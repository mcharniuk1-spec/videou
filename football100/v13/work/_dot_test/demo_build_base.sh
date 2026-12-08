#!/bin/bash
# Builds demo_base.mp4 (36.2 s, 1080x1920 30 fps, 1086 frames). Round 2: S6 is ONE scene-change-free range (bg.mp4 f118-178) and S7 is the FREEZE
# of S6's last frame (no cut at 25.2 s: the shot simply stops, one continuous image into the think window) with a SUB-PIXEL push-in (demo_s7.py).
# S8 holds frame 0 of t1_closeup, so the LAST video frame is the FIRST frame of S1 (the loop is seamless; the end card dissolves onto it).
# Cover cut times (from `node gfx_dot/cuts.mjs`): 6.4 / 10.5 / 14.6 / 20.6 (frames 192, 315, 438, 618). No cut at 25.2.
# Encoded H.264 crf 14, yuv420p, tagged bt709 / tv.
set -euo pipefail
W="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
T="$W/_tracker_test"; P="$W/_palmier_test"; G="$W/_gfx_test"
D="$W/_dot_test"; S="$D/demo_scratch"
OUT="$D/demo_base.mp4"
mkdir -p "$S"
S6CHAIN="[1:v]trim=start_frame=118:end_frame=179,setpts=1.56*(PTS-STARTPTS),fps=30,trim=end_frame=95,setpts=N/30/TB,setsar=1"
# last frame of S6 (same filter chain as the main graph) = the freeze frame
ffmpeg -v error -y -i "$G/bg.mp4" -vf "${S6CHAIN#\[1:v\]},select=eq(n\,94)" -frames:v 1 "$S/s6_last.png"
# S7: 337 frames (base frames 713..1049 = 23.77 s .. 35.0 s), sub-pixel push-in 1.0 -> 1.134
python3 "$D/demo_s7.py" "$S/s6_last.png" "$S/s7.mp4" 337 0.0004
# S8: hold frame 0 of t1_closeup for 36 frames
ffmpeg -v error -y -i "$T/t1_closeup.mp4" -vf "select=eq(n\,0)" -frames:v 1 "$S/s8_first.png"
ffmpeg -v error -y \
 -i "$T/t1_closeup.mp4" -i "$G/bg.mp4" -i "$T/t4_goal_wide.mp4" -i "$P/clip3.mp4" -i "$T/t3_strike_slowmo.mp4" -i "$S/s7.mp4" -loop 1 -framerate 30 -t 1.3 -i "$S/s8_first.png" \
 -filter_complex "
[0:v]trim=end_frame=72,setpts=N/30/TB,fps=30,setsar=1[v1];
[1:v]trim=start_frame=0:end_frame=117,setpts=1.04*(PTS-STARTPTS),fps=30,trim=end_frame=120,setpts=N/30/TB,setsar=1[v2];
[2:v]setpts=1.43*PTS,fps=30,trim=end_frame=123,setpts=N/30/TB,setsar=1[v3];
[3:v]trim=start_frame=2:end_frame=102,setpts=1.23*(PTS-STARTPTS),fps=30,trim=end_frame=123,setpts=N/30/TB,setsar=1[v4];
[4:v]setpts=1.14*PTS,fps=30,trim=end_frame=180,setpts=N/30/TB,setsar=1[v5];
${S6CHAIN}[v6];
[5:v]trim=end_frame=337,setpts=N/30/TB,fps=30,setsar=1[v7];
[6:v]trim=end_frame=36,setpts=N/30/TB,setsar=1[v8];
[v1][v2][v3][v4][v5][v6][v7][v8]concat=n=8:v=1:a=0,scale=out_color_matrix=bt709:out_range=tv:flags=accurate_rnd+full_chroma_int,format=yuv420p,setparams=colorspace=bt709:color_primaries=bt709:color_trc=bt709:range=tv[o]" \
 -map "[o]" -r 30 -c:v libx264 -crf 14 -preset medium -pix_fmt yuv420p -colorspace bt709 -color_primaries bt709 -color_trc bt709 -color_range tv "$OUT"
ffprobe -v error -count_frames -select_streams v:0 -show_entries stream=nb_read_frames,width,height,r_frame_rate,duration,color_space,color_range -of csv=p=0 "$OUT"
# freeze-frame pick rule (QC): share of pixels within 25 deg of the dot hue (#FF5620 ~ 14 deg) with saturation > 0.45 and value > 0.35 must stay < 1 %
python3 - "$S/s6_last.png" <<'PY'
import sys, colorsys
from PIL import Image
im = Image.open(sys.argv[1]).convert("RGB").resize((270, 480))
n = hit = 0
for r, g, b in im.getdata():
    h, s, v = colorsys.rgb_to_hsv(r / 255, g / 255, b / 255)
    d = min(abs(h * 360 - 14), 360 - abs(h * 360 - 14))
    n += 1
    if d <= 25 and s > 0.45 and v > 0.35:
        hit += 1
print(f"freeze frame dot-hue share: {100*hit/n:.2f} % (rule: < 1 %)")
PY
