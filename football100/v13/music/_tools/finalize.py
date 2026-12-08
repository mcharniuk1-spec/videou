#!/usr/bin/env python3
import sys, json, shutil, os
sys.path.insert(0, os.path.dirname(__file__))
import analyse
DL='<TMP>'
OUT='<VIDEO_OPS>/research/football100/v13/music'
sel=json.load(open(os.path.join(os.path.dirname(__file__),'selection.json')))
res=[]
for e in sel:
    src=e['src'].replace('$DL',DL)
    dst=f"{OUT}/{e['slug']}.mp3"
    shutil.copyfile(src,dst)
    a=analyse.analyse(dst, e.get('bpm_hint'))
    e=dict(e); e['analysis']=a; res.append(e)
    print(e['slug'], a['bpm'], a['first_beat_s'], a['onset_grid_hit_beat'], a['onset_grid_hit_8th'], a['onset_grid_hit_halftime'], a['lufs_i'], flush=True)
json.dump(res,open(OUT+'/_tools/analysis_raw.json','w'),indent=1)
