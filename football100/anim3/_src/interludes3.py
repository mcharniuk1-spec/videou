"""Wave-one sitcom poses for the first two v3 video briefs."""
import math,re,sys,subprocess
from PIL import Image
from toolkit3 import Art,WHITE,INK,person,icon,burst,wrap,ease,kf
from posters3 import ROOT,PLAN,ART,kit,backdrop
COPY={
'011':{'s01':'Messi in the dugout?', 's51':'Lionel Messi','s52':'Retired at 39','s03':'Staff job offer','s53':'OOF','s54':'Welcome, says Scaloni','s55':'Already said no','s56':'43'},
'012':{'s01':'Three penalties missed?', 's51':'OOF','s52':'Since 2014','s53':'The HR department','s04':'Three coaches, one Messi','s54':'The HR department','s55':'Lionel Messi','s56':'The Messi Cup'}}
COPY.update({
'013':{'s01':'Why is Figo missing?','s51':"Not on FIFA's list",'s52':"UEFA's Plan C",'s04':'Wenger said no','s53':'Luis Figo','s54':'Three names, no Figo','s55':'OOF','s56':'The CV is fine'},
'014':{'s01':'Did Figo call it?','s51':'Luis Figo','s52':'Four scorers picked','s53':'OOF','s54':'Two-one Madrid','s04':'Two out of four','s55':'Two out of four','s56':'Could have started'},
'015':{'s01':'Still not retiring?','s51':'HA','s52':'208 caps','s03':'208 caps, like Messi','s53':'Losing run ends','s54':'Full 90 as captain','s55':'Luka Modric','s56':'Full 90 as captain'},
})
NEXT={'016':'How did it end seven-nil?', '017':'Can United finish top four?', '018':'Owen or Raul?', '019':'From winner to seventh?', '020':'A transfer after missed training?'}
def load_more():
    for v,hook in NEXT.items():
        brief=(ROOT/f'codex/v3/plan/{v}.md').read_text()
        lines=[(float(t),text) for t,text in re.findall(r'^\d+\. \[\s*([\d.]+)s\] .*?\(card: (.*?)\)\s*$',brief,re.M)]
        assert lines,v
        COPY[v]={}
        for s in PLAN[v]['sequences']:
            kind=s['kind'];k=s['id']
            fact=next((x for time,x in reversed(lines) if time<=s['start']+.18),lines[0][1])
            if 'aboutfootball' in fact.lower() or 'bet' in fact.lower():fact=ART[v][0]
            COPY[v][k]=hook if kind=='HOOK' else ART[v][1] if kind=='ZOOMFACE' else 'OOF' if kind=='REACTION' else fact
NEXT.update({'021':'Zero points, full confidence?','022':'That mane, no trophy?','023':'Did Rodri wait too long?','024':'Zero accounts, golden ball?','025':'Eleven years off. Worth it?'})
NEXT.update({'026':'Can a free kick loop?','027':'Lose and still go up?','028':'How memorable was that forelock?','029':'A trophy for the museum?','030':'Three finals, still no trophy?'})
load_more()
PAIR=[(i,(i*5+3)%13) for i in range(13)]

def title(a,text,y=196,size=59,bg=INK):
    lines=wrap(text,20)
    if len(lines)>2:lines=wrap(text,28)
    h=max(51,23+len(lines)*51)
    a.box((29,y-h/2,449,y+h/2),bg,19,3)
    for j,line in enumerate(lines):a.txt(240,y+(j-(len(lines)-1)/2)*51,line,size,WHITE,2,388)
def flash(a,f,n,k,pair,color):
    width=4 if k['origin']=='v3' else 6
    if width<f<=n-width:return
    in_=f<=width
    mode=pair[0 if in_ else 1]
    q=(width-f+1)/(width+1) if in_ else (f-n+width)/(width+1)
    accent=['#ffe16a','#82bed4','#f39a88','#b1d5af'][mode%4]
    if mode%5==0:
        edge=q*690-55
        a.shape([(0,0),(edge,0),(edge-75,960),(0,960)],accent,0)
        icon(a,'ball',edge-35,432,47,f)
    elif mode%5==1:
        a.oval(265,475,560*q,660*q,accent,0)
        a.oval(265,475,510*q,610*q,color,0)
    elif mode%5==2:
        for i in range(6):
            y=i*170
            edge=690*q-(i%3)*36
            a.shape([(0,y),(edge,y),(edge-100,y+174),(0,y+174)],accent if i%2 else color,0)
    elif mode%5==3:
        h=q*490
        a.d.rectangle((0,0,540,h),fill=accent)
        a.d.rectangle((0,960-h,540,960),fill=accent)
    else:
        edge=540*q
        a.shape([(0,0),(edge,0),(edge+96,960),(0,960)],accent,0)
        a.line([(edge,0),(edge+96,960)],color,9)
def hero(a,col,x,y,h,f,expr=0,gesture=0):
    _,_,shirt,_,_,cut,hair,num=col
    return person(a,x,y,h,shirt,hair,cut,expr,f,gesture,0,num)
def fan(a,col,x,y,h,f,expr=0,gesture=0):
    return person(a,x,y,h,col[3],'#573638',1,expr,f,gesture)
def clip_upside(a,x,y,r,f):
    layer=Art('#fff8e4')
    icon(layer,'clipboard',80,80,r,f)
    cut=layer.im.crop((0,0,160,160)).transpose(Image.Transpose.ROTATE_180)
    from PIL import ImageChops
    mask=ImageChops.difference(cut,Image.new('RGB',cut.size,'#fff8e4')).convert('L').point(lambda k:255 if k else 0)
    a.im.paste(cut,(int(x-80),int(y-80)),mask)
def scene(v,s,f,pair):
    n=s['frames']; kind=s['kind']; code=s['id']; c=kit(v)
    bg,cream,shirt,fan_col,grass,*_=c
    act=ease((f-5)/max(1,n-12)); osc=math.sin(f*.32)
    a=Art(bg)
    backdrop(a,118,760,c,1 if kind in ('COMIC1','THOUGHT') and v=='011' else 0)
    text=COPY[v].get(code)
    mainprop=ART[v][2]
    if kind=='HOOK':
        title(a,text)
        hero(a,c,247,735,398+18*act,f,0 if f<11 else 1,.37+.23*osc)
        icon(a,mainprop,424,550+11*osc,68,f)
    elif kind=='NEWS':
        hero(a,c,240,652,417,f,0,.24+.19*osc)
        for i,(k,x,y) in enumerate([(mainprop,78,433),('ball',426,438),('clock',438,345)]):
            icon(a,k,x,y+12*math.sin(f*.26+i),41,f)
        title(a,ART[v][1],184,60)
        title(a,text,716,56)
    elif kind in ('REACTION','ZOOMFACE'):
        h=675+90*ease(f/9)
        hero(a,c,268+5*osc,797+h*.47,h,f,1 if f>8 else 0,.3)
        if kind=='REACTION':
            burst(a,353,629,86,59,'#f8cb63',10)
            a.txt(348,625,text,58,maxw=130)
        else:title(a,text,702,58)
    elif kind in ('TICKER','STICKER'):
        y=402+18*osc
        x=240+kf(f,[(1,-170),(7,6),(10,0),(n,0)])
        if kind=='STICKER':
            burst(a,x,y,211,91,'#f6b85d',12)
            title(a,text,y,60,'#514565')
        else:
            title(a,text,y,64,'#a4475d')
        icon(a,'ball' if kind=='TICKER' else mainprop,86+f*15,581+21*osc,57,f)
    elif kind=='THOUGHT':
        hero(a,c,270,727,401,f,0,.29+.2*osc)
        for i in range(3):a.oval(276+21*i,332-12*i,6+i*4,5+i*4,WHITE)
        a.oval(260,240+6*osc,216,101,WHITE,3)
        a.txt(243,208,text,54,INK,0,366)
        icon(a,'whistle' if v=='011' else 'clipboard',258,273+8*osc,40,f)
    elif kind=='CROWD':
        for i in range(5):
            x=55+i*107
            fan(a,c,x,683+31*math.sin(f*.38-i*.64),295 if i==2 else 250,f+i,1 if math.sin(f*.35-i)>.1 else 0,.42+.45*math.sin(f*.37+i))
        title(a,text,192,60)
    elif kind=='COMIC1':
        if v=='011':
            fan(a,c,116,698,289,f,0,.39)
            hero(a,c,314,704-8*osc,412,f,1 if 12<f<31 else 0,.14 if f<36 else .55)
            start=kf(f,[(1,170),(12,259),(19,301),(35,302),(48,299)])
            if f<16:icon(a,'clipboard',start,552,65,f)
            elif f<32:clip_upside(a,328,545+6*osc,60,f)
            else:icon(a,'ball',381,595+5*osc,52,f)
            x=kf(f,[(1,192),(12,219),(31,234),(36,249),(42,322),(48,332)])
            y=kf(f,[(1,655),(36,655),(42,563),(48,557)])
            if f<=42:icon(a,'whistle',x,y+4*osc,32,f)
        elif v=='012':
            # Penalty, loft over the net, then a shop handback with a snack.
            icon(a,'net',410,474,100,f)
            a.box((326,317,490,373),'#eea887',9,2)
            for x in range(334,488,30):a.box((x,318,x+12,368),WHITE,2,0)
            fan(a,c,101,704,271,f,0,.52)
            hero(a,c,209,713-54*math.sin(math.pi*act),374,f,1 if 12<f<21 else 0,.20+.46*osc)
            bx=kf(f,[(1,283),(12,297),(25,423),(35,440),(48,310)])
            by=kf(f,[(1,678),(12,677),(23,303),(35,341),(48,565)])
            icon(a,'ball',bx,by,38,f)
            if f>=36:
                a.oval(406,537+9*osc,42,38,'#d88351',3)
                a.oval(406,537+9*osc,17,14,cream,2)
                icon(a,'tag',456,601+3*osc,29,f)
        elif v=='013':
            a.shape([(112,742),(419,742),(345,485),(185,485)],'#d77687',3)
            for i in range(4):fan(a,c,32+i*148,729,178,f+i,1 if f>14 else 0,.39)
            hero(a,c,255,700,400,f,0,.12+.49*act)
            px=kf(f,[(1,385),(11,336),(20,296),(35,304),(48,330)])
            py=kf(f,[(1,589),(13,520),(27,433),(48,552)])
            icon(a,'shirt',px,py,90,f)
            if f<36:
                title(a,'Not a hobby',178,51)
            else:
                a.box((px+3,py+4,px+37,py+36),'#f6dcc0',5,3)
                a.line([(px+8,py+11),(px+31,py+11)],INK,5)
        elif v=='014':
            a.box((63,308,466,509),'#406456',15,4)
            count=4 if f<19 else 2
            for i in range(count):
                y=335+i*44
                a.line([(90,y),(93+214-i*36,y)],WHITE,5)
            if 14<=f<=26:
                x=kf(f,[(14,93),(26,435)])
                a.box((x-29,441,x+28,485),'#dd8858',8,3)
            hero(a,c,160,737,369,f,0,.37+.31*osc)
            if f<36:
                person(a,410,725,307,c[3],'#573638',1,1,f,.55)
            else:
                hero(a,c,374,724,351,f,1,.41)
            title(a,'Two out of four',174,54)
        elif v=='015':
            fan(a,c,411,727,303,f,1,.32+.44*osc)
            hero(a,c,213+kf(f,[(1,-36),(12,0),(35,30),(48,-52)]),732,376,f,0,.35+.22*osc)
            a.box((288,553,482,624),'#ebbd74',11,4)
            a.oval(383,555,90,16,WHITE)
            a.box((313,480,451,550),'#ed8c92',16,3)
            a.oval(382,479,69,18,WHITE)
            a.line([(382,464),(382,497)],'#e17275',4)
            if f>=13:
                x=kf(f,[(13,361),(27,327),(35,365),(42,450),(48,451)])
                y=kf(f,[(13,564),(27,641),(35,599),(42,542),(48,545)])
                a.shape([(x-26,y+16),(x+34,y+19),(x+25,y-22)],'#f1ab80',3)
                a.line([(x-25,y+13),(x+23,y-20)],WHITE,5)
            title(a,'Still not retiring',176,55)
        else:
            hero(a,c,192+28*act,732-9*osc,397,f,1 if 12<f<29 else 0,.3+.35*osc)
            if v=='016':
                icon(a,'score',390,367,112,f)
                a.txt(387,351,'7–0' if f<36 else '—',45)
                if f>=13:icon(a,'tag',329+27*act,612-66*act,47,f)
                if 15<f<34:
                    for j in range(3):a.oval(390+15*math.sin(f*.14+j),285-17*j,12+j*4,8+j*4,'#adb4bf',0)
            elif v=='017':
                a.oval(391,535,100,100,'#b3d5df',4)
                a.oval(391,635,65,13,'#6f536e',4)
                if f<15:icon(a,'cup',391,535,49,f)
                else:
                    a.line([(323,504),(365,524),(404,554),(452,577)],'#b75966',9)
                    if f>=36:a.line([(445,462),(413,508),(427,547),(385,573)],INK,4)
            elif v=='018':
                fan(a,c,442,741,232,f,1 if f>16 else 0,.28)
                x=kf(f,[(1,288),(12,413),(23,424),(31,405),(42,275),(48,264)])
                y=kf(f,[(1,555),(12,562),(23,709),(31,636),(42,536),(48,553)])
                icon(a,'ball',x,y,58,f)
            elif v=='019':
                a.box((311,651,498,668),'#ab785f',5,3)
                r=kf(f,[(1,83),(12,79),(30,40),(36,32),(48,31)])
                icon(a,'ball',397-65*act,625-r+7*osc,r,f)
                if 12<f<33:a.oval(359,611+19*osc,26,12,WHITE,2)
            elif v=='021':
                icon(a,'score',375,352,106,f)
                title(a,'Zero points',179,57)
                x=kf(f,[(1,272),(12,288),(25,378),(35,400),(48,394)])
                y=kf(f,[(1,614),(12,570),(25,509),(48,562)])
                a.box((x-46,y-33,x+46,y+44),'#eea25b',7,3)
                a.line([(x,y-32),(x,y+43)],WHITE,8)
                a.oval(x-12,y-38,14,9,'#73ada7',3);a.oval(x+11,y-38,14,9,'#73ada7',3)
                fan(a,c,456,722,224,f,1 if f>16 else 0,.3)
                if f>=35:icon(a,'tag',416,447+7*osc,40,f)
            elif v=='022':
                fan(a,c,438,716,245,f,1,.46)
                for i in range(3):
                    a.line([(202,359+i*16),(280+100*act,390+i*14)],'#b67e39',7)
                bx=396;by=627
                for u in (-22,22):a.oval(bx+u,by-26,15,14,'#b58663')
                a.oval(bx,by,33,30,'#bb8d63',3)
                for u in (-10,10):a.oval(bx+u,by-1,4,5,INK,0)
                x=kf(f,[(1,438),(13,441),(25,339),(36,390),(48,397)])
                y=kf(f,[(1,484),(13,480),(25,414),(36,590),(48,591)])
                a.oval(x,y,39,9,'#5b7791',3);a.box((x-24,y-25,x+24,y),'#5b7791',9,3)
            elif v=='023':
                x=402;y=533
                if f<36:
                    a.shape([(x-65,y-88),(x+65,y-88),(x+22,y),(x+64,y+88),(x-64,y+88),(x-22,y)],'#aed5d9',4)
                    a.shape([(x-35,y+68),(x+35,y+68),(x,y+29)],'#e4b375',0)
                    a.line([(x,y-18),(x,y+35)],'#e4b375',4)
                else:
                    a.shape([(x-65,y-63),(x+55,y-68),(x+66,y+71),(x+30,y+73),(x+20,y-29),(x-63,y-25)],'#5971b2',3)
                    a.line([(x-52,y-43),(x+33,y-50),(x+47,y+58)],'#c76a7a',7)
            elif v=='024':
                a.oval(420,511-40*act,46,26,'#929db3',3)
                a.oval(449,492-40*act,22,22,'#adc0c6',3)
                a.shape([(466,487-40*act),(487,492-40*act),(466,500-40*act)],'#e4ac6e',3)
                x=kf(f,[(1,271),(13,320),(26,415),(48,423)])
                y=kf(f,[(1,547),(13,592),(26,485),(48,489)])
                a.box((x-28,y-46,x+28,y+43),INK,9,3)
                a.box((x-22,y-39,x+22,y+34),'#b2d8d6',6,0)
                if f>=36:icon(a,'cup',422,628+5*osc,56,f)
            elif v=='025':
                icon(a,'clock',427,414,71,f)
                x=kf(f,[(1,273),(12,289),(26,431),(35,449),(48,370)])
                y=kf(f,[(1,682),(12,677),(24,403),(35,506),(48,666)])
                icon(a,'ball',x,y,45,f)
                a.box((337,558,491,659),WHITE,11,3)
                a.box((337,558,491,581),'#db7380',10,3)
                if f<36:a.txt(414,617,'Eleven years',26,INK,0,133)
                else:a.txt(414,617,'45',52,INK,0,117)
            elif v=='026':
                icon(a,'net',429,502,99,f)
                fan(a,c,423-38*act,707,272,f,1 if f>36 else 0,.39)
                x=kf(f,[(1,286),(12,291),(23,369),(31,435),(48,460)])
                y=kf(f,[(1,690),(12,672),(23,346),(31,389),(48,483)])
                if 13<f<35:
                    a.line([(x-26,y+48),(x-10,y+20),(x,y)],WHITE,9)
                icon(a,'ball',x,y,39,f)
            elif v=='027':
                icon(a,'score',375,381,107,f)
                title(a,'Lost 2-0, promoted',177,57)
                x=kf(f,[(1,382),(12,349),(30,343),(48,471)])
                a.box((x-42,487,x+48,640),'#5f7387',9,4)
                a.box((x-30,498,x+37,544),'#d0e4ce',8,3)
                for j in range(3):
                    for k in range(3):a.oval(x-24+j*26,561+k*23,6,6,'#edc28a',0)
            elif v=='028':
                burst(a,382,469,119,124,'#ffde6e',13)
                icon(a,'boot',387,489+9*osc,68,f)
                if f>=13:
                    h=kf(f,[(13,13),(27,86),(35,101),(48,57)])
                    a.line([(208,354),(218,338-h),(226+18*act,341-h)],INK,9)
                title(a,'The forelock',177,60)
            elif v=='029':
                a.box((305,384,491,659),'#a6d8d8',8,4)
                a.line([(312,455),(362,397)],WHITE,7)
                fan(a,c,477,703,192,f,1 if f>33 else 0,.32)
                x=kf(f,[(1,280),(12,303),(29,383),(48,399)])
                y=kf(f,[(1,601),(12,549),(29,509),(48,501)])
                icon(a,'cup',x,y,51,f)
                if f>=36:a.line([(445,433),(425,459)],WHITE,7)
            elif v=='030':
                a.box((321,666,500,714),'#8492b0',9,4)
                bounce=abs(math.sin(f*.29))*88 if 12<f<36 else 8*osc
                x=kf(f,[(1,318),(13,357),(31,449),(48,408)])
                y=kf(f,[(1,541),(12,535),(37,538),(48,623)])-bounce
                icon(a,'cup',x,y,67,f)
                if f>=36:a.oval(446,644,16,19,'#bacbd3')
            else:
                icon(a,'bench',406,690,81,f)
                x=kf(f,[(1,521),(14,495),(25,394),(35,350),(48,344)])
                a.line([(x-26,675),(x+34,675),(x+53,631)],INK,7)
                for u in (-26,42):a.oval(x+u,680,12,12,'#42364d',3)
                if f>=36:icon(a,'clipboard',389-36*act,467+7*osc,92,f)
    else:raise ValueError((v,code,kind))
    flash(a,f,n,s,pair,shirt)
    return a.finish()

def main(keys):
    for key in keys:
        v,sid=key.split('/')
        if v not in COPY:break
        ix,s=next((ix,s) for ix,s in enumerate(PLAN[v]['sequences']) if s['id']==sid)
        brief=(ROOT/f'codex/v3/plan/{v}.md').read_text()
        assert re.search(r'^## '+sid+r'\b',brief,re.M)
        dst=ROOT/'anim3'/v/sid; dst.mkdir(exist_ok=True)
        for f in range(1,s['frames']+1):
            scene(v,s,f,PAIR[ix%len(PAIR)]).save(dst/f'f{f:04}.png',compress_level=2)
        r=subprocess.run([sys.executable,str(ROOT/'codex/v3/check_v3.py'),'--fix','--video',v],capture_output=True,text=True)
        if not r.stdout or f'FAIL {v}/{sid}:' in r.stdout:
            print(r.stdout+r.stderr);raise SystemExit(2)
        with (ROOT/'anim3/PROGRESS.md').open('a') as log:log.write(key+' done\n')
        print(key,flush=True)
if __name__=='__main__':main(sys.argv[1:])
