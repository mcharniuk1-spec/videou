#!/usr/bin/env python3
"""Join official YouTube Atom metadata to already classified public videos."""

from datetime import datetime
import sys
from urllib.error import HTTPError
import xml.etree.ElementTree as ET

import harvest

XML_NS = {'a': 'http://www.w3.org/2005/Atom', 'yt': 'http://www.youtube.com/xml/schemas/2015',
          'm': 'http://search.yahoo.com/mrss/'}


def parse_feed(body, channel, listings, url, http_date):
    root = ET.fromstring(body)
    observed = harvest.utc_now()
    for node in root.findall('a:entry', XML_NS):
        vid = node.findtext('yt:videoId', namespaces=XML_NS)
        cid = node.findtext('yt:channelId', namespaces=XML_NS)
        if cid != channel or vid not in listings or listings[vid]['channel_id'] != channel:
            continue
        row = listings[vid]
        date = node.findtext('a:published', namespaces=XML_NS)
        desc = node.findtext('m:group/m:description', namespaces=XML_NS) or ''
        metrics = node.find('m:group/m:community/m:statistics', XML_NS)
        views_raw = metrics.get('views', '') if metrics is not None else ''
        views = int(views_raw) if views_raw.isdigit() else row['views']
        age = (datetime.fromisoformat(observed) - datetime.fromisoformat(date)).total_seconds() / 86400 if date else None
        yield {
            'id': vid, 'rss_source_url': url, 'rss_observed_at_utc': observed, 'rss_source_http_date': http_date,
            'publish_date': date, 'views': views, 'view_source': 'official YouTube Atom feed' if views_raw.isdigit() else 'listing display',
            'views_per_day': round(views / max(1, age), 2) if age is not None and age >= 0 and views is not None else None,
            'views_per_subscriber': round(views / row['subscribers'], 6) if row['subscribers'] and views is not None else None,
            'description_excerpt': desc[:700] or None, 'hashtags': harvest.hashtags(row['title'] + '\n' + desc),
        }


def main():
    listings = {r['id']: r for r in harvest.read_jsonl(harvest.HERE / 'listings.jsonl')}
    channels = {r['channel_id']: r['channel'] for r in listings.values() if r['channel_id']}
    output = harvest.HERE / 'rss_metadata.jsonl'
    log_path = harvest.HERE / 'rss_requests.jsonl'
    checked = {r['channel_id'] for r in harvest.read_jsonl(log_path) if r.get('result') in ('ok', 'missing')}
    found = {r['id'] for r in harvest.read_jsonl(output)}
    for channel, name in channels.items():
        if channel in checked:
            continue
        url = f'{harvest.HOST}/feeds/videos.xml?channel_id={channel}'
        log = {'channel_id': channel, 'channel': name, 'url': url, 'observed_at_utc': harvest.utc_now()}
        try:
            body, http_date, _ = harvest.fetch(url, ('text/xml', 'application/atom+xml', 'application/xml'))
            records = [r for r in parse_feed(body, channel, listings, url, http_date) if r['id'] not in found]
            harvest.append(output, records)
            found.update(r['id'] for r in records)
            log.update(result='ok', rows=len(records))
        except HTTPError as exc:
            log.update(result='missing' if exc.code == 404 else exc.code)
            if exc.code != 404:
                harvest.append(log_path, [log])
                raise harvest.StopHarvest(f'RSS URL returned HTTP {exc.code}') from exc
        except (harvest.StopHarvest, ET.ParseError, ValueError) as exc:
            log.update(result='stopped', detail=str(exc))
            harvest.append(log_path, [log])
            raise harvest.StopHarvest(str(exc)) from exc
        harvest.append(log_path, [log])
        print(name, log.get('rows', 0), log['result'], flush=True)


if __name__ == '__main__':
    try:
        main()
    except harvest.StopHarvest as err:
        print(f'Stopped: {err}', file=sys.stderr)
        sys.exit(2)
