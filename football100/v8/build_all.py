#!/usr/bin/env python3
"""build_all.py [-j N] NNN ... : run assemble_v8 per video in parallel (own work dir per video)."""
import os, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
H = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); a = sys.argv[1:]; J = 4
if "-j" in a: i = a.index("-j"); J = int(a[i + 1]); del a[i:i + 2]
def go(no):
    r = subprocess.run(["python3", f"{H}/v8/assemble_v8.py", str(no)], capture_output=True, text=True, cwd=H)
    return no, r.returncode, (r.stdout.strip().splitlines() or [""])[-1] + (" " + r.stderr[-400:] if r.returncode else "")
with ThreadPoolExecutor(J) as ex:
    for no, rc, msg in ex.map(go, [int(x) for x in a]): print("OK  " if rc == 0 else "FAIL", no, msg, flush=True)
