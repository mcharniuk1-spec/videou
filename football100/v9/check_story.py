#!/usr/bin/env python3
import json, os, re, sys
H = os.path.dirname(os.path.abspath(__file__))
SFX = {"whistle_short","whistle_full_time","ball_kick","net_swish","post_hit","crowd_roar","crowd_groan","crowd_chant","applause","boot_steps_tunnel"}
CTA = "Football news, deep analysis and forecasts at aboutfootball dot UK."
def check(n):
    e = []; J = json.load(open(f"{H}/story/{n}.json")); B = J["beats"]
    ids = {c["id"] for c in J["cast"]}; locs = {l["id"] for l in J["locations"]}
    if not 3 <= len(ids) <= 5: e.append("cast must be 3-5")
    if len(B) != 8: return e + ["need 8 beats"]
    wc = [len(b["vo"].split()) for b in B[:7]]
    if any(not 9 <= w <= 20 for w in wc): e.append(f"beat word counts {wc} outside 9-20")
    if not 85 <= sum(wc) <= 115: e.append(f"total words {sum(wc)} outside 85-115")
    if B[7]["vo"] != CTA or "scene" in B[7]: e.append("beat 8 must be the exact CTA without scene")
    for b in B:
        if re.search(r"\b(bet|bets|betting|tips|odds|bookmaker|today|yesterday|tonight|this week|next week)\b", b["vo"] + " " + b.get("card", ""), re.I): e.append(f"beat {b['n']} banned word")
        if re.search(r"\d", b["vo"]): e.append(f"beat {b['n']} has digits in vo")
        if not 1 <= len(b.get("card", "").split()) <= 5: e.append(f"beat {b['n']} card length")
    for b in B[:7]:
        s = b["scene"]
        if s["location"] not in locs: e.append(f"beat {b['n']} unknown location")
        if not 3 <= len(s["shots"]) <= 4: e.append(f"beat {b['n']} needs 3-4 shots")
        for sh in s["shots"]:
            for k in ("k","framing","chars","action_start","action_mid","action_end","expression","camera","on_screen_text"):
                if k not in sh: e.append(f"beat {b['n']} shot missing {k}")
            if set(sh.get("chars", [])) - ids: e.append(f"beat {b['n']} unknown char {set(sh['chars']) - ids}")
            if len(sh.get("on_screen_text", "").split()) > 5: e.append(f"beat {b['n']} on-screen text > 5 words")
        if len(s.get("sfx", [])) > 2 or any(x["name"] not in SFX for x in s.get("sfx", [])): e.append(f"beat {b['n']} sfx invalid")
    return e
bad = 0
for n in sys.argv[1:]:
    try: e = check(n)
    except Exception as ex: e = [repr(ex)]
    print(n, "OK" if not e else "; ".join(e)); bad += bool(e)
sys.exit(1 if bad else 0)
