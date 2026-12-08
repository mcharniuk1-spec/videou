#!/usr/bin/env python3
"""Build a UK-English track and uppercase source-text captions from spoken phrases."""
import json
from pathlib import Path
import subprocess
import sys
import wave

from kokoro import KPipeline
import numpy as np

HERE = Path(__file__).resolve().parent
OUT = HERE / "export"
SAMPLE_RATE = 44100
LEAD = .52
TAIL = 1.06


def synthesize(pipeline, words, speed):
    utterance = np.concatenate([
        chunk.audio.numpy() for chunk in pipeline(words, voice="bm_george", speed=speed)
    ])
    levels = np.flatnonzero(np.abs(utterance) > .003)
    if not len(levels):
        raise ValueError(f"No speech generated for {words}")
    source_rate = 24000
    start = max(0, levels[0] - round(.042 * source_rate))
    end = min(len(utterance), levels[-1] + round(.075 * source_rate))
    raw = subprocess.check_output([
        "ffmpeg", "-v", "error", "-f", "f32le", "-ar", str(source_rate), "-ac", "1",
        "-i", "-", "-ar", str(SAMPLE_RATE), "-f", "s16le", "-",
    ], input=utterance[start:end].astype("<f4").tobytes())
    return np.frombuffer(raw, dtype="<i2")


def timecode(seconds):
    m, s = divmod(round(seconds * 1000), 60000)
    whole, ms = divmod(s, 1000)
    return f"00:{m:02}:{whole:02},{ms:03}"


def main():
    speed = float(sys.argv[1]) if len(sys.argv) > 1 else 1.01
    story = json.loads((HERE / "story.json").read_text())
    phrases = [phrase for beat in story["beats"] for phrase in beat["voice"]]
    pipeline = KPipeline(lang_code='b', device='cpu', repo_id='hexgrad/Kokoro-82M')
    audio = iter(synthesize(pipeline, line, speed) for line in phrases)
    samples = [np.zeros(round(LEAD * SAMPLE_RATE), dtype="<i2")]
    offset = len(samples[0])
    rows = []
    captions = []
    for beat in story["beats"]:
        start = offset
        for line in beat["voice"]:
            sound = next(audio)
            captions.append((offset / SAMPLE_RATE, (offset + len(sound)) / SAMPLE_RATE, line.upper()))
            gap = .18 if line.endswith(",") else .26
            samples.append(sound)
            samples.append(np.zeros(round(gap * SAMPLE_RATE), dtype="<i2"))
            offset += len(samples[-1]) + len(sound)
        rows.append({"start": start/SAMPLE_RATE, "end": offset/SAMPLE_RATE})
    samples.append(np.zeros(round(TAIL * SAMPLE_RATE), dtype="<i2"))
    audio = np.concatenate(samples)
    duration = len(audio) / SAMPLE_RATE
    if not 45 <= duration <= 58:
        raise ValueError(f"{duration:.3f}s needs another narration rate.")
    raw = OUT / "voice-raw.wav"
    with wave.open(str(raw), "wb") as file:
        file.setparams((1, 2, SAMPLE_RATE, 0, "NONE", "not compressed"))
        file.writeframes(audio.tobytes())
    subprocess.run([
        "ffmpeg", "-v", "error", "-y", "-i", str(raw), "-af",
        "highpass=f=82,acompressor=threshold=-19dB:ratio=2.6,loudnorm=I=-16:TP=-2.2:LRA=6,aresample=44100",
        str(OUT / "voice.wav"),
    ], check=True)
    raw.unlink()
    (OUT / "voice-timing.json").write_text(json.dumps({
        "engine": "Kokoro bm_george en_GB", "duration": duration,
        "beats": rows, "captions": captions,
    }, ensure_ascii=False, indent=2) + "\n")
    (OUT / "106.srt").write_text("".join(
        f"{i}\n{timecode(start)} --> {timecode(end)}\n{line}\n\n"
        for i, (start, end, line) in enumerate(captions, 1)
    ))
    print(f"{duration:.3f}s, {len(rows)} beats, {len(captions)} cues", flush=True)


if __name__ == "__main__":
    main()
