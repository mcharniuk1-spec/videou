#!/usr/bin/env python3
"""Build the v8 Codex pack for 079, 091, 096, 097: plan.json (style SITCOM-YELLOW), plan/NNN.md (current narration, anim8 paths)."""
import json, re, os
H = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); IDS = ["079", "091", "096", "097"]
P2 = json.load(open(f"{H}/codex/v2/plan.json")); out = {}
for n in IDS:
    p = json.loads(json.dumps(P2[n])); old = p["style"]; p["style"] = "SITCOM-YELLOW"; p["style_prev"] = old
    for s in p["sequences"]: s["style"] = "SITCOM-YELLOW"
    p["out_dir"] = f"anim8/{n}"; out[n] = p
    S = json.load(open(f"{H}/scripts/{n}.json")); L = S["lines"]
    md = open(f"{H}/codex/v2/plan/{n}.md", encoding="utf-8").read()
    md = md.replace(f"anim/{n}/", f"anim8/{n}/").replace(f"`anim/{n}", f"`anim8/{n}")
    md = re.sub(r"Style label: \*\*[A-Z\-]+\*\*", f"Style label: **SITCOM-YELLOW** (v8 restyle; the v2 label was {old})", md)
    def rep(m):
        i = int(m.group(1)); return f"{i}. [{m.group(2)}] {L[i]['vo']}  (card: {L[i].get('card')})" if i < len(L) else m.group(0)
    md = re.sub(r"^(\d+)\. \[\s*([\d.]+s)\] .*$", rep, md, flags=re.M)
    md = md.replace(" | Match news and predictions", "")
    md = md.replace("(frames are drawn by you)", "")
    hdr = ("> **v8 restyle.** Redraw every sequence of this video in SITCOM-YELLOW (classic yellow-skinned prime-time TV sitcom cartoon, 24 drawings per second). "
           "Where a brief below says cut-paper, cardboard, cutout, stick figure, shonen or anime, keep the story beat but draw it with SITCOM-YELLOW characters and props. "
           "Safety notes from the script editor: " + str(S.get("notes", ""))[:900] + "\n\n")
    md = md.replace("\n", "\n\n" + hdr, 1) if False else md.split("\n", 1)[0] + "\n\n" + hdr + md.split("\n", 1)[1]
    open(f"{H}/codex/v8/plan/{n}.md", "w", encoding="utf-8").write(md)
json.dump(out, open(f"{H}/codex/v8/plan.json", "w"), indent=1, ensure_ascii=False)
tot = sum(s["frames"] for v in out.values() for s in v["sequences"]); print("videos", len(out), "sequences", sum(len(v["sequences"]) for v in out.values()), "frames", tot, "=", round(tot / 24, 1), "s")
