#!/bin/zsh
set -euo pipefail
cd "$(dirname "$0")"
duration="$(ffprobe -v error -select_streams v:0 -show_entries stream=duration -of csv=p=0 video-silent.mp4)"
ffmpeg -v error -y -i video-silent.mp4 -i audio/mix-pre.wav \
    -map 0:v:0 -map 1:a:0 -c:v copy \
    -af "loudnorm=I=-14:TP=-1.60:LRA=8,atrim=duration=${duration}" -c:a aac -b:a 256k -ar 44100 \
    -movflags +faststart -metadata title="NEYMAR FACED TEN MEN. BRAZIL STILL COULDN’T SCORE." \
    -metadata comment="Original collection incorporating independently framed Rio 2016 CC BY-SA 4.0 fan camera windows by Rodrigogomesonetwo. Source licences and changes in upload description." \
    091-neymar-editorial-proof.mp4
ffprobe -v error -show_entries stream=codec_name,width,height,r_frame_rate,nb_frames,duration,sample_rate,channels,pix_fmt:format=duration -of json 091-neymar-editorial-proof.mp4 > qa/ffprobe.json
ffmpeg -hide_banner -i 091-neymar-editorial-proof.mp4 -vn -af loudnorm=I=-14:TP=-1.5:LRA=8:print_format=json -f null - 2>&1 | rg 'input_i|input_tp|input_lra' > qa/loudness.txt
ffmpeg -v error -xerror -i 091-neymar-editorial-proof.mp4 -map 0:v -map 0:a -f null -
