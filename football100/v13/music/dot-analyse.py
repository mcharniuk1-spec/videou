#!/usr/bin/env python3
"""DOT music pool analysis (extends music/_tools/analyse.py; read-only import).
Adds: 'clean space' metrics (short-term dynamic spread, hi-band onset density), drop detection, bar grid,
8-second energy profile, cross-check of BPM with tools/palmier_notes/beat_grid.py, 20 s excerpt render.
Sound is NOT heard; numbers only.
usage: python3 -I dot-analyse.py analyse <mp3> [bpm_hint]   -> JSON on stdout
       python3 -I dot-analyse.py excerpt <mp3> <start_s> <out.wav> [dur=20]
"""
import sys, os, json, subprocess, numpy as np
from scipy import signal
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '_tools'))
sys.path.insert(0, os.path.join(HERE, '..', 'tools', 'palmier_notes'))
import analyse as A          # noqa: E402
import beat_grid as BG       # noqa: E402

SR = A.SR


def frame_db(x, win_s=0.02):
    n = int(SR * win_s)
    m = len(x) // n
    r = np.sqrt((x[:m * n].reshape(m, n) ** 2).mean(1) + 1e-12)
    return 20 * np.log10(r)


def band(x, lo, hi):
    sos = signal.butter(4, [lo, hi], btype='band', fs=SR, output='sos')
    return signal.sosfilt(sos, x)


def space_metrics(x, dur):
    """How much clean air is between hits. spread = p90-p10 of 20 ms RMS (dB) in the body of the track;
    hi_onsets_per_s = strong onsets/s in >1.5 kHz band (plucks/hats/arps density)."""
    a, b = int(4 * SR), int(max(5, dur - 4) * SR)
    body = x[a:b]
    db = frame_db(body)
    spread = float(np.percentile(db, 90) - np.percentile(db, 10))
    hi = band(body, 1500, 9000)
    env, t = A.onset_env(hi.astype(np.float32))
    fps = SR / A.HOP
    pk, _ = signal.find_peaks(env, height=0.30, distance=int(0.06 * fps))
    return dict(dyn_spread_db=round(spread, 1), hi_onsets_per_s=round(len(pk) / (len(body) / SR), 2))


def drop_and_structure(x, dur, first_beat, beat):
    """Per-beat energy. drop = beat where mean energy of the next 8 beats / previous 8 beats is max (previous 8 below the
    track median = a real build/break before it), then localised to the single beat (+-3) with the largest one-beat jump.
    break = beat where the next 8 beats are < 0.5 x the previous 8 (energy leaves). Both are phrase boundaries."""
    nb = int((dur - first_beat) / beat)
    e = np.zeros(nb)
    for k in range(nb):
        a = int((first_beat + k * beat) * SR)
        b = int((first_beat + (k + 1) * beat) * SR)
        e[k] = np.sqrt((x[a:b] ** 2).mean() + 1e-12)
    med = np.median(e[e > e.max() * 0.05])

    def localise(k):
        js = range(max(1, k - 3), min(nb - 1, k + 4))
        return max(js, key=lambda j: e[j] / (e[j - 1] + 1e-9))

    cands = []
    for k in range(8, nb - 8):
        prev = e[k - 8:k].mean()
        nxt = e[k:k + 8].mean()
        if prev < med:
            cands.append((nxt / (prev + 1e-9), k))
    cands.sort(reverse=True)
    drops = []
    for ratio, k in cands:
        k2 = localise(k)
        t = first_beat + k2 * beat
        if all(abs(t - o['t']) > 12 for o in drops):
            drops.append(dict(t=round(float(t), 3), beat_index=int(k2), ratio=round(float(ratio), 2)))
        if len(drops) == 4:
            break
    brk = []
    bc = []
    for k in range(8, nb - 8):
        prev = e[k - 8:k].mean()
        nxt = e[k:k + 8].mean()
        bc.append((prev / (nxt + 1e-9), k))
    bc.sort(reverse=True)
    for ratio, k in bc:
        if ratio < 2.0:
            break
        j = max(range(max(1, k - 3), min(nb - 1, k + 4)), key=lambda j: e[j - 1] / (e[j] + 1e-9))
        t = first_beat + j * beat
        if all(abs(t - o['t']) > 12 for o in brk):
            brk.append(dict(t=round(float(t), 3), beat_index=int(j), ratio=round(float(ratio), 2)))
        if len(brk) == 3:
            break
    w = int(4 * SR)
    prof = []
    for i in range(0, len(x) - w + 1, w):
        prof.append(round(float(20 * np.log10(np.sqrt((x[i:i + w] ** 2).mean()) + 1e-9)), 1))
    return drops, brk, prof


def run(path, hint=None):
    x = A.decode(path)
    dur = len(x) / SR
    base = A.analyse(path, bpm_hint=hint)
    g = BG.grid(path, dur=min(90, dur))
    first_beat = base['first_beat_s']
    beat = base['beat_period_s']
    drops, breaks, prof = drop_and_structure(x, dur, first_beat, beat)
    sp = space_metrics(x, dur)
    return dict(base=base, beatgrid_check=dict(bpm=g['bpm'], first_beat=g['first_beat']), drops=drops, breaks=breaks, profile_4s_db=prof, space=sp)


def excerpt(path, start, out, dur=20.0):
    fade = 0.02
    af = f"afade=t=in:st=0:d={fade},afade=t=out:st={dur - fade}:d={fade}"
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', f'{start:.3f}', '-t', f'{dur:.3f}', '-i', path,
                    '-af', af, '-ar', '44100', '-ac', '2', '-c:a', 'pcm_s16le', out], check=True)


if __name__ == '__main__':
    cmd = sys.argv[1]
    if cmd == 'analyse':
        print(json.dumps(run(sys.argv[2], float(sys.argv[3]) if len(sys.argv) > 3 else None)))
    elif cmd == 'excerpt':
        excerpt(sys.argv[2], float(sys.argv[3]), sys.argv[4], float(sys.argv[5]) if len(sys.argv) > 5 else 20.0)
