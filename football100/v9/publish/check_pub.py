#!/usr/bin/env python3
import json,re,os,sys
H=os.path.dirname(os.path.abspath(__file__)); N="010 021 028 059 061 067 069 070 072 074 079 091 096 097".split(); bad=0
for n in N:
    e=[]
    try: d=json.load(open(f"{H}/{n}.json"))
    except Exception as x: print(n,"missing/invalid",x); bad+=1; continue
    for k in "no title hook posthook question description hashtags tags pinned_comment thumbnail_text".split():
        if not d.get(k): e.append("missing "+k)
    if not e:
        wc=lambda s:len(s.split())
        if d["no"]!=n: e.append("no")
        if len(d["title"])>70 or re.search("[<>]",d["title"]): e.append(f"title len {len(d['title'])}")
        if not 2<=wc(d["hook"])<=5: e.append("hook words")
        if not 3<=wc(d["posthook"])<=6: e.append("posthook words")
        if wc(d["question"])>7 or not d["question"].endswith("?"): e.append("question")
        for k in ("hook","posthook","question","thumbnail_text"):
            if d[k]!=d[k].upper(): e.append(k+" not upper")
        if not 4<=len(d["hashtags"])<=5 or d["hashtags"][0]!="#Shorts": e.append("hashtags")
        if sum(map(len,d["tags"]))>450 or not 10<=len(d["tags"])<=14: e.append("tags")
        if "https://aboutfootball.uk" not in d["description"] or "Cartoon re-enactment." not in d["description"]: e.append("description footer")
        if len(d["description"])>4900 or re.search("[<>]",d["description"]): e.append("description")
        if re.search(r"\b(bet|bets|betting|odds|tips|bookmaker|gambl\w*)\b",json.dumps(d),re.I): e.append("banned word")
    if e: print(n,e); bad+=1
print(f"{len(N)-bad}/{len(N)} pass"); sys.exit(1 if bad else 0)
