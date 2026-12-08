"""Build and align the British English match narration."""

from difflib import SequenceMatcher
import json
from pathlib import Path
import re
import subprocess as sp
import unicodedata

from faster_whisper import WhisperModel
from kokoro import KPipeline
import numpy as np
import soundfile as sf


HERE = Path(__file__).resolve().parent
RATE = 44_100
FPS = 24


def pcm(path, rate, *options):
    args = ['ffmpeg', '-v', 'error', *options, '-i', str(path), '-vn', '-ac', '1',
            '-ar', str(rate), '-f', 'f32le', '-']
    return np.frombuffer(sp.check_output(args), dtype=np.float32)


def normalise(token):
    token = unicodedata.normalize('NFKD', token).encode('ascii', 'ignore').decode().casefold()
    return re.sub(r'[^a-z0-9]', '', token)


def timing(text, aligned, duration):
    tokens = text.split()
    expected = [normalise(token) for token in tokens]
    actual = [normalise(w.word) for w in aligned]
    matches = SequenceMatcher(None, expected, actual, autojunk=False)
    cuts = {0: 0.0, len(tokens): duration}
    for tag, i0, i1, j0, j1 in matches.get_opcodes():
        if tag == 'equal':
            for i, j in zip(range(i0, i1), range(j0, j1)):
                cuts[i] = max(0, min(duration, aligned[j].start))
        elif j0 < len(aligned) and tag == 'replace':
            cuts[i0] = max(0, min(duration, aligned[j0].start))
    positions = sorted(cuts)
    return np.interp(np.arange(len(tokens)+1), positions, [cuts[i] for i in positions]).tolist()


def text_for_cues(groups):
    text = ' '.join(groups)
    for number, spoken in {'1948':'NINETEEN FORTY-EIGHT', '19-YEAR-OLD':'NINETEEN-YEAR-OLD', '1–1':'ONE ALL', '2–1':'TWO ONE', '33RD':'THIRTY-THIRD', '77TH':'SEVENTY-SEVENTH', '17 YEARS':'SEVENTEEN YEARS'}.items():
        text = text.replace(number, spoken)
    return text


def frame_time(seconds):
    return round(seconds * FPS) / FPS


def main():
    story = json.loads((HERE / 'story.json').read_text())
    voice = KPipeline(lang_code='b', device='cpu', repo_id='hexgrad/Kokoro-82M')
    asr = WhisperModel('small', local_files_only=True, device='cpu', compute_type='int8', cpu_threads=4)
    clips, beats, captions = [], [], []
    offset = 0
    for i, beat in enumerate(story['beats']):
        start = frame_time(offset / RATE)
        goal = round(start * RATE)
        if goal < offset:
            goal = round((start + 1/FPS) * RATE)
            start = frame_time(goal / RATE)
        clips.append(np.zeros(goal-offset, np.float32))
        offset = goal
        speech = beat['vo'].replace('Clavan','[Clavan](/ˈklaːvɑn/)').replace('Kees','[Kees](/keɪs/)').replace('Rijvers','[Rijvers](/ˈraivərs/)').replace('Tuyn','[Tuyn](/tœyn/)')
        generated = np.concatenate([r.audio.numpy() for r in voice(speech, voice='bm_george', speed=1.08)])
        active = np.flatnonzero(np.abs(generated) > .003)
        part = HERE / 'media' / f'voice-{i:02}.wav'
        sf.write(part, generated[max(0, active[0]-400):active[-1]+650], 24000)
        sound = pcm(part, RATE)
        duration = len(sound)/RATE
        clips.append(sound)
        reference = text_for_cues(beat['groups'])
        aligned, _ = asr.transcribe(np.interp(np.arange(round(len(sound)*16000/RATE))*RATE/16000,
                                             np.arange(len(sound)), sound).astype(np.float32),
                                    language='en', word_timestamps=True, beam_size=4,
                                    condition_on_previous_text=False)
        words = [w for s in aligned for w in s.words or []]
        times = timing(reference, words, duration)
        pos = 0
        for cue in beat['groups']:
            nxt = pos+len(text_for_cues([cue]).split())
            a = start+times[pos]
            b = start+times[nxt]
            captions.append(dict(start=round(a,4),end=round(b,4),text=cue,beat=i))
            pos = nxt
        beats.append(dict(start=start,end=round(start+duration,6),spoken=' '.join(s.word.strip() for s in words)))
        gap = round((.47 if i == 2 else .29)*RATE)
        offset += len(sound)+gap
        clips.append(np.zeros(gap,np.float32))
    tail = round(1.64*RATE)
    clips.append(np.zeros(tail, np.float32))
    waveform = np.concatenate(clips)
    sf.write(HERE / 'voice.wav', waveform, RATE)
    result = dict(total_frames=int(np.ceil(len(waveform)/RATE*FPS)), beats=beats, cues=captions)
    (HERE / 'voice-timing.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
    print(json.dumps(beats,ensure_ascii=False,indent=2), flush=True)
    print(f'{result["total_frames"]} frames, {len(waveform)/RATE:.2f} seconds', flush=True)


if __name__ == '__main__':
    main()
