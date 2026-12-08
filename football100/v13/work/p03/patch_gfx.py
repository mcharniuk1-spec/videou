#!/usr/bin/env python3
"""p03 build lane: suppress the caption word that repeats a hero_word while the hero is on screen (DOT_STYLE section 5).
Run after `build13.py p03 --stage gfxjson` and before gfx_dot/render.sh. Idempotent. build13 --stage video rewrites gfx.json unpatched, so re-run it after the video stage."""
import json, sys
P = "<VIDEO_OPS>/research/football100/v13/work/p03/gfx.json"
g = json.load(open(P)); done = []
heroes = [i for i in g["items"] if i["type"] == "hero_word"]
for hw in heroes:
    word = hw["props"]["hero"].upper()
    if word not in ("PENALTY", "MILD"): continue
    for c in g["captions"]:
        ws = c["text"].split()
        if word in ws and c["t0"] < hw["t"] + hw["len"] and c["t1"] > hw["t"]:
            k = ws.index(word)
            if k == len(ws) - 1:        # word at the end: drop it, keep the lead-in words, shorten the card
                c["text"] = " ".join(ws[:k]); c["t1"] = round(min(c["t1"], c["t0"] + 0.62), 3)
            else:                       # word at the start: drop it, start the card at the next word
                frac = len(ws[0]) / sum(len(w) for w in ws)
                c["text"] = " ".join(ws[1:]); c["t0"] = round(c["t0"] + (c["t1"] - c["t0"]) * max(frac, 0.3), 3)
            if "hi" in c: c["hi"] = [h for h in c["hi"] if h < len(c["text"].split())]
            done.append((word, c["t0"], c["t1"], c["text"]))
json.dump(g, open(P, "w"), indent=1); print("patched", done)
