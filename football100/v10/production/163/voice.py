"""Generate British narration and prepare aligned words for the edit."""

import json
from pathlib import Path
import runpy
import subprocess
import sys

from kokoro import KPipeline
import numpy as np
import soundfile as sf

HERE = Path(__file__).resolve().parent
RATE = 24000


def main():
    beats = json.loads((HERE / 'render-plan.json').read_text())['beats']
    voice = KPipeline(lang_code='b', device='cpu', repo_id='hexgrad/Kokoro-82M')
    speed = float(sys.argv[1]) if len(sys.argv) > 1 else .94
    audio = [np.zeros(round(.18 * RATE), dtype=np.float32)]
    offset = len(audio[0])
    marks = []
    for i, beat in enumerate(beats):
        line = beat['narration'].replace('Champs-Élysées', '[Champs-Élysées](/ʃɑ̃z‿elize/)')
        line = line.replace('Pelé', '[Pelé](/ˈpɛleɪ/)')
        spoken = np.concatenate([r.audio.numpy() for r in voice(line, voice='bm_george', speed=speed)])
        non_silent = np.flatnonzero(np.abs(spoken) > .003)
        speech = spoken[max(0, non_silent[0] - 720):non_silent[-1] + 960]
        pause = np.zeros(round((.42 if i in (0, 3, 5) else .24) * RATE), dtype=np.float32)
        marks.append({'start': offset / RATE, 'end': (offset + len(speech)) / RATE})
        offset += len(speech) + len(pause)
        audio.extend((speech, pause))
    audio.append(np.zeros(round(.34 * RATE), dtype=np.float32))
    body = np.concatenate(audio)
    sf.write(HERE / 'voice-dry.wav', body, RATE)
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', str(HERE / 'voice-dry.wav'),
        '-af', 'highpass=f=78,acompressor=threshold=-19dB:ratio=2.2,loudnorm=I=-16:TP=-2.2:LRA=6',
        '-ar', '44100', str(HERE / 'export/voice.wav')], check=True)
    (HERE / 'voice-beat-timing.json').write_text(json.dumps({'seconds': len(body) / RATE, 'beats': marks}, indent=2) + '\n')
    align = runpy.run_path(str(HERE.parent / '040/align_voice.py'))['main']
    align.__globals__['HERE'] = HERE
    align()
    (HERE / 'export/163.srt').write_text((HERE / '040.srt').read_text().upper())
    (HERE / '040.srt').unlink()
    print(f'{len(body) / RATE:.3f}s', flush=True)


if __name__ == '__main__':
    main()
