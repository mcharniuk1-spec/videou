"""Generate British narration and aligned all-caps captions for 025."""

from pathlib import Path
import runpy

HERE=Path(__file__).resolve().parent
REFERENCE=HERE.parent/'040'

original=runpy.run_path(str(REFERENCE/'record_voice.py'))
voice=original['main']
voice.__globals__.update(HERE=HERE, GAP=round(.30*24000), PRONUNCIATION={
    'Ronaldinho':'ɹɒnælˈdiːnjə','Forlì':'fɔːɹˈliː', 'Giulio':'ˈdʒuːljoʊ',
    'Donati':'doʊˈnɑːti','Martelli':'mɑːɹˈtɛli','Lonardi':'loʊˈnɑːɹdi',
    'Rabbi':'ˈɹɑːbi','Ravenna':'ɹəˈvɛnə'
})
voice()
original=runpy.run_path(str(REFERENCE/'align_voice.py'))
align=original['main']
align.__globals__['HERE']=HERE
align()
cue=HERE/'040.srt'
(HERE/'025.srt').write_text(cue.read_text().upper())
cue.unlink()
