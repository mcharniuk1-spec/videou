#!/usr/bin/env python3
"""Read the first page of the public Popular tab for selected football channels."""

import argparse
import json
import re
import subprocess
import sys
import time
from urllib.error import HTTPError

import harvest

CHANNELS = {
    'Tifo Football by The Athletic', 'Sky Sports News', 'Football Meta', 'Football Made Simple',
    'FourFourTwo', 'HITC Sevens', 'Football Daily', 'Rabona TV', 'ESPN FC', 'talkSPORT',
    'COPA90', 'Ninety', 'The United Stand', 'UEFA', 'Premier League', 'Bundesliga',
}


def fetch_popular(html):
    document = harvest.initial_data(html)
    selected = next((r for r in harvest.find(document.get('contents', {}), 'tabRenderer') if r.get('selected')), None)
    if not selected or selected.get('title') != 'Videos':
        return document, None
    chip = next((x for x in harvest.find(selected.get('content', {}), 'chipViewModel') if x.get('text') == 'Popular'), {})
    client = re.search(r'"INNERTUBE_CLIENT_VERSION":"([\d.]+)"', html)
    command = chip.get('tapCommand', {}).get('innertubeCommand', {})
    continuation = command.get('continuationCommand', {}).get('token')
    endpoint = command.get('commandMetadata', {}).get('webCommandMetadata', {}).get('apiUrl')
    if not client or not continuation or endpoint != '/youtubei/v1/browse':
        return document, None
    payload = {
        'context': {'client': {'clientName': 'WEB', 'clientVersion': client.group(1), 'hl': 'en', 'gl': 'GB'}},
        'continuation': continuation,
    }
    time.sleep(harvest.DELAY)
    response = subprocess.run(
        ['curl', '--disable', '--silent', '--show-error', '--max-time', '12', '--max-filesize',
         str(harvest.MAX_BODY_BYTES), '--header', 'Content-Type: application/json', '--data-binary', '@-',
         '--write-out', '\n%{http_code}\t%{content_type}', f'{harvest.HOST}{endpoint}?prettyPrint=false'],
        input=json.dumps(payload).encode('utf-8'), capture_output=True, check=False, timeout=15,
    )
    if response.returncode:
        raise harvest.StopHarvest('Public Popular browse request failed')
    body, trailer = response.stdout.rsplit(b'\n', 1)
    code, content_type = trailer.decode().split('\t', 1)
    if int(code) != 200 or not content_type.startswith('application/json'):
        raise harvest.StopHarvest(f'Public Popular browse returned HTTP {code}')
    result = json.loads(body)
    selected_chip = next((c for c in harvest.find(result, 'chipViewModel') if c.get('selected')), {})
    if selected_chip.get('text') != 'Popular':
        raise harvest.StopHarvest('The response did not confirm the requested Popular sort')
    selected['content'] = result
    return document, selected_chip['text']


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--channels', nargs='*')
    parser.add_argument('--refresh', action='store_true')
    args = parser.parse_args()
    names = set(args.channels) if args.channels else CHANNELS
    canonical = harvest.HERE / 'popular_observations.jsonl'
    output = harvest.HERE / 'popular_observations.refresh.jsonl' if args.refresh else canonical
    if args.refresh:
        output.write_text('', encoding='utf-8')
    log_path = harvest.HERE / 'popular_requests.jsonl'
    known = {(r['channel_id'], r['id']) for r in harvest.read_jsonl(output)}
    checked = set() if args.refresh else {r['url'] for r in harvest.read_jsonl(log_path) if r.get('result') in ('ok', 'missing', 'empty')}
    for source in harvest.load_channels():
        if source[2] not in names:
            continue
        mode = source[1] if source[1].startswith('@') else f'channel/{source[1]}'
        url = f'{harvest.HOST}/{mode}/videos?{harvest.LOCALE}'
        if url in checked:
            continue
        log = {'channel': source[2], 'url': url, 'observed_at_utc': harvest.utc_now()}
        try:
            html, http_date, final_url = harvest.fetch(url)
            document, chip = fetch_popular(html)
            rows, _ = harvest.parse_tab(document, final_url, source, 'long') if chip else ([], None)
            for i, row in enumerate(rows, 1):
                row.update(selected_filter=chip, popular_rank_eligible_video=i, listing_http_date=http_date)
            new = [r for r in rows if (r['channel_id'], r['id']) not in known]
            harvest.append(output, new)
            known.update((r['channel_id'], r['id']) for r in new)
            log.update(result='ok' if rows else 'empty', rows=len(rows), added=len(new))
        except HTTPError as exc:
            log.update(result='missing' if exc.code == 404 else exc.code)
            if exc.code != 404:
                harvest.append(log_path, [log])
                raise harvest.StopHarvest(f'Public listing returned HTTP {exc.code}') from exc
        except (harvest.StopHarvest, ValueError, subprocess.TimeoutExpired) as exc:
            log.update(result='stopped', detail=str(exc))
            harvest.append(log_path, [log])
            raise harvest.StopHarvest(str(exc)) from exc
        harvest.append(log_path, [log])
        print(source[2], log.get('rows', 0), log['result'], flush=True)
    if args.refresh and not args.channels and output.stat().st_size:
        output.replace(canonical)


if __name__ == '__main__':
    try:
        main()
    except harvest.StopHarvest as err:
        print(f'Stopped: {err}', file=sys.stderr)
        sys.exit(2)
