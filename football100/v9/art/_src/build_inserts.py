#!/usr/bin/env python3
"""Write v9/art/inserts/NNN/inserts.json from SPEC: reviewed excerpts of the v7 clips (footage/NNN) plus licensed
Commons files (v9/art/inserts/downloaded.json). Entry: line -> ("c0", ss, dur) or ("w03", ss, dur)."""
import json, os, re
from pathlib import Path
ART = Path(__file__).resolve().parents[1]
H = ART.parents[1]
INS = ART / "inserts"

V7 = {  # line numbers are the V9 narration (v9/voice/NNN.json), NOT the older scripts/NNN.json; segments viewed frame by frame
    "079": {1: ("c0", .2, 2.5), 3: ("c0", 5.2, 2.0), 4: ("c2", 8.0, 2.5)},
    "097": {1: ("c2", 6.0, 2.5), 3: ("c0", .2, 2.5), 4: ("c0", 4.0, 2.1)},
    "096": {1: ("c2", 7.0, 2.6), 2: ("c0", 11.2, 2.4), 3: ("c0", 0.0, 3.0), 4: ("c2", 10.8, 2.4), 5: ("c1", .1, 1.8)},
    "010": {3: ("c0", 1.0, 3.0), 4: ("c3", 8.0, 3.0)},
    "021": {2: ("c4", 1.0, 3.0), 3: ("c1", 8.0, 3.0), 4: ("c3", 4.0, 3.0)},
    "028": {1: ("c4", 1.0, 2.2), 2: ("c0", 8.0, 1.6), 3: ("c2", 1.5, 2.5), 4: ("c1", 2.5, 2.5)},
    "059": {1: ("c1", 10.5, 2.5), 4: ("c4", 1.0, 2.5), 5: ("c3", 10.0, 2.5)},
    "061": {2: ("c2", 2.5, 2.4), 3: ("c0", 0.0, 3.0), 4: ("c0", 9.0, 3.0)},
    "067": {5: ("c3", 3.4, 2.8), 7: ("c0", 10.0, 3.0)},
    "069": {2: ("c4", 6.0, 3.0), 4: ("c3", 2.0, 3.0), 5: ("c4", .2, 3.0)},
    "070": {1: ("c0", 10.5, 2.7), 2: ("c3", 7.7, 2.2), 3: ("c2", 2.2, 3.0), 5: ("c3", 2.0, 3.0)},
    "072": {1: ("c1", 3.6, 2.5), 5: ("c1", 8.0, 2.5)},
    "074": {1: ("c0", 3.8, 2.6), 3: ("c3", 7.6, 2.4)},
}
WM = {}   # filled from inserts/wm_spec.json: {"NNN": {"line": ["w03", ss, dur]}}
if (INS / "wm_spec.json").exists():
    WM = {n: {int(k): tuple(v) for k, v in d.items()} for n, d in json.load(open(INS / "wm_spec.json")).items()}
DL = {(m["no"], f"w{m['i']:02d}"): m for m in json.load(open(INS / "downloaded.json")) if m.get("ok")} if (INS / "downloaded.json").exists() else {}

for n in sorted(set(V7) | set(WM)):
    edl = json.load(open(ART / "exports/edl" / f"{n}_master.json"))
    voice = json.load(open(H / "v9/voice" / f"{n}.json"))
    e0 = edl["voice_edits"][0]
    assert len(edl["voice_edits"]) == 1, n
    shift = e0["out"] - e0["src0"]
    lines = {**WM.get(n, {}), **V7.get(n, {})}   # existing footage wins; Commons only fills free lines
    items = []
    for line in sorted(lines):
        key, ss, dur = lines[line]
        a, b = voice["line_starts"][line - 1] + shift, voice["line_ends"][line - 1] + shift
        at = round((a + 0.35) * 24) / 24
        dur = round(min(dur, b - at - 0.1) * 24) / 24
        assert dur >= 1.2, (n, line, dur)
        folder = INS / n
        folder.mkdir(exist_ok=True)
        if key.startswith("c"):
            link = folder / f"{key}.mp4"
            if not link.exists():
                os.symlink(os.path.relpath(H / "footage" / n / f"{key}.mp4", folder), link)
            items.append(dict(file=f"{key}.mp4", at=at, dur=dur, ss=ss, line=line, crop="1080:730:0:595", third_party=True,
                              credit="Footage: rights holders", licence="none held (third-party excerpt)",
                              source=f"footage/{n}/{key}.mp4 (v7 excerpt, original URL not logged)"))
        else:
            m = DL[(n, key)]
            author = re.sub(r"<[^>]+>", "", m["author"]).strip()
            kind = "Video" if m["file"].endswith(("webm", "ogv")) else "Photo"
            items.append(dict(file=str(Path(m["file"]).relative_to(n)), at=at, dur=dur, ss=ss, line=line,
                              credit=f"{kind}: {author} / {m['license']}", licence=m["license"], source=m["source"]))
    (INS / n).mkdir(exist_ok=True)
    json.dump(items, open(INS / n / "inserts.json", "w"), indent=1)
    print(n, len(items), "inserts", round(sum(i["dur"] for i in items), 1), "s", "of", edl["duration_s"])
