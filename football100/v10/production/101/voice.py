"""Use the project's cached Kokoro and Whisper pipeline for episode 101."""

import json
from pathlib import Path
import runpy

HERE = Path(__file__).resolve().parent
REFERENCE = HERE.parent / '040'

speech = runpy.run_path(str(REFERENCE / 'record_voice.py'))
speech_main = speech['main']
speech_main.__globals__['HERE'] = HERE
speech_main.__globals__['PRONUNCIATION'] = {
    'Yamal': 'jæˈmɑːl',
    'Riazor': 'riˈɑːθoɹ',
    'Aubameyang': 'oʊˈbɑːməjɑːŋ',
    'Raphinha': 'ɹæˈfiːnjə',
    'Barça': 'ˈbɑːsə',
    'Olmo': 'ˈoʊlmoʊ',
}
speech_main()

alignment = runpy.run_path(str(REFERENCE / 'align_voice.py'))
align_main = alignment['main']
align_main.__globals__['HERE'] = HERE
align_main()
temporary = HERE / '040.srt'
(HERE / '101.srt').write_text(temporary.read_text().upper())
temporary.unlink()
