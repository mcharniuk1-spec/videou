#!/usr/bin/env python3
"""Regular beat grid for a music file (numpy/scipy only, system python3).
Palmier's detect_beats returns irregular onset-ish candidates (intervals 0.08-0.44 s on 126.mp3), so for beat-snapped
cuts build a regular grid with this and snap story cut times to it.
usage: beat_grid.py <audio> [--max 60] [--out grid.json]   -> prints bpm, first beat, and writes JSON
       from beat_grid import grid, snap_frame
"""
import sys, json, subprocess, numpy as np
from scipy.signal import find_peaks
SR=22050; HOP=256
def _onsets(path, dur):
    raw=subprocess.run(["ffmpeg","-v","error","-i",path,"-t",str(dur),"-ac","1","-ar",str(SR),"-f","f32le","-"],capture_output=True).stdout
    x=np.frombuffer(raw,dtype=np.float32); n=(len(x)-1024)//HOP; w=np.hanning(1024)
    S=np.abs(np.array([np.fft.rfft(x[i*HOP:i*HOP+1024]*w) for i in range(n)]))
    flux=np.maximum(0,np.diff(np.log1p(S[:,:60]*10),axis=0)).sum(1)   # low-band flux (kick/bass)
    return flux, np.arange(len(flux))*HOP/SR
def grid(path, dur=60):
    flux,t=_onsets(path,dur); f=flux-flux.mean(); ac=np.correlate(f,f,"full")[len(f)-1:]
    lags=np.arange(len(ac))*HOP/SR; m=(lags>0.33)&(lags<0.75)
    # refine period with parabolic interpolation around the best lag
    i=np.where(m)[0][np.argmax(ac[m])]; p=lags[i]
    if 0<i<len(ac)-1:
        a,b,c=ac[i-1],ac[i],ac[i+1]; d=(a-c)/(2*(a-2*b+c)+1e-9); p=(i+d)*HOP/SR
    # phase: choose offset maximising summed flux at grid points
    best=None
    for ph in np.arange(0,p,0.005):
        pts=np.arange(ph,t[-1],p); idx=np.clip((pts*SR/HOP).astype(int),0,len(flux)-1)
        sc=flux[idx].sum()
        if best is None or sc>best[0]: best=(sc,ph)
    ph=best[1]; beats=np.arange(ph,t[-1],p)
    return {"bpm":round(60/p,2),"period":round(float(p),4),"first_beat":round(float(ph),3),"beats":[round(float(b),3) for b in beats]}
def snap_frame(t_sec, g, fps=30, every=1, music_offset=0.0):
    """nearest grid beat (every=1 beats, 4 bars of 4 -> every=4 downbeat-ish) -> timeline frame. music_offset = timeline sec where music source t=0 sits"""
    b=np.array(g["beats"])[::every]+music_offset
    return int(round(float(b[np.argmin(np.abs(b-t_sec))])*fps))
if __name__=="__main__":
    a=sys.argv[1]; mx=float(sys.argv[sys.argv.index("--max")+1]) if "--max" in sys.argv else 60
    g=grid(a,mx); print(g["bpm"],"BPM period",g["period"],"first beat",g["first_beat"],"n",len(g["beats"]))
    if "--out" in sys.argv: json.dump(g,open(sys.argv[sys.argv.index("--out")+1],"w"))
