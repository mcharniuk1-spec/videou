#!/usr/bin/env python3
"""Compare current portrait framing with the locked release on identical frames."""
import hashlib
import json
from pathlib import Path
import subprocess

from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parent
PRIOR = ROOT.parent / 'romero-two-saves-exterior'
OLD = PRIOR / 'export/103-romero-two-saves-exterior.mp4'
NEW = ROOT / 'export/103-romero-two-saves-portrait.mp4'
old = json.loads((PRIOR / '103-edl.json').read_text())
new = json.loads((ROOT / '103-edl.json').read_text())

def check_audio(path):
    return subprocess.check_output(['ffmpeg','-hide_banner','-v','error','-i',str(path),'-map','0:a:0',
                                    '-c','copy','-f','hash','-hash','SHA256','-']).decode().strip()

def hash_file(path):
    with path.open('rb') as handle:
        return hashlib.file_digest(handle,'sha256').hexdigest()

def main():
    assert all(old[k] == new[k] for k in ('fps','frames','cover','generated'))
    baseline = old['cuts']
    candidate = new['cuts']
    pairs = list(zip(baseline, candidate, strict=True))
    assert all(all(a[k] == b[k] for k in ('first','end','camera','source_in','source_out')) for a,b in pairs)
    unchanged = [(OLD.with_suffix('.srt'), NEW.with_suffix('.srt'))]
    for key in ('export/poster-1080x1920.jpg','export/poster-2160x3840.jpg','story.json','metadata.txt',
                '103-voice.wav','103-music-and-foley.wav','media/FYjsbwey3f4.mp4'):
        unchanged.append((PRIOR/key,ROOT/key))
    assert all(hash_file(a)==hash_file(b) for a,b in unchanged)
    digest = check_audio(OLD)
    assert digest == check_audio(NEW)
    bigger = [(a,b) for a,b in pairs if b['area'][3] > a['area'][3]]
    assert len(bigger) >= 20
    assert {a['first'] for a,b in pairs if b['area'][3] < a['area'][3]} == {681}
    assert all(a['area'] == b['area'] and not b['crop'] for a,b in pairs if a['first'] in {12,573})
    for item in candidate:
        x,y,w,h = item['area']
        assert 0 <= x < x+w <= 1080 and 0 <= y < y+h <= 1920
        if item['crop']:
            left,top,right,bottom = item['crop']
            assert abs((bottom-top)*w/(right-left) - h) <= 1
    frames = old['frames']-old['cover'][0][1]
    def share(shots):
        return sum((s['end']-s['first'])*s['area'][3] for s in shots)/(1920*frames)
    report = dict(unchanged_source_windows=len(pairs),larger_native_windows=len(bigger),
                  larger_native_frames=sum(b['end']-b['first'] for _,b in bigger),
                  previous_mean_sharp_native_percent=round(100*share(baseline),4),
                  candidate_mean_sharp_native_percent=round(100*share(candidate),4),
                  same_audio_packets=digest,unchanged_inputs=len(unchanged), prior_master_sha256=hash_file(OLD),
                  candidate_master_sha256=hash_file(NEW))
    assert share(candidate) >= share(baseline) + .13
    (ROOT/'qa/framing-ab.json').write_text(json.dumps(report,indent=2)+'\n')
    width,height=180,320
    # Cover, wide street, quiet pub and four increasingly energetic close pictures.
    picks=(9,24,75,155,280,427,556,712)
    expr='+'.join(f'eq(n,{i})' for i in picks)
    positions=[]
    for path in (OLD,NEW):
        data=subprocess.check_output(['ffmpeg','-hide_banner','-v','error','-i',str(path),'-vf',
                                      f"select='{expr}',scale={width}:{height}",'-fps_mode','passthrough',
                                      '-pix_fmt','rgb24','-an','-f','rawvideo','-'])
        assert len(data)==len(picks)*width*height*3
        step=width*height*3
        positions.append(tuple(Image.frombytes('RGB',(width,height),data[i:i+step]) for i in range(0,len(data),step)))
    for chunk in range(2):
        sheet=Image.new('RGB',(width*4,height*2+64),(14,17,26))
        label=ImageDraw.Draw(sheet)
        for variant in range(2):
            for i,frame in enumerate(picks[chunk*4:chunk*4+4]):
                x,y=i*width,variant*(height+32)
                label.text((x+5,y+7),f'{"Prior" if variant==0 else "Portrait"} · {frame/24:.2f} s',fill='white')
                sheet.paste(positions[variant][chunk*4+i],(x,y+27))
        sheet.save(ROOT/'qa'/f'framing-ab-{chunk+1}.jpg',quality=93)
    print(json.dumps(report,indent=2))

if __name__ == '__main__':
    main()
