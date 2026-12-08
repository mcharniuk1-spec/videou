#!/usr/bin/env python3
"""Enrich YouTube listings using their public, media-free watch pages."""

import argparse
import collections
from datetime import datetime
import re
import sys
from urllib.error import HTTPError

import harvest

ENTITY_PATTERNS = {
    'Lamine Yamal': r'\byamal\b', 'Lionel Messi': r'\bmessi\b',
    'Kylian Mbappé': r'\bmbapp[eé]\b', 'Cristiano Ronaldo': r'\bcristiano\b|\bcr7\b',
    'Ronaldo Nazário': r'\bnaz[aá]rio\b|\bR9\b', 'Jude Bellingham': r'\bjude\b|\bbellingham\b',
    'Ronaldo (unspecified)': r'\bronaldo\b', 'Erling Haaland': r'\bhaaland\b',
    'Harry Kane': r'\bharry kane\b|\bkane\b', 'Mohamed Salah': r'\bsalah\b',
    'Michael Olise': r'\bolise\b', 'Vinícius Júnior': r'\bvin[ií]cius\b|\bvini\s*j[ruú]',
    'Arsenal': r'\barsenal\b', 'Real Madrid': r'\breal madrid\b|\bhala madrid\b',
    'FC Barcelona': r'\bbarcelona\b|\bbar[cç]a\b|\bbarca\b', 'Liverpool': r'\bliverpool\b',
    'Manchester United': r'\bmanchester united\b|\bman(?:\.?|chester)?\s?utd\b',
    'Manchester City': r'\bmanchester city\b|\bman\.?\s?city\b', 'Chelsea': r'\bchelsea\b',
    'Tottenham Hotspur': r'\btottenham\b|\bspurs\b', 'Paris Saint-Germain': r'\bparis saint[- ]germain\b|\bpsg\b',
    'Bayern Munich': r'\bbayern\b', 'Inter Miami': r'\binter miami\b',
    'Al Nassr': r'\bal[- ]nassr\b', 'England': r'\bengland\b',
    'Premier League': r'\bpremier league\b', 'Champions League': r'\bchampions league\b|\bucl\b',
    'World Cup': r'\bworld cup\b|\bworldcup\b', 'La Liga': r'\bla ?liga\b',
}
TOPIC_PATTERNS = [
    ('transfer', r'\btransfer\b|\bsign(?:s|ing|ed)?\b|\bmedical\b|\bcontract\b|\bdeal\b'),
    ('tactics', r'\btactics\b|\btactical\b|\bpress(?:ing)?\b|\bformation\b|\bmidfield\b'),
    ('title race', r'\btitle race\b|\btitle contenders?\b|\brelegation\b'),
    ('review or reaction', r'\breaction\b|\breview\b|\bround.?up\b|\banalysis\b|\bbreakdown\b'),
    ('highlights or recap', r'\bhighlights?\b|\bgoals?\b|\brecap\b|\bcomeback\b'),
    ('interview', r'\binterview\b|\binterviews\b|\bpress conference\b'),
    ('history or explainer', r'\bhistory\b|\bexplained\b|\bwhat happened\b|\bwhy\b'),
    ('quiz or challenge', r'\bquiz\b|\bguess\b|\bchallenge\b|\bcan you name\b'),
]


def classify(title):
    entities = [name for name, pattern in ENTITY_PATTERNS.items() if re.search(pattern, title, re.IGNORECASE)]
    if 'Cristiano Ronaldo' in entities or 'Ronaldo Nazário' in entities:
        if 'Ronaldo (unspecified)' in entities:
            entities.remove('Ronaldo (unspecified)')
    topics = [name for name, pattern in TOPIC_PATTERNS if re.search(pattern, title, re.IGNORECASE)]
    return entities, topics


def parse_watch(html, row, http_date):
    data = harvest.initial_data(html, 'ytInitialPlayerResponse')
    status = data.get('playabilityStatus', {})
    if status.get('status') in ('LOGIN_REQUIRED', 'AGE_CHECK_REQUIRED', 'CONTENT_CHECK_REQUIRED'):
        if 'bot' in (status.get('reason') or '').lower():
            raise harvest.StopHarvest('Public YouTube watch page displayed a bot check')
        return None
    details = data.get('videoDetails', {})
    if status.get('status') != 'OK' or details.get('videoId') != row['id']:
        return None
    micro = data.get('microformat', {}).get('playerMicroformatRenderer', {})
    recorded = harvest.utc_now()
    duration_number = details.get('lengthSeconds', '')
    view_number = details.get('viewCount', '')
    views = int(view_number) if view_number.isdigit() else row['views']
    date = micro.get('publishDate')
    age = None
    if date:
        published = datetime.fromisoformat(date)
        observed = datetime.fromisoformat(recorded)
        if published.tzinfo is None:
            published = published.replace(tzinfo=observed.tzinfo)
        age = (observed - published).total_seconds() / 86400
    description = details.get('shortDescription') or ''
    entities, topics = classify(details.get('title') or row['title'])
    captions = list(harvest.find(data.get('captions', {}), 'captionTracks'))
    languages = [x.get('languageCode') for x in captions[0] if x.get('languageCode')] if captions else []
    peak = None
    page = harvest.initial_data(html)
    for heat in harvest.find(page.get('frameworkUpdates', {}), 'heatMarkers'):
        marks = [m for m in harvest.find(heat, 'heatMarkerRenderer') if m.get('heatMarkerIntensityScoreNormalized') is not None]
        if marks:
            maximum = max(marks, key=lambda x: x['heatMarkerIntensityScoreNormalized'])
            peak = {'start_milliseconds': maximum.get('timeRangeStartMillis'),
                    'normalized_intensity': maximum.get('heatMarkerIntensityScoreNormalized')}
            break
    return {
        'id': row['id'], 'detail_source_url': f"{harvest.HOST}/watch?v={row['id']}",
        'detail_observed_at_utc': recorded, 'detail_source_http_date': http_date,
        'upload_date': micro.get('uploadDate'), 'publish_date': date, 'category': micro.get('category'),
        'duration_seconds': int(duration_number) if duration_number.isdigit() else row['duration_seconds'],
        'views': views, 'view_source': 'watch videoDetails exact' if view_number.isdigit() else 'listing display',
        'views_per_day': round(views / max(1, age), 2) if age is not None and age >= 0 and views is not None else None,
        'views_per_subscriber': round(views / row['subscribers'], 6) if row['subscribers'] and views is not None else None,
        'hashtags': harvest.hashtags((details.get('title') or row['title']) + '\n' + description),
        'description_excerpt': description[:700] or None,
        'category_keywords': details.get('keywords', [])[:15],
        'topics': topics, 'entities': entities, 'classification_evidence': 'literal matches in listing/watch title',
        'caption_language_codes': languages, 'first_sentence_hook': None, 'heatmap_peak': peak,
    }


def sample_order(rows, kind):
    selected = [r for r in rows if r['kind'] == kind and r['views'] is not None]
    buckets = collections.defaultdict(collections.deque)
    for row in sorted(selected, key=lambda r: (-(r['views_per_subscriber'] or 0), -r['views'], r['id'])):
        buckets[row['channel_id']].append(row)
    return [bucket.popleft() for _ in range(max(map(len, buckets.values()), default=0)) for bucket in buckets.values() if bucket]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--long', type=int, default=50)
    parser.add_argument('--short', type=int, default=150)
    args = parser.parse_args()
    rows = list(harvest.read_jsonl(harvest.HERE / 'listings.jsonl'))
    output = harvest.HERE / 'watch_metadata.jsonl'
    log_path = harvest.HERE / 'watch_requests.jsonl'
    done = {r['id'] for r in harvest.read_jsonl(output)}
    skipped = {r['id'] for r in harvest.read_jsonl(log_path) if r.get('result') in ('unavailable', 404)}
    orders = {kind: iter(sample_order(rows, kind)[:limit]) for kind, limit in (('long', args.long), ('short', args.short))}
    while orders:
        for kind in list(orders):
            row = next(orders[kind], None)
            if row is None:
                del orders[kind]
                continue
            if row['id'] in done | skipped:
                continue
            url = f"{harvest.HOST}/watch?v={row['id']}&{harvest.LOCALE}"
            log = {'id': row['id'], 'kind': kind, 'observed_at_utc': harvest.utc_now(), 'url': url}
            try:
                html, date, _ = harvest.fetch(url)
                data = parse_watch(html, row, date)
                if data:
                    harvest.append(output, [data])
                    done.add(row['id'])
                log['result'] = 'ok' if data else 'unavailable'
            except HTTPError as exc:
                log['result'] = exc.code
                if exc.code != 404:
                    harvest.append(log_path, [log])
                    raise harvest.StopHarvest(f'Watch page returned HTTP {exc.code}') from exc
            except (harvest.StopHarvest, ValueError) as exc:
                log['result'] = str(exc)
                harvest.append(log_path, [log])
                raise harvest.StopHarvest(str(exc)) from exc
            harvest.append(log_path, [log])
            if len(done) % 25 == 0:
                print(f'{len(done)} enriched pages', flush=True)
    print(f'{len(done)} enriched pages', flush=True)


if __name__ == '__main__':
    try:
        main()
    except harvest.StopHarvest as err:
        print(f'Stopped: {err}', file=sys.stderr)
        sys.exit(2)
