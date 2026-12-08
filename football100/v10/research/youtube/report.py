#!/usr/bin/env python3
"""Verify corpus coverage and produce analysis and browser review queues."""

import collections
import csv
import json
import re
import statistics

import enrich
import harvest

MIXED_CHANNELS = {'BBC Sport', 'Sky Sports News', 'ESPN UK', 'talkSPORT'}
OTHER_SPORTS = re.compile(
    r'\bbasketball\b|\bbaloncesto\b|\beuroleague\b|\bbar[çc]a basket\b|\bnba\b|\bnfl\b|\bf1\b|'
    r'\bformula 1\b|\bformula one\b|\bcricket\b|\bsandpapergate\b|\brush?by\b|\btennis\b|'
    r'\bdarts\b|\bwrestling\b|\bboxing\b|\bhandball team\b|\bmotogp\b|\bfutsal\b|\bclub rugbi\b',
    re.IGNORECASE,
)


def count_by_kind(rows):
    return dict(collections.Counter(r['kind'] for r in rows))


def write_jsonl(path, rows):
    with path.open('w', encoding='utf-8') as file:
        for row in rows:
            file.write(json.dumps(row, ensure_ascii=False) + '\n')


def filtered_reason(row):
    if row['channel'] in MIXED_CHANNELS:
        return 'mixed-sport outlet; segregated from the football-only count'
    if OTHER_SPORTS.search(row['title']):
        return 'title matches another sport; manually inspect before promotion'
    if not row['channel_id'] or row['views'] is None:
        return 'required source identity or view count missing'
    return None


def median(rows, field):
    present = [r[field] for r in rows if r.get(field) is not None]
    return int(round(statistics.median(present))) if present else None


def link(row):
    title = row['title'].replace('[', '').replace(']', '').replace('|', '/').replace('\n', ' ')
    return f'[{title}]({row["url"]})'


def rank_watch_queue(rows, visual):
    targets = {'short': 150, 'long': 50}
    output = harvest.HERE / 'ranked_browser_review.csv'
    with output.open('w', encoding='utf-8', newline='') as file:
        writer = csv.writer(file)
        writer.writerow(['kind', 'rank', 'id', 'channel', 'title', 'url', 'view_count', 'views_per_subscriber',
                         'views_per_day', 'duration_seconds', 'first_2_seconds', 'cut_rhythm', 'captions',
                         'most_replayed', 'thumbnail', 'sound', 'status'])
        for kind, n in targets.items():
            for i, row in enumerate(enrich.sample_order(rows, kind)[:n], 1):
                observation = visual.get(row['id'], {})
                writer.writerow([kind, i, row['id'], row['channel'], row['title'], row['url'], row['views'],
                                 row['views_per_subscriber'], row['views_per_day'], row['duration_seconds'],
                                 *[observation.get(field, '') for field in ('first_2_seconds', 'cut_rhythm',
                                     'captions', 'most_replayed', 'thumbnail', 'sound')],
                                 observation.get('status', 'requires browser viewing')])


def main():
    here = harvest.HERE
    raw = list(harvest.read_jsonl(here / 'listings.jsonl'))
    historical = json.loads((harvest.ROOT / 'corpus' / 'corpus_all.json').read_text(encoding='utf-8'))
    historical_ids = {row['id'] for row in historical}
    listings = {row['id']: row for row in raw}
    observations = list(harvest.read_jsonl(here / 'watch_metadata.jsonl'))
    detail = {r['id']: r for r in observations}
    feed_rows = list(harvest.read_jsonl(here / 'rss_metadata.jsonl'))
    feeds = {r['id']: r for r in feed_rows}
    visual_rows = list(harvest.read_jsonl(here / 'visual_observations.jsonl'))
    visual = {r['id']: r for r in visual_rows}
    assert len(listings) == len(raw), 'Duplicate listing ID'
    assert len(detail) == len(observations), 'Duplicate watch ID'
    assert all(harvest.VIDEO_ID.fullmatch(vid) and vid not in historical_ids for vid in listings)
    assert set(detail) <= set(listings)
    assert len(feeds) == len(feed_rows) and set(feeds) <= set(listings)
    assert len(visual) == len(visual_rows) and set(visual) <= set(listings)
    assert all(row['url'] == (f'{harvest.HOST}/shorts/{vid}' if row['kind'] == 'short' else f'{harvest.HOST}/watch?v={vid}')
               for vid, row in listings.items())
    assert all(row['duration_seconds'] and row['duration_seconds'] > 60 for row in raw if row['kind'] == 'long')
    assert all('WEB_PAGE_TYPE_SHORTS' in row['format_evidence'] for row in raw if row['kind'] == 'short')
    assert all(row.get('duration_seconds', 0) <= 180 for row in detail.values() if listings[row['id']]['kind'] == 'short')
    rows = []
    for vid, item in listings.items():
        source_metadata = {field: None for field in ('publish_date', 'category', 'category_keywords',
                           'caption_language_codes', 'detail_source_url', 'detail_observed_at_utc',
                           'detail_source_http_date', 'rss_source_url', 'rss_observed_at_utc', 'rss_source_http_date')}
        merged = item | source_metadata | {'view_source': 'listing display'} | feeds.get(vid, {}) | detail.get(vid, {})
        merged['views_listing_display'] = item['views']
        merged['views_per_subscriber_listing_display'] = item['views_per_subscriber']
        merged['metadata_depth'] = 'watch' if vid in detail else 'feed' if vid in feeds else 'listing'
        merged['source_filter'] = 'latest'
        merged['entities'], merged['topics'] = enrich.classify(merged['title'])
        merged['classification_evidence'] = 'literal matches in public listing title'
        merged['topic'] = merged['topics'][0] if merged['topics'] else None
        merged['exclusion_reason'] = filtered_reason(merged)
        rows.append(merged)
    qualified = [r for r in rows if r['exclusion_reason'] is None]
    excluded = [r for r in rows if r['exclusion_reason']]
    popular = list(harvest.read_jsonl(here / 'popular_observations.jsonl'))
    assert len(popular) == len({(r['channel_id'], r['id']) for r in popular})
    assert all(r['selected_filter'] == 'Popular' and r['duration_seconds'] > 60 for r in popular)
    write_jsonl(here / 'corpus_verified.jsonl', qualified)
    write_jsonl(here / 'excluded_listings.jsonl', excluded)
    rank_watch_queue(qualified, visual)
    view_fit = [r for r in qualified if r['metadata_depth'] == 'watch']
    groups = sorted({r['channel_group'] for r in qualified})
    figures = {
        'historical_count_by_kind': count_by_kind(historical),
        'historical_unique_ids': len(historical_ids),
        'new_id_overlap_with_historical': len(set(listings) & historical_ids),
        'new_count_by_kind': count_by_kind(raw), 'qualified_count_by_kind': count_by_kind(qualified),
        'excluded_count_by_kind': count_by_kind(excluded), 'watch_count_by_kind': count_by_kind(view_fit),
        'feed_count_by_kind': count_by_kind(r for r in qualified if r['id'] in feeds),
        'popular_count': len(popular), 'popular_channels': len({r['channel_id'] for r in popular}),
        'popular_new_vs_finalized_history': len({r['id'] for r in popular} - historical_ids),
        'popular_also_in_latest': len({r['id'] for r in popular} & set(listings)),
        'coverage': {key: count_by_kind(r for r in qualified if r.get(key) is not None) for key in (
            'title', 'views', 'subscribers', 'upload_date', 'publish_date', 'duration_seconds', 'views_per_day',
            'views_per_subscriber', 'description_excerpt', 'first_sentence_hook', 'heatmap_peak',
        )},
        'browser_opening_samples': dict(collections.Counter(r['kind'] for r in visual.values() if r['status'] == 'opening sampled')),
        'browser_full_viewings': {'short': 0, 'long': 0},
    }
    (here / 'summary.json').write_text(json.dumps(figures, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    section = ['# YouTube football research', '',
        'Snapshot collected from public YouTube HTML on 1 December 2026. The collector requested text and JSON '
        'metadata only. The older `corpus/` and `db/f100.sqlite` were preserved as historical evidence.', '',
        '| Cohort | Long videos | Shorts |', '| --- | ---: | ---: |',
        *[f"| {label} | {figures[key].get('long', 0):,} | {figures[key].get('short', 0):,} |" for label, key in (
            ('Historical baseline', 'historical_count_by_kind'), ('Fresh unique listings', 'new_count_by_kind'),
            ('Qualified football sample', 'qualified_count_by_kind'), ('Excluded listings', 'excluded_count_by_kind'),
            ('Qualified sample with watch-page enrichment', 'watch_count_by_kind'),
            ('Qualified sample matched to official Atom feeds', 'feed_count_by_kind'),
            ('Sampled opening in browser', 'browser_opening_samples'),
            ('Full browser viewings', 'browser_full_viewings'),
        )], '',
        f"The comparison against all {figures['historical_unique_ids']:,} finalized historical IDs returned zero matches. "
        'The qualified sample excludes multi-sport outlets as a conservative cohort filter, alternative sports title matches '
        'and rows without a source channel identity or views. “Fresh” refers to the collection date and novel IDs relative '
        'to the finalized old corpus. Publication timestamps come from official Atom or watch pages. Listings remain in `listings.jsonl`.', '',
        f"The separate Popular-tab sample contains {figures['popular_count']:,} videos across {figures['popular_channels']} channels. "
        'The channel’s own Popular sort was verified in every returned page. The scope covers the first visible batch of the '
        'selected channels.', '',
        '## Listing patterns', '',
        '| Format | Source group | Videos | Median listing views | Questions in title |',
        '| --- | --- | ---: | ---: | ---: |',
    ]
    for kind in ('short', 'long'):
        for group in groups:
            group_rows = [r for r in qualified if r['kind'] == kind and r['channel_group'] == group]
            if group_rows:
                observed = sum('?' in r['title'] for r in group_rows)
                section.append(f'| {kind} | {group} | {len(group_rows):,} | {median(group_rows, "views_listing_display"):,} | {observed} |')
    section.extend(['', 'Title topics and entities use reproducible literal matches. '
        'View counts show audience response. Test wording effects with matched cohorts. '
        'Many recaps benefit from match rights and established audiences.', '',
        '## Most-viewed qualifying examples in the sampled sources', '',
        'Historical channel Popular titles are restricted below to analysis, news and football stories. '
        'Numbers are first-party listing displays and may be rounded.', '',
    ])
    examples = sorted((r for r in popular if r['channel_group'] in {'analysis', 'news', 'stories'} and not filtered_reason(r) and not re.search(r'\b(highlights|skills|dangerous|amstel|collapses)\b', r['title'], re.IGNORECASE)),
                      key=lambda x: -(x['views'] or 0))
    per_source = collections.Counter()
    shown = 0
    for row in examples:
        if per_source[row['channel_id']] >= 2:
            continue
        per_source[row['channel_id']] += 1
        section.append(f'- {row["channel"]} · {row["views"]:,} views · {link(row)}')
        shown += 1
        if shown == 10:
            break
    section.extend(['', '## Priority player signals', '',
        'The table is based on named players in titles. Story and fixture opportunities must be verified independently.', '',
        '| Name | Long titles | Shorts titles | Highest-viewed sample |', '| --- | ---: | ---: | --- |',
    ])
    for name in ('Lamine Yamal', 'Lionel Messi', 'Kylian Mbappé', 'Cristiano Ronaldo', 'Jude Bellingham'):
        matches = [r for r in qualified if name in r['entities']]
        if not matches:
            section.append(f'| {name} | 0 | 0 | — |')
            continue
        count = count_by_kind(matches)
        best = max(matches, key=lambda x: x['views'] or 0)
        section.append(f"| {name} | {count.get('long', 0)} | {count.get('short', 0)} | {best['views']:,} views · {link(best)} |")
    section.extend(['', '## Editorial hypotheses to test', '',
        '- Test a named subject followed by one specific question. The sampled Popular analysis titles repeatedly give a research question the editor can answer before the end card.',
        '- For a current-match hook, pick a single turning point or decision that connects the event to a consequence. A reaction title is a demand signal and still needs primary verification and supporting evidence.',
        '- Compare star-led and stakes-led titles with a separate cohort for each format and channel size. Compare a 48-hour window on the user’s channel and retain audience-fit metrics where available.', '',
        '## Remaining observation gaps', '',
        '- `ranked_browser_review.csv` queues 150 Shorts and 50 long videos. It diversifies channels and ranks on relative '
        'audience and displayed views. See `VISUAL_REVIEW.md` for the limited opening samples. Full-length visual and audio review remains to be done.',
        '- Exact publish times, available runtimes and views per day come from Atom or watch HTML. Listing views and subscriber counts are often rounded. '
        'Views per day are age-normalised cumulative averages.',
        '- Presence of a caption language is metadata only. The first public caption text check returned an empty body. '
        'Spoken first sentences, most-replayed charts and retention require further direct observation where available.',
        '- The collector classifies Shorts from YouTube’s own Shorts endpoint and observed Shorts run to nearly 3 minutes. '
        'The long sample uses greater than 60 seconds and YouTube’s separate Videos tab.',
    ])
    (here / 'VIRAL_PATTERNS.md').write_text('\n'.join(section) + '\n', encoding='utf-8')
    print(json.dumps(figures, ensure_ascii=False, indent=2))
    if any(figures['qualified_count_by_kind'].get(kind, 0) < 1000 for kind in ('short', 'long')):
        raise SystemExit('Qualified sample below target')


if __name__ == '__main__':
    main()
