"""Generate British narration and timed all-caps subtitle export for 162."""
from pathlib import Path
import runpy
import json

HERE=Path(__file__).resolve().parent
REFERENCE=HERE.parent/'040'

original=runpy.run_path(str(REFERENCE/'record_voice.py'))
voice=original['main']
voice.__globals__.update(HERE=HERE,GAP=round(.32*24000),PRONUNCIATION={
    'VAR':'vɑː','Ajax':'ˈaɪæks','Tagliafico':'tæɡliəˈfiːkəʊ',
    'Dušan':'duːʃæn','Tadić':'tɑːdɪtʃ','Thibaut':'tiːbɔː','Courtois':'kuːɹˈtwɑː',
    'Benzema':'bɛnˈzɛmə','Ziyech':'ziːˈjɛʃ','Asensio':'əˈsɛnsiəʊ'
})
voice()
original=runpy.run_path(str(REFERENCE/'align_voice.py'))
align=original['main']
align.__globals__['HERE']=HERE
align()
cue=HERE/'040.srt'
alignment = HERE / 'voice-words.json'
data = json.loads(alignment.read_text())
assert [w['w'].upper() for w in data['groups'][-2]] == ['ABOUT', 'FOOTBALL', 'DOT']
assert [w['w'].upper() for w in data['groups'][-1]] == ['UK.']
data['groups'][-2][-1]['e'] = 46.32
data['groups'][-1][0].update(s=46.32, e=46.83)
data['groups'][-2].extend(data['groups'].pop())
alignment.write_text(json.dumps(data, ensure_ascii=False, indent=2) + '\n')
blocks = cue.read_text().upper().strip().split('\n\n')
assert blocks[-2].endswith('ABOUT FOOTBALL DOT') and blocks[-1].endswith('UK.')
number, time, words = blocks[-2].splitlines()
blocks[-2:] = [f'{number}\n{time.split(" --> ")[0]} --> 00:00:46,830\n{words} UK.']
(HERE / '162.srt').write_text('\n\n'.join(blocks) + '\n')
cue.unlink()
