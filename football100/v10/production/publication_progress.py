#!/usr/bin/env python3
"""Summarise the 104-video programme from confirmed public Studio entries."""

import argparse
import csv
import json
from pathlib import Path
import re

HERE = Path(__file__).resolve().parent
PUBLISH = HERE.parents[1] / 'publish' / 'published_v10.json'
COHORTS = (
    ('Перемонтаж V9', 4, 'зі старої черги'),
    ('Попередня', 20, 'зі старої вибірки'),
    ('Нова', 80, 'з нового збору даних'),
)
STYLES = {'comic realism': 'коміксний стиль', 'neo-synthwave': 'neo-synthwave'}


def progress():
    with (HERE / 'QUEUE.tsv').open(encoding='utf-8', newline='') as source:
        queue = list(csv.DictReader(source, delimiter='\t'))
    by_number = {row['id']: row for row in queue}
    if len(queue) != 104 or len(by_number) != len(queue):
        raise ValueError('The production queue must contain 104 distinct episode numbers.')
    events = {row['event_key'] for row in queue}
    if '' in events or len(events) != len(queue):
        raise ValueError('Every episode must have its own canonical event key.')
    programme = [row for row in queue if row['cohort'] != 'Перемонтаж V9']
    if sum(row['style'] == 'neo-synthwave' for row in programme) != 20 or sum(
        row['style'] == 'comic realism' for row in programme
    ) != 80:
        raise ValueError('The 100-story programme must contain 20 neo-synthwave and 80 comic episodes.')
    ledger = json.loads(PUBLISH.read_text(encoding='utf-8')) if PUBLISH.is_file() else []
    numbers = {entry['number'] for entry in ledger}
    assigned_ids = [entry['youtube_id'] for entry in ledger if entry.get('youtube_id')]
    if len(set(assigned_ids)) != len(assigned_ids) or len(numbers) != len(ledger):
        raise ValueError('An uploaded or reserved entry appears more than once.')
    public = [entry for entry in ledger if entry['status'] == 'public']
    for entry in ledger:
        row = by_number[entry['number']]
        status = entry['status']
        if entry['event_key'] != row['event_key']:
            raise ValueError(f'Invalid release record for {entry["number"]}.')
        youtube_id = entry.get('youtube_id')
        if status == 'reserved' and not youtube_id and not entry.get('url'):
            continue
        if not re.fullmatch(r'[A-Za-z0-9_-]{11}', youtube_id or ''):
            raise ValueError(f'Invalid uploaded edition for {entry["number"]}.')
        expected_url = f'https://www.youtube.com/shorts/{youtube_id}'
        if entry.get('url') != expected_url or (
            status == 'public' and (not entry.get('visibility_evidence') or row['published_url'] != expected_url)
        ):
            raise ValueError(f'Visibility or attached URL does not match the queue for {entry["number"]}.')
    if {row['id'] for row in queue if row['published_url']} != {entry['number'] for entry in public}:
        raise ValueError('The queue contains a public URL that is absent from the confirmed public ledger.')

    lines = ['# Публікація About Football', '', f'**{len(public)} із {len(queue)} опубліковано.**']
    for cohort, total, label in COHORTS:
        group = [row for row in queue if row['cohort'] == cohort]
        if len(group) != total:
            raise ValueError(f'Expected {total} episodes in {cohort}, found {len(group)}.')
        completed = [entry for entry in public if by_number[entry['number']]['cohort'] == cohort]
        lines.extend(('', f'## {len(completed)} із {total} {label}'))
        if completed:
            lines.append('')
        for entry in completed:
            number = entry['number']
            topic = entry.get('topic', entry['title'])
            style = f' · {STYLES[by_number[number]["style"]]}' if cohort != 'Перемонтаж V9' else ''
            lines.append(f'- **{number} · {topic}**{style}. [YouTube Short](https://www.youtube.com/shorts/{entry["youtube_id"]})')
    return '\n'.join(lines) + '\n'


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--write', action='store_true', help='Refresh PUBLICATION_PROGRESS.md next to the queue.')
    args = parser.parse_args()
    result = progress()
    if args.write:
        (HERE / 'PUBLICATION_PROGRESS.md').write_text(result, encoding='utf-8')
    print(result, end='')


if __name__ == '__main__':
    main()
