#!/usr/bin/env python3
"""Builds demo_gfx.json (36.2 s DOT demo, round 2 fixes) + gfx_dot/examples/demo_dot.gfx.json.
Track = real t4_goal_wide Vision track (small player, wide shot), retimed to the shot (x1.43, +6.4 s).
Compressed stress test: 8 beats in 36 s. A real 55 s video has ~one cover per 6 s; this demo has one per 4-5 s on purpose."""
import json, os
V13 = "<VIDEO_OPS>/research/football100/v13"
src = json.load(open(V13 + "/work/_tracker_test/t4_goal_wide.json"))["subject_track"]   # real Vision track
S3_START, S3_END = 6.4, 10.5
SLOW = (S3_END - S3_START) / 2.8667
track = [{"t": round(S3_START + s["t"] * SLOW, 4), "cx": s["cx"], "cy": s["cy"], "w": s["w"], "h": s["h"]} for s in src if S3_START + s["t"] * SLOW <= S3_END + 1e-6]
D = 36.2
Q_T = 2.3            # quiz card enter (0.1 s before the hard cut at 2.4, overlapping the hook exit)
T_PILL, T_THINK = 5.5, 27.2   # absolute
T_REVEAL = T_THINK + 2.5      # 29.7
RL = 3.2                      # reveal card seconds
g = {
 "fps": 30, "duration": D, "style": "dot",
 "header": {"left": "ABOUT FOOTBALL", "right": "6 DEC 2026 · DOT DEMO"},
 "beat_times": [0, 2.4, 6.4, 10.5, 14.6, 20.6, 25.2, 33.3],
 "hide_subtitle_ranges": [],
 "captions": [
  {"t0": 6.9, "t1": 8.3, "text": "The form player"},
  {"t0": 8.4, "t1": 10.0, "text": "Ten games", "hi": [0]},
  {"t0": 11.1, "t1": 13.1, "text": "It started in 2019", "hi": [3]},
  {"t0": 21.2, "t1": 23.2, "text": "Nothing went right"},
  {"t0": 24.2, "t1": 26.2, "text": "One question left"},
  {"t0": 33.3, "t1": 35.0, "text": "Did you pick B?"}
 ],
 "items": [
  {"type": "frame_furniture", "t": 0, "len": D, "props": {"beats": 8, "chapter_names": ["Hook", "Question", "Player", "Background", "Forecast", "Twist", "Think", "Closer"]}},
  # frame 1 / thumbnail: three ranks, status pill, red full stop
  {"type": "hook_title", "t": 0, "len": 2.2, "props": {"kicker": "The odds were", "hero": "75 %", "sub": "to win the league", "status": "MARKET", "avoid": {"x": 290, "y": 260, "w": 300, "h": 330}}},
  {"type": "quiz_card", "t": Q_T, "len": 35.0 - Q_T, "props": {
     "question": "WHAT ARE THE ODDS NOW?", "question_short": "TITLE ODDS NOW?",
     "options": [{"key": "A", "text": "75 %"}, {"key": "B", "text": "61 %"}, {"key": "C", "text": "48 %"}],
     "correct": "B", "answer_text": "61 %", "answer_source": "DEMO DATA, 6 Dec 2026",
     "t_opt": [0.3, 0.65, 1.0], "t_pill": round(T_PILL - Q_T, 3), "t_think": round(T_THINK - Q_T, 3), "t_reveal": round(T_REVEAL - Q_T, 3), "think_s": 2.5, "reveal_large_s": RL}},
  # cover 1 (cut 6.4): dot_wipe, the dot grows into a GIANT SOLID #FF5620 circle, shrinks onto the tracked player and becomes the ball_marker
  {"type": "transition", "t": 6.0, "len": 0.8, "props": {"kind": "dot_wipe", "anchor": {"x": 540, "y": 900}, "anchor_out": {"track": "p9"}, "hold": 0.1}},
  {"type": "ball_marker", "t": 6.75, "len": 3.2, "props": {"track": "p9", "label": "Striker", "sublabel": "DEMO TRACK", "status": "CONFIRMED"}},
  # cover 2 (cut 10.5): halftone into the archive shot; hero status with the red full stop; lower third
  {"type": "transition", "t": 10.1, "len": 0.8, "props": {"kind": "halftone", "theme": "ink", "anchor": {"x": 540, "y": 960}, "grid": 36}},
  {"type": "hero_word", "t": 11.0, "len": 2.6, "props": {"kicker": "Status", "hero": "REPORTED", "sub": "DEMO DATA · 6 Dec 2026", "dot": "period", "pos": "upper"}},
  # cover 3 (cut 14.6): `card` PAPER -> PAPER INTERLUDE after the bright archive shot (small luma step); the ball becomes the O of SON.
  # Header + counter stay on it (mute-on-paper). len 2.6: the sub is fully visible 2.0 s
  {"type": "transition", "t": 14.3, "len": 0.6, "props": {"kind": "card", "theme": "paper"}},
  {"type": "interlude", "t": 14.6, "len": 2.6, "props": {"theme": "paper", "enter": "cut", "kicker": "Man to watch", "hero": "SON", "sub": "Forward · demo", "dot": "letter:1", "rule": True, "echoes": 2}},
  # forecast: leading number as the hero + one thin bar per row (no card); the source is in the hero sub
  {"type": "prob_bars", "t": 17.2, "len": 3.0, "props": {"y": 330, "title": "TITLE ODDS", "rows": [
     {"label": "ARSENAL", "value": 75, "display": "75 %", "sub": "bet365"},
     {"label": "MAN CITY", "value": 18, "display": "18 %", "sub": "bet365"}], "source": "DEMO DATA", "date": "6 Dec 2026"}},
  # cover 4 (cut 20.6): streak, len 0.9 (12 frames of closing); the label is the previous beat's phrase, not the next hero
  {"type": "transition", "t": 20.15, "len": 0.9, "props": {"kind": "streak", "label": "NO WINS", "seed": 5}},
  {"type": "hero_word", "t": 21.1, "len": 2.6, "props": {"kicker": "Then came", "hero": "4 draws", "sub": "Premier League · DEMO", "dot": "period", "pos": "upper", "count": True}},
  # 25.2 = beat boundary WITHOUT a cover: the shot freezes (one continuous image into the think window), 2 s later the hourglass
  # quiz think: hourglass window, ends under the reveal card
  {"type": "transition", "t": T_THINK, "len": 2.75, "props": {"kind": "hourglass", "mode": "window", "end": "cover", "theme": "ink", "seed": 7}},
  {"type": "end_card", "t": 35.0, "len": 1.2, "props": {"sub": "More football stories.", "sub2": "Numbers with sources."}}
 ],
 "subject_tracks": [{"id": "p9", "t0": track[0]["t"], "t1": track[-1]["t"], "track": track}]
}
for p in ["work/_dot_test/demo_gfx.json", "gfx_dot/examples/demo_dot.gfx.json"]:
    json.dump(g, open(os.path.join(V13, p), "w"), indent=1, ensure_ascii=False)
print("track", track[0]["t"], track[-1]["t"], len(track))
