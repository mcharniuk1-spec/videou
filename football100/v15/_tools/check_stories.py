#!/usr/bin/env python3
"""Validator for v15 stories (v13 SCHEMA + v14 extensions + v15 rules).

Usage: python3 v15/_tools/check_stories.py [story.json ...]   (default: v15/stories/v15_*.json)
Exit code 0 = no errors (warnings allowed), 1 = errors.

Checks per story: required fields; 115-140 spoken words; duration estimate 48-58 s; quiz rules (A/B/C in the
hook window, think 2.5 s, reveal wording, answer not spoken/shown before the reveal); <= 7 SFX with names and
per-type limits from v14/design_system/SFX_LIBRARY.md; no repeated clip or moment; every hero number has a dated
source URL; publish pack; title dedup against published / unpublished / v13-v14 titles and banned angles.
Batch checks: unique music, unique variant, quiz count ~5, correct-letter spread.
"""
import csv, glob, json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
V15 = os.path.dirname(HERE)
F100 = os.path.dirname(V15)                      # research/football100
VOPS = os.path.dirname(os.path.dirname(F100))    # Video Operations
WPS = 2.65            # words per second, bm_george @1.15 (calibrated on v14 t14_01: 130 words -> 53.9 s)
PIPE_S = 0.55
DUR_MIN, DUR_MAX = 48.0, 58.0
WORDS_MIN, WORDS_MAX = 115, 140

SFX_MAX = {  # v14/design_system/SFX_LIBRARY.md §2 (max per video); 0 = forbidden
    "sub_drop": 2, "impact_hit": 1, "whoosh_soft": 3, "reverse_cymbal": 1, "riser_short": 1, "ui_tick": 3,
    "card_ding": 1, "split_flap": 3, "mech_roll": 3, "clock_tick": 1, "camera_shutter": 2, "stamp_thud": 3,
    "paper_flip": 1, "tape_start": 1, "spray_hiss": 1, "boot_steps": 1, "ball_kick": 1, "net_swish": 1,
    "crowd_swell": 2, "crowd_groan": 1, "chant_bed": 1, "applause": 1, "ref_whistle": 1, "sparkle": 1,
    "heartbeat": 1, "record_scratch": 0, "glitch_zap": 1, "notification_pop": 1, "coins_cash": 0, "cartoon_boing": 0,
}
STOP = set("the a an of in on at to and or is are was were his her their its it this that for with by from then "
           "still now just one two his he she they guess how what why who when which did does do vs v".split())
BANNED = [  # known duplicates (HANDOFF / task brief)
    (r"pusk[aá]s", "Vinícius-after-Puskás already published (VWyiCc129zY)"),
    (r"\b1,?000\b|thousand goals|\bfrom 1,?000\b", "Ronaldo N-goals-from-1,000 done 3+ times"),
    (r"golden shoe", "Mbappé Golden Shoe already published"),
    (r"arsenal[^.]{0,40}penalt|penalt[^.]{0,40}arsenal|shoot-?out", "Arsenal penalties already published"),
]
ROLES = {"claim", "quiz_q", "story", "lock_in", "think", "reveal", "closer"}


def words(text):
    return re.findall(r"[A-Za-zÀ-ÿ0-9'’\-\.,%$£€+]+", (text or "").replace("|", " "))


def norm(text):
    t = (text or "").lower().replace("’", "'")
    t = re.sub(r"[^a-z0-9à-ÿ'+\- ]", " ", t)
    return " " + re.sub(r"\s+", " ", t).strip() + " "


def title_tokens(t):
    t = re.sub(r"[^\w\s]", " ", (t or "").lower())
    return {w for w in t.split() if w not in STOP and len(w) > 1}


def load_titles():
    out = []
    for p, col in [(os.path.join(VOPS, "_github/videou/catalog/performance.csv"), "title"),
                   (os.path.join(VOPS, "_github/videou/catalog/youtube_published.csv"), "title")]:
        if os.path.exists(p):
            for r in csv.DictReader(open(p, encoding="utf-8")):
                out.append(("published", r.get(col, "")))
    inv = os.path.join(F100, "UNPUBLISHED_INVENTORY.md")
    if os.path.exists(inv):
        for m in re.findall(r"\*\*([A-Z0-9][^*]{8,120})\*\*", open(inv, encoding="utf-8").read()):
            out.append(("unpublished", m))
    for d in ("v13", "v14"):
        for p in glob.glob(os.path.join(F100, d, "stories", "*.json")):
            try:
                j = json.load(open(p, encoding="utf-8"))
                out.append((f"{d}-story", j.get("title", "")))
            except Exception:
                pass
    return [(k, t) for k, t in out if t]


def est_duration(story):
    total, timeline = 0.0, []
    for ln in story["lines"]:
        lead, gap = ln.get("lead_s", 0.1), ln.get("gap_s", 0.3)
        if ln.get("role") == "think":
            dur = ln.get("hold_s", 2.5)
        else:
            dur = lead + len(words(ln["vo"])) / WPS + ln["vo"].count("|") * PIPE_S + gap
        timeline.append((ln.get("role"), round(total, 2), round(total + dur, 2)))
        total += dur
    return total, timeline


def check(path, titles):
    E, W = [], []
    s = json.load(open(path, encoding="utf-8"))
    sid = s.get("id", "?")
    for k in ("id", "title", "hook", "status", "news_date", "voice", "music", "style", "lines", "sources", "publish"):
        if k not in s:
            E.append(f"missing field {k}")
    if not re.fullmatch(r"v15_\d\d", sid):
        E.append(f"id {sid} not v15_XX")
    lines = s.get("lines", [])
    for i, ln in enumerate(lines):
        if ln.get("role") not in ROLES:
            E.append(f"line {i}: bad role {ln.get('role')}")
        if not ln.get("shots"):
            E.append(f"line {i}: no shots")
        if ln.get("role") not in ("think", "lock_in", "closer") and not ln.get("hi"):
            W.append(f"line {i} ({ln.get('role')}): no focus words (hi)")
        for h in ln.get("hi", []):
            if norm(h) not in norm(ln["vo"]):
                W.append(f"line {i}: hi '{h}' not in vo")
    if lines and lines[0].get("role") != "claim":
        E.append("first line must be the claim/hook")
    if lines and len(words(lines[0]["vo"])) > 22:
        W.append("hook line > 22 words (hook must land in ~1.5 s: put the key words first)")

    # words + duration
    n_words = sum(len(words(l["vo"])) for l in lines)
    if not WORDS_MIN <= n_words <= WORDS_MAX:
        E.append(f"{n_words} words (need {WORDS_MIN}-{WORDS_MAX})")
    dur, tl = est_duration(s)
    if not DUR_MIN <= dur <= DUR_MAX:
        E.append(f"duration estimate {dur:.1f} s (need {DUR_MIN}-{DUR_MAX})")

    # quiz
    q = s.get("quiz")
    roles = [l.get("role") for l in lines]
    if q:
        keys = [o["key"] for o in q.get("options", [])]
        if keys != ["A", "B", "C"]:
            E.append(f"quiz options must be A,B,C (got {keys})")
        if q.get("correct") not in keys:
            E.append("quiz.correct not among options")
        corr = next((o["text"] for o in q.get("options", []) if o["key"] == q.get("correct")), None)
        if corr is not None and corr != q.get("answer_text"):
            E.append(f"answer_text {q.get('answer_text')} != correct option {corr}")
        if q.get("think_s", 0) < 2.0 or q.get("think_s", 0) > 3.0:
            E.append("think_s must be 2.0-3.0 (target 2.5)")
        for r in ("quiz_q", "lock_in", "think", "reveal"):
            if r not in roles:
                E.append(f"quiz story missing role {r}")
        if all(r in roles for r in ("lock_in", "think", "reveal")):
            a, b, c = roles.index("lock_in"), roles.index("think"), roles.index("reveal")
            if not (a + 1 == b and b + 1 == c):
                E.append("lock_in -> think -> reveal must be consecutive")
            th = lines[b]
            if th.get("vo"):
                E.append("think line must be silent")
            if abs(th.get("hold_s", 0) - 2.5) > 0.05:
                E.append("think hold_s must be 2.5")
            if th.get("sfx"):
                E.append("no SFX in the think pause")
            if not re.match(rf"The answer is {q.get('correct')}\.", lines[c]["vo"]):
                E.append(f"reveal must start 'The answer is {q.get('correct')}.'")
        if "quiz_q" in roles:
            qi = roles.index("quiz_q")
            qv = lines[qi]["vo"]
            if not re.search(r"\bA,.*\bB,.*\bC,", qv):
                E.append("quiz_q must read the options as 'A, ... B, ... C, ...'")
            qrole = next(t for t in tl if t[0] == "quiz_q")
            if qrole[1] > 3.5:
                E.append(f"quiz_q starts at {qrole[1]} s (must start by ~3.5 s)")
            if qrole[2] > 10.5:
                W.append(f"quiz_q ends at {qrole[2]} s (options should be done by ~7-10 s)")
        # answer leak: spoken or shown before the reveal (quiz_q options excluded)
        leaks = [q.get("answer_text", "")] + q.get("answer_spoken", [])
        ri = roles.index("reveal") if "reveal" in roles else len(lines)
        for i, ln in enumerate(lines[:ri]):
            if ln.get("role") == "quiz_q":
                continue
            texts = [ln.get("vo", ""), ln.get("show", "")]
            h = ln.get("hero")
            if h:
                texts += [h.get("word", ""), h.get("kicker", ""), h.get("sub", "")]
            for t in texts:
                for lk in leaks:
                    if lk and norm(lk).strip() and norm(lk) in norm(t):
                        E.append(f"answer leak before reveal: '{lk}' in line {i} ({ln.get('role')})")
        for fld in ("title", "hook"):
            val = s.get(fld) if fld == "title" else (s.get("hook") or {}).get("text", "")
            for lk in leaks:
                if lk and norm(lk) in norm(val):
                    E.append(f"answer leak in {fld}: '{lk}'")
        pin = s.get("publish", {}).get("pinned", "")
        for lk in leaks:
            if lk and norm(lk) in norm(pin):
                E.append("pinned comment leaks the answer")
        if norm(q.get("answer_text", "")) in norm(s.get("publish", {}).get("description", "")):
            E.append("description leaks the answer")
    else:
        for r in ("quiz_q", "lock_in", "think", "reveal"):
            if r in roles:
                E.append(f"non-quiz story has role {r}")

    # SFX
    cues = [(i, c) for i, ln in enumerate(lines) for c in ln.get("sfx", [])]
    if len(cues) > 7:
        E.append(f"{len(cues)} SFX cues (max 7)")
    cnt = {}
    for i, c in cues:
        n = c.get("name")
        if n not in SFX_MAX:
            E.append(f"line {i}: unknown SFX '{n}' (not in SFX_LIBRARY)")
            continue
        cnt[n] = cnt.get(n, 0) + 1
        if not c.get("purpose"):
            W.append(f"line {i}: SFX {n} has no purpose (rule: sound = event in frame)")
        if n == "card_ding" and (not q or lines[i].get("role") != "reveal"):
            E.append(f"line {i}: card_ding only on a quiz reveal")
    for n, k in cnt.items():
        if k > SFX_MAX.get(n, 0):
            E.append(f"SFX {n} used {k}x (max {SFX_MAX.get(n, 0)})")

    # shots: no repeated clip / moment
    seen_clip, seen_moment = {}, {}
    first_clip = lines[0]["shots"][0]["clip"] if lines and lines[0].get("shots") else None
    for i, ln in enumerate(lines):
        for sh in ln.get("shots", []):
            if sh.get("freeze_continue"):
                prev = lines[i - 1]["shots"][-1]["clip"] if i else None
                if sh["clip"] != prev:
                    E.append(f"line {i}: freeze_continue must reuse the previous shot's clip")
                continue
            if sh.get("echo_of_frame1"):
                if sh["clip"] != first_clip:
                    E.append(f"line {i}: loop echo must reuse clip {first_clip}")
                continue
            c = sh.get("clip")
            m = norm((sh.get("plan") or {}).get("moment", ""))
            if not (sh.get("plan") or {}).get("moment"):
                E.append(f"line {i}: shot {c} has no plan.moment")
            if c in seen_clip:
                E.append(f"clip {c} repeated (lines {seen_clip[c]} and {i})")
            if m in seen_moment:
                E.append(f"moment repeated: '{m.strip()}' (lines {seen_moment[m]} and {i})")
            seen_clip[c], seen_moment[m] = i, i

    # sources + hero numbers
    srcs = {x.get("id"): x for x in s.get("sources", [])}
    for x in s.get("sources", []):
        if not str(x.get("url", "")).startswith("http"):
            E.append(f"source {x.get('id')}: no URL")
        if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", str(x.get("date", ""))):
            E.append(f"source {x.get('id')}: bad date {x.get('date')}")
        for k in ("claim", "name"):
            if not x.get(k):
                E.append(f"source {x.get('id')}: missing {k}")
    if sum(1 for x in s.get("sources", []) if x.get("show")) > 2:
        W.append("more than 2 sources flagged show (source card shows max 2)")
    for i, ln in enumerate(lines):
        h = ln.get("hero")
        if not h:
            continue
        if h.get("src") not in srcs:
            E.append(f"line {i}: hero '{h.get('word')}' has no valid src")
        aw = h.get("at_word", "").split("#")[0]
        if aw and norm(aw) not in norm(ln["vo"]):
            E.append(f"line {i}: hero at_word '{aw}' not spoken in this line")
    if q and q.get("answer_source") is None:
        E.append("quiz answer_source missing")

    # music / style
    m = s.get("music", {})
    mp = os.path.join(F100, m.get("file", ""))
    if not os.path.exists(mp):
        E.append(f"music file missing: {m.get('file')}")
    if not m.get("bpm"):
        E.append("music bpm (tempo) not noted")
    if not s.get("style", {}).get("variant") or not s.get("style", {}).get("signature"):
        E.append("style.variant / style.signature missing")

    # publish
    p = s.get("publish", {})
    t = p.get("title", "")
    if len(t) > 70:
        E.append(f"title {len(t)} chars (max 70)")
    if t != s.get("title"):
        W.append("publish.title differs from story title")
    if not re.search(r"\d", t):
        W.append("title has no number")
    for k in ("description", "pinned", "tags"):
        if not p.get(k):
            E.append(f"publish.{k} missing")
    d = p.get("description", "")
    if "Sources:" not in d or "Music:" not in d:
        E.append("description needs 'Sources:' and 'Music:' lines")
    if m.get("attribution_required") and "creativecommons.org/licenses/by/4.0" not in d:
        E.append("CC BY track without attribution in description")
    if "licensed" in d.lower() and "not licensed" not in d.lower() and "licensed under creative commons" not in d.lower():
        W.append("description says 'licensed' about footage?")

    # dedup
    tt = title_tokens(t)
    for kind, other in titles:
        ot = title_tokens(other)
        if not tt or not ot:
            continue
        j = len(tt & ot) / len(tt | ot)
        if j >= 0.5:
            E.append(f"title too close to {kind}: '{other}' (J={j:.2f})")
        elif j >= 0.34:
            W.append(f"title similar to {kind}: '{other}' (J={j:.2f})")
    blob = " ".join([t, s.get("hook", {}).get("text", "")] + [l["vo"] for l in lines])
    for rx, why in BANNED:
        if re.search(rx, blob, re.I):
            E.append(f"banned angle: {why}")
    return s, n_words, dur, E, W


def main():
    paths = sys.argv[1:] or sorted(glob.glob(os.path.join(V15, "stories", "v15_*.json")))
    titles = load_titles()
    print(f"dedup base: {len(titles)} titles (published + unpublished + v13/v14 stories)\n")
    errs, rows, batch = 0, [], []
    for p in paths:
        s, nw, dur, E, W = check(p, titles)
        batch.append(s)
        q = s.get("quiz")
        rows.append((s["id"], nw, dur, "Q-" + q["correct"] if q else "-", len(E), len(W), s["title"]))
        for e in E:
            print(f"  ERROR {s['id']}: {e}")
        for w in W:
            print(f"  warn  {s['id']}: {w}")
        errs += len(E)
    # batch checks
    tracks = [s["music"]["track"] for s in batch]
    if len(set(tracks)) != len(tracks):
        print("  ERROR batch: music tracks repeat"); errs += 1
    vars_ = [s["style"]["variant"] for s in batch]
    if len(set(vars_)) != len(vars_):
        print("  ERROR batch: style variants repeat"); errs += 1
    nq = sum(1 for s in batch if s.get("quiz"))
    letters = [s["quiz"]["correct"] for s in batch if s.get("quiz")]
    if len(batch) == 10 and not 4 <= nq <= 6:
        print(f"  warn  batch: {nq} quiz stories (target ~5)")
    if letters and len(set(letters)) < min(3, len(letters)):
        print(f"  warn  batch: correct letters not spread {letters}")
    ts = [title_tokens(s["title"]) for s in batch]
    for i in range(len(ts)):
        for j in range(i + 1, len(ts)):
            if ts[i] and ts[j] and len(ts[i] & ts[j]) / len(ts[i] | ts[j]) >= 0.5:
                print(f"  ERROR batch: titles {batch[i]['id']} and {batch[j]['id']} too similar"); errs += 1
    print("\nid      words  est_s  quiz  err warn  title")
    for r in rows:
        print(f"{r[0]:7} {r[1]:5}  {r[2]:5.1f}  {r[3]:4}  {r[4]:3} {r[5]:4}  {r[6]}")
    print(f"\nquiz stories: {nq}, correct letters: {letters}, unique tracks: {len(set(tracks))}")
    print("RESULT:", "PASS" if errs == 0 else f"FAIL ({errs} errors)")
    sys.exit(1 if errs else 0)


if __name__ == "__main__":
    main()
