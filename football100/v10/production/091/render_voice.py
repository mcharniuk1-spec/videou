#!/usr/bin/env python3
"""Render the 091 narration and its Kokoro word timings with the existing offline environment."""

import json
from pathlib import Path
import subprocess
import tempfile

from kokoro import KPipeline
import numpy as np
import soundfile as sf

SR = 24_000
GAP = 0.19
ROOT = Path(__file__).resolve().parent
PIPE = KPipeline(lang_code='b', repo_id='hexgrad/Kokoro-82M')


def timecode(seconds):
    millis = round(seconds * 1000)
    minutes, millis = divmod(millis, 60_000)
    seconds, millis = divmod(millis, 1000)
    return f'00:{minutes:02d}:{seconds:02d},{millis:03d}'


def main():
    story = json.loads((ROOT / '091-script.json').read_text())
    segments = []
    beats = []
    cues = []
    cursor = 0
    for beat in story['beats']:
        text = beat['vo'].replace('told ge ', 'told [ge](/ʒeɪ/) ')
        result, = PIPE(text, voice=story['voice'], speed=1.0)
        audio = result.audio.numpy()
        tokens = [t for t in result.tokens if t.start_ts is not None and t.end_ts is not None]
        start = cursor / SR
        end = start + len(audio) / SR
        words = [{'text': t.text, 'start': round(start + t.start_ts, 4),
                  'end': round(min(end, start + t.end_ts), 4)} for t in tokens if t.text.strip()]
        # Join punctuation to the preceding displayed word and keep groups at four words or fewer.
        caption_words = []
        for word in words:
            if caption_words and not any(ch.isalnum() for ch in word['text']):
                caption_words[-1]['text'] += word['text']
                caption_words[-1]['end'] = word['end']
            else:
                caption_words.append(word.copy())
        for pos in range(0, len(caption_words), 3):
            group = caption_words[pos:pos + 3]
            cues.append((group[0]['start'], group[-1]['end'], ' '.join(x['text'] for x in group)))
        beats.append({'id': beat['id'], 'start': start, 'end': end, 'words': caption_words})
        segments.extend((audio, np.zeros(round(GAP * SR), np.float32)))
        cursor += len(segments[-2]) + len(segments[-1])
    joined = np.concatenate(segments)
    with tempfile.TemporaryDirectory() as work:
        raw = Path(work) / 'voice.wav'
        sf.write(raw, joined, SR)
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', str(raw), '-af',
                        'acompressor=threshold=-18dB:ratio=3,loudnorm=I=-16:TP=-1.5:LRA=7,aresample=44100',
                        str(ROOT / '091-voice.wav')], check=True)
    (ROOT / '091-voice-timing.json').write_text(json.dumps({'duration': len(joined) / SR, 'beats': beats}, ensure_ascii=False, indent=2) + '\n')
    (ROOT / '091.srt').write_text(''.join(f'{i}\n{timecode(a)} --> {timecode(b)}\n{s}\n\n' for i, (a, b, s) in enumerate(cues, 1)))
    print(f'{len(joined) / SR:.3f}s narration; {len(beats)} beats, {len(cues)} cues')


if __name__ == '__main__':
    main()
