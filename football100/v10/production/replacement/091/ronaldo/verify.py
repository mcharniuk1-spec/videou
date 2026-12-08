"""Validate the episode package and active pixels from every archived motion frame."""
from hashlib import sha1,sha256
from array import array
import json,math,re,struct,subprocess
from pathlib import Path
from PIL import Image,ImageDraw

ROOT=Path(__file__).resolve().parent
PROJECT=ROOT.parents[2]
MASTER=ROOT/'091-ronaldo-belem.mp4'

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
    record=next(iter(read('qa/commons.json')['query']['pages'].values()))['imageinfo'][0]
    source=ROOT/recipe['sources']['lusa']['file']
    assert sha1(source.read_bytes()).hexdigest()==record['sha1']=='8a71c14b891729435b59aabb5754cea7b8192ad7'
    for name in ('ronaldo','cavaco','palace'):
        with Image.open(ROOT/f'media/{name}.jpg') as photo:
            photo.load()
            assert photo.size==(854,470)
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
    assert rows[0]['visual']=='poster' and rows[0]['end']==14
    assert rows[1]['source_type']=='real_motion' and rows[1]['first']==14
    assert rows[2]['first']==53
    assert rows[-1]['visual']=='cover' and rows[-1]['end']-rows[-1]['first']>=72
    kind_counts={}
    pictures={}
    comparison=[]
    for shot in rows:
        kind=shot['source_type']; count=shot['end']-shot['first']
        kind_counts[kind]=kind_counts.get(kind,0)+count
        if kind=='real_motion':
            cfg=recipe['sources'][shot['clip']]
            assert shot['licence']==cfg['licence']=='https://creativecommons.org/licenses/by/3.0/'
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
    assert set(pictures)=={'awards','winner','debt'}
    assert len(comparison)==11 and kind_counts['real_motion']==754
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
    assert title.upper()==title and title.startswith('RONALDO') and len(title)<=70
    assert len(m.split('\nTAGS\n')[1].splitlines()[0].split(','))==12
    assert '#Shorts #CristianoRonaldo' in m and 'https://aboutfootball.uk' in m
    assert 'CC BY 3.0' in m and 'original Portuguese quote' in m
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
    q=read('voice-beat-timing.json')['quote_window']
    clip=next(r for r in rows if 'ORIGINAL PORTUGUESE' in r.get('label',''))
    assert q['first']==clip['first'] and clip['source_in']==q['source_in'] and q['end']-q['first']==72
    def pcm(path,start):
        raw=subprocess.check_output(['ffmpeg','-v','error','-ss',str(start),'-i',str(path),'-t','2.65',
                                     '-vn','-ar','6000','-ac','1','-f','f32le','-'])
        val=array('f')
        val.frombytes(raw)
        return val
    original=pcm(source,q['source_in']+.15)
    dry=pcm(ROOT/'voice-dry.wav',q['first']/24+.15)
    encoded=pcm(MASTER,q['first']/24+.15)
    def score(a,b):
        aa=a[90:-90]
        scale=sum(x*x for x in aa)
        return max(sum(x*y for x,y in zip(aa,b[offset:offset+len(aa)]))/
                   math.sqrt(scale*sum(y*y for y in b[offset:offset+len(aa)]))
                   for offset in range(60,121))
    direct, corr = score(original,dry), score(original,encoded)
    assert direct > .98 and corr > .85,(direct,corr)
    unrelated=pcm(source,45)
    assert corr-score(unrelated,encoded) > .5
    stats={'archive_to_dry_audio_correlation':round(direct,5),'archive_to_encoded_audio_correlation':round(corr,5),'duration_s':duration,'frames':e['total_frames'],'cuts':len(rows),'frame_counts':kind_counts,
           'art_frames':pictures,'motion_windows':comparison,'captions':len(srt),'all_caps_words':len(tokens),
           'exact_match_motion_s':round(kind_counts['real_motion']/24,6),
           'real_picture_share':round(100*((kind_counts['real_motion']+kind_counts['real_photo'])/e['total_frames']),2),
           'master_sha256':sha256(MASTER.read_bytes()).hexdigest(),
           'release':'agency_lusa_cc_by_3_0'}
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
