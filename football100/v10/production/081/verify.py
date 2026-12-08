"""Validate the episode package and active pixels from every archived motion frame."""
from hashlib import sha1,sha256
import json,re,struct,subprocess
from pathlib import Path
from PIL import Image,ImageChops,ImageDraw,ImageStat

ROOT=Path(__file__).resolve().parent
PROJECT=ROOT.parents[2]
MASTER=ROOT/'081-golden-boy.mp4'

def read(name):
    return json.loads((ROOT/name).read_text())

def millis(text):
    h,m,s,ms=map(int,re.split('[:,]',text))
    return (h*3600+m*60+s)*1000+ms

def frames(start, source, last, count):
    filter_='[0:v]fps=24,scale=996:560,format=yuv420p[s];[1:v]crop=996:560:44:616:exact=1,format=yuv420p[d];[s][d]ssim'
    x=subprocess.run(['ffmpeg','-hide_banner','-ss',str(start),'-i',str(source),
        '-ss',str(last),'-i',str(MASTER),'-filter_complex',filter_,'-frames:v',str(count),
        '-an','-f','null','-'],capture_output=True,check=True,text=True)
    return float(re.findall(r'All:([.0-9]+)',x.stderr)[-1])

def opening_check():
    numbers=[*range(15),41,68,1108]
    selected='+'.join(f'eq(n,{i})' for i in numbers)
    def decode(path, filters):
        return subprocess.check_output(['ffmpeg','-v','error','-i',str(path),'-vf',filters,
            '-fps_mode','passthrough','-pix_fmt','rgb24','-f','rawvideo','-'])

    size=(270,480)
    step=size[0]*size[1]*3
    poster=Image.frombytes('RGB',size,decode(ROOT/'poster.png','scale=270:480'))
    raw=decode(MASTER,f"select='{selected}',scale=270:480")
    assert len(raw)==step*len(numbers)
    samples={n:Image.frombytes('RGB',size,raw[i*step:(i+1)*step]) for i,n in enumerate(numbers)}

    def error(left,right):
        return sum(ImageStat.Stat(ImageChops.difference(left,right)).mean)/3

    first=max(error(poster,samples[n]) for n in range(14))
    changed=error(poster,samples[14])
    portrait=(20,131,152,282)
    moving=error(samples[14].crop(portrait),samples[68].crop(portrait))
    region=(0,0,270,380)
    closed=error(poster.crop(region),samples[1108].crop(region))
    assert first<5 and changed>12 and moving>5 and closed<5,(first,changed,moving,closed)

    evidence=[8,14,41,68,1108]
    strip=Image.new('RGB',(size[0]*len(evidence),size[1]+24),'#091221')
    draw=ImageDraw.Draw(strip)
    for i,frame in enumerate(evidence):
        x=i*size[0]
        strip.paste(samples[frame],(x,24))
        draw.text((x+10,5),f'FRAME {frame}  /  {frame/24:.3f} S')
    strip.save(ROOT/'qa/opening-comparison.jpg',quality=92)
    return {'cover_frames':14,'photo_motion_frames':55,'first_ceremony_frame':69,
            'cover_max_rgb_difference':round(first,3),'portrait_rgb_difference':round(moving,3)}

def verify():
    e=read('081-edl.json')
    q=read('qa/ffprobe.json')
    recipe=read('picture-recipe.json')
    source=PROJECT/recipe['source']['file']
    assert sha256(source.read_bytes()).hexdigest()==recipe['source']['sha256']
    commons={}
    for record in ('commons', 'portraits'):
        for page in read(f'qa/{record}.json')['query']['pages'].values():
            if 'imageinfo' in page:
                commons[page['title']]=page['imageinfo'][0]
    for name,key in (
        ('cubarsi.jpg','File:Pau Cubarsi Argentina v Spain 19 July 2026-287 (face crop).jpg'),
        ('cubarsi-award.jpg','File:Pau Cubarsi Argentina v Spain 19 July 2026-287.jpg'),
        ('de-ligt.jpg','File:Deligt-juventus-2019 (cropped).jpg'),
        ('yamal.jpg','File:Lamine Yamal Argentina v Spain 19 July 2026-144.jpg'),
    ):
        assert sha1((ROOT/'media'/name).read_bytes()).hexdigest()==commons[key]['sha1'], name
    duplicates=read('qa/dupcheck.json')
    assert all(not duplicates[snapshot]['text_candidates'] for snapshot in ('studio_audit','public_snapshot'))
    assert duplicates['single_matching_event_key']
    v,a=q['streams'];duration=float(q['format']['duration'])
    assert (v['codec_name'],v['width'],v['height'],v['r_frame_rate'],v['pix_fmt'])==('h264',1080,1920,'24/1','yuv420p')
    assert (a['codec_name'],a['sample_rate'],a['channels'])==('aac','44100',2)
    assert 45<=duration<=58 and abs(float(v['duration'])-float(a['duration']))<.03
    assert e['total_frames']==int(v['nb_frames'])
    rows=e['shots']
    assert len(rows)==18 and rows[-1]['end']==e['total_frames']
    assert [(s['first'],s['end'],s['visual']) for s in rows[:3]]==[
        (0,14,'poster'),(14,69,'photo-intro'),(69,145,'motion')]
    assert (rows[-1]['first'],rows[-1]['visual'])==(1037,'cover')
    assert all(l['end']==r['first'] for l,r in zip(rows,rows[1:]))
    assert all(0<r['end']-r['first']<=84 for r in rows)
    kind_counts={}
    pictures={}
    comparison=[]
    for shot in rows:
        kind=shot['source_type']; count=shot['end']-shot['first']
        kind_counts[kind]=kind_counts.get(kind,0)+count
        if kind=='real_motion':
            assert shot['release']=='pd_usgov_confirmed'
            ssim=frames(shot['source_in'],source,shot['first']/24,count)
            # Compare a one-frame displaced control to catch a shifted cut.
            displaced=frames(shot['source_in']+.04,source,shot['first']/24,count)
            assert ssim>.94 and ssim-displaced>.04,(shot,ssim,displaced)
            comparison.append(dict(source_in=shot['source_in'],source_out=shot['source_out'],
                                   frames=count,ssim=ssim,displaced_ssim=displaced))
        if kind!='ai_illustration':
            continue
        label=shot['visual']
        paths=sorted((ROOT/'frames'/label).glob('*.png'))
        assert [p.name for p in paths]==[f'{i:04d}.png' for i in range(count)]
        for p in paths:
            with Image.open(p) as im:
                im.load()
                assert im.size==(1080,1920)
        assert len({sha256(p.read_bytes()).digest() for p in paths})==count
        pictures[label]=count
    assert set(pictures)=={'defending','ballotcount','defenders'}
    assert len(comparison)==6 and kind_counts['real_motion']==382
    legacy=json.loads((ROOT.parent/'167/167-edit-timeline.json').read_text())
    reference=[(r['source_in'],r['source_out']) for r in legacy['shots'] if 'source_in' in r]
    for shot in comparison:
        assert all(shot['source_out'] <= left or shot['source_in'] >= right for left,right in reference)
    own=[(s['source_in'],s['source_out']) for s in sorted(comparison,key=lambda x:x['source_in'])]
    assert all(a[1]<=b[0] for a,b in zip(own, own[1:]))

    assert sum(pictures.values())/e['total_frames']<.30
    srt=(ROOT/'081.srt').read_text().rstrip().split('\n\n')
    previous=0;tokens=[]
    for index,block in enumerate(srt,1):
        num,ts,phrase=block.splitlines()
        start,end=[millis(it) for it in ts.split(' --> ')]
        assert previous<=start<end<=duration*1000,(index,start,end)
        assert num==str(index) and phrase==phrase.upper() and len(phrase.split())<=4
        previous=end
        tokens.extend(phrase.split())
    expected=' '.join(beat['narration'] for beat in read('render-plan.json')['beats']).upper().split()
    assert tokens==expected
    for name,size in [('poster.png',(1080,1920)),('poster-4k.jpg',(2160,3840))]:
        with Image.open(ROOT/name) as im:
            im.load()
            assert im.size==size
        assert (ROOT/name).stat().st_size<50_000_000
    m=(ROOT/'metadata.txt').read_text()
    title=m.splitlines()[1]
    assert title.upper()==title and title.startswith('PAU CUBARSÍ') and len(title)<=70
    assert len(m.split('\nTAGS\n')[1].splitlines()[0].split(','))==12
    assert '#Shorts #PauCubarsi' in m and 'https://aboutfootball.uk' in m
    assert 'public domain' in m and '2026-287_(face_crop).jpg' in m
    pos=0; atoms={}
    with MASTER.open('rb') as f:
        while pos<MASTER.stat().st_size:
            f.seek(pos)
            length,name=struct.unpack('>I4s',f.read(8))
            atoms[name]=pos
            if length==1:
                length=struct.unpack('>Q',f.read(8))[0]
            if length==0:
                break
            pos+=length
    assert 0<atoms[b'moov']<atoms[b'mdat']
    stats={'unused_separate_from_167': True, 'duration_s':duration,'frames':e['total_frames'],'cuts':len(rows),'frame_counts':kind_counts,
           'art_frames':pictures,'motion_windows':comparison,'captions':len(srt),'all_caps_words':len(tokens),
           'relevant_july_motion_s':round(kind_counts['real_motion']/24,6),
           'real_picture_share':round(100*((kind_counts['real_motion']+kind_counts['real_photo'])/e['total_frames']),2),
           'opening':opening_check(),
           'master_sha256':sha256(MASTER.read_bytes()).hexdigest(),
           'release':'pd_usgov_confirmed'}
    payload=json.dumps(stats,indent=2)
    (ROOT/'qa/verification.json').write_text(payload+'\n')
    print(payload)
    paths=sorted((ROOT/'qa').glob('[0-9][0-9][0-9][0-9]-*.jpg'))
    assert len(paths)==len(rows)
    contact=Image.new('RGB',(960,4*299),'#12233b')
    d=ImageDraw.Draw(contact)
    for i,path in enumerate(paths):
        x=i%6*160;y=i//6*299
        im=Image.open(path).resize((156,278),Image.Resampling.LANCZOS)
        contact.paste(im,(x,y))
        d.text((x+4,y+281),path.stem)
    contact.save(ROOT/'qa/final-contact.jpg',quality=93)

if __name__=='__main__':
    verify()
