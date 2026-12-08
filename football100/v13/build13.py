#!/usr/bin/env python3
"""build13.py - v13 assembler (pure ffmpeg + numpy; no Palmier needed).

  python3 v13/build13.py <story id | story.json> [--stage gfxjson|audio|video|all] [--validate]
        [--story PATH] [--work DIR] [--voice-dir DIR] [--out-dir DIR] [--cover-t S] [--crf N] [--preset P]
        [--no-upload] [--require-gfx] [--no-drift] [--no-beat-snap]

Stages (schema in v13/SCHEMA.md):
  gfxjson  -> <work>/gfx.json (contract shared with the gfx lane) + <work>/timeline.json (line times, shot plan, cut list)
  audio    -> <work>/mix.wav  (48 kHz stereo 24-bit, voice + ducked music + <=2 SFX, loudnorm -14 LUFS / -1.5 dBTP)
              <work>/stems/{voice,music,sfx}.wav (pre-loudnorm) and <work>/mix.json (levels + ratios). Palmier assemblies reuse mix.wav.
  video    -> <out>/<id>-v13.mp4 (master), <id>-v13-upload.mp4 (<= 9.4 MB), <id>-first-frame.png, qc.json
Heavy encodes go through v13/tools/slot.sh heavy 3 -- .
"""
from __future__ import annotations
import argparse, datetime, difflib, json, math, os, re, subprocess, sys, time
from pathlib import Path
import numpy as np

HERE = Path(__file__).resolve().parent            # .../football100/v13
ROOT = HERE.parent
sys.path.insert(0, str(HERE / "tools"))
import tts_respell as TR                          # display spellings (captions/.srt) + ASR aliases of TTS-only respellings
FPS = 30; SR = 48000; W, H = 1080, 1920
SLOT = HERE / "tools" / "slot.sh"
STATUS_TAGS = {"CONFIRMED", "OFFICIAL", "REPORTED", "RUMOUR", "MARKET"}
ITEM_TYPES = {"scorebug", "goal_banner", "player_tag", "stat_row", "prob_bars", "rumour_card", "transfer_card", "rating_badge", "lower_third", "hook_title", "source_card", "end_card",
              "transition", "hero_word", "interlude", "frame_furniture", "ball_marker", "quiz_card"}
ROLES = {"claim", "quiz_q", "story", "lock_in", "think", "reveal", "closer"}
TKIND_FRAMES = {"dot_wipe": 18, "hourglass": 30, "halftone": 24, "streak": 18, "card": 16}     # even frame counts: cut = t + len/2 lands on a frame
DOT_GFX = HERE / "gfx_dot"
TRANSITIONS = {"cut": None, "dissolve": "fade", "dip": "fadeblack"}
EVENT_PRIO = {"goal": 5, "strike": 4, "save": 3, "card": 2, "celebration": 2, "talk": 1}
# mix constants (spec)
MUSIC_SPEECH_DB, MUSIC_GAP_DB = -10.0, -4.0       # music RMS relative to voice RMS: under speech / in pauses
DUCK_ATTACK, DUCK_RELEASE = 0.09, 0.40            # time constants (s): >= 80 ms attack, >= 350 ms release
MUSIC_FADE_IN, MUSIC_FADE_OUT = 0.4, 1.8
LUFS, TP = -14.0, -1.5
DING_DEFAULT_DB, DING_MAX_DB, DING_CLEAR_S = -16.0, -14.0, 0.12   # card-ding gain rel. voice RMS (default / loudest allowed), attack end before the reveal onset
SFX_BANK = {   # name -> (file relative to ROOT, start s, max len s, fade-in s, fade-out s, reverse)   real recordings only (Mixkit SFX licence, see v9/sfx/LICENSE.md)
    "kick": ("v9/sfx/ball_kick.mp3", 0, 1.0, .001, .25, False), "post": ("v9/sfx/post_hit.mp3", 0, 1.5, .001, .3, False),
    "net": ("v9/sfx/net_swish.mp3", 0, 1.2, .001, .15, False), "cheer": ("v9/sfx/crowd_roar.mp3", 0, 2.8, .25, .9, False),
    "swell": ("v9/sfx/crowd_roar.mp3", 0, 1.5, .6, .02, True), "applause": ("v9/sfx/applause.mp3", 0, 2.2, .05, .8, False),
    "chant": ("v9/sfx/crowd_chant.mp3", 0, 2.5, .15, .8, False), "groan": ("v9/sfx/crowd_groan.mp3", 0, 2.2, .2, .8, False),
    "steps": ("v9/sfx/boot_steps_tunnel.mp3", 0, 2.0, .05, .5, False),
    "ding": ("v13/music/sfx/card-ding.wav", 0, 1.6, .001, .6, False), "whoosh": ("v13/music/sfx/stadium-whoosh.wav", 0, 1.2, .01, .3, False), "bass": ("v13/music/sfx/bass-hit-deep.wav", 0, 1.2, .001, .4, False),
    "thud": ("v13/music/sfx/ball-strike-thud.wav", 0, 0.9, .001, .2, False)}


def log(*a): print(*a, flush=True)


# ====================================================================== generic helpers
def sh(cmd, check=True):
    p = subprocess.run([str(c) for c in cmd], capture_output=True, text=True)
    if check and p.returncode: raise RuntimeError(f"{cmd[0]} failed ({p.returncode}): {p.stderr[-1800:]}")
    return p


def heavy(cmd):
    """Run a heavy ffmpeg job through the machine-wide semaphore."""
    return sh([SLOT, "heavy", "3", "--", *cmd])


def probe(path):
    return json.loads(sh(["ffprobe", "-v", "error", "-show_streams", "-show_format", "-of", "json", path]).stdout)


def load_audio(path, ss=0.0, dur=None, ch=2):
    cmd = ["ffmpeg", "-v", "error", "-nostdin"] + (["-ss", f"{ss}"] if ss else []) + ["-i", str(path)] + (["-t", f"{dur}"] if dur else []) + ["-f", "f32le", "-ac", str(ch), "-ar", str(SR), "-"]
    raw = subprocess.check_output(cmd)
    return np.frombuffer(raw, np.float32).reshape(-1, ch).copy()


def write_wav(path, x, subtype="pcm_s24le"):
    p = subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", str(x.shape[1]), "-i", "-", "-c:a", subtype, str(path)], input=x.astype(np.float32).tobytes(), capture_output=True)
    if p.returncode: raise RuntimeError(p.stderr.decode()[-800:])


def ebur(path):
    """-> dict(I, LRA, TP) from ffmpeg ebur128 (true peak)."""
    e = sh(["ffmpeg", "-hide_banner", "-nostats", "-nostdin", "-i", path, "-af", "ebur128=peak=true", "-vn", "-f", "null", "-"], check=False).stderr
    s = e[e.rfind("Summary:"):]
    g = lambda pat: (float(re.search(pat, s).group(1)) if re.search(pat, s) else None)
    return {"I": g(r"I:\s+(-?[\d.]+) LUFS"), "LRA": g(r"LRA:\s+(-?[\d.]+) LU"), "TP": g(r"Peak:\s+(-?[\d.]+) dBFS")}


def norm_key(w): return re.sub(r"[^a-z0-9]", "", TR.fold(w).lower())


MONTHS_T = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]


def fmt_date(d):
    """'2026-12-03' | date -> '3 Dec 2026'. Anything that is not ISO is returned unchanged (already human text)."""
    if isinstance(d, (datetime.date, datetime.datetime)): d = d.isoformat()[:10]
    try: x = datetime.date.fromisoformat(str(d)[:10]) if re.fullmatch(r"\d{4}-\d{2}-\d{2}", str(d)[:10]) and len(str(d)) <= 10 else None
    except ValueError: x = None
    return f"{x.day} {MONTHS_T[x.month - 1]} {x.year}" if x else str(d)


def hook_text(story):
    h = story.get("hook")
    return h.get("text", story.get("title", "")) if isinstance(h, dict) else str(h or "")


def hook_source(story):
    """Source + PUBLICATION date for the hook_title sub line (never news_date).
    Priority: story.hook {source,date} (or story.hook_source) > sources[i] with hook:true > sources[0] (its own date)."""
    h = story.get("hook") if isinstance(story.get("hook"), dict) else (story.get("hook_source") if isinstance(story.get("hook_source"), dict) else None)
    srcs = story.get("sources") or []
    if h and (h.get("source") or h.get("name")):
        return {"source": h.get("source") or h.get("name"), "date": fmt_date(h.get("date", "")), "from": "story.hook"}
    flagged = [x for x in srcs if x.get("hook")]
    s0 = flagged[0] if flagged else (srcs[0] if srcs else {})
    return {"source": s0.get("name", ""), "date": fmt_date(s0.get("date", "")), "from": "sources[hook]" if flagged else "sources[0]"}


# ====================================================================== story + validation
def resolve(arg, story_opt=None, work_opt=None, voice_opt=None, out_opt=None):
    p = Path(story_opt or arg)
    if story_opt is None and not (arg.endswith(".json") or "/" in arg): p = HERE / "stories" / f"{arg}.json"
    story = json.load(open(p))
    sid = story["id"]
    return {"story": story, "story_path": p, "id": sid, "work": Path(work_opt) if work_opt else HERE / "work" / sid,
            "voice": Path(voice_opt) if voice_opt else HERE / "voice", "out": Path(out_opt) if out_opt else HERE / "out" / sid}


def validate_story(s, today=None):
    err, warn = [], []
    today = today or datetime.date.today()
    for k in ("id", "title", "hook", "status", "news_date", "music", "lines", "sources"):
        if k not in s: err.append(f"missing top-level '{k}'")
    if not re.fullmatch(r"[A-Za-z0-9_\-]+", str(s.get("id", ""))): err.append("id must match [A-Za-z0-9_-]+")
    st = s.get("status", {})
    if st.get("tag") not in STATUS_TAGS: err.append(f"status.tag must be one of {sorted(STATUS_TAGS)}")
    if "color" not in st: warn.append("status.color missing (gfx lane will use its default for the tag)")
    try:
        d = datetime.date.fromisoformat(s.get("news_date", ""))
        if (today - d).days > 7: warn.append(f"news_date {d} is {(today - d).days} days old (brief: <= 7 days)")
        if d > today: warn.append("news_date is in the future")
    except ValueError: err.append("news_date must be YYYY-MM-DD")
    m = s.get("music", {})
    if not m.get("track"): err.append("music.track missing")
    if "level" in m and not isinstance(m["level"], (int, float)): err.append("music.level must be a number (dB offset, default 0)")
    lines = s.get("lines", [])
    if not lines: err.append("lines is empty")
    nsfx = 0
    for i, ln in enumerate(lines, 1):
        p = f"lines[{i}]"
        role = ln.get("role", "story")
        if role not in ROLES: err.append(f"{p}.role '{role}' not in {sorted(ROLES)}")
        if role == "think":
            if str(ln.get("vo", "")).strip(): err.append(f"{p}: think line must have vo '' (silence)")
            if not (isinstance(ln.get("hold_s"), (int, float)) and 2.0 <= ln["hold_s"] <= 3.0): err.append(f"{p}.hold_s must be 2.0-3.0 for a think line")
        elif not str(ln.get("vo", "")).strip(): err.append(f"{p}.vo empty")
        if "transition_in" in ln:
            ti = ln["transition_in"]
            if i == 1: err.append(f"{p}.transition_in not allowed on the first line")
            if ti.get("kind") not in TKIND_FRAMES: err.append(f"{p}.transition_in.kind must be one of {sorted(TKIND_FRAMES)}")
        if "hero" in ln:
            h = ln["hero"]
            if not h.get("word"): err.append(f"{p}.hero.word missing")
            if len(str(h.get("kicker", "")).split()) > 3: err.append(f"{p}.hero.kicker over 3 words")
        if "beat" in ln and not (isinstance(ln["beat"], int) and 1 <= ln["beat"] <= 8): err.append(f"{p}.beat must be 1..8")
        for sent in re.split(r"(?<=[.!?])\s+", str(ln.get("vo", ""))):
            if len(sent.split()) > 24: warn.append(f"{p}: sentence over 24 words ('{sent[:40]}...') - storytelling wants short sentences")
        shots = ln.get("shots")
        if not shots: err.append(f"{p}.shots missing/empty")
        for j, sh_ in enumerate(shots or [], 1):
            q = f"{p}.shots[{j}]"
            if not re.fullmatch(r"\d+", str(sh_.get("clip", ""))): err.append(f"{q}.clip must be a numeric clip id string like '03'")
            if "dur_s" in sh_ and not (isinstance(sh_["dur_s"], (int, float)) and sh_["dur_s"] > 0): err.append(f"{q}.dur_s must be > 0")
            if sh_.get("hold", "freeze_last_s") not in ("freeze_last_s",): err.append(f"{q}.hold must be 'freeze_last_s'")
            if sh_.get("into", "cut") not in TRANSITIONS: err.append(f"{q}.into must be one of {sorted(TRANSITIONS)}")
        for j, it in enumerate(ln.get("items", []) or [], 1):
            q = f"{p}.items[{j}]"
            if it.get("type") not in ITEM_TYPES: err.append(f"{q}.type '{it.get('type')}' not in {sorted(ITEM_TYPES)}")
            if not (isinstance(it.get("len"), (int, float)) and it["len"] > 0): err.append(f"{q}.len must be > 0")
            if "t_offset" not in it and "at_word" not in it: err.append(f"{q} needs t_offset or at_word")
            if not isinstance(it.get("props", {}), dict): err.append(f"{q}.props must be an object")
        for j, fx in enumerate(ln.get("sfx", []) or [], 1):
            nsfx += 1
            if fx.get("name") not in SFX_BANK: err.append(f"{p}.sfx[{j}].name '{fx.get('name')}' not in {sorted(SFX_BANK)}")
            if "t_offset" not in fx and "at_word" not in fx: err.append(f"{p}.sfx[{j}] needs t_offset or at_word")
        if "hi" in ln and not isinstance(ln["hi"], list): err.append(f"{p}.hi must be a list of words")
    if nsfx > 2: err.append(f"{nsfx} SFX in the story; the maximum is 2 per video")
    q = s.get("quiz")
    if q:
        roles = [ln.get("role", "story") for ln in lines]
        for need in ("claim", "quiz_q", "think", "reveal"):
            if roles.count(need) != 1: err.append(f"quiz story needs exactly one '{need}' line (found {roles.count(need)})")
        if "think" in roles and "lock_in" in roles and roles.index("lock_in") + 1 != roles.index("think"): err.append("lock_in must come right before think")
        if "think" in roles and "reveal" in roles and roles.index("reveal") != roles.index("think") + 1: err.append("reveal must come right after think")
        opts = q.get("options", [])
        if [o.get("key") for o in opts] != ["A", "B", "C"]: err.append("quiz.options must be exactly A,B,C")
        for o in opts:
            if len(str(o.get("text", ""))) > 18 or len(str(o.get("text", "")).split()) > 4: err.append(f"quiz option '{o.get('text')}' over 18 chars / 4 words")
        if q.get("correct") not in ("A", "B", "C"): err.append("quiz.correct must be A, B or C")
        for k in ("question", "question_short", "answer_text", "answer_source"):
            if not q.get(k): err.append(f"quiz.{k} missing")
        if len(str(q.get("question", "")).split()) > 6: err.append("quiz.question over 6 words")
        if len(str(q.get("question_short", ""))) > 22: err.append("quiz.question_short over 22 chars")
        if len(set(norm_key(o.get("text", "")) for o in opts)) < 3: err.append("quiz options not distinct")
        # answer must not be spoken before the reveal line
        ans = norm_key(str(q.get("answer_text", "")))
        if ans and "reveal" in roles:
            ri = roles.index("reveal")
            for li, ln in enumerate(lines[:ri]):
                if ln.get("role") in ("story", "claim", "lock_in", "closer") and ans in norm_key(str(ln.get("vo", ""))): warn.append(f"lines[{li + 1}] speaks the answer '{q.get('answer_text')}' before the reveal - check it does not give the answer away")
        words = sum(len(str(ln.get("vo", "")).split()) for ln in lines)
        if not 105 <= words <= 140: warn.append(f"spoken words {words} (quiz spec 115-135)")
        if not s.get("topic"): warn.append("story.topic missing (header right shows it)")
        if any(ln.get("beat") is None for ln in lines): err.append("every line needs 'beat' (1..8) in a quiz story")
        elif sorted({ln["beat"] for ln in lines}) != list(range(1, 9)): warn.append("beats used are not exactly 1..8")
    for j, so in enumerate(s.get("sources", []) or [], 1):
        for k in ("claim", "url", "name", "date"):
            if not so.get(k): err.append(f"sources[{j}].{k} missing")
    if not s.get("footage_credits"): warn.append("footage_credits empty")
    return err, warn


# ====================================================================== voice / clips / music inputs
def load_voice(R):
    jp = R["voice"] / f"{R['id']}.json"
    v = json.load(open(jp))
    v["wavs"] = [R["voice"] / f"{R['id']}_{i}.wav" for i in range(1, len(v["durs"]) + 1)]
    for w in v["wavs"]:
        if not w.exists(): raise FileNotFoundError(w)
    return v


def apply_display_vo(story, voice):
    """voice13 may reword a line for the voice AND the display (reveal "It's X" -> "The answer is X", tools/tts_respell.py).
    The voice json carries the reworded text in display_vo[i]; use it in memory for alignment, captions, .srt and publish so the
    picture matches the words. at_word anchors on the replaced "It's" move to token 0. Old voice files (no display_vo) are untouched."""
    out = []
    for i, dv in enumerate(voice.get("display_vo") or []):
        if not dv or i >= len(story["lines"]): continue
        ln = story["lines"][i]
        if ln.get("vo") == dv: continue
        out.append(f"line {i + 1}: {ln.get('vo', '')[:40]!r} -> {dv[:40]!r}")
        ln["vo"] = dv
        for fx in ln.get("sfx", []) or []:
            if isinstance(fx.get("at_word"), str) and norm_key(fx["at_word"]) in ("its", "it"): fx["at_word"] = 0
    return out


def clip_info(clips_dir, cid):
    mp4 = clips_dir / f"{cid}.mp4"
    if not mp4.exists(): raise FileNotFoundError(f"prepped clip missing: {mp4}")
    pr = probe(mp4); vs = [s for s in pr["streams"] if s["codec_type"] == "video"][0]
    fr = eval(vs["r_frame_rate"]); dur = float(vs.get("duration") or pr["format"]["duration"])
    nb = int(vs.get("nb_frames") or round(dur * fr))
    side = {}
    sj = clips_dir / f"{cid}.json"
    if sj.exists(): side = json.load(open(sj))
    return {"id": cid, "path": mp4, "w": vs["width"], "h": vs["height"], "fps": fr, "C": nb / FPS, "nb": nb, "events": side.get("events", []) or [],
            "track": side.get("subject_track", []) or [], "subject": side.get("subject"), "side": side}


def find_music(track):
    for d in (HERE / "music", ROOT / "v3" / "music"):
        for ext in (".mp3", ".wav", ".m4a", ".flac", ".ogg", ".opus"):
            for p in [d / f"{track}{ext}", *sorted(d.glob(f"*/{track}{ext}"))]:
                if p.exists(): return p
    raise FileNotFoundError(f"music track '{track}' not found in v13/music or v3/music")


def load_beats(track, path=None):
    """Optional v13/music/music.json. Tolerated shapes: {"<track>": {...}} | {"tracks": {...} or [...]} | [ {...,"track"|"id"|"name":...} ].
    Entry fields: beats | beat_times | downbeats (seconds in the music file). Returns sorted np.array or None."""
    for pp in ([Path(path)] if path else [HERE / "music" / "music.json", HERE / "music" / "dot_music.json"]):
        b = _load_beats_from(track, pp)
        if b is not None: return b
    return None


def _load_beats_from(track, p):
    if not p.exists(): return None
    try: j = json.load(open(p))
    except Exception: return None
    cands = []
    if isinstance(j, dict):
        if track in j: cands.append(j[track])
        tr = j.get("tracks")
        if isinstance(tr, dict) and track in tr: cands.append(tr[track])
        if isinstance(tr, list): cands += tr
    elif isinstance(j, list): cands += j
    for e in cands:
        if isinstance(e, dict) and (str(e.get("track") or e.get("id") or e.get("name") or e.get("file") or track).split("/")[-1].rsplit(".", 1)[0] == track):
            b = e.get("beats") or e.get("beat_times") or e.get("downbeats")
            if b: return np.array(sorted(float(x) for x in b))
            if e.get("bpm") and e.get("beat_offset_s") is not None:
                per = 60.0 / float(e["bpm"]); return float(e["beat_offset_s"]) + per * np.arange(0, int(200 / per))
    return None


# ====================================================================== alignment of script tokens to Whisper word times
_ALIASES = None


def asr_alias_pass(aw):
    """Rewrite Whisper words that are the TTS respelling (or a known mis-hearing) of a display name back to the display token keys,
    so a respelt name still aligns 1:1 with the script token(s) of the story vo (tools/tts_respell.py)."""
    global _ALIASES
    if _ALIASES is None: _ALIASES = TR.asr_aliases()
    out = []; i = 0
    while i < len(aw):
        hit = None
        for L in (3, 2, 1):
            if i + L <= len(aw):
                k = "".join(a[0] for a in aw[i:i + L])
                if k in _ALIASES and _ALIASES[k] != [a[0] for a in aw[i:i + L]]: hit = (L, _ALIASES[k]); break
        if hit:
            L, dk = hit; t0 = aw[i][1]; t1 = aw[i + L - 1][2]
            for q, kk in enumerate(dk): out.append((kk, t0 + (t1 - t0) * q / len(dk), t0 + (t1 - t0) * (q + 1) / len(dk)))
            i += L
        else: out.append(aw[i]); i += 1
    return out


def line_tokens(vo, words, dur):
    """-> list of {text, key, s, e} (voice-relative seconds) for the whitespace tokens of the script text."""
    toks = [t for t in vo.split() if norm_key(t)]
    keys = [norm_key(t) for t in toks]
    aw = asr_alias_pass([(norm_key(w[0]), w[1], w[2]) for w in words if norm_key(w[0])])
    n = len(toks); S = [None] * n; E = [None] * n
    if not aw:
        tot = sum(len(k) for k in keys) or 1; c = 0
        for i, k in enumerate(keys): S[i] = dur * c / tot; c += len(k); E[i] = dur * c / tot
    else:
        sm = difflib.SequenceMatcher(None, keys, [a[0] for a in aw], autojunk=False)
        def spread(i1, i2, t0, t1):
            w = [max(1, len(keys[i])) for i in range(i1, i2)]; tot = sum(w); c = 0
            for i, ww in zip(range(i1, i2), w): S[i] = t0 + (t1 - t0) * c / tot; c += ww; E[i] = t0 + (t1 - t0) * c / tot
        for op, i1, i2, j1, j2 in sm.get_opcodes():
            if op == "equal":
                for d in range(i2 - i1): S[i1 + d] = aw[j1 + d][1]; E[i1 + d] = aw[j1 + d][2]
            elif op == "replace": spread(i1, i2, aw[j1][1], aw[j2 - 1][2])
        for op, i1, i2, j1, j2 in sm.get_opcodes():          # tokens the ASR did not hear: squeeze between neighbours
            if op == "delete":
                t0 = E[i1 - 1] if i1 > 0 and E[i1 - 1] is not None else 0.0
                nxt = next((S[k] for k in range(i2, n) if S[k] is not None), dur)
                spread(i1, i2, t0, max(nxt, t0 + 0.06 * (i2 - i1)))
    return [{"text": t, "key": k, "s": float(S[i]), "e": float(E[i])} for i, (t, k) in enumerate(zip(toks, keys))]


FUNC = {"the", "a", "an", "of", "to", "in", "and", "for", "with", "at", "on", "by", "but", "or", "as", "than", "that", "his", "her", "their", "is", "was"}
UNIT_NEXT = {"percent", "%", "million", "billion", "thousand", "goals", "games", "points", "years", "days", "pounds", "euros", "dollars", "to"}
NUMW = {"zero", "nil", "oh", "one", "two", "three", "four", "five", "six", "seven", "eight", "nine", "ten", "eleven", "twelve", "thirteen", "fourteen", "fifteen",
        "sixteen", "seventeen", "eighteen", "nineteen", "twenty", "thirty", "forty", "fifty", "sixty", "seventy", "eighty", "ninety", "hundred", "thousand",
        "million", "billion", "point", "first", "second", "third", "fourth", "fifth", "sixth", "seventh", "eighth", "ninth", "tenth", "eleventh", "twelfth",
        "thirteenth", "fourteenth", "fifteenth", "sixteenth", "seventeenth", "eighteenth", "nineteenth", "twentieth", "thirtieth", "fortieth", "fiftieth",
        "sixtieth", "seventieth", "eightieth", "ninetieth", "hundredth", "half", "all", "to", "and", "a"}
UNITW = {"percent", "per", "cent", "seconds", "second", "sec", "secs", "minutes", "minute", "min", "mins", "goals", "goal", "games", "game", "points", "pts",
         "years", "year", "days", "day", "pounds", "euros", "dollars", "assists", "assist", "wins", "win", "draws", "draw", "losses", "matches", "match",
         "million", "billion", "thousand", "m", "bn", "k", "places", "place", "teams", "times", "caps", "starts", "apps", "shots", "saves", "yards", "metres", "km"}
UNIT_ABBR = {"sec": "seconds", "secs": "seconds", "min": "minutes", "mins": "minutes", "pts": "points", "pct": "percent", "%": "percent", "g": "goals", "a": "assists"}


def is_num_token(text):
    """digits, or a spoken number/ordinal/odds made of number words ("seventy-four", "twenty-first", "four-to-one", "one-all")."""
    t = TR.fold(text).lower().strip(".,;:!?\"'()“”‘’")
    if re.search(r"\d", t): return True
    parts = [x for x in re.split(r"[-–]", re.sub(r"'s$", "", t)) if x]
    core = [x for x in parts if x not in ("to", "and", "a", "all")]
    return bool(parts) and bool(core) and all(x in NUMW for x in parts)


def is_name_cap(text):
    """Capitalised word of a proper name (Le, Bris, Calvert-Lewin, Sunderland's); ALL-CAPS show text never counts."""
    t = text.strip("\"'(“‘")
    return len(t) > 1 and t[0].isupper() and any(c.islower() for c in t)


def group_cards(toks):
    """DP partition into 2-4 word cards: prefers 3, breaks after punctuation, never ends on a function word, keeps number+unit together,
    never splits between consecutive capitalised tokens of one name ('LE / BRIS')."""
    n = len(toks)
    if n <= 4: return [(0, n)]
    INF = 1e9; best = [INF] * (n + 1); prev = [0] * (n + 1); best[0] = 0
    for j in range(1, n + 1):
        for size in (1, 2, 3, 4):
            i = j - size
            if i < 0 or best[i] >= INF: continue
            grp = toks[i:j]; chars = sum(len(t["text"]) for t in grp) + size - 1
            c = {1: 3.0, 2: 0.4, 3: 0.0, 4: 0.6}[size]
            last = grp[-1]["text"]
            if re.sub(r"[^a-z]", "", last.lower()) in FUNC and j < n: c += 1.6
            if last[-1] in ".!?:;—": c -= 1.2
            elif last[-1] == ",": c -= 0.6
            if any(t["text"][-1] in ".!?" for t in grp[:-1]): c += 2.5           # never straddle a sentence end
            if j < n and re.search(r"\d", last) and norm_key(toks[j]["text"]) in UNIT_NEXT: c += 2.0
            if j < n and is_num_token(last) and norm_key(toks[j]["text"]) in UNITW: c += 2.0
            if j < n and last[-1] not in ".,!?:;—" and is_name_cap(last) and is_name_cap(toks[j]["text"]): c += 8.0   # one name stays on one card
            if chars > 22: c += 0.35 * (chars - 22)
            if best[i] + c < best[j]: best[j] = best[i] + c; prev[j] = i
    cards = []; j = n
    while j > 0: cards.append((prev[j], j)); j = prev[j]
    return cards[::-1]


def clean_caption(t):
    t = t.replace("—", " ").replace("–", "-")
    t = re.sub(r"[“”\"]", "", t)
    t = re.sub(r"[,;:!?]+$", "", t.strip()).rstrip(".") if not re.search(r"\d\.$", t) else t
    return t.upper()


def display_tokens(toks, extra=None):
    """Token-wise display spelling (tools/tts_respell.DISPLAY_MAP + story.display_map): 'Dee Stefano' -> 'Di Stéfano', 'Puskas.' -> 'Puskás.'.
    Keeps the token count and times (each display word replaces the core of one token; punctuation and 's are kept)."""
    table = dict(TR.DISPLAY_MAP); table.update(extra or {})
    out = [dict(t) for t in toks]
    keys = [norm_key(re.sub(r"'s$", "", t["text"].strip(".,;:!?\"'“”"))) for t in out]
    for k in sorted(table, key=lambda x: -len(x.split())):
        src = [norm_key(w) for w in k.split()]; dst = table[k].split()
        if len(src) != len(dst): continue
        for i in range(len(out) - len(src) + 1):
            if keys[i:i + len(src)] == src:
                for q in range(len(src)):
                    m = re.match(r"^([\"'“‘(]*)(.*?)((?:'s)?[.,;:!?\"'”’)]*)$", out[i + q]["text"])
                    out[i + q]["text"] = m.group(1) + dst[q] + m.group(3)
    return out


def quiz_times(tl, story, voice):
    """Quiz card times on the video timeline (shared by captions, hide ranges and the quiz_card item).
    Default card trigger = the first spoken word of the quiz_q line (0.05 s before it) unless quiz.trigger_words.card is set."""
    q = story.get("quiz")
    if not q: return None
    by_role = {story["lines"][L["i"]].get("role", "story"): L for L in tl["lines"]}
    if not all(r in by_role for r in ("quiz_q", "think", "reveal")): return None
    Lq, Lt, Lr = by_role["quiz_q"], by_role["think"], by_role["reveal"]; lq = story["lines"][Lq["i"]]
    toks = line_tokens(lq["vo"], voice["words"][Lq["i"]], voice["durs"][Lq["i"]]); tw = q.get("trigger_words", {}) or {}
    def at(key, default):
        w = tw.get(key)
        if not w: return default
        if isinstance(w, dict): return abs_time(dict(w), Lq, toks)        # {"at_word": "B", "t_offset": 0.36}: t_offset corrects ASR onsets that swallow a pause
        return abs_time({"at_word": w}, Lq, toks)
    first = abs_time({"at_word": 0}, Lq, toks) if toks else Lq["voice_start_s"]
    t0 = max(0.0, at("card", first))
    opts = [at(k, Lq["voice_start_s"] + 0.5 * (n + 1)) for n, k in enumerate("ABC")]
    think_s = float(q.get("think_s", story["lines"][Lt["i"]].get("hold_s", 2.5)))
    t_think = Lt["start_s"]; t_rev = Lt["start_s"] + think_s
    t_pill = max(opts[2] + 0.5, Lq["end_s"] - 0.1)
    if t_pill >= t_think - 0.2: t_pill = max(opts[2] + 0.3, t_think - 0.5)
    return {"t0": t0, "opts": opts, "t_pill": t_pill, "t_think": t_think, "t_rev": t_rev, "think_s": think_s, "Lq": Lq, "Lt": Lt, "Lr": Lr,
            "card_default": not tw.get("card")}


def build_captions(tl, story, voice, qt=None):
    """Impact subtitle cards. Plain white (no highlight). Each card keeps private refs (_line, _idx = token indices of the line's
    token list, _words = display words) for the hero/hook suppression pass in build_gfx; those keys are stripped before writing."""
    caps = []; dmap = story.get("display_map") or {}
    for li, L in enumerate(tl["lines"]):
        ln = story["lines"][li]; role = ln.get("role")
        if role == "think": continue
        if not str(ln.get("vo", "")).strip(): continue
        vstart = L["voice_start_s"]; dur = voice["durs"][li]
        toks = line_tokens(ln["vo"], voice["words"][li], dur); from_show = False
        if "show" in ln:
            show = str(ln["show"]).strip()
            if not show: continue
            st = [t for t in show.split() if norm_key(t)]; a, b = (toks[0]["s"], toks[-1]["e"]) if toks else (0, dur)
            tot = sum(len(t) for t in st) or 1; c = 0; nt = []
            for t in st: nt.append({"text": t, "key": norm_key(t), "s": a + (b - a) * c / tot, "e": a + (b - a) * (c + len(t)) / tot}); c += len(t)
            toks = nt; from_show = True
        toks = display_tokens(toks, dmap)
        for k, t in enumerate(toks): t["_k"] = k
        line_end = L["end_s"]
        if role == "quiz_q":                       # only the words spoken BEFORE the card enters; the card is the text from then on
            if qt is None: continue
            toks = [t for t in toks if vstart + t["s"] < qt["t0"] - 0.05]
            line_end = qt["t0"]
            if not toks: continue
        if not toks: continue
        cards = group_cards(toks)
        for ci, (i, j) in enumerate(cards):
            grp = toks[i:j]; t0 = vstart + grp[0]["s"] - 0.04
            nxt = vstart + toks[cards[ci + 1][0]]["s"] - 0.04 if ci + 1 < len(cards) else None
            t1 = vstart + grp[-1]["e"] + 0.14
            if nxt is not None and nxt - t1 < 0.3: t1 = nxt                      # no flicker: butt the cards together when the gap is small
            t1 = min(max(t1, t0 + 0.34), line_end)
            if t1 - max(0, t0) < 0.12: continue
            caps.append({"t0": round(max(0, t0), 3), "t1": round(t1, 3), "text": " ".join(clean_caption(t["text"]) for t in grp),
                         "_line": li, "_idx": [t["_k"] for t in grp], "_words": [t["text"] for t in grp], "_show": from_show,
                         "_ts": [round(vstart + t["s"], 3) for t in grp]})
    return caps


def hero_rep_tokens(toks, idx, hero):
    """Token indices (of a line's token list) that a hero_word/interlude REPRESENTS: the trigger token plus its number/unit words
    ('seventy-four seconds' for '74 SEC', 'twenty-two goals' for '22', 'eight to one' for '8/1')."""
    hero = str(hero or ""); numeric = bool(re.search(r"\d", hero))
    hk = {norm_key(w) for w in re.split(r"[\s·/+\-]+", hero) if len(norm_key(w)) >= 2}
    hk |= {UNIT_ABBR[k] for k in hk if k in UNIT_ABBR}
    rep = {idx}
    def joinable(k):
        t = toks[k]["text"]; key = norm_key(t)
        return (numeric and is_num_token(t)) or (numeric and key in UNITW) or key in hk or (UNIT_ABBR.get(key) in hk)
    j = idx + 1
    while j < len(toks) and toks[j - 1]["text"][-1] not in ".!?;:,":
        if joinable(j) and not (norm_key(toks[j]["text"]) in ("to", "and", "a") and not (j + 1 < len(toks) and is_num_token(toks[j + 1]["text"]))): rep.add(j); j += 1
        else: break
    j = idx - 1
    while j >= 0 and toks[j]["text"][-1] not in ".!?;:," and numeric and is_num_token(toks[j]["text"]) and norm_key(toks[j]["text"]) not in ("to", "and", "a"):
        rep.add(j); j -= 1
    return rep


def suppress_captions(g, story):
    """B2: (1) no captions while hook_title is up (it carries the claim); (2) while a hero_word/interlude is visible, drop from each
    overlapping card the tokens the hero represents; empty cards are skipped."""
    caps = g["captions"]; log_ = []
    hooks = [it for it in g["items"] if it["type"] == "hook_title"]
    hook_end = max((it["t"] + it["len"] for it in hooks), default=0.0)
    if hook_end > 0:
        keep = []
        for c in caps:
            if c["t1"] <= hook_end + 0.25: log_.append(f"hook: dropped '{c['text']}'"); continue
            if c["t0"] < hook_end: c["t0"] = round(hook_end, 3)
            keep.append(c)
        caps = keep
        g.setdefault("hide_subtitle_ranges", []).append([0.0, round(hook_end, 3)])
    for it in g["items"]:
        r = it.get("_rep")
        if not r: continue
        a, b = it["t"], it["t"] + it["len"]
        for c in caps:
            if c["t1"] <= a or c["t0"] >= b: continue
            drop = set()
            for q, (k, w, ts) in enumerate(zip(c["_idx"], c["_words"], c["_ts"])):
                if c["_line"] == r["line"] and not c["_show"] and k in r["idx"]: drop.add(q)
                elif (c["_show"] or c["_line"] != r["line"]) and a - 0.3 <= ts <= b and (norm_key(w) in r["keys"] or (r["numeric"] and is_num_token(w) and c["_line"] == r["line"])): drop.add(q)
            if drop:
                log_.append(f"{it['type']} '{it['props'].get('hero')}' @{it['t']}: dropped {[c['_words'][q] for q in sorted(drop)]} from '{c['text']}'")
                for nm in ("_idx", "_words", "_ts"): c[nm] = [x for q, x in enumerate(c[nm]) if q not in drop]
                c["text"] = " ".join(clean_caption(w) for w in c["_words"])
    # Integration: clip captions to the hidden-subtitle ranges (the overlay hides per frame, so a caption straddling a range end would
    # otherwise flash its remainder, e.g. 4 frames of 'IS A THREE-NIL' after the reveal veil). Remnants under 0.2 s are dropped below.
    hr = sorted([float(a), float(b)] for a, b in g.get("hide_subtitle_ranges", []))
    mr = []
    for a, b in hr:
        if mr and a <= mr[-1][1] + 1e-6: mr[-1][1] = max(mr[-1][1], b)
        else: mr.append([a, b])
    for c in caps:
        for a, b in mr:
            if c["t1"] <= a or c["t0"] >= b: continue
            if c["t0"] >= a and c["t1"] <= b: c["t1"] = c["t0"]; break                       # fully hidden -> dropped
            if c["t0"] >= a: c["t0"] = round(b, 3)                                           # starts hidden -> starts at the range end
            elif c["t1"] <= b: c["t1"] = round(a, 3)                                         # ends hidden -> ends at the range start
            else: c["t1"] = round(a, 3)                                                      # spans the range -> keep the part before it
        if c["t1"] - c["t0"] < 0.2 and c["text"].strip(): log_.append(f"hide ranges: dropped '{c['text']}'")
    caps = [c for c in caps if c["text"].strip() and c["t1"] - c["t0"] >= 0.2]
    for c in caps:
        for k in [k for k in c if k.startswith("_")]: del c[k]
    for it in g["items"]: it.pop("_rep", None)
    g["captions"] = caps
    return log_


# ====================================================================== timeline planning
def plan(R, story, voice, args=None):
    clips_dir = R["work"] / "clips"
    warns = []; lines = []; T = 0.0; nl = len(story["lines"])
    if len(voice["durs"]) != nl: raise ValueError(f"voice json has {len(voice['durs'])} lines, story has {nl}; re-run voice13.py")
    pauses = []
    for i, ln in enumerate(story["lines"]):
        lead = float(ln.get("lead_s", story.get("lead_s", 0.25 if i == 0 else 0.10)))
        gap = float(ln.get("gap_s", 1.2 if i == nl - 1 else story.get("gap_s", 0.30)))
        if ln.get("role") == "think": lead = 0.0; gap = 0.0                     # exact silence of hold_s
        if story.get("quiz") and ln.get("role") == "lock_in" and gap != 0.0:   # B6: measured voice silence (last lock-in sample -> reveal onset) = hold_s
            warns.append(f"line {i + 1} (lock_in): gap_s {gap} forced to 0 so the think silence is exactly hold_s"); gap = 0.0
        if story.get("quiz") and ln.get("role") == "reveal" and lead != 0.0:
            warns.append(f"line {i + 1} (reveal): lead_s {lead} forced to 0 so the think silence is exactly hold_s"); lead = 0.0
        pauses.append([lead, gap])
    # Integration fit (B4 cap vs B10 longer reveal): if the plan is over the cap, compress only the elastic pauses between story lines
    # (leads of lines 2.., gaps of non-final lines; never the think hold, quiz_q/lock_in gap, reveal lead or the end-card tail) proportionally
    # down to a 0.10 s floor. The narration itself is untouched.
    cap = float(story.get("max_duration_s", 58.0)) - 0.6 / FPS
    raw_T = sum(voice["durs"]) + sum(a + b for a, b in pauses)
    if raw_T > cap and not story.get("_example") and not story.get("test"):
        FLOOR = 0.10; el = []
        for i, ln in enumerate(story["lines"]):
            r = ln.get("role")
            if r in ("think",): continue
            if i > 0 and not (story.get("quiz") and r == "reveal"): el.append((i, 0))
            if i < nl - 1 and not (story.get("quiz") and r in ("lock_in", "quiz_q")): el.append((i, 1))   # quiz_q gap = the A/B/C rows -> pill hold
        room = sum(max(0.0, pauses[i][k] - FLOOR) for i, k in el); excess = raw_T - cap
        if room > 0:
            f = min(1.0, excess / room)
            for i, k in el: pauses[i][k] -= max(0.0, pauses[i][k] - FLOOR) * f
            warns.append(f"duration fit: {raw_T:.2f}s > cap {cap + 0.6 / FPS:.2f}s; elastic pauses compressed by {f * 100:.0f}% of their room above {FLOOR}s (-{min(excess, room):.2f}s)")
        if excess > room + 1e-9: warns.append(f"duration fit: still {excess - room:.2f}s over the cap after compressing pauses; shorten the script")
    for i, ln in enumerate(story["lines"]):
        lead, gap = pauses[i]
        d = voice["durs"][i]; Ls = lead + d + gap
        lines.append({"i": i, "start_s": T, "lead_s": lead, "voice_start_s": T + lead, "voice_dur_s": d, "gap_s": gap, "end_s": T + Ls, "wav": str(voice["wavs"][i])})
        T += Ls
    N = int(round(T * FPS)); dur = N / FPS
    for L in lines: L["f0"] = int(round(L["start_s"] * FPS)); L["f1"] = int(round(L["end_s"] * FPS))
    lines[-1]["f1"] = N; lines[-1]["end_s"] = dur
    info = {}
    def ci(cid):
        if cid not in info: info[cid] = clip_info(clips_dir, cid)
        return info[cid]
    shots = []; MIN = 12
    for L in lines:
        ln = story["lines"][L["i"]]; sl = ln["shots"]; Lf = L["f1"] - L["f0"]
        fixed = [int(round(s["dur_s"] * FPS)) if s.get("dur_s") else None for s in sl]
        nfree = fixed.count(None); fx = sum(f for f in fixed if f)
        if nfree:
            if Lf - fx < nfree * MIN:
                sc = max(0.0, (Lf - nfree * MIN)) / max(1, fx); fixed = [max(MIN, int(round(f * sc))) if f else None for f in fixed]; fx = sum(f for f in fixed if f)
                warns.append(f"line {L['i'] + 1}: fixed shot durations scaled by {sc:.2f} to leave room for the other shots")
            rem = Lf - fx; base = rem // nfree; extra = rem - base * nfree; k = 0; alloc = []
            for f in fixed:
                if f: alloc.append(f)
                else: alloc.append(base + (1 if k < extra else 0)); k += 1
        else:
            alloc = fixed[:]; diff = Lf - sum(alloc)
            if diff:
                if alloc[-1] + diff >= MIN: alloc[-1] += diff
                else:
                    sc = Lf / sum(alloc); alloc = [max(1, int(round(a * sc))) for a in alloc]; alloc[-1] += Lf - sum(alloc)
                if abs(diff) > 3: warns.append(f"line {L['i'] + 1}: shot dur_s sum differs from line length by {diff / FPS:+.2f}s; last shot absorbed it")
        f = L["f0"]
        for j, (s, n) in enumerate(zip(sl, alloc)):
            shots.append({"line": L["i"], "j": j, "clip": s["clip"], "f0": f, "n": n, "spec": s}); f += n
    # B7 loop echo: the last frames are a freeze of the frame-0 picture (same clip, same source frame, same crop, no drift), joined by a
    # 6-frame dissolve, so the final >= fade_out_s (end_card fades to transparent there) shows exactly the base picture of frame 0.
    loop_cfg = story.get("loop_echo", True); ec = story.get("end_card", {}) or {}
    fade_out = float(ec.get("fade_out_s", 0.45)); LOOP_DISS = 6
    if loop_cfg and shots:
        Lf = int(math.ceil(fade_out * FPS - 1e-6)) + LOOP_DISS // 2
        last = shots[-1]
        if last["n"] - Lf >= 8:
            last["n"] -= Lf
            shots.append({"line": last["line"], "j": last["j"] + 1, "clip": shots[0]["clip"], "f0": last["f0"] + last["n"], "n": Lf, "loop": True,
                          "spec": {"clip": shots[0]["clip"], "into": "dissolve", "into_frames": LOOP_DISS, "drift": 0}})
        else: warns.append(f"loop echo skipped: last shot has only {last['n']} frames (needs {Lf + 8})")
    # beat snapping of cuts inside a line
    beats = load_beats(story["music"]["track"], getattr(args, "music_json", None)) if (args is None or not getattr(args, "no_beat_snap", False)) and story.get("beat_snap", True) else None
    snapped = 0
    if beats is not None:
        tb = beats - float(story["music"].get("start_s", 0)); tb = tb[(tb > 0) & (tb < dur)]
        for k in range(1, len(shots)):
            if shots[k]["line"] != shots[k - 1]["line"] or len(tb) == 0 or shots[k].get("loop"): continue
            b = shots[k]["f0"]; nb = int(round(tb[np.argmin(np.abs(tb * FPS - b))] * FPS))
            if 0 < abs(nb - b) <= 5 and shots[k - 1]["n"] + (nb - b) >= MIN and shots[k]["n"] - (nb - b) >= MIN:
                shots[k - 1]["n"] += nb - b; shots[k]["f0"] = nb; shots[k]["n"] -= nb - b; snapped += 1
    # per-shot source window
    drift_default = 0.0 if (args is not None and getattr(args, "no_drift", False)) else float(story.get("style", {}).get("drift", 0.03))
    for k, S in enumerate(shots):
        c = ci(S["clip"]); sp = S["spec"]; D = S["n"] / FPS; C = c["C"]; rate = 1.0; mode = "trim"; a = 0.0
        if S.get("loop"):
            S.update({"a": shots[0]["a"], "rate": 1.0, "freeze_s": D, "mode": "loop_freeze_frame0", "src_len": C, "event": None, "into": "dissolve",
                      "into_f": int(sp.get("into_frames", 6)), "drift": 0.0, "drift_dir": "in", "loop_zoompan": shots[0].get("drift", 0) > 0,
                      "loop_zoom": round(1.0 + (float(shots[0].get("drift", 0)) if shots[0].get("drift_dir") == "out" else 0.0), 6)})   # shot 0's zoom at its frame 0
            continue
        ev = None
        evs = [e for e in c["events"] if isinstance(e, dict) and "t" in e]
        if sp.get("anchor") is not None:
            ev = next((e for e in evs if e.get("kind") == sp["anchor"]), None)
            if ev is None and isinstance(sp["anchor"], (int, float)): ev = {"t": float(sp["anchor"]), "kind": "anchor"}
        elif evs: ev = max(evs, key=lambda e: (EVENT_PRIO.get(e.get("kind"), 0), -float(e["t"])))
        if "rate" in sp: rate = float(sp["rate"])
        need_src = D * rate
        if C + 1e-6 >= need_src:
            if "in_s" in sp: a = min(float(sp["in_s"]), C - need_src)
            elif ev is not None: a = float(ev["t"]) - float(sp.get("ev_at", 0.62)) * need_src; a = min(max(a, 0.0), C - need_src); mode = "trim@event"
            else: a = 0.0
            freeze = 0.0
        else:
            a = float(sp.get("in_s", 0.0)); avail = C - a; X = D - avail / rate
            if X * FPS <= 3: freeze = max(0.0, X); mode = "trim+freeze(<=3f)"
            elif sp.get("hold") == "freeze_last_s": freeze = X; mode = "freeze_last"
            elif "rate" not in sp and avail / D >= 0.72: rate = avail / D; freeze = 0.0; mode = f"slow x{rate:.2f}"
            elif "rate" not in sp: rate = 0.72; freeze = D - avail / rate; mode = "slow x0.72 + freeze"
            else: freeze = X; mode = "rate+freeze"
            if freeze > 1.0: warns.append(f"line {S['line'] + 1} shot {S['j'] + 1} (clip {S['clip']}, {C:.2f}s) is {freeze:.2f}s too short for its {D:.2f}s slot: {mode}. Give the story a longer clip or another shot.")
        S.update({"a": a, "rate": rate, "freeze_s": freeze, "mode": mode, "src_len": C, "event": ev,
                  "into": sp.get("into", "cut") if k > 0 else "cut", "into_f": int(sp.get("into_frames", 5)),
                  "drift": float(sp.get("drift", drift_default)) if D >= 0.9 else 0.0, "drift_dir": "in" if k % 2 == 0 else "out"})
    # B8: no hard cut at the start of the think hold. If the think line's first shot is not the continuation of the previous shot,
    # dissolve into it over 6 frames (centred on the line boundary) unless the story set an explicit `into` on that shot.
    roles = [ln.get("role", "story") for ln in story["lines"]]
    if "think" in roles:
        ti = roles.index("think")
        for k in range(1, len(shots)):
            S = shots[k]
            if S["line"] == ti and S["j"] == 0:
                P = shots[k - 1]; cont = S["clip"] == P["clip"] and P.get("freeze_s", 0) < 1e-6 and abs(S["a"] - (P["a"] + P["n"] / FPS * P["rate"])) < 0.1
                if not cont and "into" not in S["spec"]:
                    S["into"] = "dissolve"; S["into_f"] = 6; S["auto_into"] = "B8 think-start dissolve"
                    warns.append(f"line {ti + 1} (think): hard cut clip {P['clip']} -> {S['clip']} at {S['f0'] / FPS:.2f}s replaced by a 6-frame dissolve")
                break
    for k, S in enumerate(shots):                     # dissolve overlap: tail on the outgoing shot, head on the incoming one
        S["head_f"] = S["tail_f"] = 0
    for k in range(1, len(shots)):
        S = shots[k]
        if S["into"] != "cut":
            d = max(2, min(S["into_f"], 8, S["n"] // 2, shots[k - 1]["n"] // 2)); d += d % 2; S["into_f"] = d; shots[k - 1]["tail_f"] = d // 2; S["head_f"] = d - d // 2
    total_s = sum(l["voice_dur_s"] for l in lines)
    if not 38 <= dur <= 60 and not story.get("_example") and not story.get("test"): warns.append(f"video length {dur:.1f}s outside the 40-58 s target")
    return {"id": R["id"], "fps": FPS, "frames": N, "duration_s": dur, "speech_s": total_s, "lines": lines, "shots": shots, "clips": {k: {kk: vv for kk, vv in v.items() if kk in ("w", "h", "fps", "C", "nb")} for k, v in info.items()},
            "clip_objs": info, "beats_snapped": snapped, "beats_used": beats is not None, "warnings": warns}


# ====================================================================== subject tracks + gfx.json
def gauss1d(y, sigma):
    if len(y) < 3 or sigma <= 0: return y
    r = int(3 * sigma); k = np.exp(-0.5 * (np.arange(-r, r + 1) / sigma) ** 2); k /= k.sum()
    yp = np.pad(y, (r, r), mode="edge"); return np.convolve(yp, k, mode="valid")


def subject_tracks(tl, story):
    out = []; used = {}
    for S in tl["shots"]:
        c = tl["clip_objs"][S["clip"]]; tr = c["track"]
        if len(tr) < 2: continue
        ts = np.array([p["t"] for p in tr], float); o = np.argsort(ts); ts = ts[o]
        arr = {k: np.array([tr[i][k] for i in o], float) for k in ("cx", "cy", "w", "h")}
        grid = np.arange(0, ts[-1] + 1e-6, 1 / FPS); sm = {k: gauss1d(np.interp(grid, ts, v), 1.5) for k, v in arr.items()}
        tid = str(S["spec"].get("subject") or c.get("subject") or f"c{S['clip']}"); used[tid] = used.get(tid, 0) + 1
        if used[tid] > 1: tid = f"{tid}_{used[tid]}"
        S["track_id"] = tid
        pts = []
        for k in range(S["n"]):
            src = S["a"] if S.get("loop") else min(S["a"] + (k / FPS) * S["rate"], c["C"])
            pts.append({"t": round((S["f0"] + k) / FPS, 4), **{kk: round(float(np.interp(src, grid, sm[kk])), 4) for kk in ("cx", "cy", "w", "h")}})
        out.append({"id": tid, "t0": round(S["f0"] / FPS, 4), "t1": round((S["f0"] + S["n"]) / FPS, 4), "track": pts})
    return out


def abs_time(it, L, toks):
    t = L["start_s"] + float(it.get("t_offset", 0))
    if "at_word" in it:
        spec = it["at_word"]
        if isinstance(spec, int): idx = spec
        else:
            m = re.fullmatch(r"(.+?)(?:#(\d+))?", str(spec)); key = norm_key(m.group(1)); nth = int(m.group(2) or 1); hits = [k for k, t in enumerate(toks) if t["key"] == key]
            if len(hits) < nth: raise ValueError(f"at_word '{spec}' not found in line {L['i'] + 1}")
            idx = hits[nth - 1]
        t = L["voice_start_s"] + toks[idx]["s"] - 0.05 + float(it.get("t_offset", 0))
    return t


def build_gfx(tl, story, voice):
    dur = tl["duration_s"]; items = []; sub = subject_tracks(tl, story)
    tracks_by_line = {}
    for S in tl["shots"]:
        if S.get("track_id"): tracks_by_line.setdefault(S["line"], {}).setdefault(S["clip"], S["track_id"])
    all_tracks = {}
    for ln_, d in tracks_by_line.items():
        for cl, tid in d.items(): all_tracks.setdefault(cl, tid)
    auto = {"hook_title": True, "source_card": True, "end_card": True, **(story.get("auto", {}) or {})}
    if story.get("style", {}).get("renderer", "dot") == "dot" and (story.get("auto", {}) or {}).get("source_card") is not True: auto["source_card"] = False
    dot_mode = story.get("style", {}).get("renderer", "dot") == "dot"
    if auto["hook_title"]:
        if dot_mode:
            hs = hook_source(story)      # B3: the SOURCE's publication date ('3 Dec 2026'), never news_date
            hp = {"text": hook_text(story), "status": story["status"]["tag"], "source": hs["source"], "date": hs["date"]}
            hp.update({k: v for k, v in (story.get("hook_props", {}) or {}).items()})
            if hp.get("date"): hp["date"] = fmt_date(hp["date"])
            if isinstance(hp.get("status"), dict): hp["status"] = hp["status"].get("tag", story["status"]["tag"])
            items.append({"type": "hook_title", "t": 0.0, "len": 2.0, "props": hp})
        else:
            items.append({"type": "hook_title", "t": 0.0, "len": 1.3, "props": {"text": hook_text(story), "title": story["title"], "status": story["status"], "news_date": story["news_date"], **(story.get("hook_props", {}) or {})}})
    for L in tl["lines"]:
        ln = story["lines"][L["i"]]; toks = line_tokens(ln["vo"], voice["words"][L["i"]], voice["durs"][L["i"]])
        for it in ln.get("items", []) or []:
            t = max(0.0, abs_time(it, L, toks)); ln_len = float(it["len"]); props = json.loads(json.dumps(it.get("props", {})))
            tk = props.get("track")
            if isinstance(tk, str) and tk.startswith("clip:"):
                cid = tk[5:]; props["track"] = tracks_by_line.get(L["i"], {}).get(cid) or all_tracks.get(cid) or tk
            if t >= dur: continue
            if t + ln_len > dur: ln_len = dur - t
            if it["type"] == "prob_bars": props = prob_rows(props, ln["vo"])
            item = {"type": it["type"], "t": round(t, 3), "len": round(ln_len, 3), "props": props}
            if it["type"] in ("hero_word", "interlude"): item["_rep"] = rep_for(L["i"], toks, it.get("at_word") if it.get("at_word") is not None else props.get("trigger_word"), props.get("hero", ""))
            items.append(item)
    srcs = story.get("sources", [])
    if auto["source_card"] and srcs and not dot_mode:
        show = [s for s in srcs if s.get("show")] or srcs[:2]
        items.append({"type": "source_card", "t": round(max(0, dur - 1.6 - 2.7), 3), "len": 2.5, "props": {"sources": [{"name": s["name"], "date": s["date"], "claim": s["claim"]} for s in show[:2]]}})
    if auto["source_card"] and srcs and dot_mode and story.get("auto", {}).get("source_card") is True:   # DOT: opt-in only (every number card carries its own source/date)
        s1 = ([x for x in srcs if x.get("show")] or srcs)[0]
        items.append({"type": "source_card", "t": round(max(0, dur - 1.2 - 3.2), 3), "len": 3.0, "props": {"author": s1["name"], "text": s1["claim"], "date": s1["date"], "label": "Source"}})
    if auto["end_card"]:
        if dot_mode: items.append({"type": "end_card", "t": round(dur - 1.2, 3), "len": 1.2, "props": {"title": "ABOUT FOOTBALL", "url": "aboutfootball.uk", "echo": True, "fade_out_s": 0.45, **(story.get("end_card", {}) or {})}})
        else: items.append({"type": "end_card", "t": round(dur - 1.6, 3), "len": 1.6, "props": {"handle": "ABOUT FOOTBALL", "url": "aboutfootball.uk", **(story.get("end_card", {}) or {})}})
    qt = quiz_times(tl, story, voice)
    g = {"fps": FPS, "duration": round(dur, 4), "subtitle_hi": "white", "captions": build_captions(tl, story, voice, qt), "items": items, "subject_tracks": sub}
    if story.get("style", {}).get("renderer", "dot") == "dot": add_dot(g, tl, story, voice, tracks_by_line, all_tracks, qt)
    g["_suppress_log"] = suppress_captions(g, story)
    g["items"].sort(key=lambda x: (x["t"], x["type"]))
    return g


def rep_for(li, toks, at_word, hero):
    """-> {"line", "idx" (token indices the hero represents), "keys", "numeric"} for the caption suppression pass."""
    idx = None
    if isinstance(at_word, int): idx = at_word if 0 <= at_word < len(toks) else None
    elif at_word:
        m = re.fullmatch(r"(.+?)(?:#(\d+))?", str(at_word)); key = norm_key(m.group(1)); nth = int(m.group(2) or 1)
        hits = [k for k, t in enumerate(toks) if t["key"] == key]
        idx = hits[nth - 1] if len(hits) >= nth else None
    hk = {norm_key(w) for w in re.split(r"[\s·/+\-]+", str(hero)) if len(norm_key(w)) >= 3 and not norm_key(w).isdigit()}
    numeric = bool(re.search(r"\d", str(hero)))
    rep = hero_rep_tokens(toks, idx, hero) if idx is not None else set()
    # Integration (B2): a numeric hero whose trigger is a non-number word (t02 '12 DEC' on 'Away') still represents the spoken number:
    # mark the matching spoken number run (+ a directly following unit / month word: 'twelve December' -> '12 DEC').
    # Strict: the run's value must equal a number the hero shows, and either a matching unit/month word follows it, or the hero IS
    # that single number (so '1921' never swallows 'ten games', and '1G+2A' never swallows 'one').
    if numeric and idx is not None and not is_num_token(toks[idx]["text"]):
        mon = {m.lower() for m in MONTHS_T}; hnums = {int(x) for x in re.findall(r"\d+", str(hero))}
        hero_single = re.fullmatch(r"\s*\d+\s*", str(hero)) is not None
        for k0 in [k for k, t in enumerate(toks) if is_num_token(t["text"]) and (k == 0 or not is_num_token(toks[k - 1]["text"]))]:
            run = []; k = k0
            while k < len(toks) and is_num_token(toks[k]["text"]):
                run.append(k); end = toks[k]["text"][-1] in ".!?;:,"; k += 1
                if end: break
            val = words_value([toks[q]["text"] for q in run])
            if val is None or val not in hnums: continue
            nxt = norm_key(toks[k]["text"]) if (k < len(toks) and toks[run[-1]]["text"][-1] not in ".!?;:,") else ""
            unit = bool(nxt) and (nxt in UNITW or (nxt[:3] in mon and nxt[:3] in hk))
            if unit or hero_single:
                rep.update(run)
                if unit: rep.add(k)
                break
    return {"line": li, "idx": rep, "keys": hk, "numeric": numeric}


_NUMV = {"zero": 0, "nil": 0, "one": 1, "two": 2, "three": 3, "four": 4, "five": 5, "six": 6, "seven": 7, "eight": 8, "nine": 9, "ten": 10, "eleven": 11,
         "twelve": 12, "thirteen": 13, "fourteen": 14, "fifteen": 15, "sixteen": 16, "seventeen": 17, "eighteen": 18, "nineteen": 19, "twenty": 20,
         "thirty": 30, "forty": 40, "fifty": 50, "sixty": 60, "seventy": 70, "eighty": 80, "ninety": 90, "first": 1, "second": 2, "third": 3, "fourth": 4,
         "fifth": 5, "sixth": 6, "seventh": 7, "eighth": 8, "ninth": 9, "tenth": 10, "eleventh": 11, "twelfth": 12, "thirteenth": 13, "twentieth": 20, "thirtieth": 30}


def words_value(words):
    """'twelve' -> 12, 'twenty-first' -> 21, '74' -> 74; anything else (odds, scores, hundreds) -> None."""
    t = " ".join(TR.fold(w).lower().strip(".,;:!?\"'()") for w in words)
    if re.fullmatch(r"\d+", t): return int(t)
    parts = [p for p in re.split(r"[\s-]+", t) if p]
    if not parts or any(p not in _NUMV for p in parts): return None
    if len(parts) == 1: return _NUMV[parts[0]]
    if len(parts) == 2 and _NUMV[parts[0]] % 10 == 0 and _NUMV[parts[0]] >= 20 and _NUMV[parts[1]] < 10: return _NUMV[parts[0]] + _NUMV[parts[1]]
    return None


def prob_rows(props, vo):
    """B11: prob_bars rows in the order the voice speaks them; each row gets pct (number) and keeps label/value/display; sub = quoted price."""
    rows = [dict(r) for r in props.get("rows", []) or []]
    fv = TR.fold(vo).lower()
    def pos(r):
        ws = [w for w in re.findall(r"[a-z]+", TR.fold(str(r.get("label", ""))).lower()) if len(w) >= 3]
        ps = [m.start() for w in ws for m in [re.search(r"\b" + re.escape(w) + r"\b", fv)] if m]
        return min(ps) if ps else 10 ** 6
    order = sorted(range(len(rows)), key=lambda k: (pos(rows[k]), k))
    out = []
    for k in order:
        r = rows[k]
        if "pct" not in r:
            v = r.get("value")
            if not isinstance(v, (int, float)):
                m = re.search(r"-?\d+(?:\.\d+)?", str(r.get("display", ""))); v = float(m.group(0)) if m else None
            if v is not None: r["pct"] = v
        if not r.get("sub") and (r.get("price") or r.get("odds")): r["sub"] = str(r.get("price") or r.get("odds"))
        out.append(r)
    p = dict(props); p["rows"] = out; p["row_order"] = "spoken"
    return p


MONTHS = ["JAN", "FEB", "MAR", "APR", "MAY", "JUN", "JUL", "AUG", "SEP", "OCT", "NOV", "DEC"]


def add_dot(g, tl, story, voice, tracks_by_line, all_tracks, qt=None):
    """DOT style extras: frame furniture, hero_word / transition items from line sugar, quiz_card + hourglass window, hidden subtitle ranges."""
    dur = tl["duration_s"]; items = g["items"]; d = datetime.date.fromisoformat(story["news_date"])
    g["style"] = "dot"; g["header"] = {"left": "ABOUT FOOTBALL", "right": f"{d.day} {MONTHS[d.month - 1]} {d.year} \u00b7 {str(story.get('topic', story['status']['tag'])).upper()}"}
    # beats: start of the first line of each beat
    bt = {}
    for L in tl["lines"]:
        b = story["lines"][L["i"]].get("beat")
        if b and b not in bt: bt[b] = round(L["start_s"], 3)
    if len(bt) == 8: g["beat_times"] = [bt[k] for k in range(1, 9)]
    else:
        g["beat_times"] = [round(dur * k / 8, 3) for k in range(8)]
    items.append({"type": "frame_furniture", "t": 0.0, "len": round(dur, 3), "props": {"beats": 8, "beat_times": g["beat_times"]}})
    # auto end_card: last 1.2 s (DOT)
    for it in items:
        if it["type"] == "end_card": it["t"] = round(dur - 1.2, 3); it["len"] = 1.2
        if it["type"] == "source_card": it["t"] = round(max(0, dur - 1.2 - 2.6), 3)
    hide = []
    for L in tl["lines"]:
        ln = story["lines"][L["i"]]; toks = line_tokens(ln["vo"], voice["words"][L["i"]], voice["durs"][L["i"]]) if ln.get("vo", "").strip() else []
        # hero sugar
        if "hero" in ln:
            h = ln["hero"]; spec = {"at_word": h["trigger_word"]} if h.get("trigger_word") else {}
            t = max(0.0, abs_time({**spec, "t_offset": h.get("t_offset", 0)}, L, toks)) if spec else L["voice_start_s"] + float(h.get("t_offset", 0.0))
            props = {"hero": h["word"], **{k: h[k] for k in ("kicker", "sub", "dot", "pos", "theme", "accent_word") if k in h}}
            if h.get("trigger_word"): props["trigger_word"] = h["trigger_word"]
            ln_len = max(2.4, float(h.get("len", 2.4))); t = min(t, dur - ln_len)
            items.append({"type": "hero_word", "t": round(t, 3), "len": round(ln_len, 3), "props": props, "_rep": rep_for(L["i"], toks, h.get("trigger_word"), h["word"])})
        # transition sugar: centred on the line's first cut
        if "transition_in" in ln:
            ti = ln["transition_in"]; kind = ti["kind"]; lf = int(ti.get("frames", TKIND_FRAMES[kind])); lf += lf % 2
            props = {"kind": kind, **{k: ti[k] for k in ("theme", "hold", "seed", "label", "grid", "mode") if k in ti}}
            for ak in ("anchor", "anchor_out"):
                if ak in ti:
                    a = json.loads(json.dumps(ti[ak]))
                    if isinstance(a, dict) and isinstance(a.get("track"), str) and a["track"].startswith("clip:"):
                        cid = a["track"][5:]; a["track"] = tracks_by_line.get(L["i"], {}).get(cid) or all_tracks.get(cid) or a["track"]
                    props[ak] = a
            t = (L["f0"] - lf / 2) / FPS
            items.append({"type": "transition", "t": round(t, 4), "len": round(lf / FPS, 4), "props": props})
        if ln.get("role") == "quiz_q": hide.append([round(qt["t0"] if qt else L["start_s"], 3), round(L["end_s"], 3)])   # B2: hidden exactly from card entry
        if ln.get("role") == "think": hide.append([round(L["start_s"], 3), round(L["end_s"], 3)])
    g["hide_subtitle_ranges"] = hide
    q = story.get("quiz")
    if q and qt:
        t0, opts, t_pill, t_think, t_rev, think_s = qt["t0"], qt["opts"], qt["t_pill"], qt["t_think"], qt["t_rev"], qt["think_s"]
        rl = max(float(q.get("reveal_large_s", REVEAL_LARGE_DEFAULT)), reveal_large_min())
        end = min(dur - 1.2, t_rev + max(3.6, rl + 0.3)); ln_ = end - t0
        pr = {"question": q["question"], "question_short": q["question_short"], "options": q["options"], "correct": q["correct"], "answer_text": q["answer_text"], "answer_source": q["answer_source"],
              "t_opt": [round(o - t0, 3) for o in opts], "t_pill": round(t_pill - t0, 3), "t_think": round(t_think - t0, 3), "t_reveal": round(t_rev - t0, 3), "think_s": think_s,
              "reveal_large_s": round(rl, 3),
              # B11: display strings with real casing (the component must not sentence-case proper nouns/acronyms itself)
              "kicker": q.get("kicker") or case_like_vo(q["question_short"], story),
              "question_display": q.get("question_display") or case_like_vo(q["question"], story),
              "question_short_display": q.get("question_short_display") or case_like_vo(q["question_short"], story)}
        if q.get("answer_sub"): pr["answer_sub"] = q["answer_sub"]
        items.append({"type": "quiz_card", "t": round(t0, 3), "len": round(ln_, 3), "props": pr})
        items.append({"type": "transition", "t": round(t_think, 3), "len": round(think_s + 0.25, 3), "props": {"kind": "hourglass", "mode": "window"}})
        # reveal-large subtitles hidden (overlay also derives this; keep builder range for the .srt-independent check)
        hide.append([round(t_rev, 3), round(t_rev + rl + reveal_exit_s(), 3)])   # same as the overlay: veil + its 0.4 s fade-out


REVEAL_LARGE_DEFAULT = 2.0


def reveal_exit_s():
    """gfx_dot/src/dot/timing.ts REVEAL_EXIT_S (the overlay keeps subtitles hidden until revealLargeEnd + this)."""
    try:
        m = re.search(r"REVEAL_EXIT_S\s*=\s*([\d.]+)", (DOT_GFX / "src" / "dot" / "timing.ts").read_text())
        return float(m.group(1)) if m else 0.4
    except OSError: return 0.4


def reveal_large_min():
    """The validator's current minimum (gfx_dot/src/dot/timing.ts REVEAL_LARGE_MIN_S); the builder never emits less than that."""
    try:
        m = re.search(r"REVEAL_LARGE_MIN_S\s*=\s*([\d.]+)", (DOT_GFX / "src" / "dot" / "timing.ts").read_text())
        return float(m.group(1)) if m else 2.0
    except OSError: return 2.0


def case_like_vo(text, story):
    """ALL-CAPS card text -> sentence case that keeps proper nouns and acronyms: a word keeps the capitalisation it has in the story's
    spoken lines (Liverpool, Chelsea, Saturday); unknown words of <= 3 letters stay upper (UCL, PSV); 'V'/'VS' -> 'v'; numbers unchanged."""
    vo = " ".join(str(ln.get("vo", "")) for ln in story.get("lines", [])) + " " + " ".join(str(o.get("text", "")) for o in (story.get("quiz") or {}).get("options", []))
    seen = {}
    for w in re.findall(r"[A-Za-zÀ-ÿ][\w'À-ÿ\-]*", vo):
        k = norm_key(w); seen.setdefault(k, set()).add("cap" if w[:1].isupper() and not w.isupper() else ("upper" if w.isupper() and len(w) > 1 else "low"))
    out = []; first = True
    for tok in str(text).split():
        m = re.match(r"^([^\w]*)([\w'À-ÿ\-]+)([^\w]*)$", tok)
        if not m: out.append(tok); continue
        pre, w, post = m.groups(); k = norm_key(w); kinds = seen.get(k, set())
        if any(c.isdigit() for c in w) or not w.isupper(): ww = w
        elif k in ("v", "vs"): ww = w.lower()
        elif "upper" in kinds: ww = w
        elif "cap" in kinds and "low" not in kinds: ww = w.capitalize()
        elif "low" in kinds: ww = w.lower() if not first else w.capitalize()
        elif len(w) <= 3: ww = w
        else: ww = w.lower() if not first else w.capitalize()
        if first and ww.islower(): ww = ww.capitalize()
        out.append(pre + ww + post); first = False
        if post.endswith((".", "?", "!", ":")): first = True
    return " ".join(out)


SRT_LINE, SRT_LINES = 42, 2


def srt_ts(ms):
    """integer milliseconds -> 'HH:MM:SS,mmm' (B1: total ms first, then split; never ',1000')."""
    ms = max(0, int(ms)); h, r = divmod(ms, 3600000); m, r = divmod(r, 60000); s_, r = divmod(r, 1000)
    return f"{h:02d}:{m:02d}:{s_:02d},{r:03d}"


def wrap2(txt, width=SRT_LINE):
    """-> list of <= 2 lines of <= width chars (balanced), or None if impossible."""
    if len(txt) <= width: return [txt]
    w = txt.split(); best = None
    for k in range(1, len(w)):
        a, b = " ".join(w[:k]), " ".join(w[k:])
        if len(a) <= width and len(b) <= width:
            sc = max(len(a), len(b)) - (4 if a[-1] in ",;:—" else 0)
            if best is None or sc < best[0]: best = (sc, [a, b])
    return best[1] if best else None


def srt_cues(tl, story, voice):
    """Sentence/phrase-level cues of the spoken text in DISPLAY spelling (B1). Text source per line: line.srt > a mixed-case line.show >
    the vo (display map applied: Raúl, Puskás, Di Stéfano, Estêvão ...). Quiz-phase lines are kept (accessibility track).
    -> [(start_ms, end_ms, [line1, line2?])], strictly non-overlapping, inside the video."""
    dmap = story.get("display_map") or {}; raw = []
    for L in tl["lines"]:
        ln = story["lines"][L["i"]]
        if not str(ln.get("vo", "")).strip(): continue
        toks = line_tokens(ln["vo"], voice["words"][L["i"]], voice["durs"][L["i"]])
        alt = ln.get("srt") or (ln.get("show") if ln.get("show") and not str(ln["show"]).isupper() else None)
        if alt and toks:
            st = [t for t in str(alt).split() if norm_key(t)]; a, b = toks[0]["s"], toks[-1]["e"]; tot = sum(len(t) for t in st) or 1; c = 0; nt = []
            for t in st: nt.append({"text": t, "key": norm_key(t), "s": a + (b - a) * c / tot, "e": a + (b - a) * (c + len(t)) / tot}); c += len(t)
            toks = nt
        toks = display_tokens(toks, dmap); vs = L["voice_start_s"]; cur = []
        def flush():
            if cur: raw.append([vs + cur[0]["s"], vs + cur[-1]["e"] + 0.15, " ".join(c["text"] for c in cur)])
        for t in toks:
            if cur and wrap2(" ".join(c["text"] for c in cur + [t])) is None: flush(); cur = []
            cur.append(t); txt = " ".join(c["text"] for c in cur); end = t["text"][-1]
            if end in ".!?" or (end in ",;:—" and len(txt) >= 34) or (t["e"] - cur[0]["s"] > 6.0 and len(txt) >= 20): flush(); cur = []
        flush()
    raw.sort(key=lambda x: x[0])
    dur_ms = int(math.floor(tl["duration_s"] * 1000)) - 1; out = []
    for a, b, txt in raw:
        sa = int(round(a * 1000)); sb = int(round(max(b, a + 0.8) * 1000))
        if out:
            pa, pb, pt = out[-1]
            if sa <= pb: pb = sa - 1                                    # clamp the previous end to next_start - 1 ms
            if pb - pa < 300: pb = pa + 300; sa = max(sa, pb + 1)       # never a zero/negative/flash cue
            out[-1] = (pa, pb, pt)
        sb = min(max(sb, sa + 300), dur_ms)
        if sb <= sa: continue
        out.append((sa, sb, txt))
    return [(a, b, wrap2(t) or [t]) for a, b, t in out]


def write_srt(R, tl, story, voice):
    cues = srt_cues(tl, story, voice)
    body = "\n".join(f"{n}\n{srt_ts(a)} --> {srt_ts(b)}\n" + "\n".join(lines) + "\n" for n, (a, b, lines) in enumerate(cues, 1))
    p = R["out"] / f"{R['id']}.srt"; R["out"].mkdir(parents=True, exist_ok=True); p.write_text(body, encoding="utf-8"); return p, len(cues)


def srt_check(path, duration_s):
    """Mechanical SRT validity: timestamps HH:MM:SS,mmm (ms < 1000), start < end, no overlaps, sequential numbers, inside the video,
    <= 42 chars/line, <= 2 lines, no empty text. -> {"cues", "errors": [...]}"""
    errs = []; txt = Path(path).read_text(encoding="utf-8"); blocks = [b for b in re.split(r"\n\s*\n", txt.strip()) if b.strip()]
    prev_end = -1; tre = re.compile(r"^(\d{2}):([0-5]\d):([0-5]\d),(\d{3}) --> (\d{2}):([0-5]\d):([0-5]\d),(\d{3})$")
    for n, b in enumerate(blocks, 1):
        ls = b.split("\n")
        if len(ls) < 3: errs.append(f"cue {n}: fewer than 3 lines"); continue
        if ls[0].strip() != str(n): errs.append(f"cue {n}: number '{ls[0]}'")
        m = tre.match(ls[1].strip())
        if not m: errs.append(f"cue {n}: bad timestamp line '{ls[1]}'"); continue
        g = [int(x) for x in m.groups()]; a = ((g[0] * 60 + g[1]) * 60 + g[2]) * 1000 + g[3]; e = ((g[4] * 60 + g[5]) * 60 + g[6]) * 1000 + g[7]
        if e <= a: errs.append(f"cue {n}: end <= start")
        if a < prev_end: errs.append(f"cue {n}: overlaps previous by {prev_end - a} ms")
        if e > duration_s * 1000 + 1: errs.append(f"cue {n}: ends {e} ms after the video end {duration_s * 1000:.0f} ms")
        text = ls[2:]
        if len(text) > SRT_LINES: errs.append(f"cue {n}: {len(text)} lines")
        for t in text:
            if len(t) > SRT_LINE: errs.append(f"cue {n}: line {len(t)} chars > {SRT_LINE}")
            if not t.strip(): errs.append(f"cue {n}: empty text line")
        prev_end = e
    return {"cues": len(blocks), "errors": errs}


def music_credit(track):
    for fn in ("music.json", "dot_music.json"):
        pj = HERE / "music" / fn
        if not pj.exists(): continue
        j = json.load(open(pj)); tr = j.get("tracks", [])
        tr = list(tr.values()) if isinstance(tr, dict) else tr
        for e in tr:
            if str(e.get("slug")) == track or str(e.get("file", "")).rsplit(".", 1)[0] == track:
                lic = e.get("licence"); lic = lic.get("name") if isinstance(lic, dict) else lic
                return {"track": track, "title": e.get("title"), "artist": e.get("artist"), "library": e.get("library"), "licence": lic, "attribution": e.get("attribution") if isinstance(e.get("attribution"), str) else (e.get("licence", {}) or {}).get("attribution") if isinstance(e.get("licence"), dict) else None, "source_url": e.get("source_url") or e.get("asset_url")}
    return {"track": track}


SAFE_PIN = "Which did you pick: A, B or C? Tell me why."
ODDS_DISCLAIMER = "Prices and odds are market snapshots for information only, with the source and date shown in the video. They are not betting advice."
STATS_DISCLAIMER = "Model figures and statistics are third-party numbers for information only, with the source and date shown in the video; not betting advice."
BETTING_BRANDS = re.compile(r"\b(Betano|Bet365|William Hill|Paddy ?Power|Betfair|Sky ?Bet|Ladbrokes|Coral|Unibet|Betway|888sport|Bwin|DraftKings|"
                            r"FanDuel|BetMGM|Betfred|1xBet|Stake\.com|BetVictor|Boylesports|Kwiff|Midnite|Fitzdares)\b", re.I)
FOOTAGE_LINE = "Footage: uncleared third-party broadcast footage, used for commentary; credits and takedown on request. Voice is AI-generated."


def answer_leaks(text, q):
    """True if a text gives away the quiz answer: the correct letter used as an answer ('pick B', 'Did you pick C?', 'answer is A',
    'B:'), the answer value, or the correct option's text."""
    if not q or not text: return False
    t = re.sub(r"\b[ABC]\s*(?:,|/)\s*[ABC]\s*(?:,|/|or)\s*[ABC]\b", " ", text)          # the neutral 'A, B or C' / 'A/B/C' listing is fine
    L = q["correct"]
    if re.search(rf"(?:pick(?:ed)?|answer(?: is|:)?|it'?s|letter|option|choose|chose)\s*\(?{L}\b", t, re.I) and re.search(rf"\b{L}\b", t): return True
    if re.search(rf"(?<![\w'])\(?{L}\)?\s*[:?]", t): return True
    fk = norm_key(t)
    for v in (q.get("answer_text"), next((o.get("text") for o in q.get("options", []) if o.get("key") == L), None)):
        k = norm_key(str(v or ""))
        if len(k) >= 2 and k in fk: return True
    return False


def story_has_odds(story):
    """Odds/prices present? fractional prices in spoken/visible text, a price 'sub' on prob_bars rows, or odds words."""
    txt = " ".join([hook_text(story)] + [str(ln.get("vo", "")) for ln in story.get("lines", [])] + [str(o.get("text", "")) for o in (story.get("quiz") or {}).get("options", [])])
    if re.search(r"\b\d+/\d+\b|\b(?:one|two|three|four|five|six|seven|eight|nine|ten|eleven|twelve)[ -]to[ -](?:one|two|three|four|five)\b|\bodds\b|\bevens\b|\bbookmaker", txt, re.I): return True
    for ln in story.get("lines", []):
        for it in ln.get("items", []) or []:
            if it.get("type") == "prob_bars" and any(r.get("sub") or r.get("price") or r.get("odds") for r in it.get("props", {}).get("rows", []) or []): return True
    return False


def fix_description(desc, story):
    """B9: disclaimer matches the content (odds vs model/statistics), footage never 'licensed', standins line if present.
    -> (description, [edits])"""
    edits = []; paras = desc.split("\n")
    odds = story_has_odds(story)
    disc_re = re.compile(r"(odds|prices?|bookmaker|market snapshot|model figures?|not betting advice|not advice)", re.I)
    out = []
    for p in paras:
        if disc_re.search(p) and re.search(r"not (?:betting )?advice|for information only|snapshots?", p, re.I) and len(p) < 400:
            want = ODDS_DISCLAIMER if odds else STATS_DISCLAIMER
            if p.strip() != want: edits.append(f"disclaimer replaced ({'odds' if odds else 'no odds in story'}): '{p.strip()[:80]}'")
            p = want
        if re.search(r"(?<!not )(?<!un)\blicen[cs]ed\b", p, re.I) and re.search(r"footage|clip|video", p, re.I):
            edits.append(f"footage line claimed 'licensed', replaced: '{p.strip()[:80]}'"); p = FOOTAGE_LINE
        out.append(p)
    desc2 = "\n".join(out)
    if not re.search(r"not (?:betting )?advice", desc2, re.I) and (odds or re.search(r"model|percent|%|probabilit", " ".join(str(l.get("vo", "")) for l in story.get("lines", [])), re.I)):
        desc2 = desc2.rstrip() + "\n\n" + (ODDS_DISCLAIMER if odds else STATS_DISCLAIMER); edits.append("disclaimer appended")
    if not re.search(r"uncleared|third-party (?:broadcast )?footage|not licen[cs]ed", desc2, re.I):      # keep an accurate story-written disclosure
        desc2 = desc2.rstrip() + "\n" + FOOTAGE_LINE; edits.append("footage disclosure appended")
    st = (story.get("publish") or {}).get("standins")
    if st:
        line = st if isinstance(st, str) else "Stand-in footage: " + "; ".join(map(str, st))
        if line not in desc2: desc2 = desc2.rstrip() + "\n" + line; edits.append("standins disclosure appended")
    return desc2, edits


def write_publish(R, tl, story, g):
    """publish.json = the Studio form, filled and checked against PLAYBOOK section 7 (+ B9 rules: no answer in the pinned comment,
    disclaimer matches odds vs statistics, footage never called licensed, stand-ins disclosed)."""
    pb = dict(story.get("publish", {}) or {}); errs = []; warns = []
    title = pb.get("title", ""); desc0 = pb.get("description", ""); q = story.get("quiz")
    desc, edits = fix_description(desc0, story)
    pin = pb.get("pinned_comment", "") or SAFE_PIN
    if answer_leaks(pin, q): warns.append(f"pinned comment gave the answer away, replaced: '{pin[:90]}'"); pin = SAFE_PIN
    for nm, txt in (("title", title), ("description", desc)):
        if answer_leaks(txt, q) and nm == "title": errs.append(f"{nm} gives the quiz answer away")
    if not title: errs.append("publish.title missing")
    if len(title) > 70: errs.append(f"title {len(title)} chars (max 70)")
    if len(re.findall(r"#\w+", desc)) > 3: errs.append("more than 3 hashtags in the description")
    if len(desc) < 125: errs.append("description shorter than 125 chars (hook must fill the first 125)")
    if len(desc) > 5000: errs.append("description over 5000 chars")
    if re.search(r"(?<!not )(?<!un)\blicen[cs]ed (?:footage|clips?)", desc, re.I): errs.append("description calls the footage licensed")
    if re.search(r"\b(bet now|tip|sign up|bonus|free bet)\b", desc, re.I): errs.append("betting-promotion wording in the description")
    for nm, txt in (("title", title), ("description", desc), ("pinned_comment", pin)):
        hits = sorted(set(m.group(0) for m in BETTING_BRANDS.finditer(txt)))
        if hits: warns.append(f"{nm} names betting brand(s) {hits}: a dated source citation only, never promotion; prefer 'a bookmaker' or the odds site")
    mc = music_credit(story["music"]["track"])
    if mc.get("licence") and "CC BY" in str(mc.get("licence")) and mc.get("title") and mc["title"] not in desc: errs.append("CC BY music: credit line missing in the description")
    if not story.get("sources"): errs.append("no sources")
    out = {"id": R["id"], "title": title, "description": desc, "tags": pb.get("tags", []), "pinned_comment": pin, "category": pb.get("category", "Sports"), "visibility_on_upload": "private",
           "made_for_kids": False, "altered_content_disclosure": pb.get("altered_content_disclosure", "no (real footage, synthetic narration is disclosed in the description)"), "duration_s": round(tl["duration_s"], 3),
           "caption_file": f"{R['id']}.srt", "cover_frame": f"{R['id']}-first-frame.png", "status_tag": story["status"]["tag"], "news_date": story["news_date"], "music": mc,
           "hook_source": hook_source(story), "has_odds": story_has_odds(story),
           "quiz": {"correct": q["correct"], "answer_text": q["answer_text"], "answer_source": q["answer_source"], "note": "internal only; never in title/description/pinned comment"} if q else None,
           "sources": story.get("sources"), "footage_credits": story.get("footage_credits"), "auto_edits": edits, "checks": {"errors": errs, "warnings": warns, "pass": not errs}}
    p = R["out"] / "publish.json"; R["out"].mkdir(parents=True, exist_ok=True); json.dump(out, open(p, "w"), indent=1, ensure_ascii=False); return p, errs


def validate_gfx(g):
    e = []
    if g["fps"] != 30: e.append("fps != 30")
    for c in g["captions"]:
        if not (0 <= c["t0"] < c["t1"] <= g["duration"] + 1e-6): e.append(f"caption out of range {c}")
        n = len(c["text"].split())
        if not 1 <= n <= 4: e.append(f"caption word count {n}: {c['text']}")
        for h in c.get("hi", []):
            if h >= n: e.append(f"caption hi index {h} out of range: {c}")
    for it in g["items"]:
        if it["type"] not in ITEM_TYPES: e.append(f"bad item type {it['type']}")
        if not (0 <= it["t"] and it["t"] + it["len"] <= g["duration"] + 1e-3): e.append(f"item out of range {it['type']} {it['t']}+{it['len']}")
    ids = {s["id"]: s for s in g["subject_tracks"]}
    for it in g["items"]:
        tk = it["props"].get("track")
        if tk and tk not in ids: e.append(f"{it['type']} references unknown subject track '{tk}'")
        elif tk and not (ids[tk]["t0"] - 0.05 <= it["t"] and it["t"] + it["len"] <= ids[tk]["t1"] + 0.05): log(f"warn: {it['type']} at {it['t']}+{it['len']} is not inside subject track '{tk}' [{ids[tk]['t0']}, {ids[tk]['t1']}]")
    return e


# ====================================================================== audio
def speech_mask(vmono, vrms_db):
    """-> (frame mask at 100 Hz, smoothed envelope 0..1 at 100 Hz). Speech = frame RMS within 24 dB of the voice RMS; pauses < 0.28 s count as speech."""
    hop = SR // 100; F = len(vmono) // hop
    r = np.sqrt((vmono[:F * hop].reshape(F, hop) ** 2).mean(1)) + 1e-9
    act = 20 * np.log10(r) > vrms_db - 24
    m = act.copy(); i = 0
    while i < F:                                   # close short gaps
        if not act[i]:
            j = i
            while j < F and not act[j]: j += 1
            if 0 < i and j < F and (j - i) <= 28: m[i:j] = True
            i = j
        else: i += 1
    m = np.concatenate([m[6:], np.zeros(6, bool)])  # duck 60 ms ahead of the voice
    env = np.zeros(F); st = 0.0
    for f in range(F):
        tgt = float(m[f]); tau = DUCK_ATTACK if tgt > st else DUCK_RELEASE
        st += (tgt - st) * (1 - math.exp(-0.01 / tau)); env[f] = st
    return m, env


def biquad_peak(x, f0, gain_db, q):
    from scipy.signal import lfilter
    A = 10 ** (gain_db / 40); w0 = 2 * math.pi * f0 / SR; al = math.sin(w0) / (2 * q); c = math.cos(w0)
    b = [1 + al * A, -2 * c, 1 - al * A]; a = [1 + al / A, -2 * c, 1 - al / A]
    return lfilter(np.array(b) / a[0], np.array(a) / a[0], x, axis=0)


def music_bed(path, start, dur):
    from scipy.signal import butter, sosfilt
    n = int(round(dur * SR)); x = load_audio(path, ss=start, dur=dur + 2.0)
    if len(x) < n:                                  # too short: loop the available part with a 1.5 s equal-power crossfade
        seg = x; cf = int(1.5 * SR); out = seg.copy()
        while len(out) < n + cf:
            fo = np.cos(np.linspace(0, math.pi / 2, cf))[:, None]; fi = np.sin(np.linspace(0, math.pi / 2, cf))[:, None]
            out = np.concatenate([out[:-cf], out[-cf:] * fo + seg[:cf] * fi, seg[cf:]])
        x = out
    x = x[:n]
    x = sosfilt(butter(2, 60, "highpass", fs=SR, output="sos"), x, axis=0)       # keep sub-bass out of the mix
    x = biquad_peak(x, 2200, -2.5, 0.8)                                            # small mid scoop so the voice stays intelligible
    return level_music(x)


def level_music(x, strength=0.65, maxdb=8.0):
    """Slow gain riding: pulls passages that are far louder/quieter than the track average back toward it (65 %), so the -10 dB / -4 dB targets hold
    while beats and transients inside a 0.4 s window are untouched."""
    from scipy.ndimage import gaussian_filter1d
    hop = SR // 100; F = len(x) // hop; mono = x[:F * hop].mean(1)
    p = (mono.reshape(F, hop) ** 2).mean(1); w = 40
    loc = np.convolve(np.pad(p, (w // 2, w - w // 2 - 1), mode="edge"), np.ones(w) / w, "valid")
    db = 10 * np.log10(loc + 1e-12); ref = 10 * np.log10(p.mean() + 1e-12)
    g = np.clip(-strength * (db - ref), -maxdb, maxdb); g = gaussian_filter1d(g, 50)
    gs = np.interp(np.arange(len(x)) / hop, np.arange(F) + 0.5, g)
    return x * (10 ** (gs / 20))[:, None].astype(np.float32)


def sfx_clip(name):
    f, st, ln, fi, fo, rev = SFX_BANK[name]
    x = load_audio(ROOT / f, ss=st, dur=ln, ch=1)[:, 0]
    if rev: x = x[::-1].copy()
    a = max(1, int(fi * SR)); b = max(1, int(fo * SR)); x[:a] *= np.linspace(0, 1, a); x[-b:] *= np.linspace(1, 0, b)
    return x / (np.abs(x).max() + 1e-9)


def build_audio(R, story, tl, voice, args=None):
    work = R["work"]; (work / "stems").mkdir(parents=True, exist_ok=True)
    N = tl["frames"]; n = N * SR // FPS; dur = tl["duration_s"]
    vo = np.zeros(n, np.float32)
    for L in tl["lines"]:
        x = load_audio(L["wav"], ch=1)[:, 0]; i = int(round(L["voice_start_s"] * SR)); j = min(n, i + len(x)); vo[i:j] += x[:j - i]
    hop = SR // 100; F = len(vo) // hop; fr = np.sqrt((vo[:F * hop].reshape(F, hop) ** 2).mean(1))
    on = fr > 10 ** (-40 / 20); vrms = float(np.sqrt(np.mean(fr[on] ** 2))) if on.any() else 0.1; vrms_db = 20 * math.log10(vrms)
    mask, env = speech_mask(vo, vrms_db)
    # music
    mpath = find_music(story["music"]["track"]); m = story["music"]
    bed = music_bed(mpath, float(m.get("start_s", 0.0)), dur)
    bed = np.pad(bed, ((0, max(0, n - len(bed))), (0, 0)))[:n]
    mus_rms = float(np.sqrt(np.mean(bed ** 2))) + 1e-9
    tgrid = (np.arange(n) / SR) * 100 + 0.0; e_s = np.interp(tgrid, np.arange(F) + 0.5, env)
    g_db = MUSIC_GAP_DB + e_s * (MUSIC_SPEECH_DB - MUSIC_GAP_DB) + float(m.get("level", 0.0))
    gain = (vrms / mus_rms) * 10 ** (g_db / 20)
    fi = int(MUSIC_FADE_IN * SR); fo = int(MUSIC_FADE_OUT * SR)
    fade = np.ones(n); fade[:fi] = np.sin(np.linspace(0, math.pi / 2, fi)) ** 2; fade[-fo:] = np.cos(np.linspace(0, math.pi / 2, fo)) ** 2
    music = bed * (gain * fade)[:, None]
    # closed-loop level check: measured music RMS vs voice RMS in speech / pause windows (away from the fades)
    ok_zone = np.zeros(F, bool); ok_zone[int(0.6 * 100):F - int(2.0 * 100)] = True
    mf = np.sqrt((music[:F * hop].mean(1).reshape(F, hop) ** 2).mean(1)); mfs = np.sqrt((music[:F * hop, 0].reshape(F, hop) ** 2).mean(1) / 2 + (music[:F * hop, 1].reshape(F, hop) ** 2).mean(1) / 2)
    sp_sel = (env > 0.95) & ok_zone; gp_sel = (env < 0.45) & ok_zone & ~mask
    def rel(sel):
        return None if sel.sum() < 15 else round(20 * math.log10(math.sqrt(np.mean(mfs[sel] ** 2)) / vrms), 2)
    sp0 = rel(sp_sel); corr = 0.0
    if sp0 is not None and abs(sp0 - (MUSIC_SPEECH_DB + float(m.get("level", 0)))) > 0.4:
        corr = (MUSIC_SPEECH_DB + float(m.get("level", 0))) - sp0; corr = max(-6, min(6, corr)); music *= 10 ** (corr / 20); mfs *= 10 ** (corr / 20)
    sp_rel, gp_rel = rel(sp_sel), rel(gp_sel)
    # SFX (max 2)
    sfx = np.zeros(n, np.float32); sfx_placed = []
    for L in tl["lines"]:
        ln = story["lines"][L["i"]]; toks = None
        for fx in ln.get("sfx", []) or []:
            if "at_word" in fx and toks is None: toks = line_tokens(ln["vo"], voice["words"][L["i"]], voice["durs"][L["i"]])
            t = abs_time(fx, L, toks); x = sfx_clip(fx["name"]); info = {}
            if fx["name"] == "ding":
                # B5: quiet card-ding (default -16 dB rel. voice, never louder than -14) whose attack ends >= 0.12 s before the reveal voice onset
                gdb = min(float(fx.get("gain", DING_DEFAULT_DB)), DING_MAX_DB)
                env = np.abs(x); attack = float(np.argmax(env)) / SR
                if ln.get("role") == "reveal":
                    vx = load_audio(L["wav"], ch=1)[:, 0]; nz = np.where(np.abs(vx) > 10 ** (-40 / 20))[0]
                    onset = L["voice_start_s"] + (nz[0] / SR if len(nz) else 0.0); latest = onset - DING_CLEAR_S - attack
                    info = {"voice_onset_s": round(onset, 3), "attack_s": round(attack, 3), "requested_t": round(t, 3)}
                    if t > latest: t = latest; info["moved_earlier"] = True
                    info["attack_end_before_onset_s"] = round(onset - (t + attack), 3)
            else: gdb = float(fx.get("gain", -5.0))
            amp = vrms * 10 ** (gdb / 20) / (float(np.sqrt(np.mean(x ** 2))) + 1e-9); amp = min(amp, 0.7 / (np.abs(x).max() + 1e-9))
            i = int(round(max(0, t) * SR)); j = min(n, i + len(x)); sfx[i:j] += (x * amp)[:j - i]; sfx_placed.append({"name": fx["name"], "t": round(t, 3), "gain_db_rel_voice": gdb, **info})
    if len(sfx_placed) > 2: raise ValueError("more than 2 SFX")
    voice_st = np.stack([vo, vo], 1); sfx_st = np.stack([sfx, sfx], 1)
    pre = voice_st + music + sfx_st
    for nm, arr in (("voice", voice_st), ("music", music), ("sfx", sfx_st)): write_wav(work / "stems" / f"{nm}.wav", arr)
    pre_path = work / "mix_pre.wav"; write_wav(pre_path, pre, "pcm_f32le")
    m1 = sh(["ffmpeg", "-hide_banner", "-nostats", "-i", pre_path, "-af", f"loudnorm=I={LUFS}:TP={TP}:LRA=11:print_format=json", "-f", "null", "-"]).stderr
    mj = json.loads(m1[m1.rfind("{"):m1.rfind("}") + 1])
    ln_ = (f"loudnorm=I={LUFS}:TP={TP}:LRA=11:measured_I={mj['input_i']}:measured_TP={mj['input_tp']}:measured_LRA={mj['input_lra']}:measured_thresh={mj['input_thresh']}"
           f":offset={mj['target_offset']}:linear=true,aresample={SR}")
    mix_path = work / "mix.wav"
    sh(["ffmpeg", "-v", "error", "-y", "-i", pre_path, "-af", ln_, "-ar", str(SR), "-ac", "2", "-c:a", "pcm_s24le", mix_path])
    pre_path.unlink()
    meas = ebur(mix_path); samp = float(np.abs(load_audio(mix_path)).max())
    stats = {"mix": str(mix_path), "duration_s": dur, "voice_rms_dbfs": round(vrms_db, 2), "music_vs_voice_db_in_speech": sp_rel, "music_vs_voice_db_in_pauses": gp_rel,
             "music_target_db": {"speech": MUSIC_SPEECH_DB + float(m.get("level", 0)), "pauses": MUSIC_GAP_DB + float(m.get("level", 0))}, "music_level_correction_db": round(corr, 2),
             "duck": {"attack_tau_s": DUCK_ATTACK, "release_tau_s": DUCK_RELEASE, "lookahead_s": 0.06}, "music_fade_in_s": MUSIC_FADE_IN, "music_fade_out_s": MUSIC_FADE_OUT,
             "music_file": str(mpath), "music_highpass_hz": 60, "sfx": sfx_placed, "loudnorm_pass1_in": {k: mj[k] for k in ("input_i", "input_tp", "input_lra")},
             "final_I_lufs": meas["I"], "final_TP_dbtp": meas["TP"], "final_LRA": meas["LRA"], "final_sample_peak": round(samp, 4)}
    json.dump(stats, open(work / "mix.json", "w"), indent=1)
    return stats


# ====================================================================== video
def shot_chain(S, idx, c, hp_f, in_ss, in_t):
    """filtergraph text for one shot input idx -> label sK. total frames = head+n+tail."""
    tot = S["head_f"] + S["n"] + S["tail_f"]; rate = S["rate"]
    f = ["setpts=PTS-STARTPTS"]
    if (c["w"], c["h"]) != (W, H): f.append(f"scale={W}:{H}:force_original_aspect_ratio=increase:flags=lanczos,crop={W}:{H}")
    if abs(rate - 1) > 1e-3:
        f.append(f"setpts=PTS/{rate:.5f}")
        f.append("framerate=fps=30:interp_start=0:interp_end=255:scene=100" if rate < 1 else "fps=30")
    else: f.append("fps=30")
    if S.get("loop"): f.append("trim=end_frame=1,setpts=PTS-STARTPTS")      # B7: one frame (= the frame-0 source frame), cloned below
    if hp_f > 0: f.append(f"tpad=start_mode=clone:start_duration={hp_f / FPS:.5f}")
    f.append("tpad=stop_mode=clone:stop_duration=8")
    f.append(f"trim=end_frame={tot}"); f.append("setpts=PTS-STARTPTS")
    if S["drift"] > 0:
        d = S["drift"]; z = f"1+{d}*on/{tot}" if S["drift_dir"] == "in" else f"1+{d}*(1-on/{tot})"
        f.append(f"scale={W * 2}:{H * 2}:flags=bicubic,zoompan=z='{z}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=1:s={W}x{H}:fps=30")
    elif S.get("loop_zoompan"):                    # same resampling path and zoom as shot 0 at its first frame -> identical pixels
        f.append(f"scale={W * 2}:{H * 2}:flags=bicubic,zoompan=z='{S.get('loop_zoom', 1.0)}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=1:s={W}x{H}:fps=30")
    f.append("format=yuv420p,setsar=1,settb=1/30")
    return f"[{idx}:v]" + ",".join(f) + f"[s{idx}]"


GRADE_FMT = ("curves=all='0/0 0.12/0.095 0.5/0.5 0.88/0.905 1/1',colorbalance=rs=-0.02:bs=0.03:rh=0.025:bh=-0.02,eq=saturation=1.04,"
         "vignette=angle=PI/5.5:mode=forward,noise=alls={grain}:allf=t")


def build_video(R, story, tl, args):
    work = R["work"]; out = R["out"]; out.mkdir(parents=True, exist_ok=True)
    mix = work / "mix.wav"
    if not mix.exists(): raise FileNotFoundError("mix.wav missing - run --stage audio first")
    gfx = work / "gfx.mov"; has_gfx = gfx.exists()
    if not has_gfx:
        if args.require_gfx: raise FileNotFoundError(gfx)
        log("WARNING: no gfx.mov - building without overlay")
    inputs = []; chains = []; labels = []
    for idx, S in enumerate(tl["shots"]):
        c = tl["clip_objs"][S["clip"]]; rate = S["rate"]
        s0 = S["a"] - S["head_f"] / FPS * rate
        hp = int(round(-s0 / rate * FPS)) if s0 < 0 else 0; ss = max(0.0, s0)
        if S.get("loop"): s0 = ss = S["a"]; hp = 0                              # B7: seek exactly to shot 0's first source frame
        tot = S["head_f"] + S["n"] + S["tail_f"]; t_in = min(c["C"] - ss, (tot - hp) / FPS * rate + 0.2)
        if os.environ.get("V13_STAGGER"): inputs += ["-itsoffset", f"{max(0.0, S['f0'] / FPS - S['head_f'] / FPS):.4f}"]   # opt-in: read inputs in shot order (ffmpeg otherwise decodes all 25 clips in lockstep -> 18 GB RSS, killed under memory pressure); graph strips offsets with setpts=PTS-STARTPTS
        inputs += ["-ss", f"{ss:.4f}", "-t", f"{max(0.1, t_in):.4f}", "-i", str(c["path"])]
        chains.append(shot_chain(S, idx, c, hp, ss, t_in))
    # group consecutive hard cuts, fold groups with xfade
    groups = []; cur = [0]
    for k in range(1, len(tl["shots"])):
        if tl["shots"][k]["into"] != "cut": groups.append(cur); cur = [k]
        else: cur.append(k)
    groups.append(cur); gl = []; glen = []
    for gi, g in enumerate(groups):
        ls = "".join(f"[s{k}]" for k in g); tot = sum(tl["shots"][k]["head_f"] + tl["shots"][k]["n"] + tl["shots"][k]["tail_f"] for k in g)
        if len(g) > 1: chains.append(f"{ls}concat=n={len(g)}:v=1:a=0,settb=1/30[g{gi}]")
        else: chains.append(f"[s{g[0]}]null[g{gi}]")
        glen.append(tot)
    acc = "g0"; acc_len = glen[0]
    for gi in range(1, len(groups)):
        sh_ = tl["shots"][groups[gi][0]]; d = sh_["into_f"]; kind = TRANSITIONS[sh_["into"]]
        chains.append(f"[{acc}][g{gi}]xfade=transition={kind}:duration={d / FPS:.5f}:offset={(acc_len - d) / FPS:.5f},settb=1/30,fps=30[x{gi}]")
        acc = f"x{gi}"; acc_len = acc_len + glen[gi] - d
    assert acc_len == tl["frames"], (acc_len, tl["frames"])
    graph = ";".join(chains) + f";[{acc}]{GRADE_FMT.format(grain=args.grain)},format=yuv420p[vg]"
    nin = len(tl["shots"])
    master = out / f"{R['id']}-v13.mp4"; dur = tl["duration_s"]
    two_pass = bool(os.environ.get("V13_TWOPASS")) and has_gfx      # opt-in: ffmpeg decodes the 16 MB/frame ProRes overlay far ahead of the slow picture graph (RSS 19 GB -> killed). Pass A = graded picture (lossless), pass B = overlay + audio + final encode
    if two_pass:
        base = work / "base_nogfx.mkv"
        heavy(["ffmpeg", "-v", "error", "-y", *inputs, "-filter_complex", graph + ";[vg]null[vout]", "-map", "[vout]", "-t", f"{dur:.4f}", "-c:v", "libx264", "-preset", "ultrafast", "-qp", "0", "-pix_fmt", "yuv420p", "-r", "30", str(base)])
        inputs = ["-i", str(base)]; graph = "[0:v]null[vg]"; nin = 1
    if has_gfx:
        inputs += ["-i", str(gfx)]; graph += f";[{nin}:v]fps=30,format=yuva444p10le[ov];[vg][ov]overlay=format=auto:eof_action=pass:shortest=0,format=yuv420p[vout]"
    else: graph += ";[vg]null[vout]"
    inputs += ["-i", str(mix)]; ai = nin + (1 if has_gfx else 0)
    cmd = ["ffmpeg", "-v", "error", "-y", *inputs, "-filter_complex", graph, "-map", "[vout]", "-map", f"{ai}:a", "-t", f"{dur:.4f}",
           "-c:v", "libx264", "-preset", args.preset, "-crf", str(args.crf), "-profile:v", "high", "-level", "4.2", "-pix_fmt", "yuv420p", "-r", "30", "-g", "60", "-bf", "3",
           "-x264-params", "aq-mode=3:deblock=-1,-1", "-maxrate", args.maxrate, "-bufsize", f"{int(args.maxrate[:-1]) * 2}M", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709",
           "-c:a", "aac", "-b:a", "256k", "-ar", "48000", "-ac", "2", "-movflags", "+faststart", str(master)]
    t0 = time.time(); (work / "ffmpeg_master.cmd.txt").write_text(" ".join(json.dumps(c) for c in cmd)); heavy(cmd); log(f"master encoded in {time.time() - t0:.0f}s: {master.stat().st_size / 1e6:.1f} MB")
    res = {"master": master, "gfx_overlay": has_gfx}
    # cover frame
    cover = out / f"{R['id']}-first-frame.png"; sh(["ffmpeg", "-v", "error", "-y", "-ss", f"{args.cover_t}", "-i", master, "-frames:v", "1", cover]); res["first_frame"] = cover
    # upload copy <= 9.4 MB: two-pass bitrate
    if not args.no_upload:
        up = out / f"{R['id']}-v13-upload.mp4"; limit = 9.4e6; abr = 128000; share = 0.955; pl = work / "x264_2pass"
        for attempt in range(3):
            vb = int((limit * share * 8 / dur - abr * 1.04) / 1000)
            base = ["ffmpeg", "-v", "error", "-y", "-i", str(master), "-c:v", "libx264", "-preset", "slow", "-b:v", f"{vb}k", "-maxrate", f"{int(vb * 1.35)}k", "-bufsize", f"{vb * 2}k",
                    "-profile:v", "high", "-pix_fmt", "yuv420p", "-r", "30", "-g", "60", "-x264-params", "aq-mode=3", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-passlogfile", str(pl)]
            heavy(base + ["-pass", "1", "-an", "-f", "null", "/dev/null"])
            heavy(base + ["-pass", "2", "-c:a", "aac", "-b:a", "128k", "-ar", "48000", "-ac", "2", "-movflags", "+faststart", str(up)])
            if up.stat().st_size <= limit: break
            share *= limit / up.stat().st_size * 0.985
        for p in work.glob("x264_2pass*"): p.unlink()
        res["upload"] = up; res["upload_video_kbps"] = vb
    return res


# ====================================================================== QC
def run_qc(R, story, tl, vres, mix_stats, gfx):
    master = vres["master"]; pr = probe(master); vs = [s for s in pr["streams"] if s["codec_type"] == "video"][0]; as_ = [s for s in pr["streams"] if s["codec_type"] == "audio"][0]
    m = ebur(master)
    bd = sh(["ffmpeg", "-hide_banner", "-nostats", "-i", master, "-vf", "blackdetect=d=0.1:pix_th=0.10", "-an", "-f", "null", "-"], check=False).stderr
    black = re.findall(r"black_start:([\d.]+) black_end:([\d.]+)", bd)
    sc = sh(["ffmpeg", "-hide_banner", "-nostats", "-i", master, "-vf", "select='gt(scene,0.30)',showinfo", "-an", "-f", "null", "-"], check=False).stderr
    detected = len(re.findall(r"Parsed_showinfo.*n:", sc))
    planned = len(tl["shots"]) - 1
    dur = float(pr["format"]["duration"]); vd = float(vs.get("duration", dur)); ad = float(as_.get("duration", dur))
    qc = {"id": R["id"], "master": str(master), "size_mb": round(master.stat().st_size / 1e6, 2), "duration_s": round(dur, 3), "video_duration_s": round(vd, 3), "audio_duration_s": round(ad, 3),
          "resolution": f"{vs['width']}x{vs['height']}", "fps": vs["r_frame_rate"], "vcodec": f"{vs['codec_name']} {vs.get('profile')}", "pix_fmt": vs["pix_fmt"], "video_kbps": round(int(vs.get("bit_rate", 0)) / 1000) if vs.get("bit_rate") else None,
          "acodec": f"{as_['codec_name']} {as_['sample_rate']} Hz x{as_['channels']}", "audio_kbps": round(int(as_.get("bit_rate", 0)) / 1000) if as_.get("bit_rate") else None,
          "loudness": {"integrated_lufs": m["I"], "true_peak_dbtp": m["TP"], "lra": m["LRA"]}, "black_intervals": black, "cuts_planned_total": planned, "cuts_planned_hard": planned - sum(1 for s in tl["shots"] if s["into"] != "cut"), "cuts_scene_detected_gt0.30": detected,
          "dissolves_planned": sum(1 for s in tl["shots"] if s["into"] != "cut"), "beats_snapped": tl["beats_snapped"],
          "music_vs_voice_db_in_speech": mix_stats.get("music_vs_voice_db_in_speech"), "music_vs_voice_db_in_pauses": mix_stats.get("music_vs_voice_db_in_pauses"), "sfx_count": len(mix_stats.get("sfx", [])),
          "gfx_overlay_applied": vres["gfx_overlay"], "captions": len(gfx["captions"]), "hud_items": len(gfx["items"]), "plan_warnings": tl["warnings"]}
    if "upload" in vres:
        u = vres["upload"]; qc["upload"] = {"path": str(u), "size_bytes": u.stat().st_size, "size_mb": round(u.stat().st_size / 1e6, 3), "le_9_4MB": u.stat().st_size <= 9.4e6, "video_kbps_target": vres["upload_video_kbps"]}
    # B4: black intervals that coincide (+-0.1 s) with DESIGNED covers are not failures; only unplanned black fails
    spans = designed_cover_spans(gfx); unplanned = []; designed = []; qc_warn = []
    for a, b in black:
        a, b = float(a), float(b); sp = next((x for x in spans if a >= x[0] - 0.1 and b <= x[1] + 0.1), None)
        if sp: designed.append({"black": [a, b], "len_s": round(b - a, 3), "cover": sp[2]})
        elif b - a >= 0.12: unplanned.append([a, b])
        if sp and b - a > 0.2: qc_warn.append(f"designed cover '{sp[2]}' is black for {b - a:.2f}s (> 0.2 s) at {a:.2f}-{b:.2f}")
    qc["black_designed"] = designed; qc["black_unplanned"] = unplanned
    srtp = R["out"] / f"{R['id']}.srt"; sc_ = srt_check(srtp, dur) if srtp.exists() else {"cues": 0, "errors": ["srt missing"]}; qc["srt"] = sc_
    try: qc["loop_echo"] = loop_echo_diff(master, R["work"] / "gfx.mov" if vres["gfx_overlay"] else None, tl["frames"])
    except Exception as ex: qc["loop_echo"] = {"error": str(ex)[:300]}
    if (qc["loop_echo"].get("mean_abs_diff") or 0) >= 6: qc_warn.append(f"loop echo: last vs first base-frame mean abs diff {qc['loop_echo'].get('mean_abs_diff')} (target < 6)")
    qc["warnings"] = qc_warn
    chk = {"resolution_1080x1920": qc["resolution"] == "1080x1920", "fps_30": qc["fps"] == "30/1", "av_len_match_<0.1s": abs(vd - ad) < 0.1, "dur_matches_plan_<0.1s": abs(dur - tl["duration_s"]) < 0.1,
           "lufs_-14_+-1": m["I"] is not None and abs(m["I"] + 14) <= 1.0, "true_peak_<=-1.0": m["TP"] is not None and m["TP"] <= -1.0, "no_unplanned_black_frames": not unplanned,
           "srt_valid": not sc_["errors"], "duration_<=58s": dur <= 58.0 + 1e-3,
           "sfx_<=2": qc["sfx_count"] <= 2, "upload_<=9.4MB": qc.get("upload", {}).get("le_9_4MB", True),
           "music_audible_speech_-9..-11": (mix_stats.get("music_vs_voice_db_in_speech") is not None and -11.5 <= mix_stats["music_vs_voice_db_in_speech"] <= -8.5)}
    qc["checks"] = chk; qc["pass"] = all(chk.values())
    json.dump(qc, open(R["out"] / "qc.json", "w"), indent=1, default=str)
    return qc


def designed_cover_spans(gfx):
    """[(t0, t1, label)] of every planned full-cover moment in gfx.json: cover transitions (whole item), the quiz hourglass window
    (think + pinch), the quiz reveal-large card, interludes."""
    out = []
    for it in (gfx or {}).get("items", []):
        p = it.get("props", {}); t, l = float(it["t"]), float(it["len"])
        if it["type"] == "transition": out.append((t, t + l, f"transition:{p.get('kind')}:{p.get('mode', 'cover')}"))
        elif it["type"] == "interlude": out.append((t, t + l, "interlude"))
        elif it["type"] == "quiz_card" and "t_think" in p:
            rl = float(p.get("reveal_large_s", 3.0)); out.append((t + p["t_think"], t + p["t_reveal"] + rl, "quiz think+reveal pinch"))
    return out


def loop_echo_diff(master, gfx_mov, nframes, size=(270, 480)):
    """B7 metric: mean abs difference (0..255, RGB) between the first and the last frame of the master, measured only where the overlay
    (gfx.mov) is fully transparent in BOTH frames, i.e. on the base picture. Without gfx.mov the whole frame is used."""
    w, h = size
    def grab(path, n, fmt, ch):
        raw = subprocess.check_output(["ffmpeg", "-v", "error", "-nostdin", "-i", str(path), "-vf", f"select=eq(n\\,{n}),scale={w}:{h}:flags=area", "-frames:v", "1",
                                       "-f", "rawvideo", "-pix_fmt", fmt, "-"])
        return np.frombuffer(raw, np.uint8).reshape(h, w, ch).astype(np.float32)
    f0 = grab(master, 0, "rgb24", 3); f1 = grab(master, nframes - 1, "rgb24", 3)
    mask = np.ones((h, w), bool)
    if gfx_mov and Path(gfx_mov).exists():
        a0 = grab(gfx_mov, 0, "rgba", 4)[..., 3]; a1 = grab(gfx_mov, nframes - 1, "rgba", 4)[..., 3]; mask = (a0 < 4) & (a1 < 4)
    if mask.sum() < 100: return {"mean_abs_diff": None, "mask_frac": round(float(mask.mean()), 3), "note": "overlay covers almost everything"}
    d = float(np.abs(f0 - f1)[mask].mean())
    return {"mean_abs_diff": round(d, 2), "mask_frac": round(float(mask.mean()), 3), "target": "< 6", "pass": d < 6}


# ====================================================================== main
def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("story"); ap.add_argument("--stage", default="all", choices=["gfxjson", "audio", "video", "all"])
    ap.add_argument("--validate", action="store_true"); ap.add_argument("--story-file"); ap.add_argument("--work"); ap.add_argument("--voice-dir"); ap.add_argument("--out-dir")
    ap.add_argument("--cover-t", type=float, default=0.0); ap.add_argument("--crf", type=int, default=16); ap.add_argument("--preset", default="slow")
    ap.add_argument("--grain", type=int, default=3, help="film grain strength (noise alls), 0 = off"); ap.add_argument("--maxrate", default="35M"); ap.add_argument("--no-upload", action="store_true"); ap.add_argument("--require-gfx", action="store_true"); ap.add_argument("--no-drift", action="store_true"); ap.add_argument("--no-beat-snap", action="store_true")
    ap.add_argument("--music-json", help="beat map (default v13/music/music.json if present)"); ap.add_argument("--today", help="YYYY-MM-DD override for the news_date age check")
    a = ap.parse_args()
    R = resolve(a.story, a.story_file, a.work, a.voice_dir, a.out_dir); story = R["story"]
    err, warn = validate_story(story, datetime.date.fromisoformat(a.today) if a.today else None)
    for w in warn: log("warn:", w)
    for e in err: log("ERROR:", e)
    if err: sys.exit(2)
    log(f"story '{R['id']}' valid ({len(story['lines'])} lines)")
    if a.validate: return
    R["work"].mkdir(parents=True, exist_ok=True)
    voice = load_voice(R)
    for x in apply_display_vo(story, voice): log("display vo:", x)
    tl = plan(R, story, voice, a)
    for w in tl["warnings"]: log("plan warning:", w)
    log(f"timeline: {tl['frames']} frames = {tl['duration_s']:.2f}s, {len(tl['shots'])} shots, speech {tl['speech_s']:.1f}s, beats used={tl['beats_used']} snapped={tl['beats_snapped']}")
    gfx = None
    if a.stage in ("gfxjson", "video", "all"):
        gfx = build_gfx(tl, story, voice); ge = validate_gfx(gfx)
        for x in gfx.pop("_suppress_log", []): log("caption suppress:", x)
        json.dump(gfx, open(R["work"] / "gfx.json", "w"), indent=1, ensure_ascii=False)
        tlj = {k: v for k, v in tl.items() if k != "clip_objs"}
        for S in tlj["shots"]: S.pop("spec", None); S["t0_s"] = round(S["f0"] / FPS, 4); S["t1_s"] = round((S["f0"] + S["n"]) / FPS, 4)
        json.dump(tlj, open(R["work"] / "timeline.json", "w"), indent=1, default=str)
        log(f"gfx.json: {len(gfx['captions'])} captions, {len(gfx['items'])} items, {len(gfx['subject_tracks'])} subject tracks; contract check: {'OK' if not ge else ge}")
        if ge: sys.exit(3)
        if gfx.get("style") == "dot":
            vp = subprocess.run(["node", str(DOT_GFX / "validate.mjs"), str(R["work"] / "gfx.json")], capture_output=True, text=True)
            log("gfx_dot validate:", (vp.stdout + vp.stderr).strip()[-1500:]); 
            if vp.returncode: sys.exit(4)
        sp, nc = write_srt(R, tl, story, voice); sc_ = srt_check(sp, tl["duration_s"]); log(f".srt: {sp} ({nc} cues) check: {'OK' if not sc_['errors'] else sc_['errors']}")
        if story.get("publish") or story.get("quiz"):
            pp, pe = write_publish(R, tl, story, gfx); log(f"publish.json: {pp} errors={pe}")
        if sc_["errors"]: sys.exit(5)
    stats = None
    if a.stage in ("audio", "all") or (a.stage == "video" and not (R["work"] / "mix.wav").exists()):
        stats = build_audio(R, story, tl, voice, a); log("audio:", json.dumps({k: stats[k] for k in ("voice_rms_dbfs", "music_vs_voice_db_in_speech", "music_vs_voice_db_in_pauses", "final_I_lufs", "final_TP_dbtp", "final_LRA", "sfx")}))
    if a.stage in ("video", "all"):
        if stats is None: stats = json.load(open(R["work"] / "mix.json"))
        if gfx is None and (R["work"] / "gfx.json").exists(): gfx = json.load(open(R["work"] / "gfx.json"))
        vres = build_video(R, story, tl, a); qc = run_qc(R, story, tl, vres, stats, gfx)
        log("QC:", json.dumps({k: qc[k] for k in ("duration_s", "resolution", "fps", "size_mb", "loudness", "cuts_planned_hard", "cuts_scene_detected_gt0.30", "black_intervals", "music_vs_voice_db_in_speech", "music_vs_voice_db_in_pauses", "checks", "pass")}, default=str))
        if "upload" in qc: log("upload:", qc["upload"])


if __name__ == "__main__":
    main()
