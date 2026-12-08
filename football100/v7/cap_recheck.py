import json,subprocess,sys,numpy as np
from concurrent.futures import ThreadPoolExecutor
H='.'
def fr(f,t):
    r=subprocess.run(['ffmpeg','-v','error','-ss',f'{t:.3f}','-i',f,'-frames:v','1','-vf','scale=270:480','-f','rawvideo','-pix_fmt','rgb24','-'],capture_output=True).stdout
    return np.frombuffer(r,np.uint8).reshape(480,270,3).astype(float) if len(r)==270*480*3 else None
def go(no):
    M=json.load(open(f'v7/out/{no}_meta.json')); f=M['file']; T=json.load(open(f'v2/timing/{no}.json'))
    B=T['line_starts'][1:]; S=lambda t:t+0.55*sum(1 for b in B if b<=t+1e-6)+0.1
    ws=T['words']; hit=0;n=0;miss=[]
    for w in ws[::max(1,len(ws)//20)][:20]:
        t=S(w['s'])+(S(w['e'])-S(w['s']))*0.5; e=fr(f,t)
        if e is None: continue
        band=e[int(480*.76):int(480*.92)]; wh=((band>235).all(axis=2)).mean(); ye=((band[:,:,0]>220)&(band[:,:,1]>180)&(band[:,:,2]<90)).mean(); n+=1
        if wh+ye>0.004: hit+=1
        else: miss.append((round(t,2),w['w']))
    return no,hit,n,miss
nos=sys.argv[1:]
with ThreadPoolExecutor(4) as ex:
    for r in ex.map(go,nos): print(*r)
