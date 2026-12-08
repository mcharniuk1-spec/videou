#!/usr/bin/env python3
"""Cut / fade / peak-normalise the chosen Mixkit SFX previews into v13/music/sfx/*.wav and write sfx.json."""
import numpy as np, subprocess, json, os, sys
SR=44100
RAW=sys.argv[1]; OUT=sys.argv[2]
os.makedirs(OUT,exist_ok=True)
def load(p):
    o=subprocess.run(['ffmpeg','-v','error','-i',p,'-f','f32le','-ar',str(SR),'-ac','2','-'],capture_output=True).stdout
    return np.frombuffer(o,dtype=np.float32).reshape(-1,2).copy()
def fade(x,fin,fout):
    n=len(x)
    if fin>0:
        k=int(fin*SR); k=min(k,n); x[:k]*= (np.sin(np.linspace(0,np.pi/2,k))**2)[:,None]
    if fout>0:
        k=int(fout*SR); k=min(k,n); x[n-k:]*= (np.cos(np.linspace(0,np.pi/2,k))**2)[:,None]
    return x
def write(name,x,peak_db):
    pk=np.abs(x).max()
    x=x*(10**(peak_db/20)/pk)
    mono=np.abs(x[:,0]-x[:,1]).max()<0.01
    raw=OUT+'/_tmp.f32'
    data=(x[:,:1] if mono else x).astype('<f4')
    data.tofile(raw)
    subprocess.run(['ffmpeg','-y','-v','error','-f','f32le','-ar',str(SR),'-ac','1' if mono else '2','-i',raw,'-c:a','pcm_s16le',f'{OUT}/{name}.wav'],check=True)
    os.remove(raw)
    m=x.mean(1)
    rms=20*np.log10(np.sqrt((m**2).mean())+1e-12)
    # active-RMS: only samples within 20 dB of peak envelope (more meaningful for short hits)
    env=np.abs(m); act=m[env>env.max()*0.1]
    arms=20*np.log10(np.sqrt((act**2).mean())+1e-12)
    return dict(file=f'sfx/{name}.wav',duration_s=round(len(x)/SR,3),channels=1 if mono else 2,sample_rate=SR,
                peak_dbfs=round(float(20*np.log10(np.abs(x).max())),1),rms_dbfs=round(float(rms),1),active_rms_dbfs=round(float(arms),1))
# name: (mixkit id, title, start, end, fade_in, fade_out, peak_db, use note)
spec=[
 ('ball-strike-thud',2108,'Soccer ball quick kick',0.08,0.85,0.003,0.18,-3,'Low thump + short broadband slap; place the onset (0.06 s into file) on the strike frame.'),
 ('crowd-roar-swell',3022,'Stadium joy shouting crowd',0.0,3.4,0.15,0.9,-6,'Natural 3 s rise of a stadium crowd; start ~0.4 s before the goal/celebration cut.'),
 ('stadium-whoosh',1489,'Air woosh',0.20,1.75,0.02,0.35,-3,'Low air swoosh, peak ~0.5 s into file; peak lands on the cut.'),
 ('bass-hit-deep',2299,'Short bass hit',0.04,1.10,0.002,0.30,-3,'Sub-bass thump (centroid ~40 Hz) for title/odds reveals. Sound-design sample, not a field recording.'),
 ('camera-shutter',1430,'Camera shutter hard click',0.07,0.62,0.002,0.08,-3,'Mechanical SLR-style double click for photo/stat-card reveals.'),
 ('card-ding',2864,'Doorbell tone',0.36,1.90,0.004,0.55,-4,'Single soft bell tone (second note of the doorbell, ~1.3 kHz) for card/lower-third appear.'),
 ('whistle-short',614,'Police whistle',0.05,1.10,0.004,0.20,-3,'Referee-style pea whistle, tone 0.1-0.85 s.'),
 ('heartbeat-single',490,'Human single heart beat',0.0,1.10,0.002,0.25,-3,'Double thump heartbeat, sub-bass; tension beat before a reveal.'),
 ('crowd-chant-bed',438,'Crowd chanting at stadium',0.0,8.0,0.6,0.8,-8,'Stadium chant ambience bed; use very low under voice, <=1 per video.'),
 ('impact-cinematic',2902,'Movie impact intro presentation',0.10,4.2,0.003,1.2,-3,'Big trailer-style impact with tail; use only for the opening hook hit.'),
]
meta=[]
for name,mid,title,a,b,fi,fo,pk,note in spec:
    x=load(f'{RAW}/s{mid}.wav'); x=x[int(a*SR):int(b*SR)]
    x=fade(x,fi,fo); d=write(name,x,pk)
    d.update(slug=name,mixkit_id=mid,title=title,source_cut_s=[a,b],fade_in_s=fi,fade_out_s=fo,normalised_peak_dbfs=pk,note=note)
    meta.append(d)
json.dump(meta,open(OUT+'/sfx_levels.json','w'),indent=1)
for d in meta: print(d['slug'],d['duration_s'],d['channels'],d['peak_dbfs'],d['rms_dbfs'],d['active_rms_dbfs'])
