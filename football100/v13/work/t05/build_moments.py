#!/usr/bin/env python3
"""Builds moments.json for t05 from verified notes (ffprobe fills res/fps/duration)."""
import json, subprocess, os
ROOT = "<VIDEO_OPS>/research/football100/v13/work/t05"
RIGHTS = "uncleared - third-party broadcast footage; needs clearance or counsel decision"

SRC = {
 "leeds": dict(src_url="https://www.youtube.com/watch?v=xOC1zR6wsB4",
   title="HIGHLIGHTS | Man City 2-0 Leeds | Clean sheet and three points for the Blues at the Etihad!",
   channel="Man City (official)", published="2026-12-03", match="Man City 2-0 Leeds, Premier League, 2026-12-02"),
 "psg": dict(src_url="https://www.youtube.com/watch?v=GiK8cwvu9BE",
   title="HIGHLIGHTS | Man City 2-4 PSG | Six goal thriller at the Etihad!",
   channel="Man City (official)", published="2026-10-15", match="Man City 2-4 PSG, Champions League 2026/27 league phase (video published 2026-10-15)"),
 "ars": dict(src_url="https://www.youtube.com/watch?v=T7Vk4sjuj5Q",
   title="HIGHLIGHTS! Man City 2-1 Arsenal | Haaland fires City to a crucial victory | Premier League",
   channel="Man City (official)", published="2026-04-19", match="Man City 2-1 Arsenal, Premier League 2025/26 (Golden Boot season), 2026-04-19"),
 "rm": dict(src_url="https://www.youtube.com/watch?v=f6J5uTffqso",
   title="HIGHLIGHTS | Real Madrid 5-1 PSV | Champions League",
   channel="Real Madrid (official)", published="2026-11-24", match="Real Madrid 5-1 PSV, Champions League, Bernabeu, Nov 2026"),
}

M = [
 dict(id="m01", src="leeds", src_range=[57.5, 63.0], desc="Leeds goal, real-time wide angle: through ball, Haaland goes round the keeper, ball in (Man City 2-0 Leeds, 40')",
      t_event=3.4, inn=0.3, out=5.2, subj=(3.4, [0.452, 0.425, 0.028, 0.095], "manual: only City attacker through on goal vs keeper; same passage replayed from close angles in m02/m03 (shirt number not legible at this scale). Tiny in frame: needs 1.5-2x punch-in / tracker seed"),
      quality=3, burned=True, notes="Wide tactical angle, Haaland ~100 px tall in 4K. Small scorebug top-left (x .05-.24,y .10-.18) and '39 min' pill bottom-left first 1.5 s. Best used as the geography shot that lands before m02 close-up."),
 dict(id="m02", src="leeds", src_range=[68.56, 74.4], desc="HERO: Haaland run onto pass from a City #7, goes past the diving Leeds keeper and finishes (replay, behind-goal angle, ball hits net)",
      t_event=3.94, inn=0.15, out=5.5, subj=(3.94, [0.4016, 0.1417, 0.3659, 0.7921], "Apple Vision person box seen in peek.py frame; shirt 'HAALAND 9' / captain armband; burned-in lower third 'HAALAND - 40'' + scoreboard 2-0 v Leeds"),
      quality=5, burned=True, notes="Strike frame at t=3.94 s is razor sharp in 4K (leg through the ball, keeper beaten, sliding Leeds player). Burned-in scorebug + 'HAALAND - 40'' lower third top-left (x .05-.24, y .10-.21) visible ~0.9-4.9 s: a 9:16 crop with left edge x>=0.30 excludes it. The first 0.1 s is still a dissolve from the previous shot (use in=0.15). Passer wears #7 (research brief says Ndiaye; name not verifiable from picture). Keeper is the Leeds keeper in green (brief says Trafford; not verified visually)."),
 dict(id="m03", src="leeds", src_range=[75.0, 80.3], desc="Haaland finish from a second replay angle (side/high): dribbles round keeper, shoots into empty net",
      t_event=3.85, inn=1.0, out=5.0, subj=(3.85, [0.4594, 0.2361, 0.1471, 0.6116], "Apple Vision person box + shirt colour; same passage as m02 (keeper and sliding Leeds player match)"),
      quality=4, burned=True, notes="Strike at t=3.85 (right leg swing, ball rolls left). Small '2 0' scorebug top-left. Best slow-mo candidate (25 fps source: use optical-flow interpolation, not frame repeat)."),
 dict(id="m04", src="leeds", src_range=[63.0, 68.4], desc="Haaland goal reaction: fist-pump celebration shot from behind ('HAALAND 9' on back) then close-up face smirk, captain's armband",
      t_event=1.0, inn=0.0, out=5.4, subj=(1.0, [0.1859, 0.1778, 0.5721, 0.8116], "back of shirt reads HAALAND 9; face close-up at t=3.8 box [0.4078,0.1361,0.4346,0.856]"),
      quality=5, burned=True, notes="Celebration 0-2.5 s (name+number visible: perfect for a nameplate), face close-up 3-5.4 s. Scorebug '1 0' top-left (x .05-.24,y .10-.18), small 'GOAL' tag top-left from ~4.0 s."),
 dict(id="m05", src="leeds", src_range=[80.3, 84.1], desc="Ball into the net, goal-line camera behind the post (end of the Haaland goal replay)",
      t_event=1.5, inn=0.0, out=3.6, subj=None,
      quality=3, burned=True, notes="No player; ball rolling into net, camera behind post. Good as a cutaway / insert after the strike. Small scorebug top-left."),
 dict(id="m06", src="psg", src_range=[62.0, 67.4], desc="HERO: Haaland header goal v PSG (cross from City #7, Haaland rises, ball past keeper; score 1-3 after it)",
      t_event=3.2, inn=0.0, out=5.4, subj=(3.2, [0.1906, 0.2472, 0.1456, 0.3755], "Apple Vision person box: #9 with captain's armband seen mid-header (peek frame); name 'HAALAND' on back readable in neighbouring frames"),
      quality=4, burned=False, notes="Clean picture, NO burned-in graphics. 4K but mid-wide: Haaland ~0.37 of frame height at the header; a vertical crop of ~0.32 of the width follows him comfortably. Cross at 0.0-1.5 s, header 3.0-3.4 s, ball in net / keeper beaten 4.6-5.4 s."),
 dict(id="m07", src="psg", src_range=[92.8, 96.7], desc="HERO: Haaland low finish past the PSG keeper from behind the goal (City goal #2, 2-4), keeper sprawled, ball in net",
      t_event=1.9, inn=0.0, out=3.9, subj=(1.9, [0.5453, 0.2389, 0.1721, 0.5755], "Apple Vision person box: #9 'HAALAND' captain's armband in strike frame"),
      quality=5, burned=True, notes="Superb behind-goal angle in 4K. Burned-in YouTube 'Subscribed' pill with bell + mouse cursor top-right (x .76-.94, y .06-.17) from t=0.5 s: crop window must sit left of x=0.74 (Haaland at x .55-.72, ball at x .40: crop x .38-.70 works) or cover it with our HUD."),
 dict(id="m09", src="ars", src_range=[95.0, 103.0], desc="HERO: Haaland sliding poke finish vs Arsenal (2025/26 PL winner, 2-1, 19 Apr 2026): build-up, stretch, ball rolls past keeper into net",
      t_event=5.3, inn=0.0, out=8.0, subj=(5.3, [0.3719, 0.2389, 0.3440, 0.3338], "Apple Vision person box; light-blue #9 horizontal slide, hair bun; title of source video names Haaland as the scorer"),
      quality=4, burned=True, notes="2160p50: only clip with 50 fps (true slow-mo possible). Small '2 1' scorebug top-left. Fast dissolve in first frames removed. Haaland is horizontal at the strike: bbox is wide (0.34 x 0.33)."),
 dict(id="m10", src="ars", src_range=[118.0, 120.0], desc="Haaland close-up reaction after the Arsenal winner: smirk, looks up, hand to ear/chin (full-time Etihad)",
      t_event=0.9, inn=0.25, out=2.0, subj=(0.9, [0.0156, 0.1556, 0.7003, 0.8394], "face fills frame; same player as m09 via source title/match context"),
      quality=4, burned=True, notes="Burned-in full-time banner 'Man City 2-1 Arsenal / Premier League / Full-Time / Etihad Stadium' at y .80-.90, x .25-.75: crop with a >=1.4x punch-in on the face (centre y~0.40) removes it, or overlay our own HUD. 50 fps. First 0.2 s is a dissolve from the bench-hug shot (use in=0.25)."),
 dict(id="m11", src="ars", src_range=[91.8, 94.2], desc="Haaland close-up walking back after scoring (captain's armband, lower third 'Haaland 9')",
      t_event=0.7, inn=0.0, out=2.4, subj=(0.7, [0.3172, 0.1917, 0.4096, 0.8005], "official lower third 'Haaland 9' on screen"),
      quality=3, burned=True, notes="Small official 'Haaland 9' nameplate bottom-left (x .39-.43,y .80-.90) and '2 1' scorebug top-left; replay-style dissolve at start trimmed. 50 fps."),
 dict(id="m12", src="rm", src_range=[45.5, 49.2], desc="Bernabeu atmosphere B-roll: stands full of white-clad fans above the Hyundai ad boards, Real Madrid home match (UCL v PSV, Nov 2026)",
      t_event=None, inn=0.3, out=3.4, subj=None,
      quality=2, burned=True, notes="Official Real Madrid channel but only 1080p30 and a Real Madrid crest watermark top-right (x .91-.96, y .02-.10). Play is in the lower third; stands fill the top third: the vertical crop would show mostly pitch. Banner text 'NO IMPUNITY FOR NEGREIRA' is legible on the board (political/third-party text) - avoid or crop. Use only if a Bernabeu cutaway is essential; otherwise prefer a still photo."),
]

out = []
for m in M:
    s = SRC[m["src"]]
    f = f"{ROOT}/raw/{m['id']}.mp4"
    pr = json.loads(subprocess.check_output(["ffprobe","-v","error","-select_streams","v:0","-show_entries","stream=width,height,r_frame_rate,nb_frames","-show_entries","format=duration","-of","json",f]))
    st = pr["streams"][0]; n,dn = st["r_frame_rate"].split("/")
    d = dict(id=m["id"], desc=m["desc"], file=f, src_url=s["src_url"], title=s["title"], channel=s["channel"],
             published=s["published"], match=s["match"], res=f"{st['width']}x{st['height']}", fps=round(int(n)/int(dn),2),
             duration_s=round(float(pr["format"]["duration"]),3), t_event=m["t_event"], **{"in": m["inn"], "out": m["out"]},
             subject_hint=(None if m["subj"] is None else dict(t=m["subj"][0], bbox=m["subj"][1], how_identified=m["subj"][2])),
             quality=m["quality"], has_burned_in_graphics=m["burned"], notes=m["notes"],
             src_window_s_in_source_video=m["src_range"], rights=RIGHTS,
             codec="x264 CRF10 yuv420p no audio, re-encoded from the best YouTube stream (VP9 2160p) at native res/fps")
    out.append(d)
json.dump(out, open(f"{ROOT}/moments.json","w"), indent=1)
print(len(out), "moments; total s =", round(sum(o["duration_s"] for o in out),1),
      "; usable s =", round(sum(o["out"]-o["in"] for o in out),1))
