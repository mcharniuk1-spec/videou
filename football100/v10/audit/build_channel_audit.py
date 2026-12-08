#!/usr/bin/env python3
"""Join captured Studio data, public metadata, and the 100-story inventory."""

from collections import Counter, defaultdict
from datetime import datetime
import csv
import io
import json
from pathlib import Path
import re
from statistics import median
from zipfile import ZipFile
from zoneinfo import ZoneInfo

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
LONDON = ZoneInfo('Europe/London')
CHANNEL_ID = 'UCn0Kt7EZUh9RTzPsO_qpo4g'


def rows_by_id(rows):
    result = {}
    for row in rows:
        assert row['id'] not in result, row['id']
        result[row['id']] = row
    return result


def load_retention(studio_rows, downloads):
    duration_by_title = {
        re.sub(r'[<>:"/\\|?*]', '_', row['title']): (key, int(row['duration_s']))
        for key, row in studio_rows.items()
    }
    no_graph = {'mbuAW5QmDGI', 'Z4vZRptqgGg', 'F6vyYChV4nw', '3eVqv0aKaCY',
                'uCObZ9f0t48', '4ar3haABIgg', 'Ej1L-nb4HYQ', 'FYY2IBaErMA',
                'eVh7-3tscfU', 'WkCF124-lsw'}
    curves = {}
    for archive in sorted(downloads.glob('Audience retention 2026-11-*_2026-12-01 *.zip')):
        title = archive.stem.split('_2026-12-01 ', 1)[-1]
        if title not in duration_by_title:
            continue
        key, duration = duration_by_title[title]
        with ZipFile(archive) as source:
            with source.open('All.csv') as raw:
                points = [(int(pos), float(rate)) for pos, rate in list(csv.reader(io.TextIOWrapper(raw)))[1:]]
        if not points:
            continue
        assert [x[0] for x in points] == list(range(100)), key
        # Compare three-second windows to report local drops without double-counting adjacent points.
        step = round(300 / duration)
        candidates = sorted(((points[start][1] - points[start + step][1], start)
                             for start in range(100 - step)), reverse=True)
        chosen = []
        for loss, start in candidates:
            if loss >= 5 and all(abs(start - old_start) >= step for _, old_start in chosen):
                chosen.append((loss, start))
            if len(chosen) == 2:
                break
        drops = [f'{p * duration / 100:.1f}–{(p + step) * duration / 100:.1f} с (−{loss:.1f} в.п.)'
                 for loss, p in sorted(chosen, key=lambda x: x[1])]
        curves[key] = {'source': archive.name, 'points': points, 'drops': drops}
    assert not (no_graph & curves.keys())
    return curves, no_graph


def load_studio():
    with (HERE / 'studio_metrics_20261201.psv').open(encoding='utf-8') as file:
        interactions = rows_by_id(csv.DictReader(file, delimiter='|'))
    with ZipFile(HERE / 'studio_retention_20261201.zip') as archive:
        with archive.open('Table data.csv') as raw:
            entries = list(csv.reader(io.TextIOWrapper(raw)))
    assert entries[1][0] == 'Усього'
    assert len(entries) == 51
    totals = entries[1]
    studio = {}
    for key, title, pub_date, seconds, engaged, avg, viewed, stayed, views in entries[2:]:
        row = interactions[key]
        assert key not in studio and row['title'] == title
        assert int(row['views_28d']) == int(views) and int(row['engaged_views']) == int(engaged)
        assert datetime.strptime(pub_date, '%b %d, %Y').day == int(row['day_nov_2026'])
        studio[key] = {
            'title': title, 'date': datetime.strptime(pub_date, '%b %d, %Y').date().isoformat(),
            'duration_s': int(seconds), 'engaged': int(engaged), 'avg_view_duration': avg,
            'avg_viewed': float(viewed) / 100, 'stayed': float(stayed) / 100,
            'views': int(views), 'likes': int(row['likes']), 'gained': int(row['gained']),
            'comments': int(row['comments_added']),
        }
    assert len(studio) == len(interactions) == 49
    assert sum(r['views'] for r in studio.values()) == int(totals[8]) == 17541
    assert sum(r['engaged'] for r in studio.values()) == int(totals[4]) == 8265
    return studio


def check_title_features(title, subject):
    plain_title = re.sub(r'[^\w ]+', '', title.casefold())
    subject_tokens = re.findall(r'[^\W\d_]+', subject.casefold())
    first_token = plain_title.split()[0]
    return {
        'Капслок': title == title.upper(),
        'Знак питання': '?' in title,
        'Є цифра': any(character.isdigit() for character in title),
        'Перше слово з імені або сюжету': first_token in subject_tokens[:3],
    }


def main():
    inventory = json.loads((HERE / 'legacy_inventory.json').read_text(encoding='utf-8'))
    studio = load_studio()
    with (HERE / 'public_channel_metadata_20261201.jsonl').open(encoding='utf-8') as file:
        public = rows_by_id(map(json.loads, file))
    assert set(public) - set(studio) == {'3eDPX1Psgto'}
    assert public['3eDPX1Psgto']['channel_id'] != CHANNEL_ID
    assert {row['video_id'] for row in inventory['uploads']} == set(studio)
    assert [row['number'] for row in inventory['stories']] == [f'{n:03}' for n in range(1, 101)]
    curves, no_graph = load_retention(studio, Path.home() / 'Downloads')
    (HERE / 'retention_curves_20261201.json').write_text(
        json.dumps(curves, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    groups = defaultdict(list)
    uploads = []
    for row in inventory['uploads']:
        key = row['video_id']
        metrics = studio[key]
        page = public[key]
        assert page['channel_id'] == CHANNEL_ID and page['title'] == metrics['title']
        assert page['description'] and page['thumbnail']['url'] and page['publish_date']
        published_london = datetime.fromisoformat(page['publish_date']).astimezone(LONDON)
        graph = curves.get(key)
        retention = ' • '.join(graph['drops']) if graph and graph['drops'] else None
        if graph and not retention:
            retention = 'Спадів ≥5 в.п. на вікні ~3 с не виявлено'
        provenance = ('CSV Studio' if graph else 'Studio показав недостатньо даних' if key in no_graph
                      else 'Ряд графіка не отримано')
        upload = {
            **metrics, 'story_number': row['story_number'], 'id': key, 'subject': row['story_subject'],
            'edition': row['edition'], 'url': row['url'], 'visibility': 'Public',
            'published_uk': published_london.replace(tzinfo=None).isoformat(sep=' '),
            'description': page['description'], 'hashtags': ' '.join(page['hashtags']),
            'thumbnail': page['thumbnail']['url'], 'retention': retention, 'retention_source': provenance,
            'notices': '—', 'claims': 'Studio не показав позначки у списку Shorts',
            'duplicate': 'Так' if row['same_story_edition_count'] > 1 else 'Ні',
            'same_event_notes': json.dumps(row['cross_story_overlap'], ensure_ascii=False) if row['cross_story_overlap'] else None,
            'source': page['source_url'],
        }
        uploads.append(upload)
        groups[row['edition']].append(metrics)
        for label, decision in check_title_features(metrics['title'], row['story_subject']).items():
            groups[f'{label} — {"так" if decision else "ні"}'].append(metrics)
        index = 0 if published_london.hour < 12 else 1 if published_london.hour < 18 else 2
        groups[['UK до 12:00', 'UK 12:00–17:59', 'UK від 18:00'][index]].append(metrics)
        groups['Тривалість ≤30 с' if metrics['duration_s'] <= 30 else 'Тривалість ≥31 с'].append(metrics)
    assert len(uploads) == 49 and sum(x['duplicate'] == 'Так' for x in uploads) == 29
    with (HERE / 'channel_audit_data.json').open('w', encoding='utf-8') as file:
        json.dump({'uploads': uploads, 'stories': inventory['stories'],
                   'cohorts': {label: [len(items), median(r['views'] for r in items),
                                       median(r['engaged'] for r in items),
                                       median(r['stayed'] for r in items),
                                       median(r['avg_viewed'] for r in items)]
                               for label, items in groups.items()},
                   'retention_counts': dict(Counter(row['retention_source'] for row in uploads))},
                  file, ensure_ascii=False)
    print(f'{len(uploads)} exact-title matches, {len(curves)} exported curves, {len(no_graph)} unavailable in Studio')


if __name__ == '__main__':
    main()
