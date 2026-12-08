"""Build British narration and align the captions with the existing offline aligner."""

import json
from pathlib import Path
import runpy
import subprocess
import sys

from kokoro import KPipeline
import numpy as np
import soundfile as sf

HERE = Path(__file__).resolve().parent
PRODUCTION = HERE.parents[1]
RATE = 24000


def main():
    plan = json.loads((HERE / 'render-plan.json').read_text())
    voice = KPipeline(lang_code='b', device='cpu', repo_id='hexgrad/Kokoro-82M')
    speed = float(sys.argv[1]) if len(sys.argv) > 1 else .955
    blocks = [np.zeros(round(.18 * RATE), dtype=np.float32)]
    offset = len(blocks[0])
    timings = []
    for i, beat in enumerate(plan['beats']):
        text = beat['narration'].replace('Bernabéu', '[Bernabéu](/bɛɹnəbɛʊ/)')
        text = text.replace('Raúl', '[Raúl](/ɹaʊl/)').replace('Schalke', '[Schalke](/ʃalkə/)')
        audio = np.concatenate([r.audio.numpy() for r in voice(text, voice='bm_george', speed=speed)])
        active = np.flatnonzero(np.abs(audio) > .003)
        speech = audio[max(0, active[0] - 720):active[-1] + 960]
        silence = np.zeros(round((.31 if i in (0, 1, 4, 5) else .22) * RATE), dtype=np.float32)
        timings.append({'start': offset / RATE, 'end': (offset + len(speech)) / RATE})
        offset += len(speech) + len(silence)
        blocks.extend((speech, silence))
    blocks.append(np.zeros(round(.30 * RATE), dtype=np.float32))
    spoken = np.concatenate(blocks)
    sf.write(HERE / 'voice-dry.wav', spoken, RATE)
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', str(HERE / 'voice-dry.wav'),
        '-af', 'highpass=f=78,acompressor=threshold=-19dB:ratio=2.2,loudnorm=I=-16:TP=-2.2:LRA=6',
        '-ar', '44100', str(HERE / 'export/voice.wav')], check=True)
    (HERE / 'voice-beat-timing.json').write_text(json.dumps({'seconds': len(spoken) / RATE, 'beats': timings}, indent=2) + '\n')
    align = runpy.run_path(str(PRODUCTION / '040/align_voice.py'))['main']
    align.__globals__['HERE'] = HERE
    align()
    (HERE / 'export/133.srt').write_text((HERE / '040.srt').read_text().upper())
    (HERE / '040.srt').unlink()
    print(f'{len(spoken) / RATE:.3f}s', flush=True)


if __name__ == '__main__':
    main()
