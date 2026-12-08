#!/usr/bin/env python3
"""Check preserved delivery parts and compare visual source coverage after the shirt edit."""
import hashlib
import json
from pathlib import Path
import runpy
import subprocess as sp

from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parent
PARENT = ROOT.parent / 'ronaldo-2009'
MASTER = ROOT / 'export/133-ronaldo-number-nine-clean.mp4'
OLD = PARENT / 'export/133-ronaldo-number-nine.mp4'
COVER = ROOT / 'export/poster-1080x1920.jpg'


def digest(path):
    with path.open('rb') as f:
        return hashlib.file_digest(f, 'sha256').hexdigest()


def stream_audio(path):
    return sp.check_output(['ffmpeg','-hide_banner','-v','error','-i',str(path),'-map','0:a:0',
                            '-c','copy','-f','hash','-hash','SHA256','-']).decode().strip()


def contiguous(numbers):
    ranges = []
    for value in numbers:
        if ranges and ranges[-1][1] == value:
            ranges[-1][1] += 1
        else:
            ranges.append([value,value+1])
    return ranges


def sampled_picture(edl):
    picks = sorted({*[n for s in edl['shots'][1:] for n in range(s['first'],s['end'],4)],
                    *[s['end']-1 for s in edl['shots'][1:]]})
    width,height=324,182
    rgb = sp.check_output(['ffmpeg','-hide_banner','-v','error','-i',str(MASTER),'-vf',
                           f"format=rgb24,crop=1080:608:0:615,scale={width}:{height}",
                           '-fps_mode','passthrough','-pix_fmt','rgb24','-an','-f','rawvideo','-'])
    size=width*height*3
    assert len(rgb)==edl['frames']*size
    for k in range(0,len(picks),30):
        part=picks[k:k+30]
        sheet=Image.new('RGB',(width*5,((len(part)+4)//5)*(height+22)),(13,15,19))
        draw=ImageDraw.Draw(sheet)
        for i,n in enumerate(part):
            x,y=i%5*width,i//5*(height+22)
            offset=n*size
            sheet.paste(Image.frombytes('RGB',(width,height),rgb[offset:offset+size]),(x,y))
            draw.text((x+5,y+height+3),f'{n} / {n/24:.2f} s',fill='white')
        sheet.save(ROOT/'qa'/f'clean-review-{k//30+1}.jpg',quality=93)
    return len(picks)


def main():
    edl=json.loads((ROOT/'133-edl.json').read_text())
    prior=json.loads((PARENT/'133-edl.json').read_text())
    assert edl['fps']==prior['fps']==24 and edl['frames']==prior['frames']==495
    assert edl['caption_pulses']==prior['caption_pulses'] and edl['generated_overlay']==prior['generated_overlay']
    photo=edl['documentary_photo_overlay']
    assert (photo['first'],photo['end'])==(320,365) and photo['asset']=='raul-patrickpedia-2019.jpg'
    assert digest(ROOT/'export/133.srt')==digest(PARENT/'export/133.srt')
    a=stream_audio(MASTER)
    assert a==stream_audio(OLD)
    assert digest(OLD)=='ec292a74536f4da2f58adf36d0703288d639e9e251edc330d937a597660b3f40'
    assert digest(ROOT/'media/real-madrid-farewell-source.mp4')==digest(PARENT/'media/real-madrid-farewell-source.mp4')
    slowed = next(s for s in edl['shots'] if s['playback_speed']<1)
    f=slowed['first']; g=slowed['end']; count=g-f
    chunk=320*180
    take=sp.check_output(['ffmpeg','-hide_banner','-v','error','-ss',str(slowed['source_in']),'-i',str(ROOT/'media'/slowed['camera']),
          '-vf',f"setpts=(PTS-STARTPTS)/{slowed['playback_speed']},fps=24,scale=320:180,format=gray",'-an',
          '-frames:v',str(count),'-f','rawvideo','-'])
    assert len(take)==count*chunk
    original=[take[i:i+chunk] for i in range(0,len(take),chunk)]
    repeated={f+i for i,(before,after) in enumerate(zip(original,original[1:]),1) if before==after}
    art_range=[edl['generated_overlay']['first'],edl['generated_overlay']['end']]
    plain = [n for n in range(10,edl['frames']) if n not in repeated and not art_range[0]<=n<art_range[1]]
    checker=runpy.run_path(str(ROOT.parents[1]/'check_motion_coverage.py'))['inspect']
    report=checker(MASTER,contiguous(plain),[art_range])
    qa=dict(audio_packet_hash=a,repeated_slow_frames=sorted(repeated),sampled_native_picture_frames=sampled_picture(edl),**report)
    (ROOT/'export/motion-coverage.json').write_text(json.dumps(report,indent=2)+'\n')
    (ROOT/'qa/clean-verification.json').write_text(json.dumps(qa,indent=2)+'\n')
    print(json.dumps(qa,indent=2))

if __name__=='__main__':
    main()
