#!/usr/bin/env python3
"""Cut real clips/photos into a V9 master. python3 v9/art/_src/realcut.py NNN [NNN ...]

Reads v9/art/inserts/NNN/inserts.json:
  Optional "crop": "w:h:x:y" cuts the source first. "third_party": true marks an excerpt we hold no licence for; it is
  listed in the credits file as such instead of with a source link.
  [{"file": "a.webm", "at": 6.0, "dur": 2.5, "ss": 0, "credit": "Photo: Name / CC BY-SA 4.0",
    "licence": "CC BY-SA 4.0", "source": "https://..."}]
The media sits in a card above the caption line, so narration, captions, music and timing of the master stay untouched.
Every item needs licence + source; items without them are refused.
Writes exports/full/NNN.mp4 and exports/full/NNN_credits.txt (paste into the description)."""
import json, subprocess, sys, tempfile
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ART = Path(__file__).resolve().parents[1]
CW, CH, CY = 1000, 1120, 230          # card size and top; captions sit at y=1475
FONT = "/System/Library/Fonts/Supplemental/Arial Bold.ttf"


def duration(p):
    return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(p)],
                                capture_output=True, text=True, check=True).stdout)


def label(text, path):
    im = Image.new("RGBA", (CW, 52), (0, 0, 0, 170))
    g = ImageDraw.Draw(im)
    size = 30
    while g.textlength(text, font=ImageFont.truetype(FONT, size)) > CW - 30 and size > 14:
        size -= 1
    g.text((15, 26), text, font=ImageFont.truetype(FONT, size), fill="white", anchor="lm")
    im.save(path)


def build(n):
    folder = ART / "inserts" / n
    items = json.load(open(folder / "inserts.json"))
    master = next((ART / "exports/master").glob(f"{n}_*.mp4"))
    total = duration(master)
    end = 0
    for it in sorted(items, key=lambda x: x["at"]):
        if not it.get("licence") or not it.get("source") or not it.get("credit"):
            sys.exit(f"{n}: {it['file']} has no licence/source/credit, refused")
        if it["at"] < end or it["at"] + it["dur"] > total:
            sys.exit(f"{n}: {it['file']} overlaps another insert or runs past the end")
        end = it["at"] + it["dur"]
    out = ART / "exports/full"
    out.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory() as tmp:
        args, graph, last = ["-i", str(master)], [], "[0:v]"
        i = 1
        for k, it in enumerate(items):
            src = folder / it["file"]
            if src.suffix.lower() in (".jpg", ".jpeg", ".png"):
                args += ["-loop", "1", "-framerate", "24", "-t", str(it["dur"]), "-i", str(src)]
            else:
                args += ["-ss", str(it.get("ss", 0)), "-t", str(it["dur"]), "-i", str(src)]
            label(it["credit"], f"{tmp}/{k}.png")
            args += ["-i", f"{tmp}/{k}.png"]
            n_frames = round(it["dur"] * 24)
            pre = f"crop={it['crop']}," if it.get("crop") else ""
            graph.append(
                f"[{i}:v]{pre}fps=24,split[a{k}][b{k}];"
                f"[a{k}]scale={CW}:{CH}:force_original_aspect_ratio=increase,crop={CW}:{CH},gblur=sigma=30,eq=brightness=-0.15[bg{k}];"
                f"[b{k}]scale={CW}:{CH}:force_original_aspect_ratio=decrease[fg{k}];"
                f"[bg{k}][fg{k}]overlay=(W-w)/2:(H-h)/2,"
                f"zoompan=z='1+0.06*on/{n_frames}':x='iw/2-iw/zoom/2':y='ih/2-ih/zoom/2':d=1:s={CW}x{CH}:fps=24[card{k}];"
                f"[card{k}][{i + 1}:v]overlay=0:H-h,pad={CW + 16}:{CH + 16}:8:8:white,format=yuv420p,"
                f"setpts=PTS-STARTPTS+{it['at']}/TB[c{k}];"
                f"{last}[c{k}]overlay=(W-w)/2:{CY}:eof_action=pass:enable='between(t,{it['at']},{it['at'] + it['dur'] - 1 / 48})'[v{k}]")
            last = f"[v{k}]"
            i += 2
        dst = out / f"{n}.mp4"
        subprocess.run(["ffmpeg", "-v", "error", "-y", *args, "-filter_complex", ";".join(graph), "-map", last, "-map", "0:a",
                        "-c:v", "libx264", "-preset", "slow", "-crf", "20", "-pix_fmt", "yuv420p", "-r", "24", "-c:a", "copy",
                        "-t", str(total), "-movflags", "+faststart", str(dst)], check=True)
    lines = list(dict.fromkeys(f"{it['credit']} - {it['source']}" for it in items if not it.get("third_party")))
    text = "Images and footage:\n" + "\n".join(lines) + "\nCropped and resized.\n" if lines else ""
    if any(it.get("third_party") for it in items):
        text += "Short match/news excerpts are used for commentary; rights remain with their owners.\n"
    (out / f"{n}_credits.txt").write_text(text)
    print(n, dst, f"{duration(dst):.3f}s (master {total:.3f}s), {len(items)} inserts")


if __name__ == "__main__":
    for n in sys.argv[1:]:
        build(n)
