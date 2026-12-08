#!/bin/bash
# demo_base.mp4 + demo_gfx.mov -> DOT_DEMO.mp4 (H.264 High, 1080x1920, 30 fps) + contact sheets (every 0.5 s) in demo_fr/
# Round 2 colour pipeline: both inputs are converted to RGB (base: tagged bt709 / tv; overlay mov: untagged ProRes, encoded by Remotion with the
# swscale default matrix, decoded with the same default so the round trip is exact), composited in gbrp, then converted ONCE to yuv420p with
# an explicit bt709 matrix, tv range, and the output stream is tagged bt709 / bt709 / bt709 / tv.
set -euo pipefail
cd "$(dirname "${BASH_SOURCE[0]}")"
../../tools/slot.sh heavy 3 -- ffmpeg -v error -y -i demo_base.mp4 -i demo_gfx.mov -filter_complex "[0:v]scale=in_color_matrix=bt709:in_range=tv:flags=accurate_rnd+full_chroma_int,format=gbrp[b];[1:v]format=gbrap[o];[b][o]overlay=format=gbrp:shortest=1,scale=out_color_matrix=bt709:out_range=tv:flags=accurate_rnd+full_chroma_int,format=yuv420p,setparams=colorspace=bt709:color_primaries=bt709:color_trc=bt709:range=tv[o2]" -map "[o2]" -r 30 -c:v libx264 -profile:v high -crf 15 -preset slow -colorspace bt709 -color_primaries bt709 -color_trc bt709 -color_range tv -movflags +faststart DOT_DEMO.mp4
ffprobe -v error -count_frames -select_streams v:0 -show_entries stream=codec_name,profile,width,height,r_frame_rate,nb_read_frames,duration,color_space,color_primaries,color_transfer,color_range -of csv=p=0 DOT_DEMO.mp4
rm -rf demo_fr; mkdir -p demo_fr
ffmpeg -v error -y -i DOT_DEMO.mp4 -vf "fps=2,scale=240:427:flags=lanczos" demo_fr/h_%03d.png
python3 demo_sheets.py
