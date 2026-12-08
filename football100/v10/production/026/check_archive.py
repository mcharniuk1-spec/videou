"""Measure the active picture preservation in the released review candidate."""

import json
from pathlib import Path
import re
import subprocess

HERE=Path(__file__).resolve().parent
PROJECT=HERE.parents[2]
MASTER=HERE/'026-match-edit.mp4'
CLIP=PROJECT/'footage/026/c0.mp4'
FOOTPRINT='crop=1080:762:0:560,format=yuv420p'

def inspect():
    shots=json.loads((HERE/'026-edl.json').read_text())['shots']
    rows=[]
    for shot in [row for row in shots if row['source_type']=='local_match_excerpt']:
        sec=shot['first']/24
        frames=shot['end']-shot['first']
        filters=f'[0:v]fps=24,{FOOTPRINT}[s];[1:v]{FOOTPRINT}[r];[s][r]ssim'
        rendered=subprocess.run(
            ['ffmpeg','-hide_banner','-ss',str(shot['time_in']),'-i',str(CLIP),'-ss',str(sec),
             '-i',str(MASTER),'-filter_complex',filters,'-frames:v',str(frames),
             '-an','-f','null','-'],capture_output=True,check=True,text=True)
        s=float(re.findall(r'All:([.0-9]+)',rendered.stderr)[-1])
        assert s > .975, (shot,s)
        rows.append({'source_range':[shot['time_in'],shot['time_out']],
                     'master_start_s':round(sec,6),'frames':frames,'active_picture_ssim':s})
    print(json.dumps(rows,indent=2))
    (HERE/'qa/active-picture-comparison.json').write_text(json.dumps(rows,indent=2)+'\n')

if __name__=='__main__':
    inspect()
