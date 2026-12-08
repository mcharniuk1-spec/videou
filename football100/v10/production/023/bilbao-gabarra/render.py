"""Render the Basque Government camera, dated Nico portrait and original boat artwork."""

from bisect import bisect_right
import json
from pathlib import Path
import runpy
import subprocess as sp

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageOps


HERE=Path(__file__).resolve().parent
PRODUCTION=HERE.parents[1]
REFERENCE=runpy.run_path(str(PRODUCTION/'178'/'render.py'))
DRAW,OPEN=REFERENCE['line'],REFERENCE['opened']
W,H,FPS=1080,1920,24
CAM=(0,602,1080,608)
SOURCE=HERE/'media'/'ertzaintza-gabarra-original.mp4'
SOURCE_ID='irekia-92915-ertzaintza-main'
MASTER=HERE/'023-bilbao-gabarra.mp4'
LANCZOS=Image.Resampling.LANCZOS
WHITE,GOLD,SKY=REFERENCE['WHITE'],(255,201,97),(133,220,246)
ART_FIRST,ART_END=607,633
ART_BOX=(83,1480,1003,1820)
PHOTO_FIRST,PHOTO_END=0,30
PORTRAIT=HERE/'media'/'nico-williams-maider-20230404.jpg'


def native_picture(source_in,count):
    cmd=['ffmpeg','-v','error','-threads','4','-ss',str(source_in),'-i',str(SOURCE),'-an',
         '-vf',f'fps={FPS},scale={CAM[2]}:{CAM[3]}:flags=lanczos','-frames:v',str(count),
         '-threads','1','-pix_fmt','rgb24','-f','rawvideo','-']
    width,height=CAM[2:]
    stride=width*height*3
    with sp.Popen(cmd,stdout=sp.PIPE) as archive:
        for _ in range(count):
            raw=archive.stdout.read(stride)
            if len(raw)!=stride:
                raise RuntimeError(f'Source ended at {source_in:g}')
            yield Image.frombytes('RGB',(width,height),raw)
        assert archive.wait()==0


def decorate(native):
    background=ImageOps.fit(native,(216,384),Image.Resampling.BICUBIC,centering=(.5,.51))
    background=background.filter(ImageFilter.GaussianBlur(radius=10)).resize((W,H),Image.Resampling.BICUBIC)
    background=Image.blend(background,Image.new('RGB',(W,H),(29,9,15)),.54)
    background.paste(native,CAM[:2])
    return background


def still(at,name):
    path=HERE/'media'/name
    sp.run(['ffmpeg','-v','error','-y','-ss',str(at),'-i',str(SOURCE),'-frames:v','1','-q:v','2',str(path)],check=True)
    return OPEN(path)


def split_atlas():
    art=HERE/'art'
    props=OPEN(art/'gabarra-prop-atlas.png')
    hero=OPEN(art/'bilbao-supporter-atlas.png')
    x,y=props.size
    hx,hy=hero.size
    inputs=[(props,((0,0,x//2,y//2),(x//2,0,x,y//2),(0,y//2,x//2,y),(x//2,y//2,x,y)),
             ('gabarra-level','gabarra-roll','river-wake','scarf')),
            (hero,((0,0,hx//2,hy),(hx//2,0,hx,hy)),('supporter-start','supporter-raised'))]
    out={}
    for sheet,regions,names in inputs:
        for name,box in zip(names,regions):
            piece=sheet.crop(box)
            assert piece.getchannel('A').getextrema()[0]==0
            out[name]=piece.crop(piece.getbbox())
            out[name].save(art/f'{name}.png')
    return out


def art_frame(index,props):
    q=(index-ART_FIRST)/(ART_END-ART_FIRST-1)
    out=Image.new('RGBA',(W,H))
    boat=ImageOps.contain(props['gabarra-level' if q<.55 else 'gabarra-roll'],(365,225),LANCZOS)
    out.alpha_composite(boat,(103+round(243*q),1566-round(52*np.sin(np.pi*q))))
    wake=ImageOps.contain(props['river-wake'],(225,79),LANCZOS)
    out.alpha_composite(wake,(136+round(229*q),1734))
    supporter=ImageOps.contain(props['supporter-start' if q<.48 else 'supporter-raised'],(183,257),LANCZOS)
    out.alpha_composite(supporter,(783,1529-round(16*np.sin(np.pi*q))))
    out.save(HERE/'frames'/f'harbour-{index-ART_FIRST:03d}.png',compress_level=1)
    return out


def poster(props):
    unit=2
    face=OPEN(PORTRAIT)
    boat=still(64.16,'gabarra-bilbao-20240411.jpg')
    canvas=ImageOps.fit(boat,(W*unit,H*unit),LANCZOS,centering=(.5,.51))
    canvas=Image.blend(canvas,Image.new('RGBA',canvas.size,(45,8,18,255)),.78)
    badge=OPEN(REFERENCE['BRAND']).resize((284*unit,76*unit),LANCZOS)
    canvas.alpha_composite(badge,(57*unit,82*unit))
    draw=ImageDraw.Draw(canvas)
    DRAW(draw,54*unit,243*unit,'40 YEARS.',184*unit,GOLD,960*unit,8*unit,anchor='lm')
    DRAW(draw,52*unit,411*unit,'THEN THE BOAT CAME OUT.',100*unit,WHITE,970*unit,7*unit,anchor='lm')
    focus=ImageOps.contain(face,(690*unit,705*unit),LANCZOS)
    x,y=196*unit,502*unit
    draw.rectangle((x-5*unit,y-5*unit,x+focus.width+5*unit,y+focus.height+5*unit),fill=(191,78,79))
    canvas.alpha_composite(focus,(x,y))
    stage=boat.resize((932*unit,524*unit),LANCZOS)
    x,y=74*unit,1260*unit
    draw.rectangle((x-5*unit,y-5*unit,x+stage.width+5*unit,y+stage.height+5*unit),fill=(191,78,79))
    canvas.alpha_composite(stage,(x,y))
    scarf=ImageOps.contain(props['scarf'],(162*unit,145*unit),LANCZOS)
    canvas.alpha_composite(scarf,(905*unit,1059*unit))
    DRAW(draw,540*unit,1221*unit,'NICO WILLIAMS  •  APR 2023',42*unit,WHITE,919*unit,5*unit,italic=False)
    DRAW(draw,542*unit,1813*unit,'BILBAO  •  11 APR 2024',50*unit,WHITE,910*unit,6*unit,italic=False)
    canvas=canvas.convert('RGB')
    canvas.save(HERE/'poster-4k.jpg',quality=95,subsampling=0)
    canvas.resize((W,H),LANCZOS).save(HERE/'poster.jpg',quality=94,subsampling=0)


def stamp(sec):
    minute,ms=divmod(round(sec*1000),60000)
    second,ms=divmod(ms,1000)
    return f'00:{minute:02}:{second:02},{ms:03}'


def make_captions(timing):
    cues=timing['cues']
    fixed=[]
    for i,cue in enumerate(cues):
        ceiling=cues[i+1]['start'] if i+1<len(cues) else timing['total_frames']/FPS
        fixed.append({**cue,'end':min(ceiling,max(cue['end'],cue['start']+.21))})
    lines='\n\n'.join(f"{i}\n{stamp(r['start'])} --> {stamp(r['end'])}\n{r['text']}" for i,r in enumerate(fixed,1))+'\n'
    (HERE/'023-en-GB.srt').write_text(lines)
    return fixed


def create_cuts(total):
    shots=(
        (30, 63.18, 'The returning Gabarra moves along the crowd-lined estuary, 11 April'),
        (62, 70.34, 'A first-party aerial look at the bank and the packed red-and-white crowd'),
        (96, 59.42, 'The camera follows boats and supporters along the estuary'),
        (133, 67.22, 'The barge approaches the bank and spectators wave their flags'),
        (159, 45.06, 'Athletic supporters gather along the river near San Mamés'),
        (202, 74.06, 'Wide aerial across Bilbao and the fan-lined Nervión'),
        (240, 40.37, 'Ertzaintza’s own water-level footage of the lead-up to the moving flotilla'),
        (266, 50.71, 'Supporters rise above the riverbank around Bilbao’s Guggenheim'),
        (283, 69.08, 'Crowds and boats moving at the bank'),
        (324, 76.73, 'Supporters standing alongside the fans’ flotilla route'),
        (373, 55.33, 'The flotilla enters a more crowded stretch of the estuary'),
        (418, 81.35, 'The club party waves from the civic balcony after the procession'),
        (457, 61.16, 'The full flotilla passes along both banks at the height of the celebration'),
        (504, 71.90, 'An overhead sweep shows the size of the riverside crowd'),
        (545, 42.64, 'Crowds and boats moving towards the city centre'),
        (582, 79.12, 'Aerial government camera shows crowds between the boats and the bridge'),
        (633, 65.07, 'The champions’ barge moves past the crowds below the original art accent'),
        (668, 57.46, 'The broad procession moving beneath Bilbao buildings'),
        (total, 83.29, 'The camera follows the team balcony above the celebration'),
    )
    rows=[]
    first=0
    for end,origin,description in shots:
        assert first < end
        rows.append(dict(start_frame=first,end_frame=end,source_id=SOURCE_ID,source_start_seconds=origin,
                         source_end_seconds=round(origin+(end-first)/FPS,7),content=description))
        first=end
    return rows


def main():
    props=split_atlas()
    poster(props)
    timing=json.loads((HERE/'voice-timing.json').read_text())
    total=timing['total_frames']
    cuts=create_cuts(total)
    assert 28*FPS<=total<=36*FPS and (ART_END-ART_FIRST)/total<=.1
    cues=make_captions(timing)
    starts=[cue['start'] for cue in cues]
    face=ImageOps.contain(OPEN(PORTRAIT),(361,370),LANCZOS)
    silent=HERE/'media'/'picture-silent.mp4'
    cmd=['ffmpeg','-y','-v','error','-f','rawvideo','-pixel_format','rgb24','-video_size',f'{W}x{H}',
         '-framerate',str(FPS),'-i','-','-an','-c:v','libx264','-preset','veryfast','-crf','17','-pix_fmt','yuv420p',
         '-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-color_range','tv',str(silent)]
    with sp.Popen(cmd,stdin=sp.PIPE) as output:
        for cut in cuts:
            first,end=cut['start_frame'],cut['end_frame']
            for i,native in enumerate(native_picture(cut['source_start_seconds'],end-first),first):
                frame=decorate(native)
                if ART_FIRST<=i<ART_END:
                    cel=art_frame(i,props)
                    frame.paste(cel,(0,0),cel)
                draw=ImageDraw.Draw(frame)
                if PHOTO_FIRST<=i<PHOTO_END:
                    left=(W-face.width)//2
                    top=100
                    draw.rectangle((left-4,top-4,left+face.width+4,top+face.height+4),fill=(199,72,77))
                    frame.paste(face,(left,top),face)
                    DRAW(draw,540,524,'NICO WILLIAMS • APR 2023',42,WHITE,965,4,italic=False)
                if i<49:
                    DRAW(draw,540,1547,'BILBAO • 11 APR 2024',46,WHITE,965,5,italic=False)
                t=i/FPS
                cue_index=bisect_right(starts,t)-1
                if cue_index>=0 and t<cues[cue_index]['end']:
                    token=cues[cue_index]['text']
                    emphasis=token in {'40 YEARS.','SIX LOST FINALS.','1–0.','4–2','CHAMPIONS AGAIN.'}
                    DRAW(draw,524,1338,token,159 if emphasis else 123,GOLD if emphasis else WHITE,956,11)
                output.stdin.write(frame.tobytes())
        output.stdin.close()
        assert output.wait()==0
    mix=runpy.run_path(str(HERE/'mix.py'))['main']
    mix(total/FPS,22.7,25.9)
    sp.run(['ffmpeg','-v','error','-y','-i',str(silent),'-i',str(HERE/'media'/'mix.wav'),
            '-map','0:v:0','-map','1:a:0','-c:v','copy','-c:a','aac','-b:a','192k','-ar','44100','-ac','2',
            '-t',str(total/FPS),'-movflags','+faststart',str(MASTER)],check=True)
    ledger=dict(fps=FPS,total_frames=total,source_rectangle=CAM,camera_windows=cuts,
                clean_thumbnail_time=(total-12)/FPS,photo_inset={'start_frame':PHOTO_FIRST,'end_frame':PHOTO_END,'licence':'CC BY-SA 2.0'},art_overlay={'start_frame':ART_FIRST,'end_frame':ART_END,
                'box':ART_BOX,'description':'Original boat and supporter poses below the intact government picture.'})
    (HERE/'edl.json').write_text(json.dumps(ledger,indent=2)+'\n')
    print(f'{MASTER.name} · {total} frames · thumbnail {(total-12)/FPS:.3f}s',flush=True)


if __name__=='__main__':
    main()
