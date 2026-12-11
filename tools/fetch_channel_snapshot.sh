#!/bin/sh
# Snapshot public counters of every Short on the About Football channel.
# Usage (repo root): bash tools/fetch_channel_snapshot.sh   -> data/channel_snapshot_YYYYMMDD.jsonl
set -eu
CH="https://www.youtube.com/channel/UCn0Kt7EZUh9RTzPsO_qpo4g/shorts"
OUT="data/channel_snapshot_$(date +%Y%m%d).jsonl"
mkdir -p data
yt-dlp --flat-playlist --print id "$CH" 2>/dev/null | while read -r id; do
  yt-dlp --skip-download --no-warnings -j "https://www.youtube.com/shorts/$id" 2>/dev/null | python3 -c '
import json,sys
d=json.load(sys.stdin)
print(json.dumps({k:d.get(k) for k in ["id","title","upload_date","timestamp","duration","view_count","like_count","comment_count","description","tags"]},ensure_ascii=False))'
done | sort > "$OUT"
wc -l "$OUT"
