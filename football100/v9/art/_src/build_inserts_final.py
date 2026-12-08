#!/usr/bin/env python3
"""Denser real-footage cut lists for 028, 059, 010 (2026-11-29). Overwrites their inserts.json, then run realcut.py.
Do NOT run build_inserts.py for these three afterwards. Entry: (line, start offset in line, source, ss, dur)."""
import json, os
from pathlib import Path
ART = Path(__file__).resolve().parents[1]; H = ART.parents[1]; INS = ART / "inserts"
CUTS = {
 "028": [(1,.3,"c4",1.2,2.0),(1,2.3,"c0",8.0,1.5),(2,.3,"c0",4.2,2.0),(2,2.3,"c2",10.8,2.4),(3,.3,"c2",0.8,3.0),(3,3.3,"c2",6.4,3.0),
         (4,.3,"c4",4.6,2.2),(4,2.5,"c1",2.0,2.5),(5,.3,"w02",0,3.0),(6,.5,"w01",0,3.0),(7,.5,"c0",2.4,2.0),(7,2.5,"c4",1.4,2.0)],
 "059": [(1,.3,"c1",4.2,2.4),(1,2.7,"c1",10.5,2.3),(2,.4,"c2",4.0,2.6),(2,3.0,"c1",0.0,1.6),(3,.3,"c0",3.0,3.0),(4,.3,"c1",9.0,2.0),
         (4,2.3,"c4",1.0,3.0),(5,.3,"c3",9.6,3.0),(6,.3,"c2",0.0,3.0),(7,.5,"c4",7.0,3.0),(7,3.5,"c1",12.0,1.8)],
 "010": [(1,.3,"c1",6.6,2.2),(1,2.5,"c3",12.6,1.3),(2,.5,"w04",0,3.0),(3,.3,"c1",8.6,2.2),(3,2.5,"c0",1.0,3.0),(4,.3,"c2",1.6,2.4),
         (4,2.7,"c3",8.0,2.8),(5,.3,"c4",1.4,2.2),(5,2.5,"c4",6.4,2.0),(6,.5,"w03",0,3.0),(7,.5,"c1",12.9,1.0),(7,1.5,"c3",12.6,1.4)],
}
DL = {(m["no"], f"w{m['i']:02d}"): m for m in json.load(open(INS / "downloaded.json")) if m.get("ok")}
for n, cuts in CUTS.items():
    e0 = json.load(open(ART / "exports/edl" / f"{n}_master.json"))["voice_edits"][0]; shift = e0["out"] - e0["src0"]
    v = json.load(open(H / "v9/voice" / f"{n}.json")); items = []; end = 0
    for line, off, key, ss, dur in cuts:
        a, b = v["line_starts"][line-1] + shift, v["line_ends"][line-1] + shift
        at = max(round((a + off) * 24) / 24, end); d = round(min(dur, b - at + .2, 14 - ss if key[0] == "c" else dur) * 24) / 24
        if d < .8: continue
        end = at + d + 1/24
        if key[0] == "c":
            link = INS / n / f"{key}.mp4"
            if not link.exists(): os.symlink(os.path.relpath(H / "footage" / n / f"{key}.mp4", INS / n), link)
            items.append(dict(file=f"{key}.mp4", at=at, dur=d, ss=ss, line=line, crop="1080:730:0:595", third_party=True,
                              credit="Footage: rights holders", licence="none held (third-party excerpt)", source=f"footage/{n}/{key}.mp4"))
        else:
            m = DL[(n, key)]
            items.append(dict(file=str(Path(m["file"]).relative_to(n)), at=at, dur=d, ss=0, line=line,
                              credit=f"Photo: {m['author']} / {m['license']}", licence=m["license"], source=m["source"]))
    json.dump(items, open(INS / n / "inserts.json", "w"), indent=1)
    print(n, len(items), "cuts", round(sum(i["dur"] for i in items), 1), "s")
