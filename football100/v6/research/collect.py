import json,subprocess,sys,concurrent.futures as cf
Q=["messi","lamine yamal","harry kane","jamal musiala","cristiano ronaldo","ballon d'or","football news today","football stats explained","player edit stats","football storytelling","why football star","premier league news","transfer news","football documentary","football interview","kylian mbappe","erling haaland","football comic animation","football facts you didn't know","football hot take"]
def run(q):
    r=subprocess.run(["yt-dlp","--flat-playlist","--dump-json","--no-warnings",f"ytsearch40:{q} shorts"],capture_output=True,text=True,timeout=240)
    out=[]
    for l in r.stdout.splitlines():
        try:j=json.loads(l)
        except: continue
        out.append({"q":q,"id":j.get("id"),"title":j.get("title"),"views":j.get("view_count"),"dur":j.get("duration"),"channel":j.get("channel") or j.get("uploader"),"url":j.get("url")})
    return out
seen={};
with cf.ThreadPoolExecutor(6) as ex:
    for res in ex.map(run,Q):
        for v in res:
            if v["id"] and v["id"] not in seen: seen[v["id"]]=v
json.dump(list(seen.values()),open("shorts_flat.json","w"),ensure_ascii=False,indent=0)
sh=[v for v in seen.values() if (v["dur"] or 999)<=62]
print(len(seen),"unique",len(sh),"shorts<=62s")
sh.sort(key=lambda v:-(v["views"] or 0))
top=sh[:260]
def full(v):
    r=subprocess.run(["yt-dlp","--skip-download","--dump-json","--no-warnings",f"https://www.youtube.com/shorts/{v['id']}"],capture_output=True,text=True,timeout=90)
    try:j=json.loads(r.stdout)
    except: return v
    v.update({k:j.get(k) for k in("upload_date","like_count","comment_count","channel_follower_count","tags","description","chapters","categories")})
    v["description"]=(v["description"] or "")[:400]
    return v
with cf.ThreadPoolExecutor(8) as ex: res=list(ex.map(full,top))
json.dump(res,open("shorts_full.json","w"),ensure_ascii=False,indent=0)
print("full",len(res))
