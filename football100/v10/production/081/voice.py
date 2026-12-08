"""Generate British narration and timed all-caps subtitle export for 081."""

from pathlib import Path
import runpy
import json

HERE = Path(__file__).resolve().parent
REFERENCE = HERE.parent / '040'

original = runpy.run_path(str(REFERENCE / 'record_voice.py'))
voice = original['main']
voice.__globals__.update(HERE=HERE, GAP=round(.29*24000), PRONUNCIATION={
    'Pau': 'paw', 'Cubarsí': 'kuːbɑːrˈsiː', 'Matthijs': 'mɑːˈteɪs',
    'de Ligt': 'də lɪxt', 'Tuttosport': 'tuːtoʊˈspɔːt',
    'Tuttosport’s': 'tuːtoʊˈspɔːts'
})
voice()
original = runpy.run_path(str(REFERENCE / 'align_voice.py'))
align = original['main']
align.__globals__['HERE'] = HERE
align()
cue = HERE / '040.srt'
alignment = HERE / 'voice-words.json'
data = json.loads(alignment.read_text())
tail = data['groups'][-2:]
assert [w['w'].upper() for group in tail for w in group] == ['AT', 'ABOUT', 'FOOTBALL', 'DOT', 'UK.']
data['groups'][-2] = [data['groups'][-3].pop()] + tail[0][:1]
tail[1][-1].update(s=45.43, e=46.02)
tail[1][0]['e'] = 45.43
data['groups'][-1] = tail[0][1:] + tail[1]
alignment.write_text(json.dumps(data, ensure_ascii=False, indent=2) + '\n')
blocks = cue.read_text().upper().strip().split('\n\n')
assert blocks[-2].endswith('AT ABOUT FOOTBALL') and blocks[-1].endswith('DOT UK.')
blocks[-3:] = [
    '38\n00:00:42,580 --> 00:00:43,200\nWIN IT?',
    '39\n00:00:43,400 --> 00:00:44,175\nMORE AT',
    '40\n00:00:44,175 --> 00:00:46,020\nABOUT FOOTBALL DOT UK.'
]
(HERE / '081.srt').write_text('\n\n'.join(blocks) + '\n')
cue.unlink()
