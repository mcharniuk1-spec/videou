"""Generate British narration and timed all-caps subtitle export for replacement 091."""
from pathlib import Path
import runpy

HERE = Path(__file__).resolve().parent
REFERENCE = HERE.parents[1] / '040'

original = runpy.run_path(str(REFERENCE / 'record_voice.py'))
voice = original['main']
voice.__globals__.update(HERE=HERE, GAP=round(.27*24000), PRONUNCIATION={
    'Neymar': 'neɪˈmɑː', 'Brasília': 'brəˈzɪliə', 'Itumeleng': 'ɪtʊˈmɛlɛŋ',
    'Khune': 'ˈkuːneɪ', 'Mothobi': 'mɔˈtoʊbi', 'Mvala': 'mˈvɑːlə',
    'Gabriel Jesus': 'ɡæbɹiˈɛl ʒeɪˈzuːs'
})
voice()
original = runpy.run_path(str(REFERENCE / 'align_voice.py'))
align = original['main']
align.__globals__['HERE'] = HERE
align()
cue = HERE / '040.srt'
(HERE / '091.srt').write_text(cue.read_text().upper())
cue.unlink()
