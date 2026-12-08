#!/usr/bin/env python3
"""Collect public YouTube HTML metadata into a separate, resumable V10 corpus."""

import argparse
import collections
from datetime import datetime, timezone
import json
from pathlib import Path
import re
import sys
import subprocess
import time
from urllib.error import HTTPError
from urllib.parse import urlsplit

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
HOST = 'https://www.youtube.com'
LOCALE = 'hl=en&gl=GB'
VIDEO_ID = re.compile(r'[A-Za-z0-9_-]{11}\Z')
BLOCKED = {401, 403, 429, 451}
MAX_BODY_BYTES = 5_000_000
DELAY = 0.85


class StopHarvest(Exception):
    """Stop the run when the source rejects access or raises a challenge."""


def utc_now():
    return datetime.now(timezone.utc).isoformat(timespec='seconds')


def fetch(url, content_types=('text/html',)):
    if urlsplit(url).hostname != 'www.youtube.com':
        raise ValueError('Only www.youtube.com public metadata pages are allowed.')
    time.sleep(DELAY)
    response = subprocess.run(
        ['curl', '--disable', '--silent', '--show-error', '--max-time', '12', '--max-filesize',
         str(MAX_BODY_BYTES), '--write-out', '\n%{http_code}\t%{content_type}\t%{redirect_url}\t%header{date}', url],
        capture_output=True, check=False, timeout=15,
    )
    if response.returncode:
        raise StopHarvest(response.stderr.decode('utf-8', errors='replace').strip())
    body, trailer = response.stdout.rsplit(b'\n', 1)
    code, content_type, redirect, date = trailer.decode().split('\t', 3)
    status = int(code)
    if status >= 400:
        raise HTTPError(url, status, 'YouTube HTML request', None, None)
    if redirect:
        raise StopHarvest(f'Unfollowed redirect to {urlsplit(redirect).hostname}')
    if not content_type.startswith(content_types):
        raise StopHarvest('Unexpected content type')
    return body.decode('utf-8'), date, url


def initial_data(html, name='ytInitialData'):
    match = re.search(rf'\b{re.escape(name)}\s*=\s*(?=\{{)', html)
    if match:
        return json.JSONDecoder().raw_decode(html, match.end())[0]
    return {}


def find(obj, key):
    if isinstance(obj, dict):
        for k, v in obj.items():
            if k == key:
                yield v
            yield from find(v, key)
    elif isinstance(obj, list):
        for entry in obj:
            yield from find(entry, key)


def text(obj):
    if isinstance(obj, str):
        return obj
    if not isinstance(obj, dict):
        return ''
    return obj.get('content') or obj.get('simpleText') or ''.join(r.get('text', '') for r in obj.get('runs', []))


def count(value):
    raw = value.lower().replace(',', '').strip()
    m = re.match(r'^(\d+(?:\.\d+)?)\s*(million|thousand|billion|[kmb]\b)?', raw)
    if not m:
        return None
    n, suffix = m.groups()
    scale = {'k': 1_000, 't': 1_000, 'm': 1_000_000, 'b': 1_000_000_000}
    return int(round(float(n) * scale[suffix[0]])) if suffix else int(float(n))


def duration(value):
    if not re.fullmatch(r'\d{1,2}(?::\d{2}){1,2}', value):
        return None
    result = 0
    for part in value.split(':'):
        result = result * 60 + int(part)
    return result


def hashtags(value):
    return list(dict.fromkeys(re.findall(r'(?<!\w)#[\w]+', value)))


def read_jsonl(path):
    if path.exists():
        with path.open(encoding='utf-8') as file:
            for line in file:
                if line.strip():
                    yield json.loads(line)


def append(path, rows):
    with path.open('a', encoding='utf-8') as file:
        for row in rows:
            file.write(json.dumps(row, ensure_ascii=False) + '\n')


def load_channels():
    with (HERE / 'channels.tsv').open(encoding='utf-8') as file:
        return [line.rstrip('\n').split('\t') for line in file if line.strip()]


def parse_tab(document, source_url, demographics, kind):
    tab = 'Shorts' if kind == 'short' else 'Videos'
    selected = next((r for r in find(document.get('contents', {}), 'tabRenderer') if r.get('selected')), {})
    if selected.get('title') != tab:
        return [], None
    channel_meta = document.get('metadata', {}).get('channelMetadataRenderer', {})
    channel_id = channel_meta.get('externalId')
    if not channel_id:
        channel_id = selected.get('endpoint', {}).get('browseEndpoint', {}).get('browseId')
    profile = next(find(document.get('header', {}), 'pageHeaderViewModel'), {})
    subs_raw = next((text(x) for x in find(profile.get('metadata', {}), 'text')
                     if ' subscriber' in text(x)), '')
    ch_name = channel_meta.get('title') or demographics[2]
    content = selected.get('content', {})
    gen = find(content, 'shortsLockupViewModel' if kind == 'short' else 'lockupViewModel')
    out = []
    for item in gen:
        if kind == 'short':
            tap = item.get('onTap', {}).get('innertubeCommand', {})
            vid = tap.get('reelWatchEndpoint', {}).get('videoId', '')
            fmt = tap.get('commandMetadata', {}).get('webCommandMetadata', {}).get('webPageType')
            if fmt != 'WEB_PAGE_TYPE_SHORTS':
                continue
            metadata = item.get('overlayMetadata', {})
            title = text(metadata.get('primaryText'))
            views_raw = text(metadata.get('secondaryText'))
            age_raw, length = '', None
            thumb = next(iter(find(item.get('thumbnailViewModel', {}), 'sources')), [])
            fmt_evidence = 'channel Shorts tab and WEB_PAGE_TYPE_SHORTS'
        else:
            if item.get('contentType') != 'LOCKUP_CONTENT_TYPE_VIDEO':
                continue
            vid = item.get('contentId', '')
            metadata = item.get('metadata', {}).get('lockupMetadataViewModel', {})
            title = text(metadata.get('title'))
            metadata_rows = metadata.get('metadata', {})
            labels = list(find(metadata_rows, 'accessibilityLabel'))
            labels.extend(text(label) for label in find(metadata_rows, 'text'))
            views_raw = next((v for v in labels if v.endswith((' view', ' views'))), '')
            age_raw = next((v for v in labels if v.endswith(' ago')), '')
            length = next((d for badge in find(item.get('contentImage', {}), 'thumbnailBadgeViewModel')
                           if (d := duration(text(badge.get('text')))) is not None), None)
            if length is None or length <= 60:
                continue
            thumb = next(iter(find(item.get('contentImage', {}), 'sources')), [])
            fmt_evidence = 'channel Videos tab and video runtime >60 seconds'
        if not VIDEO_ID.fullmatch(vid) or not title:
            continue
        views = count(views_raw)
        subscribers = count(subs_raw)
        out.append({
            'id': vid, 'kind': kind, 'title': title, 'channel': ch_name, 'channel_id': channel_id,
            'url': f'{HOST}/shorts/{vid}' if kind == 'short' else f'{HOST}/watch?v={vid}',
            'source_url': source_url, 'format_evidence': fmt_evidence, 'channel_group': demographics[0],
            'source_observed_at_utc': utc_now(), 'thumbnail_url': thumb[-1].get('url') if thumb else None,
            'subscribers': subscribers, 'subscriber_display': subs_raw or None,
            'views': views, 'view_display': views_raw or None, 'duration_seconds': length,
            'views_per_subscriber': round(views / subscribers, 6) if subscribers and views is not None else None,
            'views_per_day': None, 'upload_date': None, 'published_age_display': age_raw or None,
            'hashtags': hashtags(title), 'description_excerpt': None, 'topic': None,
            'entities': None, 'first_sentence_hook': None, 'heatmap_peak': None,
        })
    chip = next((x for x in find(content, 'chipViewModel') if x.get('selected')), {})
    return out, chip.get('text')


def run_listings(args):
    baseline = json.loads((ROOT / 'corpus' / 'corpus_all.json').read_text(encoding='utf-8'))
    baseline_ids = {row['id'] for row in baseline}
    rows_path = HERE / 'listings.jsonl'
    seen = baseline_ids | {row['id'] for row in read_jsonl(rows_path)}
    tallies = collections.Counter(row['kind'] for row in read_jsonl(rows_path))
    log_path = HERE / 'requests.jsonl'
    checked = {r['url'] for r in read_jsonl(log_path) if r.get('result') in ('ok', 'missing', 'empty')}
    sources = load_channels()
    # Round-robin source types so every lane is represented before the target is filled.
    grouped = collections.defaultdict(collections.deque)
    for source in sources:
        grouped[source[0]].append(source)
    ordered = [group.popleft() for _ in range(max(map(len, grouped.values()))) for group in grouped.values() if group]
    for source in ordered:
        mode = source[1] if source[1].startswith('@') else f'channel/{source[1]}'
        for kind, tab in (('long', 'videos'), ('short', 'shorts')):
            if tallies[kind] >= args.target:
                continue
            url = f'{HOST}/{mode}/{tab}?{LOCALE}'
            if url in checked:
                continue
            log = {'url': url, 'kind': kind, 'channel': source[2], 'observed_at_utc': utc_now()}
            try:
                html, date_header, final_url = fetch(url)
                parsed, selected_filter = parse_tab(initial_data(html), final_url, source, kind)
                new = []
                for row in parsed:
                    if row['id'] not in seen:
                        new.append(row)
                        seen.add(row['id'])
                append(rows_path, new)
                tallies[kind] += len(new)
                log.update(result='ok' if parsed else 'empty', seen_count=len(parsed), new_count=len(new),
                           source_http_date=date_header, selected_filter=selected_filter)
            except HTTPError as exc:
                log.update(result='missing' if exc.code == 404 else 'http_error', status=exc.code)
                append(log_path, [log])
                if exc.code in BLOCKED:
                    raise StopHarvest(f'Source returned HTTP {exc.code}') from exc
                if exc.code == 404:
                    continue
                if exc.code >= 500:
                    raise StopHarvest(f'Source returned HTTP {exc.code}') from exc
                continue
            except (StopHarvest, subprocess.TimeoutExpired, ValueError) as exc:
                log.update(result=type(exc).__name__, detail=str(exc))
                append(log_path, [log])
                raise StopHarvest(str(exc)) from exc
            append(log_path, [log])
            print(f'{kind:5} {source[2]}: +{len(new)} ({tallies[kind]} total)', flush=True)
    print(dict(tallies), flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--target', type=int, default=1000)
    args = parser.parse_args()
    try:
        run_listings(args)
    except StopHarvest as exc:
        print(f'Stopped: {exc}', file=sys.stderr)
        return 2
    return 0


if __name__ == '__main__':
    sys.exit(main())
