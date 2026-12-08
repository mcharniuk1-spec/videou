#!/usr/bin/env python3
"""Check a story against verified uploads and the new release ledger before Studio."""

import argparse
import csv
import json
from pathlib import Path
import re
import subprocess
import sys
import unicodedata

V10 = Path(__file__).resolve().parent
PUBLISH = V10.parent / 'publish'
NAMED_RECUTS = {'010', '028'}
REPLACEABLE_LEGACY_SLOTS = {'059', '091'}


def load(path):
    with path.open(encoding='utf-8') as file:
        return json.load(file)


def normalise_title(title):
    # Keep letters and numbers, including diacritics after normalisation.
    return ' '.join(re.findall(r'[^\W_]+', unicodedata.normalize('NFKC', title).casefold()))


def is_refreshed_prior_story(number, event_key, title):
    if not event_key or not title or int(number) > 100:
        return False
    refresh_path = V10 / 'research' / 'news' / 'PRIOR_PROGRAMME_REFRESH.tsv'
    if not refresh_path.is_file():
        return False
    with refresh_path.open(encoding='utf-8', newline='') as source:
        refresh = [row for row in csv.DictReader(source, delimiter='\t') if row['id'] == number]
    if len(refresh) != 1:
        return False
    edition, = refresh
    if edition['event_key'] != event_key or edition['title'] != title or edition['archived_event_key'] == event_key:
        return False
    with (V10 / 'production' / 'QUEUE.tsv').open(encoding='utf-8', newline='') as source:
        queued = next((row for row in csv.DictReader(source, delimiter='\t') if row['id'] == number), None)
    return bool(queued and queued['cohort'] == 'Попередня' and queued['event_key'] == event_key
                and '90/10' in queued['production_status'] and (V10.parent / queued['artifact']).is_file())


def check(number, event_key, title, *, legacy_recut=False, replacement=False, supersede_private=None):
    inventory = load(V10 / 'audit' / 'legacy_inventory.json')
    audit = load(V10 / 'audit' / 'channel_audit_data.json')
    assert {row['video_id'] for row in inventory['uploads']} == {row['id'] for row in audit['uploads']}
    story_by_number = {row['number']: row for row in inventory['stories']}
    public = {row['story_number'] for row in audit['uploads']}
    reasons = []
    if supersede_private and (legacy_recut or replacement or not title or not event_key):
        return ['A private-edition supersession requires a current slot, its event key and its exact title.']
    if legacy_recut and (number not in NAMED_RECUTS or not title or not event_key):
        return ['A named legacy recut requires number 010 or 028, an event key and the exact title.']
    if replacement:
        if legacy_recut or number not in REPLACEABLE_LEGACY_SLOTS or not title or not event_key:
            return ['A replacement requires slot 059 or 091, an event key and its exact title.']
        with (V10 / 'production' / 'QUEUE.tsv').open(encoding='utf-8', newline='') as source:
            entry = next((row for row in csv.DictReader(source, delimiter='\t') if row['id'] == number), None)
        if not entry or entry['event_key'] != event_key or not entry['artifact'].startswith(
            f'v10/production/replacement/{number}/'
        ) or not (V10.parent / entry['artifact']).is_file():
            return ['The replacement event and its artefact must match the current production slot.']
    title_key = normalise_title(title) if title else None
    direct = [row for row in audit['uploads']
              if (not (legacy_recut or replacement) and row['story_number'] == number)
              or (title_key and normalise_title(row['title']) == title_key)]
    if direct:
        reasons.append('Existing public edition(s): ' + ', '.join(row['url'] for row in direct))

    full_v9_path = PUBLISH / 'published_v9_full.json'
    if legacy_recut and full_v9_path.is_file():
        existing_recut = load(full_v9_path).get(number)
        if existing_recut:
            reasons.append(f"Full recut already recorded for {number} ({existing_recut.get('visibility', 'unknown')}).")

    refreshed = is_refreshed_prior_story(number, event_key, title)
    previous_story = {} if replacement or refreshed else story_by_number.get(number, {})
    for relation in previous_story.get('editorial_overlap', []):
        if public.intersection(relation['other_ids']):
            reasons.append('Review overlapping public story: ' + relation['note'])

    ledger_path = PUBLISH / 'published_v10.json'
    ledger = load(ledger_path) if ledger_path.is_file() else []
    matching_private = [row for row in ledger if (
        row['number'] == number and row['event_key'] == event_key and row['status'] == 'private'
        and row['youtube_id'] == supersede_private and not row.get('pending_supersession')
    )] if supersede_private else []
    if supersede_private and len(matching_private) != 1:
        reasons.append('The named prior ID must match exactly one current Private edition with no pending replacement.')
    for row in ledger:
        if row in matching_private:
            continue
        # All other uploaded and in-progress copies count in the duplicate check.
        same_title = title_key and normalise_title(row.get('title', '')) == title_key
        if row['number'] == number or (event_key and row['event_key'] == event_key) or same_title:
            reasons.append(f"V10 upload or reservation already recorded for {row['number']} ({row['status']}).")
    return reasons


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('number', help='Three-digit episode number.')
    parser.add_argument('--event-key', help='Canonical event key of the current editorial angle.')
    parser.add_argument('--title', help='Exact planned article/video title.')
    edition = parser.add_mutually_exclusive_group()
    edition.add_argument('--legacy-recut', action='store_true',
                         help='Check an owner-requested recut against exact titles and recut records.')
    edition.add_argument('--replacement', action='store_true',
                         help='Check a distinct replacement story in legacy slot 059 or 091.')
    edition.add_argument('--supersede-private', metavar='YOUTUBE_ID',
                         help='Check a new master against the explicitly identified old Private cut.')
    parser.add_argument('--verify-master', action='store_true',
                        help='Verify the queued final file against its 90/10 motion record.')
    args = parser.parse_args(argv)
    if not re.fullmatch(r'[0-9]{3}', args.number):
        parser.error('Episode number must contain three digits.')
    if int(args.number) > 100 and not args.event_key:
        parser.error('A new story requires its canonical event key.')
    if args.legacy_recut and (args.number not in NAMED_RECUTS or not args.event_key or not args.title):
        parser.error('A named legacy recut requires number 010 or 028, an event key and the exact title.')
    if args.verify_master and (not args.event_key or not args.title):
        parser.error('Final verification requires the event key and the exact title.')
    if args.supersede_private and not re.fullmatch(r'[A-Za-z0-9_-]{11}', args.supersede_private):
        parser.error('An existing Private YouTube ID must contain eleven characters.')
    results = check(args.number, args.event_key, args.title, legacy_recut=args.legacy_recut,
                    replacement=args.replacement, supersede_private=args.supersede_private)
    if results:
        print('\n'.join(results))
        return 2
    if args.verify_master:
        from production.check_motion_coverage import check as verify_motion
        with (V10 / 'production' / 'QUEUE.tsv').open(encoding='utf-8', newline='') as source:
            entry = next((row for row in csv.DictReader(source, delimiter='\t') if row['id'] == args.number), None)
        if not entry or entry['event_key'] != args.event_key or not entry['artifact']:
            print('The episode, event and final file must match the current queue.')
            return 2
        master = V10.parent / entry['artifact']
        evidence = master.with_name('motion-coverage.json')
        if not master.is_file() or not evidence.is_file():
            print('The issued final file and its motion-coverage record are required.')
            return 2
        metadata = next((directory / 'metadata.txt' for directory in (master.parent, master.parent.parent)
                         if (directory / 'metadata.txt').is_file()), None)
        if metadata is None:
            print('The queued file requires its exact title and metadata beside the master.')
            return 2
        lines = metadata.read_text(encoding='utf-8').splitlines()
        if not lines or (lines[0] == 'TITLE' and len(lines) < 2):
            print('The queued metadata is missing its title.')
            return 2
        title = lines[1] if lines[0] == 'TITLE' else lines[0]
        if args.title != title:
            print('The release title must match the queued metadata exactly.')
            return 2
        try:
            result = verify_motion(master, evidence)
        except (OSError, ValueError, KeyError, subprocess.CalledProcessError) as error:
            print(str(error))
            return 2
        print(f"Verified final file: {result['real_motion_pct']}% real motion, {result['generated_pct']}% generated.")
    print('No exact match in the saved ledger. Live Studio and editorial event checks are required.')
    return 0


if __name__ == '__main__':
    sys.exit(main())
