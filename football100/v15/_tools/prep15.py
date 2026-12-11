#!/usr/bin/env python3
"""prep15.py - v15 scenario story -> buildable story for build15.py (v15/stories_build/<id>.json).

  python3 v15/_tools/prep15.py [v15_01 ...]   (default: all v15/stories/v15_*.json)

Mapping (scenario lane names -> engine names, see v14/gfx_lux/PROPS_LUX.md):
  style.renderer        -> "dot" (build13 DOT path; lux14 is the same renderer with gfx_lux)
  transition blur_to_text -> item blur_type on the line (replaces the line hero: the big type IS the hero), no cover transition
  transition zoom_punch   -> item zoom_punch on the first word (+ hero neon), no cover transition
  transition whip_blur    -> transition whip (dir alternates)
  transition glass_shatter-> transition streak + item zoom_punch (dot colour)
  transition split_move   -> transition card
  dot_wipe/streak/halftone/card stay (only `kind`, `dir` kept)
  hero.at_word            -> hero.trigger_word; key heroes (claim/first story/closer) get sweep, every 3rd neon
  sfx `when` free text    -> at_word / t_offset (rules in when_to_spec)
  closer                  -> word_slam of the closer's `hi` words (max 3), once per video
Writes a report of every mapping to stories_build/<id>.prep.txt.
"""
import json, re, sys, glob, copy
from pathlib import Path

V15 = Path(__file__).resolve().parent.parent
OUT = V15 / "stories_build"; OUT.mkdir(exist_ok=True)
WORD = re.compile(r"[A-Za-zÀ-ÿ0-9'’\-]+")


# hand-tuned big-type texts (story, 1-based line) and closer word slams: (words, anchor word)
BLUR_OVR = {("v15_03", 5): {"text": "CAPTAIN", "kicker": "Under Flick", "accent": "CAPTAIN", "at_word": "captain's"},
            ("v15_04", 3): {"text": "BEATS BREITLING VISA", "kicker": "Forbes 2026", "accent": "VISA", "at_word": "Beats"},
            ("v15_07", 2): {"text": "LORD COE", "kicker": "Task force chief", "accent": "COE", "at_word": "Lord"},
            ("v15_08", 2): {"text": "PHOTO FINISH", "kicker": "Ballon d'Or 2026", "accent": "FINISH", "at_word": "photo"},
            ("v15_09", 2): {"text": "16 FOREIGN", "kicker": "From 2028-29", "accent": "16", "at_word": "sixteen"},
            ("v15_10", 2): {"text": "VILLA v PSG", "kicker": "8 Dec · Champions League", "accent": "PSG", "at_word": "Aston"}}
SLAM = {"v15_01": (["SWITCH OFF", "AT 5-4?"], "switched"), "v15_03": (["MOST", "IMPORTANT?"], "most"),
        "v15_04": (["HAALAND", "CHESS?"], "Haaland"), "v15_05": (["CHANGE", "RESULTS?"], "change"),
        "v15_06": (["LUCKY", "OR", "DESERVED?"], "lucky"), "v15_07": (["STADIUM", "OR", "TEAM?"], "stadium"),
        "v15_08": (["KANE", "OR", "MBAPPÉ?"], "Kane"), "v15_09": (["GOOD", "OR", "BAD?"], "good"),
        "v15_10": (["HONESTY", "GOOD?"], "honesty")}


def words(vo): return WORD.findall(vo)


def nth_spec(vo, target):
    """at_word spec 'word#n' for the first occurrence of `target` (case-insensitive) as a whole token."""
    ws = [w.lower() for w in words(vo)]; t = target.lower()
    if t not in ws: return None
    n = ws[:ws.index(t) + 1].count(t)
    return f"{target}#{n}" if n > 1 else target


def when_to_spec(when, ln, log):
    w = str(when).strip(); vo = ln["vo"]; ws = words(vo)
    m = re.match(r"^(-?\d+(?:\.\d+)?)$", w)
    if m: return {"at_word": 0, "t_offset": -0.02 + float(m.group(1))}
    if w.lower().startswith("at a/b/c"):
        # the option 'A' token after the question mark
        q = vo.find("?"); tail = vo[q + 1:] if q >= 0 else vo
        before = vo[:len(vo) - len(tail)]
        n = sum(1 for x in words(before) if x.lower() == "a") + 1
        return {"at_word": f"A#{n}" if n > 1 else "A", "t_offset": -0.03}
    if w.lower() == "beat start": return {"at_word": 0, "t_offset": -0.25}
    m = re.match(r"reveal\s*(-?\d+(?:\.\d+)?)\s*s", w)
    if m: return {"at_word": 0, "t_offset": float(m.group(1))}
    m = re.match(r"(\d+(?:\.\d+)?)\s*s before line end", w)
    if m: return {"at_word": max(0, len(ws) - 1), "t_offset": -float(m.group(1))}
    m = re.search(r"on '([^']+)'(?:\s*(-?\d+(?:\.\d+)?)\s*s)?", w)
    if m:
        first = words(m.group(1))[0]; spec = nth_spec(vo, first)
        if spec: return {"at_word": spec, "t_offset": float(m.group(2) or 0.0)}
    m = re.match(r"(\d+(?:\.\d+)?)\s*s before", w)
    if m: return {"at_word": 0, "t_offset": max(0.0, 0.9 - float(m.group(1)))}
    if "line start" in w: return {"at_word": 0, "t_offset": 0.0}
    log.append(f"  sfx when '{w}' -> generic at_word 0 +0.45 s (event inside the first shot)")
    return {"at_word": 0, "t_offset": 0.45}


def hero_text_from_hi(ln):
    hi = [h for h in (ln.get("hi") or []) if h]
    return " ".join(hi[:3]).upper() if hi else " ".join(words(ln["vo"])[:3]).upper()


def convert(src):
    s = json.load(open(src)); b = copy.deepcopy(s); log = [f"{s['id']}: {s['title']}"]
    b["style"]["renderer"] = "dot"; b["style"]["lux_variant"] = s["style"].get("variant")
    whip_dir = "left"; n_hero = 0; slam_done = False
    QFIX = {"v15_02": ("BAYERN'S LAST HOME GROUP DEFEAT?", "BAYERN: LAST HOME LOSS"), "v15_05": ("HOW DID THE PANEL VOTE?", "HANDBALL VOTE?")}
    if b.get("quiz") and s["id"] in QFIX:
        b["quiz"]["question"], b["quiz"]["question_short"] = QFIX[s["id"]]; log.append(f"  quiz question shortened -> {QFIX[s['id']][0]}")
    if b.get("quiz"):
        beat = 1
        for ln in b["lines"]:
            r = ln["role"]
            if r == "claim": beat = 1
            elif r == "quiz_q": beat = 2
            elif r == "story": beat = min(7, max(3, beat + 1))
            else: beat = 8
            ln["beat"] = beat
    for i, ln in enumerate(b["lines"]):
        items = ln.setdefault("items", [])
        h = ln.get("hero")
        if h:
            if h.get("at_word") and not h.get("trigger_word"): h["trigger_word"] = h.pop("at_word")
            h.pop("src", None)
            KOVR = {"Years without a UCL win": "UCL win drought", "Prize pool per year (min.)": "Yearly prize pool",
                    "Norway Chess · Chess Mates": "Chess Mates", "Liverpool in the UCL": "Liverpool, UCL",
                    "Games, no clean sheet": "No clean sheet", "Minutes for Saudi U23s": "Saudi U23 minutes", "Saudis on the pitch": "Saudis on pitch"}
            if h.get("kicker") in KOVR: log.append(f"  L{i+1} kicker '{h['kicker']}' -> '{KOVR[h['kicker']]}'"); h["kicker"] = KOVR[h["kicker"]]
            if len(str(h.get("kicker", "")).split()) > 3:
                old = h["kicker"]; h["kicker"] = " ".join(old.split()[:3]).rstrip(",·:;-"); log.append(f"  L{i+1} kicker '{old}' -> '{h['kicker']}'")
            n_hero += 1
            if ln["role"] in ("claim", "closer") or n_hero == 1: h["sweep"] = True
            if n_hero % 3 == 0: h["neon"] = True
        ti = ln.get("transition_in")
        if ti:
            k = ti.get("kind")
            if k == "blur_to_text":
                del ln["transition_in"]
                if h:
                    tw = h.get("trigger_word"); text = h["word"]
                    it = {"type": "blur_type", "len": 2.3, "props": {"text": text, "accent": text.split()[-1], "kicker": h.get("kicker", ""), "sub": h.get("sub", "")}}
                    if tw: it.update({"at_word": tw, "t_offset": -0.1})
                    else: it.update({"at_word": 0, "t_offset": 0.0})
                    items.append(it); del ln["hero"]; log.append(f"  L{i+1} blur_to_text -> blur_type '{text}' (hero replaced)")
                else:
                    o = BLUR_OVR.get((s["id"], i + 1))
                    if o:
                        spec = nth_spec(ln["vo"], words(o["at_word"])[0]) or 0
                        items.append({"type": "blur_type", "at_word": spec, "t_offset": -0.1, "len": 2.3, "props": {k: v for k, v in o.items() if k != "at_word"}}); log.append(f"  L{i+1} blur_to_text -> blur_type '{o['text']}' (hand-tuned)")
                    else:
                        text = hero_text_from_hi(ln)
                        items.append({"type": "blur_type", "at_word": 0, "t_offset": 0.0, "len": 2.2, "props": {"text": text}}); log.append(f"  L{i+1} blur_to_text -> blur_type '{text}' (from hi)")
            elif k == "zoom_punch":
                del ln["transition_in"]
                items.append({"type": "zoom_punch", "at_word": 0, "t_offset": 0.02, "len": 0.4, "props": {"strength": 0.1, "flash": 0.0, "color": "dot"}})
                if h: h["neon"] = True
                log.append(f"  L{i+1} zoom_punch transition -> zoom_punch item (no white flash)")
            elif k == "whip_blur":
                ln["transition_in"] = {"kind": "whip", "dir": whip_dir}; whip_dir = "right" if whip_dir == "left" else "left"; log.append(f"  L{i+1} whip_blur -> whip")
            elif k == "glass_shatter":
                ln["transition_in"] = {"kind": "streak"}
                items.append({"type": "zoom_punch", "at_word": 0, "t_offset": 0.02, "len": 0.4, "props": {"strength": 0.12, "flash": 0.0, "color": "dot"}}); log.append(f"  L{i+1} glass_shatter -> streak + zoom_punch")
            elif k == "split_move":
                ln["transition_in"] = {"kind": "card"}; log.append(f"  L{i+1} split_move -> card")
            elif k in ("dot_wipe", "streak", "halftone", "card", "hourglass", "whip", "iris"):
                ln["transition_in"] = {kk: vv for kk, vv in ti.items() if kk in ("kind", "dir", "anchor", "anchor_out", "theme")}
            else:
                del ln["transition_in"]; log.append(f"  L{i+1} unknown transition '{k}' dropped")
        for fx in ln.get("sfx", []) or []:
            if "at_word" not in fx and "t_offset" not in fx:
                spec = when_to_spec(fx.get("when", "0"), ln, log); fx.update(spec)
            for k in ("when", "purpose"): fx.pop(k, None)
        if ln["role"] == "closer" and not slam_done and s["id"] in SLAM:
            hi, anchor = SLAM[s["id"]]
            if True:
                spec = nth_spec(ln["vo"], anchor)
                if spec:
                    items.append({"type": "word_slam", "at_word": spec, "t_offset": -0.05, "len": 1.9, "props": {"words": hi, "step_s": 0.38, "flash": 0.0}})
                    slam_done = True; log.append(f"  L{i+1} closer word_slam {hi}")
        if not items: ln.pop("items")
    # owner rule "clips never repeat": no loop echo of shot 1 under the closer (own dark plate, clip 99),
    # and the think freeze continues the lock_in shot instead of replaying it
    b["loop_echo"] = False
    for k, ln in enumerate(b["lines"]):
        if ln["role"] == "closer":
            ln["shots"] = [{"clip": "99", "plan": {"source": "generated card plate", "moment": "closer question card", "tc": "gfx"}}]
        if ln["role"] == "think" and k and b["lines"][k - 1]["role"] == "lock_in":
            for sh in ln["shots"]:
                if sh["clip"] == b["lines"][k - 1]["shots"][-1]["clip"]: sh["in_s"] = 1.45
    log.append("  closer -> clip 99 plate, loop_echo off; think continues lock_in at 1.45 s")
    # contact-sheet QC round 1 (2026-12-12): no dead plate seconds, no hook-title/hero collision
    EXTRA = {("v15_03", 9): {"type": "blur_type", "at_word": "Before", "t_offset": -0.1, "len": 2.2, "props": {"text": "BEFORE: 20", "kicker": "Raphinha, pre-Flick", "accent": "20"}},
             ("v15_05", 9): {"type": "blur_type", "at_word": "Timber", "t_offset": -0.1, "len": 2.2, "props": {"text": "TIMBER GOAL 4-1", "kicker": "Panel: should not count", "accent": "4-1"}},
             ("v15_04", 5): {"type": "blur_type", "at_word": "starts", "t_offset": -0.2, "len": 1.9, "props": {"text": "WORLD TOUR 2027", "kicker": "Chess Mates", "accent": "2027"}}}
    for (sid, li), it in EXTRA.items():
        if s["id"] == sid: b["lines"][li].setdefault("items", []).append(it); log.append(f"  L{li+1} + {it['type']} '{it['props']['text']}'")
    if s["id"] == "v15_01": b["lines"][0]["hero"]["trigger_word"] = "Antony"
    if s["id"] == "v15_09":
        b["lines"][2]["hero"] = {"kicker": "XI plus bench", "word": "11+5", "sub": "ESPN · 9 Dec 2026", "dot": "period", "pos": "upper", "len": 2.4, "trigger_word": "eleven"}
    # timing fixes found by the gfxjson validator (2026-12-12)
    for sid, li, what in (("v15_01", 4, "transition_in"), ("v15_04", 4, "hero")):
        if s["id"] == sid and what in b["lines"][li]: b["lines"][li].pop(what); log.append(f"  L{li+1} {what} dropped (validator spacing)")
    for ln in b["lines"]:
        if (ln.get("transition_in") or {}).get("kind") == "streak": ln["transition_in"]["frames"] = 27
    # no two blur_type in a row closer than 6 s is checked by the validator; keep at most 2 per video
    nb = 0
    for ln in b["lines"]:
        keep = []
        for it in ln.get("items", []):
            if it["type"] == "blur_type":
                nb += 1
                if nb > 2: log.append(f"  extra blur_type '{it['props']['text']}' dropped (max 2)"); continue
            keep.append(it)
        if "items" in ln: ln["items"] = keep
    json.dump(b, open(OUT / f"{s['id']}.json", "w"), ensure_ascii=False, indent=1)
    (OUT / f"{s['id']}.prep.txt").write_text("\n".join(log) + "\n")
    return log


if __name__ == "__main__":
    ids = sys.argv[1:] or [Path(p).stem for p in sorted(glob.glob(str(V15 / "stories" / "v15_*.json")))]
    for i in ids:
        print("\n".join(convert(V15 / "stories" / f"{i}.json")))
