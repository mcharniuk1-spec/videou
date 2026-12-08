#!/usr/bin/env python3
"""v9/story + v9/voice + v9/beats.json -> v9/plan.json and v9/codex/NNN.md (one brief per video). Shot cuts snapped to music beats."""
import json, os
H = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); VO = 0.1; FPS = 24
IDS = "010 021 028 059 061 067 069 070 072 074 079 091 096 097".split()
TRACKS = ["136", "157", "51", "78", "47", "851", "1068"]
BEATS = json.load(open(f"{H}/v9/beats.json")); plan = {}
for idx, n in enumerate(IDS):
    S = json.load(open(f"{H}/v9/story/{n}.json")); V = json.load(open(f"{H}/v9/voice/{n}.json")); tr = TRACKS[idx % len(TRACKS)]; M = BEATS[tr]
    b0 = next(b for b in M["beats"] if b >= M["energy_start_s"]); grid = [round(b - b0, 3) for b in M["beats"] if b >= b0 - 1e-6]; per = M["period"]
    def snap(t): return min(grid, key=lambda g: abs(g - t))
    starts = [0.0] + [snap(V["line_starts"][i] + VO - 0.12) for i in range(1, 8)]
    endcard = starts[7]; total = round(max(V["line_ends"][7] + VO + 0.9, endcard + 3.0), 3)
    assert M["dur"] - b0 > total, (n, tr, "track too short")
    scenes = []
    for i in range(7):
        a, b = starts[i], starts[i + 1]; sc = S["beats"][i]["scene"]; shots = sc["shots"]
        nbeats = sum(1 for g in grid if a - 1e-6 <= g < b - 1e-6)
        K = max(2, min(len(shots), nbeats // 2)); use = shots[:K] if K == len(shots) else shots[:K - 1] + [shots[-1]]
        cuts = [a]
        for k in range(1, K):
            c = snap(a + (b - a) * k / K); c = max(c, snap(cuts[-1] + 2 * per)); cuts.append(min(c, b - 2 * per))
        cuts.append(b)
        out = []
        for k, sh in enumerate(use):
            fa, fb = round(cuts[k] * FPS), round(cuts[k + 1] * FPS)
            out.append({**sh, "story_k": sh["k"], "k": k + 1, "id": f"s{i + 1}k{k + 1}", "start": round(fa / FPS, 3), "end": round(fb / FPS, 3), "frames": fb - fa,
                        "beats_at_frames": [round(g * FPS) - fa for g in grid if fa <= round(g * FPS) < fb]})
        sfx = []
        for x in sc.get("sfx", []):
            tgt = next((o for o in out if o["story_k"] == x["shot"]), out[-1])
            sfx.append({"name": x["name"], "shot": tgt["id"], "t": round(tgt["start"] + min(0.35, (tgt["end"] - tgt["start"]) * 0.3), 3)})
        beat = S["beats"][i]
        scenes.append({"s": i + 1, "role": beat["role"], "vo": beat["vo"], "card": beat["card"], "vo_start": round(V["line_starts"][i] + VO, 3), "link": beat.get("link_from_previous", ""), "location": sc["location"], "summary": sc["summary"], "start": a, "end": b, "shots": out, "sfx": sfx})
    frames = sum(sh["frames"] for s in scenes for sh in s["shots"])
    plan[n] = {"title": S["title"], "logline": S["logline"], "recurring_prop": S["recurring_prop"], "cast": S["cast"], "locations": S["locations"], "track": tr, "bpm": M["bpm"], "music_ss": round(b0, 3), "beat_period_s": per,
               "endcard_start": endcard, "total": total, "frames": frames, "cta_vo": S["beats"][7]["vo"], "scenes": scenes}
    md = [f"# {n}: {S['title']}", "", f"**Logline:** {S['logline']}", f"**Recurring prop:** {S['recurring_prop']}",
          f"**Music:** {M['bpm']} BPM; one beat = {per * FPS:.1f} frames. Cuts below already sit on beats.", f"**Frames to deliver:** {frames} ({frames / FPS:.1f} s) in {sum(len(s['shots']) for s in scenes)} shots, plus cover.png and _sheet.png", "", "## Cast (draw these exact people in _sheet.png first)"]
    for c in S["cast"]:
        md.append(f"- **{c['name']}** (`{c['id']}`{', real person: kind caricature' if c.get('real_person') else ', original character'}): {c.get('role', '')}. Look: {c['look']} Outfit: {c['outfit']} Signature prop: {c.get('signature_prop', '-')}")
    md += ["", "## Locations"] + [f"- `{l['id']}`: {l['desc']}" for l in S["locations"]]
    cards = [b["card"] for b in S["beats"][:7]]
    md += ["", "## Allowed on-screen words", "Only the text given in a shot, the card lines (" + " | ".join(cards) + "), words and numbers of the narration, and the name label of a real person.", "",
           "## cover.png (first frame and thumbnail)", f"One comic panel that tells the story at a glance: the main character large, the recurring prop, one reaction face. Headline: **{cards[0]}** (2 to 5 words, huge). Safe area y 300..1400."]
    for s in scenes:
        md += ["", f"## Scene {s['s']} ({s['role']}) {s['start']:.2f}-{s['end']:.2f} s, location `{s['location']}`", f"Voice-over: \"{s['vo']}\" (voice starts {s['vo_start']:.2f} s)", f"Link from previous scene: {s['link'] or 'opening'}", f"What happens: {s['summary']}"]
        for sh in s["shots"]:
            md += ["", f"### {sh['id']}: {sh['frames']} frames -> `v9/art/{n}/{sh['id']}/f0001.png ... f{sh['frames']:04d}.png`", f"- Framing: {sh['framing']}; camera: {sh['camera']}; in shot: {', '.join(sh['chars']) or 'no characters'}",
                   f"- Action: START {sh['action_start']} -> MIDDLE {sh['action_mid']} -> END {sh['action_end']}", f"- Expressions: {sh['expression']}", f"- On-screen text: {sh['on_screen_text'] or '(none)'}",
                   f"- Beats inside the shot at frames: {', '.join(str(x + 1) for x in sh['beats_at_frames']) or '-'} (land a pose, a hit or a prop move on these)"]
            for x in s["sfx"]:
                if x["shot"] == sh["id"]: md.append(f"- A `{x['name']}` sound plays about {x['t'] - sh['start']:.2f} s into this shot: show the matching action then.")
    open(f"{H}/v9/codex/{n}.md", "w").write("\n".join(md) + "\n")
json.dump(plan, open(f"{H}/v9/plan.json", "w"), indent=1, ensure_ascii=False)
tf = sum(p["frames"] for p in plan.values()); print("videos", len(plan), "shots", sum(len(s["shots"]) for p in plan.values() for s in p["scenes"]), "frames", tf, f"= {tf / FPS:.0f} s")
for n, p in plan.items(): print(n, p["track"], p["bpm"], f"total {p['total']:.1f}s frames {p['frames']} shots {sum(len(s['shots']) for s in p['scenes'])} min shot {min(sh['frames'] for s in p['scenes'] for sh in s['shots'])}f")
