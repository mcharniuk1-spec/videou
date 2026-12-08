#!/usr/bin/env python3
"""Read public watch-page metadata for the exact Studio audit IDs."""

import csv
import json
from pathlib import Path
import re
import sys
from urllib.error import HTTPError

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / 'research' / 'youtube'))
import harvest


def main():
    with (HERE / 'studio_metrics_20261201.psv').open(encoding='utf-8') as file:
        studio_rows = list(csv.DictReader(file, delimiter='|'))
    studio_ids = {row['id'] for row in studio_rows}
    assert len(studio_ids) == len(studio_rows) == 49
    output = HERE / 'public_channel_metadata_20261201.jsonl'
    log = HERE / 'public_metadata_requests_20261201.jsonl'
    known = {row['id'] for row in harvest.read_jsonl(output)}
    for video_id in sorted(studio_ids | {'3eDPX1Psgto'}):
        assert re.fullmatch(r'[A-Za-z0-9_-]{11}', video_id)
        if video_id in known:
            continue
        url = f'{harvest.HOST}/watch?v={video_id}&{harvest.LOCALE}'
        try:
            document, date, _ = harvest.fetch(url)
            player = harvest.initial_data(document, 'ytInitialPlayerResponse')
            playability = player.get('playabilityStatus', {})
            if playability.get('status') in {'LOGIN_REQUIRED', 'AGE_CHECK_REQUIRED', 'CONTENT_CHECK_REQUIRED'}:
                raise harvest.StopHarvest(f'YouTube public access gate for {video_id}')
            details = player.get('videoDetails', {})
            if playability.get('status') != 'OK' or details.get('videoId') != video_id:
                harvest.append(log, [{'id': video_id, 'result': 'unavailable'}])
                continue
            micro = player.get('microformat', {}).get('playerMicroformatRenderer', {})
            thumbnails = details.get('thumbnail', {}).get('thumbnails', [])
            thumbnail = max(thumbnails, key=lambda row: row['width'], default={})
            description = details.get('shortDescription', '')
            harvest.append(output, [{
                'id': video_id,
                'channel_id': details.get('channelId'),
                'title': details.get('title'),
                'description': description,
                'hashtags': harvest.hashtags(description),
                'thumbnail': thumbnail,
                'publish_date': micro.get('publishDate'),
                'upload_date': micro.get('uploadDate'),
                'source_url': url,
                'source_http_date': date,
                'observed_at_utc': harvest.utc_now(),
            }])
        except HTTPError as error:
            harvest.append(log, [{'id': video_id, 'result': error.code}])
            if error.code != 404:
                raise
    print(f'{sum(1 for _ in harvest.read_jsonl(output))} watch pages captured', flush=True)


if __name__ == '__main__':
    main()
