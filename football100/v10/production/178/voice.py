#!/usr/bin/env python3
"""Render the concise UK-English narration and its timed word tokens."""

import argparse
import json
from pathlib import Path
import subprocess as sp
import tempfile

from kokoro import KPipeline
import numpy as np
import soundfile as sf

ROOT = Path(__file__).resolve().parent
SR = 24_000


def main(speed):
    story = json.loads((ROOT/'story.json').read_text())
    pipeline = KPipeline(lang_code='b', repo_id='hexgrad/Kokoro-82M', device='cpu')
    parts, rows = [], []
    offset = 0
    for beat in story['beats']:
        start = offset/SR
        words = []
        for chunk in pipeline(beat['vo'],voice=story['voice'],speed=speed):
            audio = chunk.audio.numpy()
            part_start, part_end = offset/SR, (offset+len(audio))/SR
            for token in chunk.tokens or ():
                text = token.text.strip()
                if not text or token.start_ts is None or token.end_ts is None:
                    continue
                if words and not any(ch.isalnum() for ch in text):
                    words[-1]['word'] += text
                    words[-1]['end'] = min(part_end, part_start+token.end_ts)
                else:
                    words.append(dict(word=text,start=part_start+token.start_ts,end=min(part_end,part_start+token.end_ts)))
            parts.append(audio)
            offset += len(audio)
        assert words, beat
        rows.append(dict(start=start,end=offset/SR,words=words))
        gap = np.zeros(round(.10*SR), np.float32)
        parts.append(gap)
        offset += len(gap)
    with tempfile.TemporaryDirectory() as temp:
        raw = Path(temp)/'speech.wav'
        sf.write(raw,np.concatenate(parts),SR)
        sp.run(['ffmpeg','-hide_banner','-v','error','-y','-i',str(raw),'-af',
                'highpass=f=82,acompressor=threshold=-19dB:ratio=2.7,loudnorm=I=-16:TP=-2.2:LRA=6,aresample=44100',
                str(ROOT/'178-voice.wav')],check=True)
    (ROOT/'178-voice-timing.json').write_text(json.dumps(dict(duration=offset/SR,beats=rows),ensure_ascii=False,indent=2)+'\n')
    print(f'{offset/SR:.3f}s')


if __name__ == '__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--speed',type=float,default=1.09)
    main(p.parse_args().speed)
