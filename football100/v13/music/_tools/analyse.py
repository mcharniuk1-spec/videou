#!/usr/bin/env python3
"""Audio analysis for v13 music/SFX: LUFS (ffmpeg ebur128), BPM (onset autocorrelation + comb refinement),
beat grid / downbeat guess, bar-aligned start-offset suggestions. Sound is NOT heard; numbers only."""
import sys, json, subprocess, re, numpy as np
from scipy import signal

SR = 22050
HOP = 256

def decode(path, sr=SR):
    p = subprocess.run(['ffmpeg','-v','error','-i',path,'-ac','1','-ar',str(sr),'-f','f32le','-'],capture_output=True)
    return np.frombuffer(p.stdout, dtype=np.float32)

def ebur128(path):
    p = subprocess.run(['ffmpeg','-hide_banner','-nostats','-i',path,'-af','ebur128=peak=true','-f','null','-'],capture_output=True,text=True)
    s = p.stderr
    blk = s[s.rfind('Summary:'):]
    g = lambda pat: (lambda m: float(m.group(1)) if m else None)(re.search(pat, blk))
    sv=[float(v) for v in re.findall(r'S:\s+(-?\d+\.\d)', s[:s.rfind('Summary:')]) if float(v)>-70]
    return dict(lufs_i=g(r'I:\s+(-?[\d.]+)\s+LUFS'), lra=g(r'LRA:\s+(-?[\d.]+)\s+LU'), true_peak_db=g(r'Peak:\s+(-?[\d.]+)\s+dBFS'),
                lufs_short_term_max=max(sv) if sv else None)

def onset_env(x, lo=None):
    f, t, S = signal.stft(x, SR, nperseg=1024, noverlap=1024-HOP, boundary=None)
    M = np.abs(S)
    if lo is not None:
        sel = (f>=lo[0])&(f<lo[1]); M = M[sel]
    L = np.log1p(30*M)
    d = np.maximum(0, np.diff(L,axis=1)).sum(0)
    d = np.concatenate([[0], d])
    d = d - signal.medfilt(d, 41) if len(d)>41 else d
    d = np.maximum(d,0)
    return d/(d.max()+1e-9), t

def tempo(env, fps):
    n = len(env); e = env - env.mean()
    ac = np.correlate(e, e, 'full')[n-1:]
    ac /= ac[0]+1e-9
    lags = np.arange(len(ac))
    bpms = 60*fps/np.maximum(lags,1)
    best=[]
    for i in range(int(60*fps/200), int(60*fps/55)):
        # log-gaussian prior around 105
        w = np.exp(-0.5*(np.log2(bpms[i]/105)/0.6)**2)
        best.append((ac[i]*w, bpms[i], ac[i]))
    best.sort(reverse=True)
    return best[:5]

def comb_score(env, fps, bpm, phase):
    period = fps*60/bpm
    idx = np.arange(phase, len(env)-1, period)
    ii = np.round(idx).astype(int); ii = ii[ii<len(env)]
    return env[ii].mean()

def refine(env, fps, bpm0):
    bestS=-1; best=None
    for bpm in np.arange(bpm0*0.97, bpm0*1.03, 0.05):
        period = fps*60/bpm
        for ph in np.arange(0, period, 0.5):
            s = comb_score(env, fps, bpm, ph)
            if s>bestS: bestS, best = s, (bpm, ph)
    return best[0], best[1]/fps, bestS

def analyse(path, bpm_hint=None):
    x = decode(path)
    dur = len(x)/SR
    fps = SR/HOP
    env, t = onset_env(x)
    envlo, _ = onset_env(x, (30,150))
    cands = tempo(env, fps)
    bpm0 = cands[0][1]
    if bpm_hint: bpm0 = bpm_hint
    bpm, first_beat, sc = refine(env, fps, bpm0)
    # resolve half/double: compare comb on 2x tempo
    alt = {}
    for mult in (0.5, 2.0):
        b = bpm*mult
        if 60<=b<=200:
            b2, fb2, s2 = refine(env, fps, b)
            alt[mult]=(b2,s2)
    beat = 60/bpm
    nb = int((dur-first_beat)/beat)
    beats = first_beat + beat*np.arange(nb)
    # downbeat: phase mod 4 with the highest low-freq onset strength
    bi = np.round(beats*fps).astype(int); bi=np.clip(bi,0,len(envlo)-1)
    strength = np.array([envlo[bi[k::4]].mean() for k in range(4)])
    # also include full band strength
    strength2 = np.array([env[bi[k::4]].mean() for k in range(4)])
    sc4 = strength/ (strength.sum()+1e-9) + strength2/(strength2.sum()+1e-9)
    k = int(np.argmax(sc4)); down_conf = float(sc4[k]/sc4.sum())
    first_down = first_beat + k*beat
    bar = 4*beat
    # per-bar RMS
    rms_hop = int(SR*0.05)
    frames = len(x)//rms_hop
    r = np.sqrt((x[:frames*rms_hop].reshape(frames, rms_hop)**2).mean(1))
    def rms_at(a,b):
        i0=int(a/0.05); i1=int(b/0.05); seg=r[i0:i1]
        return float(np.sqrt((seg**2).mean())) if len(seg) else 0.0
    bars = first_down + bar*np.arange(int((dur-first_down)/bar)-1)
    bars = bars[bars>=0]
    # spectral features
    f, tt, S = signal.stft(x, SR, nperseg=2048, boundary=None)
    P = (np.abs(S)**2).mean(1)
    low = P[(f>=30)&(f<120)].sum()/P.sum(); mid=P[(f>=120)&(f<2000)].sum()/P.sum(); hi=P[f>=2000].sum()/P.sum()
    cent = float((f*P).sum()/P.sum())
    # offsets
    w_ = int(SR); nwin_ = len(x)//w_
    wr_ = np.array([np.sqrt((x[i*w_:(i+1)*w_]**2).mean()) for i in range(nwin_)])
    ok_ = np.where(wr_ > wr_.max()*10**(-30/20))[0]
    usable_end = float(ok_[-1]+1) if len(ok_) else dur
    window = 16.0
    sug = []
    cand = [b for b in bars if b+window<=dur]
    def impact_ratio(b):
        return rms_at(b,b+4*bar)/(rms_at(max(0,b-2*bar),b)+1e-6) if b>=2*bar else 0
    # 1) drop / impact: bar-aligned downbeat where energy jumps the most
    ir = [(impact_ratio(b),b) for b in cand if b>=2*bar]
    if ir:
        r0,b0 = max(ir)
        if r0>1.25: sug.append(dict(offset_s=round(float(b0),2), kind='drop_impact', note='bar-aligned downbeat where loudness jumps (next 4 bars / previous 2 bars = %.2f)'%r0))
    # 2) loudest 16 s window; 3) second-loudest non-overlapping window
    sc16 = sorted(((rms_at(b,b+window),b) for b in cand), reverse=True)
    if sc16:
        sug.append(dict(offset_s=round(float(sc16[0][1]),2), kind='peak_energy', note='bar-aligned start of the loudest 16 s window'))
        for v,b in sc16[1:]:
            if all(abs(b-s_['offset_s'])>=24 for s_ in sug):
                sug.append(dict(offset_s=round(float(b),2), kind='second_peak', note='bar-aligned start of the next-loudest, non-overlapping 16 s window')); break
    # 4) track start
    sug.append(dict(offset_s=round(float(first_down),2), kind='track_intro', note='first downbeat guess (play from the start, intro build)'))
    for s_ in sug: s_['plays_cleanly_for_s']=round(max(0.0, min(usable_end,dur)-s_['offset_s']),1)
    # energy per 8 s for sparkline
    prof = [round(rms_at(a,min(a+8,dur)),4) for a in np.arange(0,dur,8)]
    # grid validation: share of strong onsets within +-35 ms of the beat grid / of the 8th-note grid
    pk,_ = signal.find_peaks(env, height=0.25, distance=int(0.08*fps))
    pt = pk/fps
    def hit(period, off=0.0):
        ph = ((pt-first_beat-off)/period + 0.5) % 1 - 0.5
        return float((np.abs(ph*period) < 0.035).mean()) if len(pt) else 0.0
    hit_beat = hit(beat); hit_8th = hit(beat/2); hit_half = max(hit(beat*2,0), hit(beat*2,beat)); hit_bar = max(hit(beat*4,k*beat) for k in range(4))
    half = len(env)//2
    s1 = comb_score(env[:half], fps, bpm, (first_beat*fps)%(fps*60/bpm))
    s2 = comb_score(env[half:], fps, bpm, ((first_beat*fps - half) % (fps*60/bpm)))
    # usable end = last 1 s window whose RMS is above peak-30 dB
    w = int(SR); nwin = len(x)//w
    wr = np.array([np.sqrt((x[i*w:(i+1)*w]**2).mean()) for i in range(nwin)])
    ok = np.where(wr > wr.max()*10**(-30/20))[0]
    usable_end = float(ok[-1]+1) if len(ok) else dur
    out = dict(usable_end_s=round(min(usable_end,dur),1), onset_grid_hit_beat=round(hit_beat,2), onset_grid_hit_8th=round(hit_8th,2), onset_grid_hit_halftime=round(hit_half,2), onset_grid_hit_bar=round(hit_bar,2),
               tempo_comb_first_half=round(float(s1),3), tempo_comb_second_half=round(float(s2),3), duration_s=round(dur,2), bpm=round(float(bpm),2), bpm_candidates=[round(float(c[1]),1) for c in cands[:3]],
               bpm_alt_scores={str(k):[round(v[0],1),round(float(v[1]),3)] for k,v in alt.items()}, comb_score=round(float(sc),3),
               first_beat_s=round(float(first_beat),3), first_downbeat_s=round(float(first_down),3), downbeat_confidence=round(down_conf,2),
               beat_period_s=round(float(beat),4), bar_s=round(float(bar),3),
               low_share=round(float(low),2), mid_share=round(float(mid),2), hi_share=round(float(hi),2), spectral_centroid_hz=round(cent),
               rms_profile_8s=prof, start_offsets=sug)
    out.update(ebur128(path))
    return out

if __name__=='__main__':
    for p in sys.argv[1:]:
        try:
            print(p, json.dumps(analyse(p)))
        except Exception as e:
            print(p, 'ERR', e)
