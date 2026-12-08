"""Re-render 097/s7k4 with the sign line fitted inside its strip ('until Istanbul' was clipped to 'intil Istanbu').
Same compositing as v9/art/_src/097/render.py; writes only to v9/art/_src/patch/097/s7k4. Originals stay untouched."""
from pathlib import Path
import sys
H = Path(__file__).resolve().parents[1]
src = (H / "097/render.py").read_text()
old = "            ImageDraw.Draw(strip).text((strip.width/2,strip.height/2), 'until Istanbul',\n                                       font=font, anchor='mm', fill='#fff4c9')\n"
new = ("            fit = font\n            while fit.getlength('until Istanbul') > strip.width * .94:\n                fit = fit.font_variant(size=fit.size - 1)\n"
       "            ImageDraw.Draw(strip).text((strip.width/2,strip.height/2), 'until Istanbul',\n                                       font=fit, anchor='mm', fill='#fff4c9')\n")
assert src.count(old) == 1
src = src.replace(old, new)
tgt = "target = folder / 'review-frames'\n    target.mkdir(exist_ok=True)"
assert tgt in src
src = src.replace(tgt, f"target = Path({str(H / 'patch/097')!r}) / sid\n    target.mkdir(parents=True, exist_ok=True)")
g = {"__name__": "patched", "__file__": str(H / "097/render.py")}
exec(compile(src, "patched_render", "exec"), g)
g["render"]("s7k4")
