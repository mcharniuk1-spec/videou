#!/usr/bin/env python3
"""After v9/make_plan.py: refresh the text-card shot list in the master prompt and rebuild the single-file prompt."""
import json, os
H = os.path.dirname(os.path.abspath(__file__)); P = json.load(open(f"{H}/plan.json")); ORDER = "097 091 096 079 010 021 028 059 061 067 069 070 072 074".split()
rows = []
for n in ORDER:
    p = P[n]; t = 0.0; ids = []
    for sc in p["scenes"]:
        for x in sc["shots"]:
            a, b = t, t + x["frames"] / 24; t = b
            if a < 5.4 or b > p["endcard_start"] - 3.5: ids.append(x["id"])
    rows.append(f"  - {n}: {', '.join(ids)}")
m = f"{H}/CODEX_V9_MASTER_PROMPT.md"; s = open(m).read(); mark = "Shots under a text card:\n"; i = s.index(mark) + len(mark); rest = s[i:].split("\n"); k = 0
while rest[k].startswith("  - "): k += 1
s = s[:i] + "\n".join(rows + rest[k:]); open(m, "w").write(s)
f = f"{H}/CODEX_V9_FULL_PROMPT.md"; old = open(f).read(); title = old[old.index("# APPENDIX:"):].split("\n")[0]
open(f, "w").write(s.rstrip() + "\n\n---\n\n" + title + "\n\n" + "\n\n".join(open(f"{H}/codex/{n}.md").read().rstrip() for n in ORDER) + "\n")
print("prompts rebuilt")
