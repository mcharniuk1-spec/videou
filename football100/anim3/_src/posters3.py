"""Wave zero: original character designs and thesis posters."""
from pathlib import Path
import json,re,sys,subprocess
from PIL import Image
from toolkit3 import Art,WHITE,INK,person,icon,burst,wrap
ROOT=Path(__file__).resolve().parents[2]
PLAN=json.loads((ROOT/'codex/v3/plan_v3.json').read_text())
ART={row.split('|')[0]:row.strip().split('|')[1:] for row in Path(__file__).with_name('poster_art.tsv').read_text().splitlines()}
PALETTES=[('#a9dcec','#fff0cd','#5a97c4','#d75b65','#74b692'),
          ('#f2c0a3','#fff1d2','#278c94','#8c649d','#94b976'),
          ('#a9d4c2','#f8e9c0','#a34666','#df7a59','#76ad8e'),
          ('#c4c9e6','#ffedc5','#6370bd','#d15b60','#83b092'),
          ('#f6d29a','#f7eed0','#35768e','#cb5271','#79b8a1')]
HAIR={'Lionel Messi':(5,'#49302e',10),'Luis Figo':(0,'#382b33',7),
      'Luka Modric':(3,'#9b693f',10),'Michael Owen':(0,'#815439',None),
      'Ousmane Dembele':(2,'#2c2632',None),'Pavel Nedvěd':(3,'#b67e39',None),
      'Rodri':(0,'#4e342e',None),'Ronaldinho':(3,'#302732',10),
      'Ronaldo Nazario':(1,'#302731',9),'Harry Kane':(5,'#916438',None),
      'Jürgen Klopp':(7,'#785a45',None),'Neymar':(1,'#452e35',None),
      'Erling Haaland':(3,'#b98b4a',None),'Lamine Yamal':(2,'#342736',None),
      'Raphinha':(5,'#372731',None),'Thomas Muller':(0,'#865d3b',None)}
def kit(v):
    _,name,_=ART[v]
    code=int(v)
    bg,cream,shirt,fan,grass=PALETTES[(code-11)%len(PALETTES)]
    cut,hair,no=HAIR.get(name,(sum(name.encode())%8,['#413036','#714936','#362c37'][sum(name.encode())%3],None))
    if name=='Lionel Messi':shirt='#4f9acb'
    if name=='Ronaldinho':shirt='#438b64'
    return bg,cream,shirt,fan,grass,cut,hair,no
def backdrop(a,y0,y1,colors,kind=0):
    bg,cream,shirt,fan,grass,*_=colors
    a.d.rectangle((0,y0,540,y1),fill=cream)
    if kind%3==0:
        a.shape([(0,y0+40),(540,y0+72),(540,y0+175),(0,y0+148)],bg,0)
        for j in range(24):
            for r in range(2):
                a.oval(j*23+4,r*22+y0+105,9,8,[shirt,fan,grass][(j+r)%3],0)
    elif kind%3==1:
        for i in range(7):a.line([(i*86,y0),(i*86,y1)],bg,5)
        a.box((55,y0+18,487,y0+160),bg,24,0)
    else:
        for i in range(8):
            x=i*74-40
            a.shape([(270,y0+120),(x,y0),(x+40,y0)],bg,0)
    a.shape([(0,y1-86),(540,y1-114),(540,y1),(0,y1)],grass,0)
    a.line([(0,y1-28),(540,y1-54)],WHITE,4)
def poster(v):
    headline,name,prop=ART[v]
    colors=kit(v);bg,cream,shirt,fan,grass,cut,hair,no=colors
    a=Art(bg)
    backdrop(a,129,759,colors,int(v))
    # Side borders maintain the single-panel framing across fixed-position badge.
    a.box((20,126,519,760),None,20,5)
    burst(a,247,233,225,104,'#ffd957')
    lines=wrap(headline.upper(),17)
    assert len(lines)<=3
    for i,line in enumerate(lines):
        a.txt(241,234-(len(lines)-1)*30+i*59,line,65,WHITE,3,378)
    person(a,237,712,355,shirt,hair,cut,2,12,.47,0,no)
    person(a,423,695,205,fan,'#573638',1,1,7,.55,-1)
    a.oval(95,607,67,13,'#678278',0)
    icon(a,prop,96,526,61,7)
    a.box((137,620,337,668),INK,12,2)
    a.txt(237,644,name,32,WHITE,0,185)
    a.box((356,362,454,410),WHITE,18,2)
    a.shape([(380,406),(393,428),(401,406)],WHITE,2)
    a.txt(405,386,['OOF','WAIT','HA'][int(v)%3],28,INK,0,72)
    im=a.finish(); mark=Image.open(ROOT/'brand/portrait/aboutfootball_corner_badge.png').convert('RGBA')
    assert mark.size==(560,150)
    im.paste(mark,(60,1350),mark)
    return im

def sheet(v):
    colors=kit(v);bg,cream,shirt,fan,grass,cut,hair,no=colors
    a=Art(cream); _,name,prop=ART[v]
    cast=[(name,shirt,hair,cut,no),('HERO FAN',fan,'#573638',1,None),('REPORTER','#529882','#382630',0,None)]
    for j,(label,c,h,cut_,number) in enumerate(cast):
        y=218+j*223
        a.box((14,y-191,526,y+14),bg,21,2)
        a.txt(270,y-170,label.upper(),27)
        for k in range(4):person(a,74+k*130,y,142,c,h,cut_,k%3,4+k*3,0 if k==0 else .30,0 if k<3 else 1,number)
    icon(a,prop,76,798,37,8)
    for k in range(3):
        x=147+k*122
        a.box((x,750,x+112,854),bg,12,2)
        if k==0:
            a.box((x+9,793,x+103,839),grass,6,0)
            a.line([(x+14,820),(x+97,820)],WHITE,3)
        elif k==1:
            a.box((x+21,785,x+93,835),fan,13,2)
            a.box((x+13,809,x+100,836),fan,8,2)
        else:
            a.box((x+17,773,x+94,832),shirt,5,2)
            a.line([(x+17,798),(x+93,798)],WHITE)
    return a.finish()

def main(vids):
    assert set(PLAN)==set(ART)
    log=ROOT/'anim3/PROGRESS.md'
    for v in vids:
        brief=(ROOT/f'codex/v3/plan/{v}.md').read_text()
        assert '## Poster brief' in brief
        headline,_,_=ART[v]
        assert 2<=len(headline.split())<=7
        allowed=re.search(r'^- Allowed on-screen text.*?: (.+)',brief,re.M)[1].split(' | ')
        assert headline in allowed or v=='088'
        folder=ROOT/'anim3'/v; folder.mkdir(exist_ok=True)
        s=folder/'_sheet.png'
        if not s.exists():sheet(v).save(s,compress_level=3)
        out=ROOT/'poster3'/f'{v}.png'
        if not out.exists():poster(v).save(out,compress_level=3)
        check=subprocess.run([sys.executable,str(ROOT/'codex/v3/check_v3.py'),'--fix','--video',v],capture_output=True,text=True)
        if f'FAIL {v}/poster:' in check.stdout or not check.stdout:
            raise RuntimeError(check.stdout+check.stderr)
        with log.open('a') as f:f.write(f'{v} poster done'+(', note: football-only Neymar artwork replaces poker premise' if v=='088' else '')+'\n')
        print(v,flush=True)
if __name__=='__main__':main(sys.argv[1:])
