#!/usr/bin/env python3
"""Align rendered speech to the approved wording and export compact word groups."""

import difflib
import json
from pathlib import Path
import re
import subprocess
import unicodedata

import numpy as np
from faster_whisper import WhisperModel


HERE = Path(__file__).resolve().parent
MAP = {'52': 'fiftytwo', '1': 'one', '3': 'three', '3-0': 'threenil', '1-0': 'onenil', 'raphina': 'raphinha',
       'fermin': 'fermin', 'joaocancelo': 'joaocancelo', 'johanmanzambi': 'johanmanzambi'}


def normal(text):
    folded = unicodedata.normalize('NFKD', text.lower())
    key = re.sub(r'[^a-z0-9]', '', folded)
    return MAP.get(text.strip().lower(), MAP.get(key, key))


def srt_time(seconds):
    value = max(0, round(seconds * 1000))
    hour, rest = divmod(value, 3_600_000)
    minute, rest = divmod(rest, 60_000)
    second, msec = divmod(rest, 1000)
    return f'{hour:02}:{minute:02}:{second:02},{msec:03}'


def main():
    plan = json.loads((HERE / 'render-plan.json').read_text())
    timings = json.loads((HERE / 'voice-beat-timing.json').read_text())
    model = WhisperModel('small', local_files_only=True, device='cpu', compute_type='int8', cpu_threads=4)
    decoded = subprocess.run(
        ['ffmpeg', '-v', 'error', '-i', str(HERE / 'voice-dry.wav'), '-f', 'f32le', '-ar', '16000', '-ac', '1', '-'],
        check=True, stdout=subprocess.PIPE,
    )
    samples = np.frombuffer(decoded.stdout, dtype=np.float32).copy()
    segments, _ = model.transcribe(samples, language='en', word_timestamps=True,
                                   beam_size=5, condition_on_previous_text=False)
    detected = [dict(word=item.word, s=item.start, e=item.end) for row in segments for item in row.words or []]
    approved = [dict(w=word, line=i) for i, beat in enumerate(plan['beats']) for word in beat['narration'].split()]
    match = difflib.SequenceMatcher(a=[normal(x['w']) for x in approved], b=[normal(x['word']) for x in detected], autojunk=False)
    exact = 0
    for tag, i1, i2, j1, j2 in match.get_opcodes():
        if tag == 'equal' or (tag == 'replace' and i2 - i1 == j2 - j1):
            for i, j in zip(range(i1, i2), range(j1, j2)):
                approved[i].update(s=detected[j]['s'], e=detected[j]['e'])
                exact += tag == 'equal'
    for i, timing in enumerate(timings['beats']):
        words = [entry for entry in approved if entry['line'] == i]
        start, end = timing['start'], timing['end']
        weights = [max(1, len(normal(entry['w']))) for entry in words]
        total = sum(weights)
        position = 0
        previous = start
        for entry, weight in zip(words, weights):
            proposed_start = start + position / total * (end - start)
            position += weight
            proposed_end = start + position / total * (end - start)
            entry['s'] = round(min(end - 0.045, max(previous, entry.get('s', proposed_start))), 4)
            entry['e'] = round(min(end, max(entry['s'] + 0.045, entry.get('e', proposed_end))), 4)
            previous = min(end - 0.045, entry['s'] + 0.02)
    groups = []
    for entry in approved:
        if (not groups or groups[-1][0]['line'] != entry['line'] or len(groups[-1]) >= 3
                or len(' '.join(x['w'] for x in [*groups[-1], entry])) > 25):
            groups.append([])
        groups[-1].append(entry)
    lines = []
    for i, group in enumerate(groups, 1):
        group_end = group[-1]['e'] + 0.08
        if i < len(groups):
            group_end = min(group_end, groups[i][0]['s'])
        group_end = max(group[0]['s'] + 0.05, group_end)
        lines.extend([str(i), f"{srt_time(group[0]['s'])} --> {srt_time(group_end)}", ' '.join(x['w'] for x in group), ''])
    (HERE / '040.srt').write_text('\n'.join(lines))
    payload = {
        'words': approved, 'groups': groups, 'dur': timings['seconds'], 'exact_word_ratio': exact / len(approved),
        'line_starts': [x['start'] for x in timings['beats']], 'line_ends': [x['end'] for x in timings['beats']],
        'asr_text': ' '.join(x['word'].strip() for x in detected),
    }
    (HERE / 'voice-words.json').write_text(json.dumps(payload, indent=2, ensure_ascii=False) + '\n')
    print(len(approved), 'timed words', len(groups), 'captions', f'{exact / len(approved):.0%} exact ASR token alignment')
    print(payload['asr_text'])


if __name__ == '__main__':
    main()
