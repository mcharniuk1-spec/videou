#!/usr/bin/env python3
"""v9/publish/NNN.json -> PUBLISH_SHEET.md (copy-paste text per video, in publishing order)."""
import json, os
H = os.path.dirname(os.path.abspath(__file__))
ORDER = "079 097 091 096 061 021 067 069 070 072 010 059 074 028".split()   # time-sensitive first
old = json.load(open(f"{H}/../../publish/published_v7.json"))
out = ["# About Football: YouTube Shorts publishing sheet (v9)", "", "Video file: `v9/stage/NNN_*.mp4` (appears after assembly). Studio: Public, \"No, not made for kids\", paste title, description, tags; post the pinned comment and pin it.", "", "About 10 uploads a day is the channel limit seen so far.", "", "Check on publish day: **079** only before the Bradford tie (round two, about 4-5 Dec). **061** league position and manager news. **010** Benzema may sign a new club. **021** coach may change. **067** ESPN ranking is monthly.", ""]
for n in ORDER:
    d = json.load(open(f"{H}/{n}.json"))
    out += [f"## {n}", ""] + ([f"Replaces the older public version: {old[n]}", ""] if n in old else []) + [
        "**Title**", "```", d["title"], "```", "**Description**", "```", d["description"], "```", "**Tags**", "```", ", ".join(d["tags"]), "```",
        "**Pinned comment**", "```", d["pinned_comment"], "```",
        f"On screen: hook \"{d['hook']}\" | post-hook \"{d['posthook']}\" | question \"{d['question']}\" | thumbnail \"{d['thumbnail_text']}\"", ""]
open(f"{H}/PUBLISH_SHEET.md", "w").write("\n".join(out)); print("sheet:", len(ORDER), "videos")
