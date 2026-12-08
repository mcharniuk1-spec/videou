#!/usr/bin/env python3
"""Build the offline preview's factual dataset from the V10 audit and research files."""

import argparse
import csv
import json
from pathlib import Path
import re
import sys
from urllib.parse import urlsplit

HERE = Path(__file__).resolve().parent
V10 = HERE.parent
sys.path.insert(0, str(V10))
from prepare_release import read_copy, release_paths

NEWS = V10 / 'research' / 'news'
PRIORITY = {'priority-player', 'priority-match'}
TREATMENTS = {'027', '029', '040', '101', '102', '105', '106', '107', '112'}
REFERENCE_REELS = {'081', '102', '163', '165', '173', '178'}


def load_json(path):
    return json.loads(path.read_text(encoding='utf-8'))


def load_tsv(path):
    with path.open(encoding='utf-8') as file:
        return list(csv.DictReader(file, delimiter='\t'))


def build_programme(shortlist, queued):
    candidates = load_tsv(NEWS / 'SCOUT_POOL.tsv')
    supplements = load_tsv(NEWS / 'PRIORITY_ADDENDUM.tsv')
    assert len(candidates) == 80 and len(supplements) == 22
    weaker = [row for row in candidates[12:] if row['focus'] not in PRIORITY]
    weaker.sort(key=lambda row: ('official' in row['source_tier'], 'attributed' not in row['source_tier'],
                                row['source_date'], row['lead_id']))
    changes = {row['lead_id']: supplement for row, supplement in zip(weaker, supplements)}
    output = []
    for row in candidates:
        replacement = changes.get(row['lead_id'])
        original = dict(row, origin='SCOUT_POOL.tsv', short_demand_url='', replaced_event_key='')
        if not replacement:
            output.append(original)
            continue
        first_sentence = replacement['safe_angle'].split('. ', 1)[0].rstrip('.')
        output.append(dict(original, event_key=replacement['event_key'], source_date=replacement['date'],
                           candidate=replacement['player'], focus='priority-player', event=first_sentence,
                           angle_to_research=replacement['safe_angle'], distinctness=replacement['duplication_note'],
                           source_tier='Офіційне архівне джерело', source_url=replacement['primary_fact_url'],
                           corroborating_url='', corpus_event_id='', origin='PRIORITY_ADDENDUM.tsv',
                           short_demand_url=replacement['shorts_demand_url'], replaced_event_key=row['event_key']))
    refresh_path = NEWS / 'PROGRAMME_REFRESH.tsv'
    if refresh_path.is_file():
        refresh = load_tsv(refresh_path)
        refreshed_leads = {row['lead_id']: row for row in refresh}
        assert len(refreshed_leads) == len(refresh)
        assert refreshed_leads.keys() <= {row['lead_id'] for row in output}
        for i, original in enumerate(output):
            replacement = refreshed_leads.get(original['lead_id'])
            if replacement:
                output[i] = {**original, **replacement, 'origin': refresh_path.name,
                             'replaced_event_key': original['event_key'], 'corpus_event_id': ''}
    for episode, row in enumerate(output, 101):
        number = f'{episode:03}'
        reviewed = shortlist.get(number)
        if reviewed and row['origin'] != refresh_path.name:
            row['event_key'] = reviewed['event_key']
        current = queued[number]
        assert row['event_key'] == current['event_key']
        if current['artifact']:
            row['status'] = current['production_status']
    assert len(output) == len({row['event_key'] for row in output}) == len({row['source_url'] for row in output}) == 80
    assert sum(row['focus'] in PRIORITY for row in output) >= 40
    with (NEWS / 'PROGRAMME_80.tsv').open('w', encoding='utf-8', newline='') as file:
        writer = csv.DictWriter(file, output[0].keys(), delimiter='\t')
        writer.writeheader()
        writer.writerows(output)
    return output


def stage_production_assets(data, serve_root):
    production = (V10 / 'production').resolve()
    destination = serve_root / 'v10' / 'production'
    if not destination.parent.is_dir():
        raise ValueError(f'The local preview root lacks its V10 directory: {serve_root}')
    references = set()
    for row in data['upcoming'] + data['archive']:
        for field in ('review', 'replacement'):
            asset = row.get(field) or {}
            references.update(asset[key] for key in ('path', 'poster', 'qa') if asset.get(key))
        if row.get('release'):
            references.add(row['release']['captions'])
    for asset in data['style'].values():
        references.update(asset[key] for key in ('poster', 'photo', 'source_notes') if asset.get(key))
    linked = 0
    for reference in sorted(references):
        if not reference.startswith('../production/'):
            continue
        source = (HERE / reference).resolve(strict=True)
        target = destination / source.relative_to(production)
        target.parent.mkdir(parents=True, exist_ok=True)
        if target.is_symlink():
            if target.resolve() != source:
                raise ValueError(f'The preview asset points to another file: {target}')
        else:
            target.symlink_to(source)
        linked += 1
    return linked


def registered_motion_edit(queued):
    artifact = queued['artifact']
    if not artifact.startswith('v10/production/') or '90/10' not in queued['production_status']:
        return None
    movie = V10.parent / artifact
    if not movie.is_file() or not movie.with_name('motion-coverage.json').is_file():
        return None
    package = movie.parent.parent if movie.parent.name == 'export' else movie.parent
    qa, metadata = package / 'QA.md', package / 'metadata.txt'
    poster = next((folder / name for folder in dict.fromkeys((movie.parent, package))
                   for name in ('poster-1080x1920.jpg', 'poster-1080x1920.png', 'poster.jpg', 'poster.png')
                   if (folder / name).is_file()), None)
    sources = next((package / name for name in ('SOURCES.md', 'SOURCE-REVIEW.md')
                    if (package / name).is_file()), None)
    if not (qa.is_file() and metadata.is_file() and poster and sources):
        raise ValueError(f'Incomplete motion-first package for episode {queued["id"]}')
    def reference(path):
        return '../' + path.relative_to(V10).as_posix()
    return (reference(movie), reference(qa), reference(metadata)), (reference(poster), reference(sources))


def prior_programme_refresh(slate, queued):
    path = NEWS / 'PRIOR_PROGRAMME_REFRESH.tsv'
    if not path.is_file():
        return {}
    rows = load_tsv(path)
    refresh = {row['id']: row for row in rows}
    assert len(rows) == len(refresh)
    assert refresh.keys() <= {row['id'] for row in slate if row['batch'] == 'Попередня'}
    for row in slate:
        if row['id'] in refresh:
            edition = refresh[row['id']]
            assert edition['archived_event_key'] == row['event_key'] != edition['event_key']
            assert edition['event_key'] == queued[row['id']]['event_key']
    return refresh


def main(serve_root=None):
    slate = load_json(V10 / 'audit' / 'slate_20261201.json')['candidates']
    inventory = load_json(V10 / 'audit' / 'legacy_inventory.json')['stories']
    shortlist = {row['id']: row for row in slate}
    queue = load_tsv(V10 / 'production' / 'QUEUE.tsv')
    queued = {row['id']: row for row in queue}
    prior_refresh = prior_programme_refresh(slate, queued)
    scouts = build_programme(shortlist, queued)
    assert len(scouts) == 80 and len({row['event_key'] for row in scouts}) == 80
    refreshed_new = {f'{number:03}' for number, row in enumerate(scouts, 101)
                     if row['origin'] == 'PROGRAMME_REFRESH.tsv'}
    treatment_text = (V10 / 'editorial' / 'TREATMENTS.md').read_text(encoding='utf-8')
    treatments = {id_: (hook, proof) for id_, hook, proof in re.findall(
        r'^\| (\d{3}) \| “([^\n]+)” \| ([^|\n]+?) \|$', treatment_text, flags=re.MULTILINE)}
    assert set(treatments) == TREATMENTS
    slate_rank = {row['id']: index + 1 for index, row in enumerate(slate)}
    upcoming = []
    for row in slate:
        if row['id'] in refreshed_new:
            continue
        if row['id'] in prior_refresh:
            upcoming.append({**prior_refresh[row['id']], 'batch': row['batch'], 'kind': 'editorial',
                             'status': queued[row['id']]['production_status']})
            continue
        ready_treatment = row['id'] in TREATMENTS
        upcoming.append({**row, 'rank': slate_rank[row['id']], 'status': 'Розбір сюжету' if ready_treatment else 'Редакційна оцінка',
                         'kind': 'editorial', 'treatment': treatments.get(row['id'])})
    for i, row in enumerate(scouts, 101):
        assert row['lead_id'] == f'SC-{i - 100:03}'
        number = f'{i:03}'
        if number in shortlist and number not in refreshed_new:
            reviewed = shortlist[number]
            paths = {urlsplit(value).path for value in (reviewed['primary'], reviewed['secondary'],
                                                       reviewed.get('scout_source')) if value}
            assert urlsplit(row['source_url']).path in paths, (i, row['source_url'])
            continue
        upcoming.append({
            'id': number, 'title': row['event'], 'subject': row['candidate'], 'batch': 'Нова',
            'date': row['source_date'], 'event_key': row['event_key'], 'angle': row['angle_to_research'],
            'primary': row['source_url'], 'secondary': row['corroborating_url'], 'rights': 'Потрібна перевірка матеріалів',
            'note': row['distinctness'], 'status': 'Джерельна зачіпка', 'kind': 'discovery',
            'source_tier': row['source_tier'], 'short_demand_url': row['short_demand_url'],
        })
    assert len(upcoming) == len({row['id'] for row in upcoming}) == 100
    assert {int(row['id']) for row in upcoming if row['batch'] == 'Нова'} == set(range(101, 181))
    assert len(inventory) == 100 and sum(not row['known_upload_count'] for row in inventory) == 67

    reviewed_edits = {
        '027': ('../production/027/027-archive-proof.mp4', 'Архівний монтаж для перегляду'),
        '029': ('../production/029/export/029-archive-review.mp4', 'Архівний монтаж для перегляду'),
        '040': ('../production/040/040-archive-proof.mp4', 'Архівний монтаж для перегляду'),
        '101': ('../production/101/101-archive-proof.mp4', 'Перевірений архівний монтаж', '../production/101/QA.md'),
        '106': ('../production/106/export/106-archive-review.mp4', 'Перевірений архівний монтаж', '../production/106/QA.md'),
        '112': ('../production/112/export/112-archive-review.mp4', 'Архівний монтаж для перегляду'),
        '176': ('../production/176/176-archive-review.mp4', 'Перевірений архівний монтаж', '../production/176/QA.md'),
    }
    release_edits = {
        '026': ('../production/026/026-match-edit.mp4', '../production/026/QA.md', '../production/026/metadata.txt'),
        '081': ('../production/081/reel/export/081-cubarsi-golden-boy.mp4', '../production/081/reel/QA.md',
                '../production/081/reel/metadata.txt'),
        '134': ('../production/134/export/134-master.mp4', '../production/134/QA.md',
                '../production/134/export/134-metadata.txt'),
        '138': ('../production/138/138-upload.mp4', '../production/138/QA.md', '../production/138/metadata.txt'),
        '162': ('../production/162/162-match-edit.mp4', '../production/162/QA.md', '../production/162/metadata.txt'),
        '163': ('../production/163/motion_first/163-motion-first.mp4', '../production/163/motion_first/QA.md',
                '../production/163/motion_first/metadata.txt'),
        '165': ('../production/165/reel/165-turin-ovation-reel.mp4', '../production/165/reel/QA.md',
                '../production/165/reel/metadata.txt'),
        '155': ('../production/155/motion_first/155-ronaldo-cap197-motion-first.mp4', '../production/155/motion_first/QA.md',
                '../production/155/motion_first/metadata.txt'),
        '156': ('../production/156/euro2024-yamal/export/156-yamal-euro-2024.mp4', '../production/156/euro2024-yamal/QA.md',
                '../production/156/euro2024-yamal/metadata.txt'),
        '151': ('../production/151/wwc2023-carmona/151-olga-carmona.mp4', '../production/151/wwc2023-carmona/QA.md',
                '../production/151/wwc2023-carmona/metadata.txt'),
        '143': ('../production/143/ramos-farewell/export/143-ramos-farewell.mp4', '../production/143/ramos-farewell/QA.md',
                '../production/143/ramos-farewell/metadata.txt'),
        '147': ('../production/147/duodecima/147-cibeles-duodecima.mp4', '../production/147/duodecima/QA.md',
                '../production/147/duodecima/metadata.txt'),
        '167': ('../production/167/motion_first/167-motion-first.mp4', '../production/167/motion_first/QA.md',
                '../production/167/motion_first/metadata.txt'),
        '173': ('../production/173/motion_first/173-beijing-motion.mp4', '../production/173/motion_first/QA.md',
                '../production/173/motion_first/metadata.txt'),
        '177': ('../production/177/export/177-master.mp4', '../production/177/QA.md',
                '../production/177/export/177-metadata.txt'),
        '178': ('../production/178/motion_first/178-carli-lloyd-motion-first.mp4', '../production/178/motion_first/QA.md',
                '../production/178/motion_first/metadata.txt'),
        '179': ('../production/179/export/179-master.mp4', '../production/179/QA.md',
                '../production/179/export/179-metadata.txt'),
    }
    registered_posters = {}
    for row in upcoming:
        editorial_proof = '../production/025/025-editorial-proof.mp4'
        if row['id'] == '025' and (HERE / editorial_proof).is_file():
            row['review'] = dict(path=editorial_proof, label='Монтаж для редакційного перегляду',
                                 qa='../production/025/QA.md')
        edit = reviewed_edits.get(row['id'])
        if edit and (HERE / edit[0]).is_file():
            row['review'] = dict(path=edit[0], label=edit[1], qa=edit[2] if len(edit) > 2 else None,
                                 awaits_match_footage=True)
            row['status'] = 'Архівне прев’ю · очікує кадрів матчу'
        release = release_edits.get(row['id'])
        if release is None:
            registered = registered_motion_edit(queued[row['id']])
            if registered:
                release, registered_posters[row['id']] = registered
        if release and (HERE / release[0]).is_file():
            path, qa, metadata = release
            row['review'] = dict(path=path, label='Фінальний монтаж', qa=qa)
            if row['id'] in registered_posters:
                row['review']['poster'] = registered_posters[row['id']][0]
            row['release_modified_at'] = (HERE / path).stat().st_mtime
            if (HERE / path).with_name('motion-coverage.json').is_file():
                row['release_style'] = 'Реалістичний reel · 90/10'
            elif row['id'] in REFERENCE_REELS:
                row['release_style'] = 'Реалістичний reel'
            title_lines = (HERE / metadata).read_text(encoding='utf-8').splitlines()
            row['title'] = title_lines[1] if title_lines[0] == 'TITLE' else title_lines[0]
            row['rights'] = 'Походження реальних матеріалів і дозволи зафіксовано у перевірці монтажу.'

    archive = []
    for row in inventory:
        archive.append({
            'id': row['number'], 'title': row['legacy_working_title'] or row['subject'], 'subject': row['subject'],
            'links': row['known_upload_urls'], 'editions': row['known_upload_count'],
            'export': row['latest_local_export'], 'details': row['current_release_gaps'],
        })

    recuts = {
        '028': ('../production/legacy/028/028-upload.mp4', 'Перевірений перемонтаж 028', 'video',
                '../production/legacy/028/028-poster-1080x1920.jpg'),
        '059': ('../production/legacy/059/059-upload.mp4', 'Оновлений монтаж 059 для перегляду', 'video'),
        '010': ('../production/legacy/010/010-release-upload.mp4', 'Оновлений монтаж 010', 'video',
                '../production/legacy/010/010-poster-1080x1920.jpg'),
        '091': ('../production/091/091-voice.wav', 'Виправлене озвучення 091', 'audio'),
    }
    for row in archive:
        recut = recuts.get(row['id'])
        if recut and (HERE / recut[0]).is_file():
            row['review'] = dict(path=recut[0], label=recut[1], media=recut[2],
                                 poster=recut[3] if len(recut) > 3 else None)

    replacements = {
        '059': ('2025-07-13-cwc-chelsea-psg-cole-palmer-final', 'poster.jpg',
                'Два голи Палмера і нагородження «Челсі» після фіналу Клубного ЧС.'),
        '091': ('2014-01-20-cristiano-ronaldo-belem-world-cup-wish', 'poster.png',
                'Дві відзнаки Роналду за сім днів і мрія про перемогу на ЧС-2014.'),
    }
    for row in archive:
        replacement = replacements.get(row['id'])
        current = queued.get(row['id'])
        if replacement and current and current['event_key'] == replacement[0]:
            _, poster, topic = replacement
            master = '../' + current['artifact'].removeprefix('v10/')
            directory = master.rsplit('/', 1)[0] + '/'
            metadata = (HERE / directory / 'metadata.txt').read_text(encoding='utf-8').splitlines()
            row['replacement'] = dict(title=metadata[1] if metadata[0] == 'TITLE' else metadata[0], topic=topic,
                                      status=current['production_status'], path=master,
                                      poster=directory + poster, qa=directory + 'QA.md', media='video',
                                      label=('Реалістичний reel · 90/10' if '90/10' in current['production_status']
                                             else 'Новий сюжет · коміксний стиль'))
            assert all((HERE / row['replacement'][key]).is_file() for key in ('path', 'poster', 'qa'))
    planned = {row['id']: row for row in upcoming}
    for row in queue:
        if row['cohort'] != 'Перемонтаж V9':
            story = planned[row['id']]
            assert story['event_key'] == row['event_key']
            story['style'] = row['style']
            if row['production_status'] != 'джерела для виробництва' and not story.get('review', {}).get('awaits_match_footage'):
                story['status'] = row['production_status']
    release_ledger = V10.parent / 'publish' / 'published_v10.json'
    public = {row['number']: row for row in load_json(release_ledger) if row['status'] == 'public'} if release_ledger.is_file() else {}
    progress = []
    for cohort, label in (('Перемонтаж V9', 'зі старої черги'),
                          ('Попередня', 'зі старої вибірки'),
                          ('Нова', 'з нового збору даних')):
        group = [row for row in queue if row['cohort'] == cohort]
        entries = [
            dict(number=row['id'], topic=public[row['id']]['topic'], url=public[row['id']]['url'], style=row['style'])
            for row in group if row['id'] in public
        ]
        ready = [row['id'] for row in group if row['id'] not in public and '90/10' in row['production_status']]
        progress.append(dict(label=label, total=len(group), entries=entries, ready=ready,
                             show_style=cohort != 'Перемонтаж V9'))
    assert [group['total'] for group in progress] == [4, 20, 80]
    assert sum(len(group['entries']) for group in progress) == len(public)
    for row in upcoming + archive:
        if row['id'] in public:
            row['public_short'] = public[row['id']]['url']
        asset = row.get('replacement') or row.get('review')
        current = queued.get(row['id'])
        if asset and current and '90/10' in current['production_status']:
            movie = V10.parent / current['artifact']
            if (HERE / asset['path']).resolve() == movie.resolve():
                metadata, captions = release_paths(movie, row['id'])
                title, description, _ = read_copy(metadata)
                row['release'] = dict(title=title, description=description,
                                      captions='../' + captions.relative_to(V10).as_posix())
                if row.get('replacement'):
                    row['replacement']['title'] = title
    ready_preview = {row['id'] for row in upcoming + archive if row.get('release') and row['id'] not in public}
    assert ready_preview == {number for group in progress for number in group['ready']}

    generated = {}
    for id_, style, album, credit, source in (
        ('112', 'Comic realism', 'art/112-maddison-archive-2024.jpg',
         'Меддісон · Jim Easton · Руфс · Timmy96 · CC0', '112-art-source.md'),
        ('040', 'Comic realism', '../../v9/art/inserts/067/wm/w02.jpg',
         'Ямаль · Biso, CC BY 4.0 · Рафінья · Bryan Berlin / WikiPortraits, CC BY-SA 4.0', '040-v2-design.md'),
        ('027', 'Neo-synthwave', '../../v9/art/inserts/028/wm/w02.jpg',
         'Роналдо Назáріо · Stephen McCarthy · Роберто Карлос · Lukas Schulze / Web Summit · CC BY 2.0',
         '027-v2-art-source.md'),
    ):
        candidates = sorted((HERE / 'art').glob(f'{id_}-*poster*1080*.*'),
                            key=lambda path: (path.name.startswith(f'{id_}-v2-'), path.name), reverse=True)
        candidates.append(HERE / 'art' / f'{id_}-poster.png')
        available = next((p for p in candidates if p.suffix in {'.jpg', '.png'} and p.is_file()), None)
        generated[id_] = {
            'title': shortlist[id_]['title'], 'style': style,
            'poster': f'art/{available.name}' if available else None,
            'photo': album, 'credit': credit, 'source_notes': f'art/{source}',
        }

    kane = '../production/029/export/poster-1080x1920.jpg'
    if (HERE / kane).is_file():
        generated['029'] = {
            'title': shortlist['029']['title'], 'style': 'Neo-synthwave', 'poster': kane,
            'credit': 'Кейн · Bryan Berlin / WikiPortraits · Шилтон · Nicholas Graham Hodder',
            'source_notes': '../production/029/SOURCES.md',
        }

    poster_101 = '../production/101/poster.png'
    if (HERE / poster_101).is_file():
        generated['101'] = {
            'title': shortlist['101']['title'], 'style': 'Comic realism', 'poster': poster_101,
            'credit': 'Ямаль і Рафінья · справжні архівні фото',
            'source_notes': '../production/101/SOURCES.md',
        }
    poster_106 = '../production/106/export/poster-1080x1920.jpg'
    if (HERE / poster_106).is_file():
        generated['106'] = {
            'title': shortlist['106']['title'], 'style': 'Neo-synthwave', 'poster': poster_106,
            'credit': 'Мбаппе · SdHb · Беллінгем · Bryan Berlin / WikiPortraits, CC BY-SA 4.0',
            'source_notes': '../production/106/SOURCES.md',
        }
    poster_176 = '../production/176/poster.jpg'
    if (HERE / poster_176).is_file():
        generated['176'] = {
            'title': next(row['title'] for row in upcoming if row['id'] == '176'),
            'style': 'Comic realism', 'poster': poster_176,
            'credit': 'Роналду, Кошта й Фелікс · Bryan Berlin / WikiPortraits, CC BY-SA 4.0',
            'source_notes': '../production/176/EDITORIAL.md',
        }
    for id_, poster_name, credit, sources in (
        ('025', 'poster.png', 'Роналдіньйо · Marcos Corrêa/PR · Донаті · Fuguito', 'SOURCES.md'),
        ('026', 'poster.png', 'Роналдіньйо · Marcos Corrêa/PR · Сімен · Christophe95', 'SOURCES.md'),
        ('081', 'reel/export/poster-1080x1920.jpg', 'Кубарсі й Ямаль · Bryan Berlin / WikiPortraits · де Лігт · Anton Zaitsev / Soccer.ru',
         'SOURCES.md'),
        ('134', 'export/poster-1080x1920.jpg', 'Ямаль · China News Service · Ван Далей · IDontHaveSkype, CC0',
         'SOURCES.md'),
        ('138', 'poster.jpg', 'Роналду й Перес · оригінальне відео «Реала», CC BY 3.0', 'EDITORIAL.md'),
        ('162', 'poster.png', 'Тальяфіко й Куртуа · Bryan Berlin / WikiPortraits · Тадич · Ekaterina Laut / Soccer.ru',
         'SOURCES.md'),
        ('163', 'motion_first/poster-1080x1920.jpg', 'Мбаппе · Anton Zaitsev / Soccer.ru · вулиці Парижа · Hossam Ouda',
         'SOURCES.md'),
        ('165', 'reel/poster.jpg', 'Роналду · Real Madrid C.F. · Буффон · Doha Stadium Plus · Карвахаль · Ido Oriane',
         'SOURCES.md'),
        ('155', 'motion_first/poster.png', 'Роналду · Agência LUSA · Мартінес · Bryan Berlin / WikiPortraits', 'EDITORIAL.md'),
        ('156', 'euro2024-yamal/export/poster-1080x1920.jpg', 'Ямаль і Мората · Pool Moncloa / Jorge Villar, Carlos Herrero y Javier Amescua', 'euro2024-yamal/SOURCES.md'),
        ('151', 'wwc2023-carmona/poster-1080x1920.jpg', 'Кармона та збірна Іспанії · Pool Moncloa', 'wwc2023-carmona/SOURCE-REVIEW.md'),
        ('143', 'ramos-farewell/export/poster-1080x1920.jpg', 'Рамос і Перес · оригінальна клубна зйомка Real Madrid · CC BY', 'ramos-farewell/SOURCES.md'),
        ('147', 'duodecima/poster-1080x1920.jpg', 'Роналду, Рамос і Марсело · оригінальна зйомка Real Madrid · CC BY', 'duodecima/SOURCE-REVIEW.md'),
        ('167', 'motion_first/poster-1080x1920.jpg', 'Мессі, Ямаль і Торрес · Bryan Berlin / WikiPortraits, CC BY-SA 4.0', 'EDITORIAL.md'),
        ('173', 'export/poster-1080x1920.png', 'Мессі · Hossein Zohrevand / Tasnim · Метт Раян · Bryan Berlin / WikiPortraits',
         'SOURCES.md'),
        ('177', 'export/poster-1080x1920.jpg',
         'Асано · Hossein Zohrevand / Tasnim · Доан · El Loko Foto', 'SOURCES.md'),
        ('178', 'motion_first/poster.jpg', 'Карлі Ллойд · Nicki Dugan Pogue і Matt Boulton · архів Білого дому',
         'SOURCE-REVIEW.md'),
        ('179', 'export/poster-1080x1920.jpg', 'Мессі та учасники вручення · оригінальна зйомка Білого дому',
         'SOURCES.md'),
    ):
        folder = f'../production/{id_}/'
        if (HERE / folder / poster_name).is_file():
            generated[id_] = {
                'title': planned[id_]['title'], 'style': planned[id_]['style'],
                'poster': folder + poster_name,
                'credit': credit, 'source_notes': folder + sources,
            }
    for id_, (poster, sources) in registered_posters.items():
        generated[id_] = {
            'title': planned[id_]['title'], 'style': planned[id_]['style'],
            'poster': poster, 'source_notes': sources,
        }

    data = {'upcoming': upcoming, 'archive': archive, 'style': generated, 'progress': progress}
    payload = json.dumps(data, ensure_ascii=False, separators=(',', ':')).replace('<', '\\u003c')
    (HERE / 'data.js').write_text('window.aboutFootballPreview = ' + payload + ';\n', encoding='utf-8')
    print(f'{len(upcoming)} programme previews, {len(archive)} audit entries, {sum(bool(v["poster"]) for v in generated.values())} design proofs')
    if serve_root:
        print(f'{stage_production_assets(data, serve_root)} production assets staged for the local preview')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--serve-root', type=Path, help='Stage referenced production files in this existing local preview root.')
    main(parser.parse_args().serve_root)
