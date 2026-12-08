#!/usr/bin/env python3
"""Ducking keyframes for Palmier set_keyframes(property="volumeDb") on the MUSIC clip.
Input : speech spans in timeline seconds (merge word timings; gaps < gap_min are treated as speech).
Output: rows [[clip_frame, dB, "smooth"], ...] (clip-relative frames; music clip must start at timeline frame 0, else subtract start).
usage : duck_keyframes.py <voice.json> [--voice-offset 0.0] [--fps 30] [--speech -10] [--gap -4] [--gap-min 0.5] [--ramp 0.2] [--total-frames N]
voice.json = voice13/voice12 format: {"words":[[["Bet",0.0,0.1],...] per segment], "durs":[seg seconds]}; segments are concatenated
with --seg-gap seconds of silence (default 0.0) in between; or pass {"spans":[[t0,t1],...]} directly.
"""
import sys, json
def spans_from_voice(d, seg_gap=0.0, offset=0.0):
    if "spans" in d: return [(a+offset,b+offset) for a,b in d["spans"]]
    out=[]; t0=offset
    for seg,dur in zip(d["words"],d["durs"]):
        for w,a,b in seg: out.append((t0+a,t0+b))
        t0+=dur+seg_gap
    return out
def merge(spans,gap_min):
    spans=sorted(spans); m=[list(spans[0])]
    for a,b in spans[1:]:
        if a-m[-1][1] < gap_min: m[-1][1]=max(m[-1][1],b)
        else: m.append([a,b])
    return m
def keyframes(spans,fps=30,speech_db=-10,gap_db=-4,ramp=0.2,total_frames=None):
    rows=[]; r=max(1,round(ramp*fps))
    first=round(spans[0][0]*fps)
    rows.append([0,speech_db if first<=r else gap_db])
    for i,(a,b) in enumerate(spans):
        fa,fb=round(a*fps),round(b*fps)
        if fa>r: rows+= [[fa-r,gap_db],[fa,speech_db]]          # duck down just before speech starts (ramp r frames)
        else: rows.append([fa,speech_db])
        nxt=spans[i+1][0]*fps if i+1<len(spans) else None
        if nxt is not None: rows+= [[fb,speech_db],[fb+r,gap_db]]   # come back up after speech ends
        elif total_frames and total_frames-fb>r: rows+= [[fb,speech_db],[fb+r,gap_db]]
    if total_frames: rows.append([total_frames-1,rows[-1][1]])
    out=[]; 
    for f,db in rows:                       # strictly increasing frames, last duplicate wins
        if out and f<=out[-1][0]: out[-1]=[out[-1][0],db]; continue
        out.append([f,db])
    return [[f,db,"smooth"] for f,db in out]
if __name__=="__main__":
    a=sys.argv; g=lambda k,d: type(d)(a[a.index(k)+1]) if k in a else d
    d=json.load(open(a[1])); sp=merge(spans_from_voice(d,g("--seg-gap",0.0),g("--voice-offset",0.0)),g("--gap-min",0.5))
    k=keyframes(sp,g("--fps",30),g("--speech",-10.0),g("--gap",-4.0),g("--ramp",0.2),g("--total-frames",0) or None)
    print(json.dumps(k))
