"""Place the pitch whistle, review tap and card snap on the verified cut."""

from pathlib import Path
import subprocess
import wave

import numpy as np

HERE = Path(__file__).resolve().parent
RATE = 44100
DURATION = 699 / 24


def main():
    rng = np.random.default_rng(102)
    audio = np.zeros(round(RATE * DURATION))
    t = np.arange(round(.22 * RATE)) / RATE
    envelope = (1 - np.exp(-750 * t)) * np.exp(-21*t)
    whistle = .19 * np.sin(2*np.pi*(2090*t - 180*t*t)) * envelope
    tap = .18 * np.sin(2*np.pi*(480*t - 590*t*t)) * np.exp(-32*t)
    snap = .33 * rng.normal(size=len(t)) * np.exp(-82*t) + .09 * np.sin(2*np.pi*144*t) * envelope
    for at, sound in ((8.70, whistle), (12.965, tap), (20.88, snap)):
        start = round(at * RATE)
        audio[start:start+len(sound)] += sound
    stem = HERE / 'focal-cues.wav'
    with wave.open(str(stem), 'wb') as file:
        file.setparams((1, 2, RATE, 0, 'NONE', 'not compressed'))
        file.writeframes(np.int16(np.clip(audio,-1,1)*32767).tobytes())
    master = HERE / '102-penalty-to-red.mp4'
    scratch = master.with_suffix('.mix.mp4')
    filters = ('[1:a]volume=.105,afade=t=out:st=28.65:d=0.45[bed];'
               '[2:a]aresample=44100,aformat=channel_layouts=stereo,apad[voice];'
               '[3:a]aformat=channel_layouts=stereo,volume=.73[fx];'
               '[voice][bed][fx]amix=inputs=3:duration=first:normalize=0,atrim=duration=29.125,'
               'loudnorm=I=-15:TP=-1.5:LRA=8,aresample=44100[out]')
    subprocess.run(['ffmpeg','-v','error','-y','-i',str(HERE/'silent.mp4'),'-i',
                    str(HERE.parents[1]/'export/original-score.wav'),'-i',str(HERE.parent/'102-voice.wav'),
                    '-i',str(stem),'-filter_complex',filters,'-map','0:v:0','-map','[out]','-c:v','copy',
                    '-c:a','aac','-ac','2','-b:a','192k','-movflags','+faststart',str(scratch)],check=True)
    scratch.replace(master)


if __name__ == '__main__':
    main()
