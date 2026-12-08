#!/usr/bin/env python3
"""Read and validate the final files and public YouTube copy for queued releases."""

import argparse
import csv
import json
import re

from preflight_release import REPLACEABLE_LEGACY_SLOTS, V10, check as check_duplicate
from production.check_motion_coverage import check as check_master


PRIVATE_CUTS = {'155': 'PlEry-cNGGE', '167': 'ML46CYQcRUY'}
OPERATOR_HEADINGS = {'TAGS', 'SETTINGS', 'LANGUAGE', 'ALTERED OR SYNTHETIC CONTENT',
                     'THUMBNAIL', 'THUMBNAIL_FRAME_SECONDS', 'END'}
PRIORITY = {episode: position for position, episode in enumerate(('059', '091', '081', '154', '118', '111'))}
TIME = r'(\d\d):(\d\d):(\d\d),(\d{3})'


def read_copy(metadata):
    lines = metadata.read_text(encoding='utf-8-sig').strip().splitlines()
    if not lines:
        raise ValueError(f'The release copy is empty: {metadata}')
    if lines[0] == 'TITLE':
        if len(lines) < 4 or lines[2:4] != ['', 'DESCRIPTION']:
            raise ValueError(f'TITLE and DESCRIPTION must be paired: {metadata}')
        title, body = lines[1], lines[4:]
    else:
        title, body = lines[0], lines[1:]
    public = []
    sections = {}
    current = public
    for line in body:
        if line in OPERATOR_HEADINGS:
            current = sections.setdefault(line, [])
        else:
            current.append(line)
    description = '\n'.join(public).strip()
    if title != title.upper() or not 1 <= len(title) <= 100:
        raise ValueError(f'The release title must be uppercase and fit YouTube: {metadata}')
    if not description or 'aboutfootball.uk' not in description.casefold():
        raise ValueError(f'The description must include the story and its About Football link: {metadata}')
    operator = {name: '\n'.join(value).strip() for name, value in sections.items()}
    return title, description, operator


def cue_millis(parts):
    hours, minutes, seconds, millis = map(int, parts)
    return ((hours * 60 + minutes) * 60 + seconds) * 1000 + millis


def validate_captions(path, duration_millis):
    content = path.read_text(encoding='utf-8-sig').strip()
    cues = re.split(r'\n[ \t]*\n', content) if content else []
    last_end = 0
    for number, cue in enumerate(cues, 1):
        lines = cue.splitlines()
        if len(lines) < 3 or lines[0] != str(number):
            raise ValueError(f'Caption {number} is malformed: {path}')
        times = re.fullmatch(f'{TIME} --> {TIME}', lines[1])
        text = ' '.join(lines[2:]).strip()
        if times is None or not text or text != text.upper():
            raise ValueError(f'Caption {number} needs uppercase text and valid timecodes: {path}')
        start = cue_millis(times.groups()[:4])
        end = cue_millis(times.groups()[4:])
        if not last_end <= start < end <= duration_millis + 50:
            raise ValueError(f'Caption {number} overlaps or falls outside the video: {path}')
        last_end = end
    if not cues:
        raise ValueError(f'There are no captions: {path}')
    return len(cues)


def release_paths(master, number):
    folders = (master.parent, master.parent.parent)
    metadata = next((folder / 'metadata.txt' for folder in folders if (folder / 'metadata.txt').is_file()), None)
    sidecar = next((folder / name for folder in folders for name in (f'{number}-en-GB.srt', f'{number}.srt')
                    if (folder / name).is_file()), None)
    if sidecar is None and master.with_suffix('.srt').is_file():
        sidecar = master.with_suffix('.srt')
    if metadata is None or sidecar is None:
        raise ValueError(f'{number} needs adjacent release copy and captions.')
    return metadata, sidecar


def package(row):
    number = row['id']
    master = V10.parent / row['artifact']
    metadata, sidecar = release_paths(master, number)
    title, description, operator = read_copy(metadata)
    old_private = PRIVATE_CUTS.get(number)
    problems = check_duplicate(number, row['event_key'], title,
                               replacement=number in REPLACEABLE_LEGACY_SLOTS, supersede_private=old_private)
    if problems:
        raise ValueError(f'{number}: ' + '\n'.join(problems))
    evidence = check_master(master, master.with_name('motion-coverage.json'))
    cues = validate_captions(sidecar, round(1000 * evidence['frames'] / evidence['fps']))
    return {'number': number, 'event_key': row['event_key'], 'style': row['style'], 'title': title,
            'master': str(master), 'master_sha256': evidence['sha256'], 'captions': str(sidecar), 'caption_count': cues,
            'real_motion_pct': evidence['real_motion_pct'], 'generated_pct': evidence['generated_pct'],
            'supersede_private': old_private, 'description': description, 'operator_fields': operator}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('episodes', nargs='*', help='Specific queued episode numbers. Default is every verified local episode.')
    parser.add_argument('--details', action='store_true', help='Include the exact public description and separate Studio fields.')
    args = parser.parse_args()
    with (V10 / 'production' / 'QUEUE.tsv').open(encoding='utf-8', newline='') as source:
        queue = list(csv.DictReader(source, delimiter='\t'))
    if len(queue) != 104 or len({row['id'] for row in queue}) != 104 or len({row['event_key'] for row in queue}) != 104:
        parser.exit(2, 'The queue must have 104 unique slots and event keys.\n')
    ready = {row['id']: row for row in queue if '90/10' in row['production_status'] and not row['published_url']}
    if len(set(args.episodes)) != len(args.episodes) or set(args.episodes) - ready.keys():
        parser.exit(2, 'Requested episodes must be distinct, locally verified and awaiting release.\n')
    numbers = args.episodes or sorted(ready, key=lambda number: PRIORITY.get(number, len(PRIORITY)))
    try:
        releases = [package(ready[number]) for number in numbers]
    except (OSError, ValueError, KeyError) as error:
        parser.exit(2, f'{error}\n')
    if len({release['master_sha256'] for release in releases}) != len(releases):
        parser.exit(2, 'The selected releases contain duplicate encoded masters.\n')
    if not args.details:
        for release in releases:
            del release['description'], release['operator_fields']
    print(json.dumps(releases, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
