#!/usr/bin/env python3
"""Right-hand safe-zone check for a DOT overlay (BRIEF safe zones: nothing opaque at x>960, y>1000).

Usage: zone_check.py <overlay.mov> <gfx.json> [--thr 170]

Reads the A of an RGBA decode of the zone crop of the ProRes 4444 overlay (crop first, so it is fast; do NOT use the alphaextract filter on this 12-bit clip, it saturates), and reports
every frame in which any pixel has alpha > thr inside x 960..1080, y 1000..1920. Frames that legitimately own the whole frame are
excluded, derived from the contract itself:
  * interlude items (full-bleed cards)        * transition items (cover frames, hourglass window)
  * quiz think .. end of the quiz item        * end_card items
Default thr 170: the soft quiz-ask scrim is a gradient ink veil of alpha 0.62 (=158) that spans the full width by design (a darkening, not an
object); real content (text, 86 % panels = 219, chips) is above 170. Run with --thr 150 to see the scrim frames too (quiz ask, frames 75-170).
Exit code 1 when a non-excluded frame violates the zone (so it can be used in demo_run_all.sh).
"""
import json, subprocess, sys
import numpy as np

W, H = 1080, 1920
X0, Y0 = 960, 1000
CW, CH = W - X0, H - Y0


def excluded_ranges(g, fps):
    ex = []
    for it in g["items"]:
        t, n = it["t"], it["len"]
        a, b = round(t * fps), round((t + n) * fps)
        ty = it["type"]
        if ty in ("interlude", "transition", "end_card"):
            ex.append((ty, a, b))
        elif ty == "quiz_card":
            p = it.get("props", {})
            if "t_think" in p:
                ex.append(("quiz_think_end", round((t + p["t_think"]) * fps), b))
    return ex


def main():
    mov, gfx = sys.argv[1], sys.argv[2]
    thr = 170
    if "--thr" in sys.argv:
        thr = int(sys.argv[sys.argv.index("--thr") + 1])
    g = json.load(open(gfx))
    fps = g.get("fps", 30)
    ex = excluded_ranges(g, fps)
    cmd = ["ffmpeg", "-v", "error", "-i", mov, "-vf", f"crop={CW}:{CH}:{X0}:{Y0}",
           "-f", "rawvideo", "-pix_fmt", "rgba", "-"]
    p = subprocess.Popen(cmd, stdout=subprocess.PIPE)
    n = 0
    bad = []
    fsz = CW * CH * 4
    while True:
        buf = p.stdout.read(fsz)
        if len(buf) < fsz:
            break
        a = np.frombuffer(buf, np.uint8)[3::4]  # A of RGBA (alphaextract on 12-bit yuva clips the values, so read RGBA)
        hit = int((a > thr).sum())
        if hit and not any(x <= n < y for _, x, y in ex):
            bad.append((n, hit))
        n += 1
    p.wait()
    print(f"frames read: {n}; excluded ranges: " + ", ".join(f"{k}[{a}-{b})" for k, a, b in ex))
    if bad:
        print(f"VIOLATIONS (alpha>{thr} in x>{X0}, y>{Y0}): {len(bad)} frames")
        runs = []
        for f, h in bad:
            if runs and f == runs[-1][1] + 1:
                runs[-1][1] = f
                runs[-1][2] = max(runs[-1][2], h)
            else:
                runs.append([f, f, h])
        for a, b, h in runs:
            print(f"  frames {a}-{b} (max {h} px)")
        sys.exit(1)
    print("zone check OK: no alpha>%d pixels in the right-hand zone outside the excluded layers" % thr)


if __name__ == "__main__":
    main()
