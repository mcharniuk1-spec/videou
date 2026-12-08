#!/usr/bin/env python3
"""Assemble the 027 shot plan, narration input and provenance records."""

import hashlib
import json
from pathlib import Path
import re


HERE = Path(__file__).resolve().parent
TITLE = 'INTER DE LIMEIRA LOST 2–0 AND STILL WENT UP'
TABLE = 'https://www.cbf.com.br/futebol-brasileiro/tabelas/campeonato-brasileiro/serie-c/2026/2098?documento=Documentos+Gerais'
RESULTS = 'https://www.cbf.com.br/futebol-brasileiro/tabelas/campeonato-brasileiro/serie-c/2026?documento=Tabela+Detalhada'
RULES = 'https://stcbfsiteprdimgbrs.blob.core.windows.net/img-site/cdn/REC_Brasileiro_Serie_C_2026_f894bdfed3.pdf#page=9'
REPORT = ('https://ge.globo.com/sp/campinas-e-regiao/futebol/times/inter-de-limeira/noticia/2026/10/11/'
          'agora-saf-com-ronaldo-e-roberto-carlos-inter-de-limeira-volta-a-serie-b-depois-de-35-anos.ghtml')
INVESTMENT = ('https://ge.globo.com/sp/campinas-e-regiao/futebol/noticia/2026/10/19/'
              'saf-da-inter-de-limeira-com-ronaldo-e-roberto-carlos-entre-os-investidores-e-assinada.ghtml')
COMMONS = 'https://commons.wikimedia.org/wiki/File:'
PHOTOS = {
    'fonte-luminosa-2016': ('Arena_Fonte_Araraquara_(2).jpg', 'Sanbjork', 'CC BY-SA 4.0', 'FONTE LUMINOSA ARCHIVE · 20 OCT 2016', 'https://creativecommons.org/licenses/by-sa/4.0/'),
    'limeirao-2010': ('Est%C3%A1dio_Major_Jos%C3%A9_Levy_Sobrinho.jpg', 'Renato Patinhas', 'CC BY 3.0', 'LIMEIRÃO ARCHIVE · 2010', 'https://creativecommons.org/licenses/by/3.0/'),
    'limeira-2011': ('Limeira_centro_planalto.jpg', 'FSogumo', 'CC BY-SA 3.0', 'LIMEIRA CITY ARCHIVE · 5 JAN 2011', 'https://creativecommons.org/licenses/by-sa/3.0/'),
    'brusque-2010': ('Panoramabrusque.jpg', 'Jezreel Grimm', 'CC BY 3.0', 'BRUSQUE CITY ARCHIVE · 14 MAR 2010', 'https://creativecommons.org/licenses/by/3.0/'),
    'ronaldo-2019': ('051119SMcC0014.jpg', 'Stephen McCarthy / Web Summit via Sportsfile', 'CC BY 2.0', 'WEB SUMMIT ARCHIVE · 5 NOV 2019', 'https://creativecommons.org/licenses/by/2.0/'),
    'roberto-carlos-2023': ('LS3_1288_(53332367864)_(cropped).jpg', 'Lukas Schulze / Web Summit via Sportsfile', 'CC BY 2.0', 'WEB SUMMIT ARCHIVE · 14 NOV 2023', 'https://creativecommons.org/licenses/by/2.0/'),
}
PRONUNCIATIONS = {
    'Ferroviária': 'fɛɾoviˈɑɾiə', 'Inter de Limeira': 'ˈɪntə də liˈmeɪɾə', 'Brusque': 'ˈbɾuski',
    'Paysandu': 'paɪsɐ̃ˈdu', 'Série': 'ˈsɛɾi',
}


def photo(key, stat, *, weight=1):
    name, creator, licence, date, _ = PHOTOS[key]
    return {'kind': 'photo', 'asset': f'media/{key}.jpg', 'label': date, 'overlay': stat, 'weight': weight,
            'source': f'{creator} · {licence} · {date} · {COMMONS}{name}'}


def art(key, stat, *, weight=1):
    return {'kind': 'animation', 'asset': f'art/{key}.mp4', 'label': 'AI STADIUM ILLUSTRATION', 'overlay': stat,
            'start': 0, 'end': 3, 'weight': weight, 'source': 'About Football original ImageGen-assisted illustration with typeset CBF facts.'}


BEATS = [
    ('They lost. They went up.', [photo('fonte-luminosa-2016', 'LOST 2–0. STILL WENT UP.')], [RESULTS, REPORT]),
    ('Ferroviária beat Inter de Limeira two nil on eleven October, in the last round of Brazil’s Série C group.',
     [photo('fonte-luminosa-2016', '11 OCT 2026 · GROUP C'), art('s01', 'FERROVIÁRIA 2–0 INTER'),
      photo('limeirao-2010', 'BRAZIL · SÉRIE C')], [RESULTS, TABLE]),
    ('Brusque drew one all with Paysandu. That left Inter and Brusque level in the table.',
     [photo('brusque-2010', 'BRUSQUE 1–1 PAYSANDU'), photo('limeira-2011', 'SECOND PLACE TIED ON POINTS')], [RESULTS, TABLE]),
    ('Seven points each. One win each. Goal difference? Zero for both.',
     [photo('limeirao-2010', '7 POINTS EACH · 1 WIN EACH'), photo('fonte-luminosa-2016', 'GOAL DIFFERENCE · BOTH 0')], [TABLE]),
    ('Article twenty takes the next step. Count all the goals scored in the group.',
     [photo('limeira-2011', 'ARTICLE 20 · GOALS SCORED'), photo('limeirao-2010', 'WINS → GOAL DIFFERENCE → GOALS')], [RULES]),
    ('Inter had eleven. Brusque had ten. One extra goal across six games decided second place.',
     [art('s02', '11–10 · GOALS SCORED'), photo('limeira-2011', 'INTER · 11 GOALS'), photo('brusque-2010', 'BRUSQUE · 10 GOALS')],
     [TABLE, RULES]),
    ('Ferroviária topped the group. Inter went up in second.',
     [photo('fonte-luminosa-2016', '1ST · FERROVIÁRIA'), photo('limeirao-2010', '2ND · INTER DE LIMEIRA')], [TABLE, REPORT]),
    ('For Inter, it secured a return to Série B after thirty-five years.',
     [art('s03', '35 YEARS · BACK TO SÉRIE B'), photo('limeira-2011', 'SÉRIE B · PROMOTION CONFIRMED')], [TABLE, REPORT]),
    ('Eight days later, the investment deal was signed. Ronaldo and Roberto Carlos were among the investors.',
     [photo('ronaldo-2019', '19 OCT · AGREEMENT SIGNED'), photo('roberto-carlos-2023', 'AFTER PROMOTION · INVESTORS')], [INVESTMENT]),
    ('Which number would you have checked first? See the full table at aboutfootball dot UK.',
     [photo('limeirao-2010', 'WHICH COLUMN FIRST?'), photo('limeira-2011', 'ABOUTFOOTBALL.UK')], [TABLE, RULES]),
]


def pron(text):
    for match, phones in PRONUNCIATIONS.items():
        text = re.sub(rf'\b{re.escape(match)}\b', f'[{match}](/{phones}/)', text)
    return text.replace('dot UK', 'dot U K')


def write(name, data):
    (HERE / name).write_text(json.dumps(data, ensure_ascii=False, indent=2) + '\n')


def main():
    archive = []
    for key, (name, creator, licence, date, terms) in PHOTOS.items():
        asset = f'media/{key}.jpg'
        archive.append({'asset': asset, 'source': COMMONS + name, 'creator': creator, 'licence': licence,
                        'licence_url': terms, 'archive_label': date, 'sha256': hashlib.sha256((HERE / asset).read_bytes()).hexdigest()})
    write('sources.json', {'sources': [TABLE, RESULTS, RULES, REPORT, INVESTMENT], 'archive': archive,
                           'audio': [{'asset': 'voice-dry.wav', 'source': 'British narration, local Kokoro bm_george'},
                                     {'asset': 'procedural synth bed and effects', 'source': 'Original score, v10/production/027/render.py'}],
                           'generated': {'assets': ['art/s01.mp4', 'art/s02.mp4', 'art/s03.mp4'], 'source': 'About Football original ImageGen-assisted art and editorial match-data overlays'},
                           'exact_match_video_seconds_cleared': 0})
    write('render-plan.json', {'id': '027', 'title': TITLE, 'style': 'neo-synthwave', 'poster': 'poster.jpg', 'poster_4k': 'poster-4k.jpg',
                               'fps': 24, 'release_status': 'local archive proof until exact moving match content is cleared',
                               'beats': [{'narration': vo, 'shots': shots, 'sources': urls} for vo, shots, urls in BEATS]})
    write('story.json', {'id': '027', 'title': TITLE, 'voice': 'bm_george',
                         'beats': [{'vo': vo, 'pronunciation': pron(vo), 'sources': urls} for vo, _, urls in BEATS]})
    print(len(BEATS), 'beats', sum(len(vo.split()) for vo, _, _ in BEATS), 'words', sum(len(shots) for _, shots, _ in BEATS), 'shots')


if __name__ == '__main__':
    main()
