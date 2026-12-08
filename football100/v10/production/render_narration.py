#!/usr/bin/env python3
"""Render ten British English beats with cached Kokoro and write word timings and SRT."""

import argparse
import json
from pathlib import Path
import subprocess
import tempfile

from kokoro import KPipeline
import numpy as np
import soundfile as sf

SR = 24_000


def timecode(seconds):
    milliseconds = round(seconds * 1000)
    minutes, milliseconds = divmod(milliseconds, 60_000)
    seconds, milliseconds = divmod(milliseconds, 1000)
    return f'00:{minutes:02d}:{seconds:02d},{milliseconds:03d}'


def render(story_path, speed, duration_range=(45, 58)):
    story = json.loads(story_path.read_text())
    parts, rows, cues = [], [], []
    offset = 0
    pipeline = KPipeline(lang_code='b', repo_id='hexgrad/Kokoro-82M')
    for i, beat in enumerate(story['beats'], 1):
        start = offset / SR
        words = []
        for chunk in pipeline(beat.get('pronunciation', beat['vo']), voice=story['voice'], speed=speed):
            if chunk.audio is None:
                raise RuntimeError(f'No speech for beat {i}.')
            substart = offset / SR
            audio = chunk.audio.numpy()
            part_end = substart + len(audio) / SR
            for token in chunk.tokens or ():
                w = token.text.strip()
                if not w or token.start_ts is None or token.end_ts is None:
                    continue
                if words and not any(ch.isalnum() for ch in w):
                    words[-1]['word'] += w
                    words[-1]['end'] = min(part_end, substart + token.end_ts)
                else:
                    words.append({'word': w, 'start': substart + token.start_ts,
                                  'end': min(part_end, substart + token.end_ts)})
            parts.append(audio)
            offset += len(audio)
        if not words:
            raise RuntimeError(f'No word timing for beat {i}.')
        for j in range(0, len(words), 3):
            group = words[j:j + 3]
            cues.append((group[0]['start'], group[-1]['end'], ' '.join(x['word'] for x in group)))
        rows.append({'id': i, 'start': start, 'end': offset / SR, 'words': words})
        gap = np.zeros(round((.22 if i < len(story['beats']) else .45) * SR), np.float32)
        parts.append(gap)
        offset += len(gap)
    duration = offset / SR
    minimum, maximum = duration_range
    if not minimum <= duration <= maximum:
        raise ValueError(f'{story["id"]} speech length {duration:.3f}s: revise copy or speed.')
    out = story_path.parent
    id_ = story['id']
    with tempfile.TemporaryDirectory() as temp:
        raw = Path(temp) / 'speech.wav'
        sf.write(raw, np.concatenate(parts), SR)
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', str(raw), '-af',
                        'acompressor=threshold=-18dB:ratio=3,loudnorm=I=-16:TP=-1.5:LRA=7,aresample=44100',
                        str(out / f'{id_}-voice.wav')], check=True)
    (out / f'{id_}-voice-timing.json').write_text(json.dumps({'duration': duration, 'beats': rows}, ensure_ascii=False, indent=2) + '\n')
    (out / f'{id_}.srt').write_text(''.join(f'{i}\n{timecode(a)} --> {timecode(b)}\n{text}\n\n'
                                           for i, (a, b, text) in enumerate(cues, 1)))
    print(f'{id_}: {duration:.3f}s, {len(rows)} beats, {len(cues)} captions')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('story', type=Path)
    parser.add_argument('--speed', type=float, default=1.0)
    parser.add_argument('--duration', nargs=2, type=float, metavar=('MIN', 'MAX'), default=(45, 58))
    args = parser.parse_args()
    render(args.story, args.speed, args.duration)
