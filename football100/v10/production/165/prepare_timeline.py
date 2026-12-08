"""Map the episode’s proof beats to authored shots and British voice cues."""

import json
from pathlib import Path

HERE = Path(__file__).resolve().parent


def load(name):
    return json.loads((HERE / name).read_text())


def write(name, data):
    (HERE / name).write_text(json.dumps(data, ensure_ascii=False, indent=2) + '\n')


def shot(kind, seconds=None):
    return {'kind': kind} if seconds is None else {'kind': kind, 'seconds': seconds}


def motion(source_in, label, seconds=None):
    return {**shot('motion', seconds), 'source_in': source_in, 'label': label}


story = load('story.json')
timing = load('165-voice-timing.json')
write('render-plan.json', story)
write('voice-beat-timing.json', {'seconds': timing['duration'], 'beats': timing['beats']})
groups = []
for beat in timing['beats']:
    words = beat['words']
    for i in range(0, len(words), 3):
        groups.append([{'w': word['word'].upper(), 's': word['start'], 'e': word['end']} for word in words[i:i + 3]])
write('voice-words.json', {'groups': groups})
subtitles = HERE / '165.srt'
subtitles.write_text(subtitles.read_text().upper())

write('picture-recipe.json', {
    'source': {
        'file': 'v10/production/165/media/realmadrid-original.mp4',
        'sha256': 'b8b439388dc22ed5b6d934cda553fa6e497cba5ee3ae8e31b5056f66e6071b7d',
        'status': 'creative_commons_attribution_3_0',
        'credit': 'Real Madrid C.F. / Cristiano Ronaldo describes his bicycle kick GOLAZO',
        'licence': 'https://creativecommons.org/licenses/by/3.0/',
    },
    'beats': [
        [shot('poster', 14 / 24), motion(1.0, 'RONALDO AT THE INTERVIEW', 3.08), motion(103.2, 'RONALDO ON THE OVATION')],
        [motion(8.15, 'RONALDO ON THE SECOND GOAL', 2.35), motion(18.9, 'RONALDO ON THE TEAM', 2.35), motion(26.0, 'RONALDO ON THE MATCH')],
        [shot('carvajal', 2.82), motion(76.75, 'RONALDO ON THE CHANCE')],
        [shot('kick', 3.25), shot('buffon', 2.42), motion(66.3, 'RONALDO ON THE FINISH')],
        [shot('ovation', 2.62), motion(107.25, 'RONALDO ON THE CROWD', 1.94), motion(114.1, 'RONALDO ON THE OVATION')],
        [motion(120.0, 'RONALDO ON THE MEMORY', 3.05), motion(125.1, 'RONALDO ON JUVENTUS')],
        [motion(128.42, 'RONALDO ON THE FANS', 2.40), motion(132.0, 'RONALDO THANKS THE CROWD')],
        [motion(29.0, 'RONALDO ON THE AWAY WIN', 2.22), motion(10.98, 'RONALDO ON THE TEAM', 2.20), motion(111.15, 'RONALDO ON THE OVATION')],
        [motion(134.7, 'RONALDO AFTER THE MATCH', 2.90), shot('cover')],
    ],
})
