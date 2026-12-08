#!/usr/bin/env python3
"""peek.py - export one source frame with a 0-1 coordinate grid and numbered person boxes (Apple Vision).

  python3 v13/tools/peek.py --src FILE --t SECONDS [--out PNG] [--tiles 3] [--pose]

Look at the PNG (Read tool), pick the player by id, then pass the printed
"subject_box" (x,y,w,h normalized, top-left origin, SOURCE frame) to prep_clip.py --subject-box.
Boxes are also printed as JSON on stdout (last line block).
"""
import argparse, json, os, subprocess, sys, tempfile
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from vt import ensure_binary  # noqa: E402

COLORS = [(255, 70, 70), (60, 200, 255), (255, 210, 40), (120, 255, 120), (255, 120, 255), (255, 150, 40),
          (150, 150, 255), (80, 255, 220), (255, 255, 255), (200, 120, 60)]


def font(sz):
    for p in ("/System/Library/Fonts/Supplemental/Arial Bold.ttf", "/System/Library/Fonts/Helvetica.ttc"):
        if os.path.exists(p):
            try:
                return ImageFont.truetype(p, sz)
            except Exception:
                pass
    return ImageFont.load_default()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--src", required=True)
    ap.add_argument("--t", type=float, required=True)
    ap.add_argument("--out")
    ap.add_argument("--tiles", type=int, default=0, help="also detect on NxN tiles (small players in wide shots), e.g. 3")
    ap.add_argument("--pose", action="store_true", help="add body-pose derived boxes")
    ap.add_argument("--view-width", type=int, default=1600, help="width of the annotated PNG")
    a = ap.parse_args()

    out = a.out or os.path.join(os.path.dirname(os.path.abspath(a.src)), f"peek_{os.path.splitext(os.path.basename(a.src))[0]}_{a.t:.2f}.png")
    raw = tempfile.mktemp(suffix=".png", dir="/tmp")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{a.t:.3f}", "-i", a.src, "-frames:v", "1", raw], check=True)
    exe = ensure_binary()
    cmd = [exe, "detect", "--image", raw]
    if a.tiles:
        cmd += ["--tiles", str(a.tiles)]
    if a.pose:
        cmd += ["--pose", "1"]
    det = json.loads(subprocess.run(cmd, check=True, capture_output=True, text=True).stdout)
    W, H = det["width"], det["height"]
    boxes = det["boxes"]  # sorted left->right
    for i, b in enumerate(boxes, 1):
        b["id"] = i
        for k in ("x", "y", "w", "h", "score"):
            b[k] = round(b[k], 4)
        b["cx"] = round(b["x"] + b["w"] / 2, 4)
        b["cy"] = round(b["y"] + b["h"] / 2, 4)
        b["px"] = [round(b["x"] * W), round(b["y"] * H), round(b["w"] * W), round(b["h"] * H)]
        b["subject_box"] = f'{b["x"]:.4f},{b["y"]:.4f},{b["w"]:.4f},{b["h"]:.4f}'

    im = Image.open(raw).convert("RGB")
    vw = min(a.view_width, W)
    vh = round(H * vw / W)
    im = im.resize((vw, vh), Image.LANCZOS)
    ov = Image.new("RGBA", im.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    f_s, f_b = font(max(11, vw // 110)), font(max(16, vw // 55))
    for g in range(0, 11):
        x = round(g / 10 * (vw - 1)); y = round(g / 10 * (vh - 1))
        major = g % 5 == 0
        col = (255, 255, 255, 110 if major else 55)
        d.line([(x, 0), (x, vh)], fill=col, width=1)
        d.line([(0, y), (vw, y)], fill=col, width=1)
        d.text((x + 3, 2), f"{g/10:.1f}", fill=(255, 255, 0, 230), font=f_s)
        d.text((3, y + 2), f"{g/10:.1f}", fill=(255, 255, 0, 230), font=f_s)
    for b in boxes:
        c = COLORS[(b["id"] - 1) % len(COLORS)]
        x0, y0 = b["x"] * vw, b["y"] * vh
        x1, y1 = (b["x"] + b["w"]) * vw, (b["y"] + b["h"]) * vh
        d.rectangle([x0, y0, x1, y1], outline=c + (255,), width=max(2, vw // 700))
        label = str(b["id"])
        tw = d.textlength(label, font=f_b)
        d.rectangle([x0, y0 - f_b.size - 4, x0 + tw + 8, y0], fill=c + (255,))
        d.text((x0 + 4, y0 - f_b.size - 3), label, fill=(0, 0, 0, 255), font=f_b)
    Image.alpha_composite(im.convert("RGBA"), ov).convert("RGB").save(out)
    os.unlink(raw)

    res = {"src": a.src, "t": a.t, "frame_w": W, "frame_h": H, "png": out, "boxes": boxes}
    print(json.dumps(res, indent=1))


if __name__ == "__main__":
    main()
