#!/usr/bin/env python3
"""Collect only public football publisher metadata. Run from any directory."""

import argparse
from collections import Counter, defaultdict
from concurrent.futures import ThreadPoolExecutor
from datetime import date, datetime, timedelta, timezone
from email.utils import parsedate_to_datetime
from hashlib import sha256
import html
import importlib.util
import json
from pathlib import Path
import re
import time
from urllib.error import HTTPError
from urllib.parse import urljoin, urlsplit, urlunsplit
from urllib.request import Request, urlopen
import xml.etree.ElementTree as ET

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
MAX_BYTES = 16_000_000
CONSUMER = 'AboutFootballResearch/1.0 (public metadata only)'
MONTHS = 'jan feb mar apr may jun jul aug sep oct nov dec'.split()
GUARDIAN_DATE = re.compile(r'^/football/(?:live/)?(\d{4})/([a-z]{3})/(\d{2})/')
GUARDIAN_CARD = re.compile(
    r'<h3\b[^>]*>\s*<a\b[^>]*\bhref="([^"]+)"[^>]*>.*?'
    r'<span class="js-headline-text">(.*?)</span>.*?</h3>', re.DOTALL,
)
BBC_TEAMS = '''arsenal aston-villa afc-bournemouth brentford brighton-and-hove-albion chelsea
coventry-city crystal-palace everton fulham hull-city ipswich-town leeds-united liverpool
manchester-city manchester-united newcastle-united nottingham-forest sunderland tottenham-hotspur
west-ham-united wolverhampton-wanderers celtic rangers wrexham leicester-city southampton
sheffield-united middlesbrough norwich-city burnley west-bromwich-albion stoke-city derby-county
blackburn-rovers swansea-city portsmouth sheffield-wednesday cardiff-city birmingham-city'''.split()
BBC_COMPETITIONS = '''premier-league championship league-one league-two womens-super-league
scottish-premiership champions-league europa-league conference-league european-football
international-football fa-cup league-cup womens-football national-league'''.split()
ESPN_LEAGUES = '''eng.1 eng.2 eng.3 eng.fa eng.league_cup esp.1 ger.1 ita.1 fra.1 ned.1 por.1
uefa.champions uefa.europa uefa.europa.conf uefa.nations sco.1 usa.1 mex.1 bra.1 arg.1
fifa.world fifa.friendly saudi.1 eng.w.1 uefa.wchampions usa.nwsl concacaf.champions
conmebol.libertadores conmebol.sudamericana aus.1 fifa.wwc'''.split()
PRIORITIES = {
    'Lamine Yamal': r'\byamal\b', 'Lionel Messi': r'\bmessi\b', 'Kylian Mbappé': r'\bmbappe\b',
    'Cristiano Ronaldo': r'\bcristiano\b|\bal nassr\b|\bcr7\b',
    'Ronaldo Nazário': r'\bronaldo nazario\b|\br9\b', 'Jude Bellingham': r'\bbellingham\b',
}
REJECT = re.compile(r'\b(?:odds|bookmakers?|sportsbooks?|betting|bet builder|promo code)\b', re.I)


def clean(text):
    return ' '.join(html.unescape(re.sub(r'<[^>]+>', ' ', text or '')).split())


def parse_date(text):
    if not text:
        return None
    try:
        return datetime.fromisoformat(text.replace('Z', '+00:00')).date()
    except ValueError:
        try:
            return parsedate_to_datetime(text).date()
        except (ValueError, TypeError):
            return None


def canonical(link):
    u = urlsplit(link)
    host = u.netloc.lower().removeprefix('www.')
    path = u.path.rstrip('/')
    if host in {'bbc.co.uk', 'bbc.com'}:
        host = 'bbc.com'
        path = path.removesuffix('/amp')
    if host.endswith('espn.co.uk') or host.endswith('espn.in'):
        host = 'espn.com'
    return urlunsplit(('https', host, path, '', '')) if host and path else ''


def article_identity(link):
    link = canonical(link)
    host = urlsplit(link).netloc
    patterns = {'goal.com': r'/(blt[\da-f]+)$', 'espn.com': r'/id/(\d+)(?:/|$)',
                'skysports.com': r'/football/news/\d+/(\d+)(?:/|$)',
                'fcbarcelona.com': r'/news/(\d+)(?:/|$)'}
    match = re.search(patterns[host], link) if host in patterns else None
    return f'{host}:{match.group(1)}' if match else link


def is_editorial_article(source, link):
    path = urlsplit(link).path
    if source == 'BBC Sport':
        return bool(re.match(r'/sport/football/(?:articles/|\d+)', path))
    if source == 'The Guardian':
        return bool(GUARDIAN_DATE.match(path))
    if source == 'Sky Sports':
        return path.startswith('/football/news/')
    if source == 'FIFA':
        return path.startswith('/en/')
    if source == 'FC Barcelona':
        return path.startswith('/en/football/')
    if source == 'FourFourTwo':
        return not path.startswith(('/quiz/', '/deals/', '/buying-guides/')) and '/watch-' not in path
    if source == 'GOAL':
        return bool(re.match(r'/en(?:-gb)?/(?:news|lists)/', path)) and not re.search(
            r'/(?:watch-|live-stream-|where-to-watch-|how-to-watch-)', path,
        )
    if source == 'ESPN':
        return bool(re.match(r'/soccer/(?:story|report|recap|preview)/', path))
    return True


def meta(source, link, headline, published, summary='', kind='rss'):
    return {'source': source, 'url': link, 'canonical_url': canonical(link), 'headline': clean(headline),
            'date': published.isoformat() if published else None, 'date_basis': kind, '_summary': clean(summary)}


def parse_feed(source, url, body):
    root = ET.fromstring(body)
    for item in root.findall('.//item'):
        link = item.findtext('link') or ''
        if source == 'Sky Sports' and '/football/' not in link:
            continue
        yield meta(source, link, item.findtext('title'), parse_date(item.findtext('pubDate') or item.findtext('{*}date')),
                   item.findtext('description'))


def parse_sitemap(source, url, body):
    root = ET.fromstring(body)
    for item in root.findall('{*}url'):
        news = item.find('{*}news')
        if news is None:
            continue
        link = item.findtext('{*}loc') or ''
        if source == 'Sky Sports' and '/football/' not in link:
            continue
        pub = parse_date(news.findtext('{*}publication_date'))
        yield meta(source, link, news.findtext('{*}title'), pub, kind='news sitemap publication_date')


def parse_espn(source, url, body):
    for item in json.loads(body)['articles']:
        if item.get('type') not in {'HeadlineNews', 'Story', 'Preview', 'Recap', 'Blog', 'Media'}:
            continue
        link = item.get('links', {}).get('web', {}).get('href', '')
        if not re.search(r'/soccer/(?:story|report|recap|preview)/', link):
            continue
        yield meta(source, link, item.get('headline'), parse_date(item.get('published')),
                   item.get('description'), kind='publisher JSON published')


def parse_guardian(source, url, body):
    for link, title in GUARDIAN_CARD.findall(body.decode('utf-8')):
        link = urljoin(url, html.unescape(link))
        match = GUARDIAN_DATE.match(urlsplit(link).path)
        if not match:
            continue
        year, month, day = match.groups()
        published = date(int(year), MONTHS.index(month) + 1, int(day))
        yield meta(source, link, title, published, kind='dated publisher archive link')


def source_groups(start, end):
    guardian = [('rss', 'https://www.theguardian.com/football/rss')]
    for days in range((end - start).days + 1):
        d = end - timedelta(days=days)
        guardian.append(('archive', f'https://www.theguardian.com/football/{d.year}/{MONTHS[d.month-1]}/{d.day:02}/all'))
    return {
        'BBC Sport': [('rss', 'https://feeds.bbci.co.uk/sport/football/rss.xml')]
                     + [('rss', f'https://feeds.bbci.co.uk/sport/football/teams/{team}/rss.xml') for team in BBC_TEAMS]
                     + [('rss', f'https://feeds.bbci.co.uk/sport/football/{comp}/rss.xml') for comp in BBC_COMPETITIONS],
        'The Guardian': guardian,
        'ESPN': [('rss', 'https://www.espn.com/espn/rss/soccer/news')]
                + [('espn', f'https://site.api.espn.com/apis/site/v2/sports/soccer/{league}/news?limit=50')
                   for league in ESPN_LEAGUES],
        'Sky Sports': [('rss', 'https://www.skysports.com/rss/11095'),
                       ('sitemap', 'https://www.skysports.com/sitemap/sitemap-news.xml')],
        'FourFourTwo': [('rss', 'https://www.fourfourtwo.com/feeds/all')],
        'Le Monde': [('rss', 'https://www.lemonde.fr/en/football/rss_full.xml')],
        'GOAL': [('sitemap', 'https://www.goal.com/en/sitemap/google-news.xml'),
                 ('sitemap', 'https://www.goal.com/en-gb/sitemap/google-news.xml')],
        'Bundesliga': [('sitemap', 'https://www.bundesliga.com/sitemaps/en/sitemap-news.xml')],
        'FIFA': [('sitemap', 'https://cxm-api.fifa.com/fifaplusweb/api/sitemaps/news/0')],
        'FC Barcelona': [('sitemap', 'https://www.fcbarcelona.com/en/sitemap/articles/detailed.xml')],
        'Football Italia': [('rss', 'https://football-italia.net/feed/')]
            + [('rss', f'https://football-italia.net/category/{name}/feed/')
               for name in ['serie-a', 'champions-league', 'serie-b', 'serie-a-news', 'transfers', 'azzurri']],
    }


PARSERS = {'rss': parse_feed, 'sitemap': parse_sitemap, 'espn': parse_espn, 'archive': parse_guardian}


def collect_group(source, endpoints, delay):
    records, checks, blocked_hosts = [], [], set()
    for method, url in endpoints:
        host = urlsplit(url).netloc
        check = {'source': source, 'url': url, 'parser': method}
        checks.append(check)
        if host in blocked_hosts:
            check['result'] = 'skipped after endpoint block'
            continue
        started = time.monotonic()
        try:
            with urlopen(Request(url, headers={'User-Agent': CONSUMER}), timeout=14) as response:
                body = response.read(MAX_BYTES + 1)
                check.update(http_status=response.status, response_date=response.headers.get('Date'),
                             body_sha256=sha256(body).hexdigest(), bytes=len(body), final_url=response.url)
                if len(body) > MAX_BYTES:
                    raise ValueError(f'Exceeded {MAX_BYTES} bytes')
            found = list(PARSERS[method](source, url, body))
            for row in found:
                row['discovery_url'] = url
                records.append(row)
            check.update(result='ok', records=len(found))
        except HTTPError as error:
            check.update(result='http error', http_status=error.code)
            if error.code in {401, 403, 429}:
                blocked_hosts.add(host)
        except (OSError, ValueError, ET.ParseError, KeyError) as error:
            check.update(result='read or parse error', detail=str(error))
        time.sleep(max(0, delay - (time.monotonic() - started)))
    return records, checks


def load_rules():
    spec = importlib.util.spec_from_file_location('legacy_news_dedupe', ROOT / 'news' / 'dedupe.py')
    rules = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(rules)
    return rules


def writing_jsonl(filename, rows):
    (HERE / filename).write_text(''.join(json.dumps(row, ensure_ascii=False) + '\n' for row in rows), encoding='utf-8')


def analyse(records, checks, start, end):
    rules = load_rules()
    known = json.loads((ROOT / 'news' / 'news_dedup.json').read_text(encoding='utf-8'))
    known_urls = {article_identity(url) for row in known for url in row['sources']}
    seen, rejects, all_by_source = {}, Counter(), Counter(row['source'] for row in records)
    for record in records:
        if not record['headline'] or not record['canonical_url']:
            rejects['missing headline or URL'] += 1
            continue
        pub = parse_date(record['date'])
        if pub is None or not start <= pub <= end:
            rejects['outside publication window or undated'] += 1
            continue
        if REJECT.search(record['headline']):
            rejects['excluded topic in headline'] += 1
            continue
        if not is_editorial_article(record['source'], record['url']):
            rejects['alternate language, multimedia, or non-article route'] += 1
            continue
        key = article_identity(record['url'])
        if key in known_urls:
            rejects['known URL in V9'] += 1
            continue
        if key in seen:
            rejects['repeat URL within run'] += 1
            seen[key]['discovery_urls'].add(record['discovery_url'])
            if not seen[key]['_summary'] and record['_summary']:
                seen[key]['_summary'] = record['_summary']
            continue
        record['discovery_urls'] = {record['discovery_url']}
        seen[key] = record

    def item_raw(row):
        summary = row.get('_summary')
        return {'headline': row['headline'], 'url': row.get('canonical_url') or canonical(row['url']), 'date': row['date'],
                'facts': [summary] if summary else row.get('facts', []), 'entities': row.get('entities', []),
                'source_domain': urlsplit(row['url']).netloc.removeprefix('www.')}

    fresh = list(seen.values())
    comparison = [{'headline': r['headline'], 'url': r['sources'][0], 'date': r['date'],
                   'facts': r['facts'], 'entities': r['entities'], 'source_domain': r['source_domain']}
                  for r in known if r['sources'] and parse_date(r['date']) and
                  start - timedelta(days=7) <= parse_date(r['date']) <= end]
    old_count = len(comparison)
    items = [rules.Item(i, item_raw(row), 'legacy' if i < old_count else 'current')
             for i, row in enumerate(comparison + fresh)]
    idf_h = rules.build_idf(items, 'tok')
    idf_f = rules.build_idf(items, 'ftok')
    cluster_rows, overlaps, kept_articles = [], [], []
    for members in rules.cluster(items, idf_h, idf_f):
        new = [fresh[i-old_count] for i in members if i >= old_count]
        if not new:
            continue
        historical = [comparison[i] for i in members if i < old_count]
        if historical:
            overlaps.extend({**r, 'matched_v9_headlines': [h['headline'] for h in historical]} for r in new)
            continue
        new.sort(key=lambda r: (r['date'], r['source'], r['canonical_url']), reverse=True)
        cluster_key = min(r['canonical_url'] for r in new)
        cid = 'news-' + sha256(cluster_key.encode()).hexdigest()[:12]
        entities = {entity for r in new for entity, pattern in PRIORITIES.items()
                    if re.search(pattern, rules.norm_text(r['headline'] + ' ' + r['_summary']))}
        sources = sorted({r['source'] for r in new})
        tokens = Counter(token for r in new for token in rules.tokens(r['headline']))
        cluster_rows.append({'event_id': cid, 'headline': new[0]['headline'], 'date': new[0]['date'],
                             'source_count': len(sources), 'source_names': sources, 'article_count': len(new),
                             'entities': sorted(entities), 'keywords': [token for token, _ in tokens.most_common(8)],
                             'articles': [{'source': r['source'], 'url': r['url'], 'headline': r['headline'],
                                           'date': r['date']} for r in new]})
        for r in new:
            r['event_id'] = cid
            r['headline_entities'] = sorted(entity for entity, pattern in PRIORITIES.items()
                                           if re.search(pattern, rules.norm_text(r['headline'])))
            kept_articles.append(r)

    def clean_record(row):
        return {key: sorted(value) if isinstance(value, set) else value for key, value in row.items()
                if key != '_summary' and key != 'discovery_url'}

    cluster_rows.sort(key=lambda r: (r['date'], r['event_id']), reverse=True)
    kept_articles.sort(key=lambda r: (r['date'], r['source'], r['canonical_url']), reverse=True)
    writing_jsonl('ARTICLES.jsonl', map(clean_record, kept_articles))
    writing_jsonl('EVENTS.jsonl', cluster_rows)
    writing_jsonl('V9_OVERLAPS.jsonl', map(clean_record, overlaps))
    writing_jsonl('SOURCE_CHECKS.jsonl', checks)
    counts = {
        'collected_at_utc': datetime.now(timezone.utc).isoformat(timespec='seconds'),
        'start': start.isoformat(), 'end': end.isoformat(),
        'historical_event_count': len(known), 'historical_spot_window_count': old_count,
        'source_record_count': len(records), 'source_outcomes': dict(Counter(c['result'] for c in checks)),
        'exclusions_by_reason': dict(rejects), 'historical_fuzzy_overlap_articles': len(overlaps),
        'distinct_articles': len(kept_articles), 'heuristically_distinct_event_clusters': len(cluster_rows),
        'outlets': {name: {'source_rows': count, 'accepted_articles': accepted, 'fresh_since_2026_11_21': fresh_count}
                    for name, count in sorted(all_by_source.items())
                    for accepted in [sum(r['source'] == name for r in kept_articles)]
                    for fresh_count in [sum(r['source'] == name and r['date'] >= '2026-11-21' for r in kept_articles)]},
        'since_2026_11_21_articles': sum(r['date'] >= '2026-11-21' for r in kept_articles),
        'since_2026_11_21_events': sum(r['date'] >= '2026-11-21' for r in cluster_rows),
        'cross_outlet_review_candidates': sum(r['source_count'] > 1 for r in cluster_rows),
        'entities_event_counts': dict(Counter(e for r in cluster_rows for e in r['entities'])),
    }
    (HERE / 'COUNTS.json').write_text(json.dumps(counts, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    print(json.dumps(counts, ensure_ascii=False, indent=2))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--start', type=date.fromisoformat, default=date(2026, 11, 12))
    parser.add_argument('--end', type=date.fromisoformat, default=date(2026, 12, 1))
    parser.add_argument('--delay', type=float, default=0.85)
    args = parser.parse_args()
    if args.delay < 0.6 or args.start > args.end:
        parser.error('Use a valid date range and a delay of at least 0.6 seconds per host group')
    records, checks = [], []
    with ThreadPoolExecutor(max_workers=5) as pool:
        groups = source_groups(args.start, args.end)
        pending = [pool.submit(collect_group, source, endpoints, args.delay) for source, endpoints in groups.items()]
        for job in pending:
            group_records, group_checks = job.result()
            records.extend(group_records)
            checks.extend(group_checks)
    analyse(records, checks, args.start, args.end)


if __name__ == '__main__':
    main()
