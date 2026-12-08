#!/usr/bin/env python3
"""Write the 040 render plan and source inventory from the selected episode material."""

import hashlib
import json
from pathlib import Path


HERE = Path(__file__).resolve().parent
CC_BY = 'https://creativecommons.org/licenses/by/4.0/'
CC_BY_SA = 'https://creativecommons.org/licenses/by-sa/4.0/'
COMMONS = 'https://commons.wikimedia.org/wiki/File:'
BERLIN = 'Bryan Berlin / WikiPortraits'
VILLA = 'https://www.avfc.co.uk/news/2026/november/03/report-barcelona-v-aston-villa/'
BARCA = 'https://www.fcbarcelona.com/en/news/4603860/fc-barcelona-3-0-aston-villa-three-goals-three-points'
UEFA = 'https://www.uefa.com/newsfiles/UCL/2027/2049607_FR.pdf'
TITLE = 'YAMAL NEEDED SEVEN MINUTES TO PUT VILLA BEHIND'

# Filenames are relative to the programme folder. Archive photos have explicit session labels.
PHOTOS = {
    'yamal-2025': ('Lamine_Yamal_in_2025.jpg', 'Biso', 'CC BY 4.0', 'SPAIN ARCHIVE · 4 SEP 2025', CC_BY),
    'yamal-2026': ('Lamine_Yamal_Argentina_v_Spain_19_July_2026-144.jpg', BERLIN, 'CC BY-SA 4.0', 'SPAIN ARCHIVE · 19 JUL 2026', CC_BY_SA),
    'yamal-2026-214': ('Lamine_Yamal_Argentina_v_Spain_19_July_2026-214.jpg', BERLIN, 'CC BY-SA 4.0', 'SPAIN ARCHIVE · 19 JUL 2026', CC_BY_SA),
    'yamal-2026-143': ('Lamine_Yamal_France_v_Spain_7.24.26-143.jpg', BERLIN, 'CC BY-SA 4.0', 'SPAIN ARCHIVE · 14 JUL 2026', CC_BY_SA),
    'raphinha-125-2026': ('Raphinha_Brazil_V_Morocco_13_June_2026-125.jpg', BERLIN, 'CC BY-SA 4.0', 'BRAZIL ARCHIVE · 13 JUN 2026', CC_BY_SA),
    'raphinha-151-2026': ('Raphinha_Brazil_V_Morocco_13_June_2026-151.jpg', BERLIN, 'CC BY-SA 4.0', 'BRAZIL ARCHIVE · 13 JUN 2026', CC_BY_SA),
    'garcia-2026': ('Joan_Garcia_Argentina_v_Spain_19_July_2026-009.jpg', BERLIN, 'CC BY-SA 4.0', 'SPAIN ARCHIVE · 19 JUL 2026', CC_BY_SA),
    'fermin-2025': ('Ferm%C3%ADn_L%C3%B3pez.jpg', 'Biso', 'CC BY 4.0', 'SPAIN ARCHIVE · 4 SEP 2025', CC_BY),
    'cancelo-2026': ('Jo%C3%A3o_Cancelo_USMNT_v_Portugal_Mar_31_2026-102.jpg', BERLIN, 'CC BY-SA 4.0', 'PORTUGAL ARCHIVE · 31 MAR 2026', CC_BY_SA),
    'villa-park-2023': ('Birmingham_aston_villa_park_stadium.jpg', 'Arne Müseler / www.arne-mueseler.com',
                        'CC BY-SA 3.0 DE', 'VILLA PARK ARCHIVE · 2 AUG 2023', 'https://creativecommons.org/licenses/by-sa/3.0/de/deed.en'),
}


def photo(key, label, *, weight=1):
    name, credit, licence, archive, _ = PHOTOS[key]
    return {
        'kind': 'photo', 'asset': f'media/{key}.jpg', 'label': archive, 'overlay': label, 'weight': weight,
        'source': f'{credit} · {licence} · {archive} · {COMMONS}{name}',
    }


def action(id_, label, *, weight=1):
    return {
        'kind': 'animation', 'asset': f'art/{id_}.mp4', 'label': 'AI ILLUSTRATION', 'overlay': label,
        'weight': weight, 'start': 0, 'end': 3,
        'source': 'About Football original ImageGen-assisted illustration. This is a stylised explanation, not documentary footage.',
    }


BEATS = [
    {'narration': 'Yamal put Villa behind.', 'shots': [photo('yamal-2026-214', '7′ · LAMINE YAMAL')]},
    {'narration': 'Three Champions League wins from three. Villa had not trailed once. At the Camp Nou, that lasted seven minutes.',
     'shots': [photo('villa-park-2023', 'VILLA · 3 WINS FROM 3'), photo('yamal-2026', 'CHAMPIONS LEAGUE'),
               photo('yamal-2026-143', 'FIRST TIME BEHIND')],
     'sources': [VILLA, UEFA]},
    {'narration': 'A wayward pass after a goal kick found Yamal in the box. He curled it into the far corner.',
     'shots': [photo('yamal-2026', 'WAYWARD PASS'), action('s01', '7′ · FAR CORNER'), photo('yamal-2026-214', 'BARCELONA 1–0 VILLA')],
     'sources': [VILLA, BARCA, UEFA]},
    {'narration': 'Villa still threatened. Joan García denied Johan Manzambi. It was only one nil at half-time.',
     'shots': [photo('garcia-2026', 'JOAN GARCÍA'), photo('yamal-2026-143', '1–0 AT HALF-TIME')],
     'sources': [VILLA, BARCA, UEFA]},
    {'narration': 'On fifty-two minutes, Fermín found Raphinha. His low shot took a deflection and made it two.',
     'shots': [photo('fermin-2025', '52′ · FERMÍN FINDS RAPHINHA'), action('s02', 'LOW SHOT · DEFLECTION'), photo('raphinha-125-2026', '2–0')],
     'sources': [VILLA, BARCA, UEFA]},
    {'narration': 'Twelve minutes later, a very different finish.', 'shots': [photo('raphinha-151-2026', '52′ → 64′')],
     'sources': [VILLA, BARCA, UEFA]},
    {'narration': 'João Cancelo supplied the pass. Raphinha turned it in from close range.',
     'shots': [photo('cancelo-2026', '64′ · JOÃO CANCELO'), action('s03', 'CLOSE-RANGE FINISH')],
     'sources': [VILLA, BARCA, UEFA]},
    {'narration': 'A deflection and a close-range touch. Two answers to the same question.',
     'shots': [photo('raphinha-125-2026', '52′ · DEFLECTION'), photo('raphinha-151-2026', '64′ · CLOSE RANGE')],
     'sources': [VILLA, BARCA]},
    {'narration': 'Three nil. One loose pass opened the door. Raphinha shut it.',
     'shots': [photo('yamal-2026', '7′ · YAMAL'), photo('raphinha-151-2026', 'BARCELONA 3–0 VILLA')],
     'sources': [VILLA, UEFA]},
    {'narration': 'What did the damage? See the full numbers at aboutfootball dot UK.',
     'shots': [photo('raphinha-125-2026', 'THE FIRST ERROR OR THE DOUBLE?'), photo('yamal-2026-214', 'ABOUTFOOTBALL.UK')]},
]
BEATS[0]['sources'] = [VILLA, UEFA]


def digest(asset):
    return hashlib.sha256((HERE / asset).read_bytes()).hexdigest()


def main():
    archive_stills = []
    for key, (name, credit, licence, date_label, licence_url) in PHOTOS.items():
        asset = f'media/{key}.jpg'
        archive_stills.append({
            'asset': asset, 'source': COMMONS + name, 'creator': credit, 'licence': licence,
            'licence_url': licence_url, 'context_label': date_label, 'sha256': digest(asset),
            'scope': ('portrait panel in existing poster only' if key == 'yamal-2025'
                      else 'labelled contextual archive photo; preserve attribution and any ShareAlike obligations'),
        })
    source_ledger = {
        'fact_sources': [VILLA, BARCA, UEFA],
        'archive_stills': archive_stills,
        'poster': {'assets': ['poster.png', 'poster-4k.jpg'], 'credits': '../../preview/art/040-v2-design.md'},
        'generated': {'assets': ['art/s01.mp4', 'art/s02.mp4', 'art/s03.mp4'], 'source': 'About Football original illustrations with OpenAI ImageGen and code composition'},
        'audio': [
            {'asset': 'voice-dry.wav', 'source': 'Original British English script, local Kokoro bm_george'},
            {'asset': 'bed bass loop', 'source': 'https://freesound.org/people/Loop_Cult/sounds/484641', 'creator': 'Loop_Cult', 'licence': 'CC0'},
            {'asset': 'bed drum loop', 'source': 'https://freesound.org/people/Loop_Cult/sounds/484626', 'creator': 'Loop_Cult', 'licence': 'CC0'},
            {'asset': 'timed whooshes and impacts', 'source': 'Original procedural synthesis in render_archive_proof.py'},
        ],
        'restricted_media': {'local': ['footage/040/c0.mp4', 'footage/040/c1.mp4', 'footage/040/c2.mp4', 'footage/040/c3.mp4', 'footage/040/c4.mp4'],
                             'status': 'Excluded. Exact origins and any removal through prior cropping still unverified.',
                             'agent_rights_route': 'https://www.uefa.com/news-media/mediaservices/video-archive/'},
    }
    plan = {
        'id': '040', 'event_key': 'ucl-2026-11-03-barcelona-aston-villa', 'title': TITLE,
        'style': 'comic realism', 'poster': 'poster.png', 'poster_4k': 'poster-4k.jpg',
        'release_status': 'internal proof only · no approved documentary footage of this fixture',
        'duration_window_s': [45, 58], 'chapter_max_shot_s': 3.5, 'fps': 24,
        'beats': BEATS, 'brief_notes': {
            'pose_inserts': [
                {'shot': 's01', 'position': 'after reception, moving right', 'effect': 'curl path and ball wipe exit', 'poses': 6},
                {'shot': 's02', 'position': 'after Fermín’s pass', 'effect': 'ball path changes after the strike, subtle impact flash', 'poses': 6},
                {'shot': 's03', 'position': 'after Cancelo’s pass', 'effect': 'compact redirection then final-score cut', 'poses': 6},
            ],
            'exact_match_footage_seconds': 0,
            'montage_fallback': 'Labelled archival stills for full timing review. Every photo slot is replaceable with clean, traced match footage once cleared.',
        },
    }
    for target, content in [('sources.json', source_ledger), ('render-plan.json', plan)]:
        (HERE / target).write_text(json.dumps(content, ensure_ascii=False, indent=2) + '\n')
    print(len(BEATS), 'beats', sum(len(beat['narration'].split()) for beat in BEATS), 'words', sum(len(beat['shots']) for beat in BEATS), 'shots')


if __name__ == '__main__':
    main()
