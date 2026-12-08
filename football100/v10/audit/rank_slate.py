#!/usr/bin/env python3
"""Rank the sourced editorial candidates using the production brief's six weights."""

from bisect import bisect_right
import csv
from datetime import date
import json
from pathlib import Path
import re
from statistics import median
import unicodedata

HERE = Path(__file__).resolve().parent
V10 = HERE.parent
AS_OF = date(2026, 12, 1)

# Editorial inputs: recognisability /20, conflict /15, UK/channel fit /5, and comparison terms.
LEGACY = {
    '023': (16, 8, 4, ['rodri']), '025': (18, 14, 4, ['ronaldinho']),
    '026': (18, 14, 5, ['ronaldinho']), '027': (18, 13, 3, ['ronaldo nazario', 'ronaldo fenomeno', 'r9']),
    '029': (19, 13, 5, ['harry kane', 'kane']), '032': (18, 14, 5, ['england', 'three lions']),
    '033': (17, 15, 5, ['manchester united', 'man utd', 'cunha']), '040': (20, 13, 5, ['yamal']),
    '043': (17, 14, 4, ['raphinha']), '047': (19, 14, 4, ['vinicius', 'vini jr']),
    '050': (14, 10, 4, ['lennart karl', 'bayern']), '057': (17, 14, 4, ['hakimi', 'psg']),
    '063': (13, 15, 4, ['cesc fabregas', 'como']), '064': (19, 15, 5, ['haaland']),
    '071': (15, 10, 3, ['juventus', 'napoli']), '075': (19, 12, 5, ['haaland']),
    '077': (14, 10, 5, ['wrexham', 'wolves']), '081': (15, 11, 4, ['cubarsi', 'golden boy']),
    '094': (18, 14, 5, ['liverpool', 'arsenal']), '100': (18, 12, 5, ['manchester city', 'man city']),
}

# Entries follow EDITORIAL_SHORTLIST.md. The title field is used only when precision needs an edit.
NEWS = [
    ('Lamine Yamal', '2026-11-29', 'laliga-2026-11-29-deportivo-barcelona', 20, 14, 5, ['yamal'],
     'YAMAL SCORED IN THE SECOND MINUTE AND SET UP RAPHINHA TWICE'),
    ('Jude Bellingham', '2026-11-28', 'laliga-2026-11-28-madrid-alaves', 20, 15, 5, ['bellingham'],
     'BELLINGHAM SAW MADRID’S PENALTY OVERTURNED. THEN CAME RED'),
    ('Lionel Messi', '2026-11-27', 'mls-2026-11-27-columbus-miami-elimination', 20, 14, 5, ['messi'], None),
    ('João Félix', '2026-11-24', 'afc-2026-11-24-al-nassr-al-sadd', 16, 14, 4, ['joao felix', 'al nassr', 'al-nassr'], None),
    ('Arsenal', '2026-11-29', 'pl-2026-11-29-arsenal-man-city-var', 19, 15, 5, ['arsenal', 'manchester city', 'man city'], None),
    ('Kylian Mbappé', '2026-11-24', 'ucl-2026-11-24-real-madrid-psv', 20, 14, 5, ['mbappe'],
     'MBAPPÉ HIT 75 CHAMPIONS LEAGUE GOALS AS MADRID BEAT PSV'),
    ('Brentford', '2026-11-28', 'pl-2026-11-28-man-united-brentford', 17, 15, 5, ['brentford', 'manchester united', 'man utd'], None),
    ('Alex Greenwood', '2026-11-30', 'wsl-2026-11-30-alex-greenwood-contract', 13, 10, 5, ['alex greenwood', 'wsl', 'women’s super league'], None),
    ('Patrik Schick', '2026-11-29', 'bundesliga-2026-11-29-dortmund-leverkusen', 14, 13, 4, ['schick', 'leverkusen', 'dortmund'], None),
    ('Anthony Gordon', '2026-11-25', 'ucl-2026-11-25-sabah-barcelona', 16, 12, 4, ['anthony gordon', 'barcelona', 'barca'], None),
    ('Liverpool', '2026-11-29', 'pl-2026-11-29-everton-liverpool-249', 19, 11, 5, ['merseyside derby', 'everton', 'liverpool'], None),
    ('James Maddison', '2026-11-29', 'pl-2026-11-29-sunderland-tottenham', 17, 14, 5, ['maddison', 'tottenham', 'spurs'], None),
]


def normalise(value):
    decomposed = unicodedata.normalize('NFKD', value.casefold())
    return ''.join(char for char in decomposed if not unicodedata.combining(char))


def readership(terms, dated):
    pattern = re.compile(r'(?<!\w)(?:' + '|'.join(re.escape(normalise(term)) for term in terms) + r')(?!\w)')
    for kind, label in (('short', 'Shorts'), ('long', 'довгі відео, запасна оцінка')):
        cohort = [row for row in dated if row['kind'] == kind]
        matches = [row for row in cohort if pattern.search(normalise(row['title']))]
        if not matches:
            continue
        rates = sorted(row['views_per_day'] for row in cohort)
        observed = median(row['views_per_day'] for row in matches)
        score = round(30 * bisect_right(rates, observed) / len(rates))
        reference = min(matches, key=lambda row: abs(row['views_per_day'] - observed))
        return score, f'{label}, n={len(matches)}, медіана {observed:,.0f} переглядів/день. {reference["url"]}'
    return 0, 'У корпусі немає зіставленого відео з підтвердженою датою.'


def candidate(id_, batch, title, subject, when, event_key, angle, primary, secondary,
              rights, rights_url, note, values, dated):
    star, conflict, fit, terms = values
    days = (AS_OF - date.fromisoformat(when)).days
    assert days >= 0
    freshness = next((points for maximum, points in ((3, 15), (7, 12), (14, 9), (30, 6), (90, 3))
                      if days <= maximum), 2)
    demand, demand_evidence = readership(terms, dated)
    footage = 5 if rights.startswith('verified stills') else 0
    total = sum((demand, star, freshness, conflict, footage, fit))
    assert title == title.upper() and 0 < len(title) <= 70
    assert not re.search(r'\b(?:betting|bet|tips|odds|bookmaker|sure thing)\b', title, re.IGNORECASE)
    return dict(id=id_, batch=batch, title=title, subject=subject, date=when, event_key=event_key,
                angle=angle, primary=primary, secondary=secondary or None, rights=rights,
                rights_url=rights_url or None, note=note, demand=demand, star=star, freshness=freshness,
                conflict=conflict, footage=footage, fit=fit, total=total, demand_evidence=demand_evidence)


def main():
    with (V10 / 'research' / 'youtube' / 'corpus_verified.jsonl').open(encoding='utf-8') as file:
        dated = [row for row in map(json.loads, file) if row['publish_date'] and row['views_per_day'] is not None]
    assert len(dated) == 673
    with (HERE / 'legacy_slate.tsv').open(encoding='utf-8') as file:
        prior = list(csv.DictReader(file, delimiter='\t'))
    prior.extend([
        dict(id='026', title='RONALDINHO BEAT SEAMAN FROM OVER 35 YARDS', principal_entity='Ronaldinho',
             event_date='2002-06-21', event_key='world-cup-2002-06-21-england-brazil',
             verified_distinct_hook='Ronaldinho curled a wide free-kick over David Seaman to win the quarter-final.',
             primary_url='https://inside.fifa.com/tournaments/mens/worldcup/2002korea-japan/news/wonder-goal-or-fluke-ronaldinho-s-2002-strike-remembered-2887509',
             second_url='https://www.fcbarcelona.com/en/football/barca-legends/players/1493844/ronaldinho',
             rights_status='lead', rights_url='https://www.fifa.com/',
             freshness_note='Evergreen. Different hero and incident from 028. Seek authorised World Cup archive.'),
        dict(id='063', title='COMO SCORED NINE AWAY AND MATCHED A CHAMPIONS LEAGUE RECORD', principal_entity='Como 1907',
             event_date='2026-11-04', event_key='ucl-2026-11-04-lens-como',
             verified_distinct_hook='Como won 9–1 at Lens in their debut campaign. Douvikas scored three.',
             primary_url='https://www.uefa.com/newsfiles/UCL/2027/2049623_FR.pdf',
             second_url='https://theanalyst.com/articles/como-champions-league-history-nine-goals-lens-cesc-fabregas',
             rights_status='lead', rights_url='https://www.uefa.com/uefachampionsleague/match/2049623--lens-vs-como/',
             freshness_note='UEFA confirmed the record eight-goal margin. Rights needed for the specific fixture.'),
    ])
    assert set(LEGACY) == {row['id'] for row in prior}
    chosen = []
    for row in prior:
        title = {
            '029': 'KANE TOOK ENGLAND’S MEN’S CAPS RECORD, THEN SCORED THE WINNER',
            '040': 'YAMAL PUT VILLA BEHIND FOR THE FIRST TIME THIS UCL SEASON',
        }.get(row['id'], row['title'])
        if row['id'] == '029':
            row['second_url'] = 'https://www.westeurope.englandfootball.com/england/mens-senior-team/fixtures-results/2026-27/Nations-League/england-v-croatia-uefa-nations-league-thursday-12-november-2026-match-centre'
            row['verified_distinct_hook'] = 'Kane passed Peter Shilton’s 125 caps, then scored his 92nd England goal to beat Croatia 2–1.'
        if row['id'] == '027':
            row['rights_url'] = 'https://commons.wikimedia.org/wiki/File:051119SMcC0014.jpg'
            row['verified_distinct_hook'] = 'Inter lost 2–0. They and Brusque finished on seven points and zero goal difference. After Brusque drew with Paysandu, Inter went up with 11 goals scored to Brusque’s 10.'
            row['primary_url'] = 'https://www.cbf.com.br/futebol-brasileiro/tabelas/campeonato-brasileiro/serie-c/2026/2098?documento=Documentos+Gerais'
        chosen.append(candidate(row['id'], 'Попередня', title, row['principal_entity'], row['event_date'],
                                row['event_key'], row['verified_distinct_hook'], row['primary_url'], row['second_url'],
                                row['rights_status'], row['rights_url'], row['freshness_note'], LEGACY[row['id']], dated))

    md = (V10 / 'research' / 'news' / 'EDITORIAL_SHORTLIST.md').read_text(encoding='utf-8')
    md_rows = [line.split(' | ', 3) for line in md.splitlines() if line.startswith('| **')]
    md_rights = [line.split(' | ', 2)[1] for line in md.splitlines() if line.endswith(' | Unverified |')]
    assert len(md_rows) == len(md_rights) == len(NEWS)
    for i, (metadata, segments, rights) in enumerate(zip(NEWS, md_rows, md_rights), 101):
        subject, when, event, star, conflict, fit, terms, title_override = metadata
        title = title_override or segments[0].removeprefix('| **').removesuffix('**')
        angle, sources = segments[1], ' | '.join(segments[2:])
        source_links = re.findall(r'\]\((https?://[^\s]+)\)', sources)
        note = ' '.join(source_links[2:])
        primary, secondary = source_links[:2]
        if i == 102:
            primary = 'https://www.realmadrid.com/es-ES/noticias/futbol/primer-equipo/cronicas/cronica-real-madrid-alaves-j14-liga-28-11-2026'
            secondary = source_links[2]
            angle = 'On 28 November, Alavés won 2–1 at the Bernabéu. Madrid were awarded a penalty in the 88th minute. After reviewing it, the referee reversed the decision and showed Bellingham a second yellow.'
            note += ' Recheck the appeal separately.'
        elif i == 112:
            primary = 'https://www.tottenhamhotspur.com/news/1269202/maddison-double-sinks-10-man-sunderland'
            angle = 'Maddison scored twice in a 2–0 win at Sunderland on 29 November. His 35th-minute opener turned in Robertson’s cross. His 70th-minute corner curled in off the far post without another player touching it.'
            note += ' Exact-event Short in the corpus: https://www.youtube.com/shorts/7UAbJ4IruR4'
        row = candidate(f'{i:03}', 'Нова', title, subject, when, event, angle, primary,
                        secondary, 'Unverified. ' + rights, None, note, (star, conflict, fit, terms), dated)
        row['scout_source'] = source_links[0]
        chosen.append(row)
    assert len(chosen) == len({row['id'] for row in chosen}) == len({row['event_key'] for row in chosen}) == 32
    chosen.sort(key=lambda row: (-row['total'], -row['freshness'], row['id']))
    output = HERE / 'slate_20261201.json'
    output.write_text(json.dumps({'snapshot': AS_OF.isoformat(), 'candidates': chosen}, ensure_ascii=False, indent=2) + '\n',
                      encoding='utf-8')
    print(f'{len(chosen)} sourced candidates. Top 30 scores {chosen[0]["total"]}–{chosen[29]["total"]}.')


if __name__ == '__main__':
    main()
