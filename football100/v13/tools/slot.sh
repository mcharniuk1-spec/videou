#!/bin/bash
# Counting semaphore for heavy jobs (Remotion render, Vision tracking, big ffmpeg). Usage: v13/tools/slot.sh NAME MAXSLOTS -- cmd args...
name="$1"; max="$2"; shift 3
d="/tmp/slot_$name"; mkdir -p "$d"
while true; do
  for i in $(seq 1 "$max"); do
    if mkdir "$d/$i" 2>/dev/null; then
      trap 'rmdir "$d/'"$i"'" 2>/dev/null' EXIT INT TERM
      "$@"; rc=$?; rmdir "$d/$i" 2>/dev/null; trap - EXIT; exit $rc
    fi
  done
  # clear stale slots older than 40 min
  find "$d" -mindepth 1 -maxdepth 1 -type d -mmin +40 -exec rmdir {} \; 2>/dev/null
  sleep 3
done
