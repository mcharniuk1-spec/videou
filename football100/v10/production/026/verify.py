"""Verify caption coverage, codecs, archive window boundaries and the illustrated frames."""

from hashlib import sha256
import json
from pathlib import Path
import re

from PIL import Image,ImageDraw

ROOT=Path(__file__).resolve().parent

def load(relative):
    return json.loads((ROOT/relative).read_text())

def millis(text):
    h,m,s,ms=map(int,re.split('[:,]',text))
    return (h*3600+m*60+s)*1000+ms

def verify():
    e=load('026-edl.json')
    probe=load('qa/ffprobe.json')
    v,a=probe['streams']
    duration=float(probe['format']['duration'])
    assert (v['codec_name'],v['width'],v['height'],v['r_frame_rate'],v['pix_fmt'])==('h264',1080,1920,'24/1','yuv420p')
    assert (a['codec_name'],a['sample_rate'],a['channels'])==('aac','44100',2)
    assert 45<=duration<=58 and abs(float(v['duration'])-float(a['duration']))<.03
    assert e['total_frames']==int(v['nb_frames'])
    rows=e['shots']
    assert len(rows)==19 and rows[0]['first']==0 and rows[-1]['end']==e['total_frames']
    assert all(l['end']==r['first'] for l,r in zip(rows,rows[1:]))
    assert all(0<r['end']-r['first']<=84 for r in rows)
    owned_media={}
    illustrations={}
    windows=[]
    for shot in rows:
        kind=shot['source_type']
        owned_media[kind]=owned_media.get(kind,0)+shot['end']-shot['first']
        if kind=='local_match_excerpt':
            windows.append((shot['time_in'],shot['time_out']))
            assert shot['source']=='footage/026/c0.mp4'
            assert 0<=shot['time_in']<shot['time_out']<=14
        if kind!='ai_illustration':
            continue
        name=shot['visual']
        count=shot['end']-shot['first']
        paths=sorted((ROOT/'frames'/name).glob('*.png'))
        assert [p.name for p in paths]==[f'{i:04d}.png' for i in range(count)]
        for p in paths:
            with Image.open(p) as im:
                im.load()
                assert im.size==(1080,1920)
        assert len({sha256(p.read_bytes()).digest() for p in paths})==count
        illustrations[name]=count
    ordered=sorted(windows)
    assert len(windows)==4 and all(l[1]<=r[0] for l,r in zip(ordered,ordered[1:]))
    assert set(illustrations)=={'aim','flight','red'}
    assert sum(illustrations.values()) / e['total_frames'] < .30
    assert owned_media['local_match_excerpt']==238
    previous=0
    tokens=[]
    srt=(ROOT/'026.srt').read_text().rstrip().split('\n\n')
    for num,block in enumerate(srt,1):
        index,ts,phrase=block.splitlines()
        start,end=[millis(it) for it in ts.split(' --> ')]
        assert previous<=start<end<=duration*1000, (index,previous,start,end)
        assert index==str(num) and phrase==phrase.upper() and len(phrase.split())<=4
        previous=end
        tokens.extend(phrase.split())
    expected=' '.join(beat['narration'] for beat in load('render-plan.json')['beats']).upper().split()
    assert tokens==expected
    for name,size in [('poster.png',(1080,1920)),('poster-4k.jpg',(2160,3840))]:
        with Image.open(ROOT/name) as im:
            im.load()
            assert im.size==size
        assert (ROOT/name).stat().st_size<50_000_000
    metadata=(ROOT/'metadata.txt').read_text()
    title=metadata.splitlines()[1]
    assert title.upper()==title and len(title)<=70 and title.startswith('RONALDINHO')
    assert len(metadata.split('\nTAGS\n')[1].splitlines()[0].split(','))==12
    assert 'https://aboutfootball.uk' in metadata and '#Shorts #Ronaldinho #WorldCup #Brazil #England' in metadata
    data={
        'duration_s':duration,'total_frames':e['total_frames'],'cuts':len(rows),
        'frame_counts':owned_media,'illustrations':illustrations,
        'exact_match_motion_s':round(owned_media['local_match_excerpt']/e['fps'],6),
        'documentary_picture_share':round(100*(1-sum(illustrations.values())/e['total_frames']),2),
        'caption_cues':len(srt),'caption_words':len(tokens),
        'title_length':len(title),
        'master_sha256':sha256((ROOT/'026-match-edit.mp4').read_bytes()).hexdigest(),
    }
    out=json.dumps(data,indent=2)
    (ROOT/'qa/verification.json').write_text(out+'\n')
    print(out)
    thumbnails=sorted((ROOT/'qa').glob('[0-9][0-9][0-9][0-9]-*.jpg'))
    contact=Image.new('RGB',(960,4*299),'#12233b')
    d=ImageDraw.Draw(contact)
    assert len(thumbnails)==len(rows)
    for i,path in enumerate(thumbnails):
        x=i%6*160;y=i//6*299
        im=Image.open(path).resize((156,278),Image.Resampling.LANCZOS)
        contact.paste(im,(x,y))
        d.text((x+4,y+281),path.stem)
    contact.save(ROOT/'qa/final-contact.jpg',quality=93)

if __name__=='__main__':
    verify()
