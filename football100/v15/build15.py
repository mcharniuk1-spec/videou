#!/usr/bin/env python3
"""build15.py - v15 assembler: a thin wrapper that imports v13/build13.py as a module and patches it (v13 stays untouched).

  python3 v15/build15.py <story id | story.json> [--stage gfxjson|audio|video|all] [all build13 options]
        defaults: --story v15/stories/<id>.json  --work v15/work/<id>  --voice-dir v15/voice  --out-dir v15/out/<id>

What v15 changes (spec: v15/AUDIO_SPEC.md, graphics props: v14/gfx_lux/PROPS_LUX.md):
  graphics  DOT_GFX -> v14/gfx_lux (Anton display type, XL hero); new item types spotlight, odometer, blur_type, word_slam, zoom_punch;
            new transition kinds whip, iris; hero sugar keys sweep/neon and transition_in keys dir/stay/rim pass through;
            captions are hidden under blur_type / word_slam (the big type IS the caption there).
  picture   footage-side halves of the effects, read from gfx.json: gblur under blur_type, directional avgblur under whip,
            zoom punch under zoom_punch; optional mono grade (story style.grade = "mono").
  audio     SFX limit 2 -> 7 with per-type max from v14/_tools/sfx_data.py; v14 SFX names (real Mixkit recordings + numpy-made UI sounds);
            voice chain (high-pass, de-ess, mud cut, presence); music -14 dB under speech / -8 dB in pauses (~20 % of the voice),
            rises into cover cuts and punches, -2 dB dips under SFX hits; SFX peak <= VO peak - 6 dB; master -14 LUFS / -1.5 dBTP.
  outputs   <out>/<id>-v15.mp4 (+ -v15-upload.mp4), qc.json with v15 checks.
Heavy encodes still go through v13/tools/slot.sh heavy 3 -- (build13.heavy).
"""
from __future__ import annotations
import importlib.util, json, math, re, subprocess, sys, tempfile
from pathlib import Path
import numpy as np

V15 = Path(__file__).resolve().parent
ROOT = V15.parent
_spec = importlib.util.spec_from_file_location("build13", ROOT / "v13" / "build13.py")
B = importlib.util.module_from_spec(_spec); sys.modules["build13"] = B; _spec.loader.exec_module(B)
sys.path.insert(0, str(ROOT / "v14" / "_tools"))
import sfx_data as SD                                           # v14 SFX library: (id, name, purpose, when, not, max, level, path, url, family)

SR, FPS, log = B.SR, B.FPS, B.log

# ---------------------------------------------------------------- graphics patches
B.DOT_GFX = ROOT / "v14" / "gfx_lux"
LUX_ITEMS = {"spotlight", "odometer", "blur_type", "word_slam", "zoom_punch"}
B.ITEM_TYPES = set(B.ITEM_TYPES) | LUX_ITEMS
B.TKIND_FRAMES = {**B.TKIND_FRAMES, "whip": 16, "iris": 24}
HERO_EXTRA = ("sweep", "neon", "echoes", "count", "scrim")
TRANS_EXTRA = ("dir", "stay", "rim", "fill", "end", "covers_cut")

# ---------------------------------------------------------------- audio constants (owner: music ~20 % of the voice)
B.MUSIC_SPEECH_DB, B.MUSIC_GAP_DB = -14.0, -7.0          # gap target -7: short pauses never reach it fully (release), measured ~-8
B.DUCK_RELEASE = 0.30                                            # v13 0.40: music comes back faster in pauses (owner: 'rises with the edit')
SFX_MAX_TOTAL = 7
SFX_PEAK_MARGIN_DB = 6.0                                        # every SFX cue peak <= VO sample peak - 6 dB
RISE_DB, RISE_PRE_S, RISE_POST_S = 3.0, 0.6, 0.45               # music lifts into cover cuts / punches
SFX_DUCK_DB = 2.0                                               # music dips under SFX hits
VOICE_CHAIN = ("highpass=f=75:poles=2,deesser=i=0.45:m=0.6:f=0.55:s=o,"
               "equalizer=f=260:t=q:w=1.1:g=-1.5,equalizer=f=3400:t=q:w=0.9:g=2.5,equalizer=f=10000:t=h:w=0.7:g=1.0")
SYN = "v15/_tools/sfx"
V15_SFX = {   # name -> (file rel. ROOT, start s, max len s, fade-in s, fade-out s, reverse); licences in v15/SFX_LEDGER.csv
    "sub_drop": ("v13/music/sfx/bass-hit-deep.wav", 0, 1.2, .001, .4, False),
    "impact_hit": ("v13/music/sfx/impact-cinematic.wav", 0, 2.6, .001, .9, False),
    "whoosh_soft": ("v13/music/sfx/stadium-whoosh.wav", 0, 1.5, .01, .3, False),
    "camera_shutter": ("v13/music/sfx/camera-shutter.wav", 0, 0.55, .001, .1, False),
    "card_ding": ("v13/music/sfx/card-ding.wav", 0, 1.6, .001, .6, False),
    "crowd_swell": ("v13/music/sfx/crowd-roar-swell.wav", 0, 3.4, .25, .9, False),
    "ball_kick": ("v13/music/sfx/ball-strike-thud.wav", 0, 0.8, .001, .2, False),
    "heartbeat": ("v13/music/sfx/heartbeat-single.wav", 0, 1.1, .001, .3, False),
    "chant_bed": ("v13/music/sfx/crowd-chant-bed.wav", 0, 2.5, .3, .8, False),
    "ref_whistle": ("v13/music/sfx/whistle-short.wav", 0, 1.05, .001, .2, False),
    "boot_steps": ("v9/sfx/boot_steps_tunnel.mp3", 0, 2.0, .05, .5, False),
    "net_swish": ("v9/sfx/net_swish.mp3", 0, 1.2, .001, .15, False),
    "crowd_groan": ("v9/sfx/crowd_groan.mp3", 0, 2.2, .2, .8, False),
    "applause": ("v9/sfx/applause.mp3", 0, 2.2, .05, .8, False),
    "reverse_cymbal": ("v13/music/sfx/crowd-roar-swell.wav", 0, 1.2, .6, .02, True),
    "ui_tick": (f"{SYN}/ui_tick.wav", 0, 0.06, .0005, .01, False),
    "clock_tick": (f"{SYN}/clock_tick.wav", 0, 0.07, .0005, .01, False),
    "mech_roll": (f"{SYN}/mech_roll.wav", 0, 1.2, .001, .05, False),
    "split_flap": (f"{SYN}/split_flap.wav", 0, 0.7, .001, .1, False),
    "stamp_thud": (f"{SYN}/stamp_thud.wav", 0, 0.45, .0005, .1, False),
    "riser_short": (f"{SYN}/riser_short.wav", 0, 1.4, .05, .02, False),
}
B.SFX_BANK = {**B.SFX_BANK, **V15_SFX}
LIB = {r[0]: {"max": r[5], "level": float(r[6])} for r in SD.SFX}
LIB["reverse_cymbal"] = LIB.get("reverse_cymbal", {"max": 1, "level": -24.0})
LEGACY_ALIAS = {"ding": "card_ding", "whoosh": "whoosh_soft", "bass": "sub_drop", "thud": "ball_kick", "kick": "ball_kick", "net": "net_swish",
                "swell": "crowd_swell", "cheer": "crowd_swell", "groan": "crowd_groan", "chant": "chant_bed", "steps": "boot_steps"}
DING_NAMES = {"ding", "card_ding"}

# ---------------------------------------------------------------- paths
_resolve13 = B.resolve


def resolve15(arg, story_opt=None, work_opt=None, voice_opt=None, out_opt=None):
    if story_opt is None and not (arg.endswith(".json") or "/" in arg): story_opt = str(V15 / "stories" / f"{arg}.json")
    R = _resolve13(arg, story_opt, work_opt, voice_opt, out_opt); sid = R["id"]
    if not work_opt: R["work"] = V15 / "work" / sid
    if not voice_opt: R["voice"] = V15 / "voice"
    if not out_opt: R["out"] = V15 / "out" / sid
    return R


B.resolve = resolve15

# ---------------------------------------------------------------- validation
_validate13 = B.validate_story


def validate15(s, today=None):
    err, warn = _validate13(s, today)
    err = [e for e in err if "the maximum is 2 per video" not in e]
    names = [fx.get("name") for ln in s.get("lines", []) for fx in (ln.get("sfx") or [])]
    if len(names) > SFX_MAX_TOTAL: err.append(f"{len(names)} SFX in the story; the v15 maximum is {SFX_MAX_TOTAL} per video")
    cnt = {}
    for n in names: k = LEGACY_ALIAS.get(n, n); cnt[k] = cnt.get(k, 0) + 1
    for k, c in cnt.items():
        mx = LIB.get(k, {}).get("max")
        if mx is not None and c > mx: err.append(f"SFX '{k}' used {c}x; SFX_LIBRARY max is {mx}")
    nonui = {k for k in cnt if k not in ("ui_tick", "card_ding", "split_flap", "mech_roll", "clock_tick")}
    if len(nonui) > 3: warn.append(f"{len(nonui)} non-UI SFX types ({sorted(nonui)}); SFX_LIBRARY rule 3 says <= 3")
    if s.get("style", {}).get("grade") not in (None, "dot", "mono"): err.append("style.grade must be 'mono' or omitted")
    return err, warn


B.validate_story = validate15

# ---------------------------------------------------------------- gfx.json: pass-through keys + caption hiding
_build_gfx13 = B.build_gfx


def build_gfx15(tl, story, voice):
    g = _build_gfx13(tl, story, voice)
    items = g["items"]
    for L in tl["lines"]:
        ln = story["lines"][L["i"]]
        h = ln.get("hero")
        if h and any(k in h for k in HERO_EXTRA):
            for it in items:
                if it["type"] == "hero_word" and it["props"].get("hero") == h["word"]:
                    it["props"].update({k: h[k] for k in HERO_EXTRA if k in h})
        ti = ln.get("transition_in")
        if ti and any(k in ti for k in TRANS_EXTRA):
            lf = int(ti.get("frames", B.TKIND_FRAMES[ti["kind"]])); lf += lf % 2; t = round((L["f0"] - lf / 2) / FPS, 4)
            for it in items:
                if it["type"] == "transition" and it["props"].get("kind") == ti["kind"] and abs(it["t"] - t) < 0.02:
                    it["props"].update({k: ti[k] for k in TRANS_EXTRA if k in ti})
    hide = g.setdefault("hide_subtitle_ranges", [])
    for it in items:
        if it["type"] in ("blur_type", "word_slam"): hide.append([round(it["t"], 3), round(it["t"] + it["len"], 3)])
    hide.sort()
    return g


B.build_gfx = build_gfx15

# ---------------------------------------------------------------- audio
def voice_chain(vo):
    """high-pass 75 Hz, de-ess (ffmpeg deesser), -1.5 dB at 260 Hz (mud), +2.5 dB at 3.4 kHz (presence), +1 dB air shelf."""
    with tempfile.TemporaryDirectory() as td:
        a, b = Path(td) / "a.wav", Path(td) / "b.wav"
        B.write_wav(a, np.stack([vo, vo], 1), "pcm_f32le")
        B.sh(["ffmpeg", "-v", "error", "-y", "-i", a, "-af", VOICE_CHAIN, "-c:a", "pcm_f32le", b])
        return B.load_audio(b, ch=1)[:, 0].astype(np.float32)[:len(vo)]


def sibilance_db(x):
    """energy of 5-10 kHz relative to 100 Hz-10 kHz, dB, over active frames (for the de-ess report)."""
    from scipy.signal import butter, sosfilt
    hi = sosfilt(butter(4, [5000, 10000], "bandpass", fs=SR, output="sos"), x); al = sosfilt(butter(2, [100, 10000], "bandpass", fs=SR, output="sos"), x)
    return round(10 * math.log10((np.mean(hi ** 2) + 1e-15) / (np.mean(al ** 2) + 1e-15)), 2)


SPEECH_SFX_MARGIN_DB, SPEECH_SFX_MAX_CUT_DB = 10.0, 8.0


def speech_overlap_db(seg, voice, vrms):
    """dB by which the cue must drop so that, in every 100 ms window (sliding, 10 ms hop) where the voice is active (within 20 dB of
    its RMS), the cue RMS stays >= SPEECH_SFX_MARGIN_DB under the voice speech level (vrms). 0 if it already does."""
    w, h = SR // 10, SR // 100
    if len(seg) < w: return 0.0
    c1 = np.concatenate([[0.0], np.cumsum(seg.astype(np.float64) ** 2)]); c2 = np.concatenate([[0.0], np.cumsum(voice.astype(np.float64) ** 2)])
    st = np.arange(0, len(seg) - w + 1, h)
    sr_ = np.sqrt((c1[st + w] - c1[st]) / w) + 1e-12; vr = np.sqrt((c2[st + w] - c2[st]) / w) + 1e-12
    act = vr > vrms * 10 ** (-20 / 20)
    if not act.any(): return 0.0
    return float(max(0.0, 20 * np.log10(np.max(sr_[act]) / vrms) + SPEECH_SFX_MARGIN_DB + 0.3))


def gfx_events(work):
    """(rise times, punch times) from gfx.json: cover-transition cut times, zoom_punch and blur_type starts."""
    gp = work / "gfx.json"; rises = []
    if not gp.exists(): return rises
    for it in json.load(open(gp)).get("items", []):
        p = it.get("props", {})
        if it["type"] == "transition" and p.get("mode", "cover") != "window": rises.append(it["t"] + it["len"] / 2)
        elif it["type"] in ("zoom_punch",): rises.append(it["t"])
        elif it["type"] == "blur_type": rises.append(it["t"] + 0.35)
    return sorted(rises)


def build_audio15(R, story, tl, voice, args=None):
    work = R["work"]; (work / "stems").mkdir(parents=True, exist_ok=True)
    N = tl["frames"]; n = N * SR // FPS; dur = tl["duration_s"]
    vo = np.zeros(n, np.float32)
    for L in tl["lines"]:
        x = B.load_audio(L["wav"], ch=1)[:, 0]; i = int(round(L["voice_start_s"] * SR)); j = min(n, i + len(x)); vo[i:j] += x[:j - i]
    sib_in = sibilance_db(vo)
    vo = voice_chain(vo); sib_out = sibilance_db(vo)
    hop = SR // 100; F = len(vo) // hop; fr = np.sqrt((vo[:F * hop].reshape(F, hop) ** 2).mean(1))
    on = fr > 10 ** (-40 / 20); vrms = float(np.sqrt(np.mean(fr[on] ** 2))) if on.any() else 0.1; vrms_db = 20 * math.log10(vrms)
    vpk = float(np.abs(vo).max()) + 1e-9
    mask, env = B.speech_mask(vo, vrms_db)
    # ---- SFX first (music dips under them)
    sfx = np.zeros(n, np.float32); placed = []
    for L in tl["lines"]:
        ln = story["lines"][L["i"]]; toks = None
        for fx in ln.get("sfx", []) or []:
            if "at_word" in fx and toks is None: toks = B.line_tokens(ln["vo"], voice["words"][L["i"]], voice["durs"][L["i"]])
            name = fx["name"]; key = LEGACY_ALIAS.get(name, name)
            t = B.abs_time(fx, L, toks); x = B.sfx_clip(name); info = {}
            if name in DING_NAMES:
                gdb = min(float(fx.get("gain", B.DING_DEFAULT_DB)), B.DING_MAX_DB); attack = float(np.argmax(np.abs(x))) / SR
                if ln.get("role") == "reveal":
                    vx = B.load_audio(L["wav"], ch=1)[:, 0]; nz = np.where(np.abs(vx) > 10 ** (-40 / 20))[0]
                    onset = L["voice_start_s"] + (nz[0] / SR if len(nz) else 0.0); latest = onset - B.DING_CLEAR_S - attack
                    info = {"voice_onset_s": round(onset, 3), "attack_s": round(attack, 3), "requested_t": round(t, 3)}
                    if t > latest: t = latest; info["moved_earlier"] = True
            else: gdb = float(fx.get("gain", LIB.get(key, {}).get("level", -18.0)))
            amp = vrms * 10 ** (gdb / 20) / (float(np.sqrt(np.mean(x ** 2))) + 1e-9)
            cap = vpk * 10 ** (-SFX_PEAK_MARGIN_DB / 20) / (np.abs(x).max() + 1e-9)           # peak rule
            if amp > cap: info["peak_capped_db"] = round(20 * math.log10(cap / amp), 2); amp = cap
            i = int(round(max(0, t) * SR)); j = min(n, i + len(x))
            over = speech_overlap_db(x[:j - i] * amp, vo[i:j], vrms)                        # SFX_LIBRARY rule 4: never on top of the voice
            if over > 0: red = min(SPEECH_SFX_MAX_CUT_DB, over); amp *= 10 ** (-red / 20); info["speech_cut_db"] = round(red, 2)
            sfx[i:j] += (x * amp)[:j - i]
            placed.append({"name": name, "type": key, "t": round(t, 3), "gain_db_rel_voice_rms": gdb, "peak_db_rel_vo_peak": round(20 * math.log10(np.abs(x * amp).max() / vpk), 2), **info})
    if len(placed) > SFX_MAX_TOTAL: raise ValueError(f"more than {SFX_MAX_TOTAL} SFX")
    # ---- music
    mpath = B.find_music(story["music"]["track"]); m = story["music"]; lvl = float(m.get("level", 0.0))
    bed = B.music_bed(mpath, float(m.get("start_s", 0.0)), dur); bed = np.pad(bed, ((0, max(0, n - len(bed))), (0, 0)))[:n]
    mus_rms = float(np.sqrt(np.mean(bed ** 2))) + 1e-9
    tgrid = np.arange(n) / SR * 100; e_s = np.interp(tgrid, np.arange(F) + 0.5, env)
    g_db = B.MUSIC_GAP_DB + e_s * (B.MUSIC_SPEECH_DB - B.MUSIC_GAP_DB) + lvl
    # rises into cuts / punches (scaled down under speech so the voice stays on top)
    ts = np.arange(n) / SR; rise = np.zeros(n); rises = gfx_events(work)
    for c in rises:
        up = np.clip((ts - (c - RISE_PRE_S)) / RISE_PRE_S, 0, 1) * (ts <= c); dn = np.clip(1 - (ts - c) / RISE_POST_S, 0, 1) * (ts > c)
        rise = np.maximum(rise, np.sin((up + dn) * math.pi / 2) ** 2)
    g_db = g_db + RISE_DB * rise * (1 - 0.7 * e_s)
    # dips under SFX hits
    sf = np.sqrt((sfx[:F * hop].reshape(F, hop) ** 2).mean(1)); hit = (sf > vrms * 10 ** (-30 / 20)).astype(float)
    from scipy.ndimage import gaussian_filter1d
    hit = np.clip(gaussian_filter1d(hit, 4) * 2, 0, 1); g_db = g_db - SFX_DUCK_DB * np.interp(tgrid, np.arange(F) + 0.5, hit)
    gain = (vrms / mus_rms) * 10 ** (g_db / 20)
    fi = int(B.MUSIC_FADE_IN * SR); fo = int(B.MUSIC_FADE_OUT * SR)
    fade = np.ones(n); fade[:fi] = np.sin(np.linspace(0, math.pi / 2, fi)) ** 2; fade[-fo:] = np.cos(np.linspace(0, math.pi / 2, fo)) ** 2
    music = (bed * (gain * fade)[:, None]).astype(np.float32)
    ok_zone = np.zeros(F, bool); ok_zone[60:F - 200] = True
    mfs = np.sqrt((music[:F * hop, 0].reshape(F, hop) ** 2).mean(1) / 2 + (music[:F * hop, 1].reshape(F, hop) ** 2).mean(1) / 2)
    rise_f = np.interp(np.arange(F) + 0.5, tgrid, rise) if n else np.zeros(F)
    sp_sel = (env > 0.95) & ok_zone & (rise_f < 0.05); gp_sel = (env < 0.45) & ok_zone & ~mask & (rise_f < 0.05)
    rel = lambda sel: None if sel.sum() < 15 else round(20 * math.log10(math.sqrt(np.mean(mfs[sel] ** 2)) / vrms), 2)
    sp0 = rel(sp_sel); corr = 0.0
    if sp0 is not None and abs(sp0 - (B.MUSIC_SPEECH_DB + lvl)) > 0.3:
        corr = max(-6, min(6, (B.MUSIC_SPEECH_DB + lvl) - sp0)); music *= 10 ** (corr / 20); mfs *= 10 ** (corr / 20)
    sp_rel, gp_rel = rel(sp_sel), rel(gp_sel)
    # ---- mix + loudnorm (2-pass, linear) -> -14 LUFS / -1.5 dBTP
    voice_st = np.stack([vo, vo], 1); sfx_st = np.stack([sfx, sfx], 1); pre = voice_st + music + sfx_st
    for nm, arr in (("voice", voice_st), ("music", music), ("sfx", sfx_st)): B.write_wav(work / "stems" / f"{nm}.wav", arr)
    pre_path = work / "mix_pre.wav"; B.write_wav(pre_path, pre, "pcm_f32le")
    m1 = B.sh(["ffmpeg", "-hide_banner", "-nostats", "-i", pre_path, "-af", f"loudnorm=I={B.LUFS}:TP={B.TP}:LRA=11:print_format=json", "-f", "null", "-"]).stderr
    mj = json.loads(m1[m1.rfind("{"):m1.rfind("}") + 1])
    ln_ = (f"loudnorm=I={B.LUFS}:TP={B.TP}:LRA=11:measured_I={mj['input_i']}:measured_TP={mj['input_tp']}:measured_LRA={mj['input_lra']}:measured_thresh={mj['input_thresh']}"
           f":offset={mj['target_offset']}:linear=true,aresample={SR}")
    mix_path = work / "mix.wav"
    B.sh(["ffmpeg", "-v", "error", "-y", "-i", pre_path, "-af", ln_, "-ar", str(SR), "-ac", "2", "-c:a", "pcm_s24le", mix_path]); pre_path.unlink()
    meas = B.ebur(mix_path)
    if meas["TP"] is not None and meas["TP"] > B.TP + 0.2:                 # loudnorm fell back to dynamic / overshoot: one limiter pass
        tmp = work / "mix_lim.wav"
        B.sh(["ffmpeg", "-v", "error", "-y", "-i", mix_path, "-af", f"alimiter=limit={10 ** ((B.TP - 0.3) / 20):.4f}:attack=2:release=60:level=false", "-c:a", "pcm_s24le", tmp]); tmp.replace(mix_path)
        meas = B.ebur(mix_path)
    samp = float(np.abs(B.load_audio(mix_path)).max())
    stats = {"mix": str(mix_path), "engine": "build15", "duration_s": dur, "voice_rms_dbfs": round(vrms_db, 2), "voice_chain": VOICE_CHAIN,
             "sibilance_5_10k_db": {"before": sib_in, "after": sib_out},
             "music_vs_voice_db_in_speech": sp_rel, "music_vs_voice_db_in_pauses": gp_rel,
             "music_target_db": {"speech": B.MUSIC_SPEECH_DB + lvl, "pauses": B.MUSIC_GAP_DB + lvl}, "music_level_correction_db": round(corr, 2),
             "music_rises_at_s": [round(c, 3) for c in rises], "music_rise_db": RISE_DB, "music_sfx_dip_db": SFX_DUCK_DB,
             "duck": {"attack_tau_s": B.DUCK_ATTACK, "release_tau_s": B.DUCK_RELEASE, "lookahead_s": 0.06},
             "music_file": str(mpath), "sfx": placed, "sfx_peak_rule_db": -SFX_PEAK_MARGIN_DB,
             "loudnorm_pass1_in": {k: mj[k] for k in ("input_i", "input_tp", "input_lra")},
             "final_I_lufs": meas["I"], "final_TP_dbtp": meas["TP"], "final_LRA": meas["LRA"], "final_sample_peak": round(samp, 4)}
    json.dump(stats, open(work / "mix.json", "w"), indent=1)
    return stats


B.build_audio = build_audio15

# ---------------------------------------------------------------- picture: footage halves of the effects + mono grade
GRADE_DOT = B.GRADE_FMT
GRADE_MONO = ("hue=s=0,curves=all='0/0 0.10/0.04 0.5/0.5 0.86/0.94 1/1',eq=contrast=1.06:brightness=-0.01,"
              "vignette=angle=PI/4.5:mode=forward,noise=alls={grain}:allf=t")


def fx_windows(gfx):
    """[(a, b, filter, fin, fout)] footage treatments derived from gfx.json items."""
    out = []
    for it in (gfx or {}).get("items", []):
        p = it.get("props", {}); t, l = float(it["t"]), float(it["len"])
        if it["type"] == "blur_type":
            s = float(p.get("blur", 26)); fi, fo = float(p.get("in_s", 0.35)), float(p.get("out_s", 0.3))
            out.append((t, t + l, f"gblur=sigma={s:.1f}:steps=2", fi, fo))
        elif it["type"] == "transition" and p.get("kind") == "whip":
            c = t + l / 2; h = min(0.3, l / 2 + 0.05)
            out.append((c - h, c + h, "avgblur=sizeX=70:sizeY=1,avgblur=sizeX=40:sizeY=1", h * 0.8, h * 0.8))
        elif it["type"] == "zoom_punch":
            s = float(p.get("strength", 0.08)); d = float(p.get("decay_s", 0.28)); L = min(1.2, d * 4)
            z = f"1+{s:.4f}*exp(-in/30/{d:.3f})"
            out.append((t, t + L, f"scale=2160:3840:flags=bicubic,zoompan=z='{z}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=1:s=1080x1920:fps=30", 0.0, min(0.15, L / 3)))
    return sorted(out)


def grade_for(story, gfx):
    base = GRADE_MONO if story.get("style", {}).get("grade") == "mono" else GRADE_DOT
    pre = []
    for k, (a, b, flt, fi, fo) in enumerate(fx_windows(gfx)):
        fades = []
        if fi > 0: fades.append(f"fade=t=in:st=0:d={fi:.3f}:alpha=1")
        if fo > 0: fades.append(f"fade=t=out:st={max(0.0, b - a - fo):.3f}:d={fo:.3f}:alpha=1")
        br = f"trim=start={a:.4f}:end={b:.4f},setpts=PTS-STARTPTS,{flt},format=yuva420p" + ("," + ",".join(fades) if fades else "") + f",setpts=PTS+{a:.4f}/TB"
        pre.append(f"split=2[fxm{k}][fxb{k}];[fxb{k}]{br}[fxo{k}];[fxm{k}][fxo{k}]overlay=eof_action=pass:format=auto")
    return ",".join(pre + [base]) if pre else base


_build_video13 = B.build_video


def build_video15(R, story, tl, args):
    gp = R["work"] / "gfx.json"; gfx = json.load(open(gp)) if gp.exists() else None
    B.GRADE_FMT = grade_for(story, gfx)
    log("v15 picture fx:", [(round(a, 2), round(b, 2), f.split("=")[0]) for a, b, f, *_ in fx_windows(gfx)], "grade:", story.get("style", {}).get("grade", "dot"))
    res = _build_video13(R, story, tl, args)
    out = R["out"]
    for k in ("master", "upload"):
        p = res.get(k)
        if p and "-v13" in p.name:
            q = p.with_name(p.name.replace("-v13", "-v15")); p.replace(q); res[k] = q
    return res


B.build_video = build_video15

# ---------------------------------------------------------------- QC with v15 targets
_run_qc13 = B.run_qc


def run_qc15(R, story, tl, vres, mix_stats, gfx):
    qc = _run_qc13(R, story, tl, vres, mix_stats, gfx)
    c = qc["checks"]; c.pop("sfx_<=2", None); c.pop("music_audible_speech_-9..-11", None)
    sp = mix_stats.get("music_vs_voice_db_in_speech"); gp = mix_stats.get("music_vs_voice_db_in_pauses")
    c["sfx_<=7"] = qc["sfx_count"] <= SFX_MAX_TOTAL
    c["music_speech_-14_+-1.5"] = sp is not None and abs(sp - B.MUSIC_SPEECH_DB) <= 1.5
    c["music_pauses_-8_+-2.5_or_no_pauses"] = gp is None or abs(gp - B.MUSIC_GAP_DB) <= 2.5
    c["true_peak_<=-1.4"] = qc["loudness"]["true_peak_dbtp"] is not None and qc["loudness"]["true_peak_dbtp"] <= -1.4
    c["sfx_peak_<=vo_peak-6"] = all(s.get("peak_db_rel_vo_peak", -99) <= -SFX_PEAK_MARGIN_DB + 0.05 for s in mix_stats.get("sfx", []))
    qc["engine"] = "build15"; qc["pass"] = all(c.values())
    json.dump(qc, open(R["out"] / "qc.json", "w"), indent=1, default=str)
    return qc


B.run_qc = run_qc15

if __name__ == "__main__":
    B.main()
