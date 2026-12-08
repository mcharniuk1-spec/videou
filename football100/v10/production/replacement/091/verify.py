"""Validate the episode package and active pixels from every archived motion frame."""
from hashlib import sha1,sha256
import json,re,struct,subprocess
from pathlib import Path
from PIL import Image,ImageDraw

ROOT=Path(__file__).resolve().parent
PROJECT=ROOT.parents[2]
MASTER=ROOT/'091-neymar-editorial-proof.mp4'

def read(name):
    return json.loads((ROOT/name).read_text())

def millis(text):
    h,m,s,ms=map(int,re.split('[:,]',text))
    return (h*3600+m*60+s)*1000+ms

def frames(start, source, last, count, box):
    px,py,w,h=box
    filt=f'[0:v]fps=24,scale={w}:{h},format=yuv420p[s];[1:v]crop={w}:{h}:{px}:{py}:exact=1,format=yuv420p[d];[s][d]ssim'
    x=subprocess.run(['ffmpeg','-hide_banner','-ss',str(start),'-i',str(source),
        '-ss',str(last),'-i',str(MASTER),'-filter_complex',filt,'-frames:v',str(count),
        '-an','-f','null','-'],capture_output=True,check=True,text=True)
    return float(re.findall(r'All:([.0-9]+)',x.stderr)[-1])

def verify():
    e=read('091-edl.json')
    q=read('qa/ffprobe.json')
    recipe=read('picture-recipe.json')
    commons={}
    for record in ('commons','final-photo'):
        for page in read(f'qa/{record}.json')['query']['pages'].values():
            if 'imageinfo' in page:
                commons[page['title']]=page['imageinfo'][0]
    for name,key in (
        ('free-kick.ogv','File:Neymar takes a free kick - BRA v. RSA, Rio 2016.ogv'),
        ('anthem.ogv','File:Fans chant the National Anthem BRA v RSA - Rio 2016.ogv'),
        ('lineup.jpg','File:Players sing national anthem BRA-RSA Rio 2016.jpg'),
        ('neymar.jpg','File:Neymar Olympics August 2016.jpg'),
        ('khune-2010.jpg','File:GK Khune.jpg'),
        ('gabriel.jpg','File:Gabriel Jesus 2016.jpg'),
        ('gold.jpg','File:Brasil conquista primeiro ouro olímpico nos penaltis 1039275-20082016- mg 4739.jpg'),
    ):
        assert sha1((ROOT/'media'/name).read_bytes()).hexdigest()==commons[key]['sha1'], name
    duplicates=read('qa/dupcheck.json')
    assert all(not data.get('candidates') for data in duplicates.values() if isinstance(data,dict))
    assert duplicates['queue']['checked']==104 and duplicates['queue']['this_replacement_slot']==1
    assert duplicates['legacy_scripts']['checked']==100
    v,a=q['streams'];duration=float(q['format']['duration'])
    assert (v['codec_name'],v['width'],v['height'],v['r_frame_rate'],v['pix_fmt'])==('h264',1080,1920,'24/1','yuv420p')
    assert (a['codec_name'],a['sample_rate'],a['channels'])==('aac','44100',2)
    assert 45<=duration<=58 and abs(float(v['duration'])-float(a['duration']))<.03
    assert e['total_frames']==int(v['nb_frames'])
    rows=e['shots']
    assert len(rows)==17 and rows[0]['first']==0 and rows[-1]['end']==e['total_frames']
    assert all(l['end']==r['first'] for l,r in zip(rows,rows[1:]))
    assert all(0<r['end']-r['first']<=84 for r in rows)
    kind_counts={}
    pictures={}
    comparison=[]
    for shot in rows:
        kind=shot['source_type']; count=shot['end']-shot['first']
        kind_counts[kind]=kind_counts.get(kind,0)+count
        if kind=='real_motion':
            cfg=recipe['sources'][shot['clip']]
            assert shot['licence']==cfg['licence']=='https://creativecommons.org/licenses/by-sa/4.0/'
            assert shot['source_box']==cfg['box'] and shot['source_file']==cfg['file']
            source=ROOT/cfg['file']
            ssim=frames(shot['source_in'],source,shot['first']/24,count,cfg['box'])
            assert ssim>.94,(shot,ssim)
            comparison.append(dict(clip=shot['clip'],source_in=shot['source_in'],
                                   source_out=shot['source_out'],frames=count,ssim=ssim))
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
    assert set(pictures)=={'save','sendingoff','woodwork'}
    assert len(comparison)==7 and kind_counts['real_motion']==452
    for clip in recipe['sources']:
        windows=sorted((r for r in comparison if r['clip']==clip),key=lambda x:x['source_in'])
        assert all(first['source_out']<=second['source_in'] for first,second in zip(windows,windows[1:]))
    assert sum(pictures.values())/e['total_frames']<.30
    srt=(ROOT/'091.srt').read_text().rstrip().split('\n\n')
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
    assert title.upper()==title and title.startswith('NEYMAR') and len(title)<=70
    assert len(m.split('\nTAGS\n')[1].splitlines()[0].split(','))==12
    assert '#Shorts #Neymar' in m and 'https://aboutfootball.uk' in m
    assert 'CC BY-SA 4.0' in m and 'Any adapted footage' in m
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
    stats={'duration_s':duration,'frames':e['total_frames'],'cuts':len(rows),'frame_counts':kind_counts,
           'art_frames':pictures,'motion_windows':comparison,'captions':len(srt),'all_caps_words':len(tokens),
           'exact_match_motion_s':round(kind_counts['real_motion']/24,6),
           'real_picture_share':round(100*((kind_counts['real_motion']+kind_counts['real_photo'])/e['total_frames']),2),
           'master_sha256':sha256(MASTER.read_bytes()).hexdigest(),
           'release':'editorial_venue_rights_unverified'}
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
