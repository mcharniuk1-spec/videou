#!/usr/bin/env python3
"""About Football on-video layer, rendered from the site design system with Chrome headless (transparent 1080x1920 PNGs).
frame.png = thin brand frame + logo chip (whole story); hook / post / question = per-video text from v9/publish/NNN.json."""
import html, json, os, re, subprocess, tempfile
H = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); B = f"{H}/v8/brand"
CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
def _mark():
    s = open(f"{B}/outro.html").read(); return "".join(re.findall(r"<svg .*?</svg>", s, re.S))
CSS = f"""<!doctype html><meta charset=utf-8><style>
@font-face{{font-family:I;font-weight:100 900;src:url(file://{B}/Inter.woff2) format("woff2")}}
@font-face{{font-family:BC;font-weight:900;src:url(file://{B}/Barlow.woff2) format("woff2")}}
html,body{{margin:0;width:1080px;height:1920px;overflow:hidden;background:transparent}}
.fr{{position:absolute;inset:0;border:10px solid #0d1b32}} .fr i{{position:absolute;inset:0;border:4px solid #ffc247}}
.chip{{position:absolute;left:34px;top:122px;height:92px;display:flex;align-items:center;gap:14px;padding:0 28px 0 16px;background:rgba(13,27,50,.93);border-radius:999px;box-shadow:0 8px 22px rgba(0,0,0,.35)}}
.mk{{position:relative;width:108px;height:71px}} .mk svg{{position:absolute;inset:0;width:100%;height:100%;overflow:visible}}
.wd{{font:800 40px/1 I,Arial;letter-spacing:-.02em;color:#fff}} .wd b{{color:#ffc247}}
.box{{position:absolute;left:60px;width:900px;top:262px;display:flex;flex-direction:column;align-items:center;gap:18px}}
.card{{max-width:860px;text-align:center;font:900 92px/.98 BC,Impact;letter-spacing:.005em;padding:22px 38px 18px;border-radius:22px;box-shadow:0 12px 30px rgba(0,0,0,.4);text-wrap:balance}}
.n{{background:#0d1b32;color:#fff;border-bottom:10px solid #ffc247}} .a{{background:#ffc247;color:#0d1b32}} .q{{background:#0d1b32;color:#ffc247;border:5px solid #ffc247}}
.pill{{font:900 44px/1 BC,Impact;background:#fff;color:#0d1b32;padding:14px 30px 11px;border-radius:999px;box-shadow:0 8px 20px rgba(0,0,0,.35)}}
</style>"""
def shot(body, dst):
    with tempfile.NamedTemporaryFile("w", suffix=".html", delete=False) as f: f.write(CSS + body); src = f.name
    if os.path.exists(dst): os.remove(dst)
    subprocess.run([CHROME, "--headless=new", "--allow-file-access-from-files", "--hide-scrollbars", "--force-device-scale-factor=1", "--default-background-color=00000000", "--window-size=1080,1920", f"--screenshot={dst}", f"file://{src}"], capture_output=True, timeout=90)
    os.remove(src)
    if not os.path.exists(dst): raise SystemExit(f"brand render failed: {dst}")
def layers(n, out):
    """returns {frame, hook, post, question} PNG paths; text layers only when v9/publish/NNN.json exists."""
    os.makedirs(out, exist_ok=True); r = {"frame": f"{out}/frame.png"}
    shot(f'<div class=fr><i></i></div><div class=chip><div class=mk>{_mark()}</div><div class=wd>about<b>football</b>.uk</div></div>', r["frame"])
    pj = f"{H}/v9/publish/{n}.json"
    if not os.path.exists(pj): return r
    d = json.load(open(pj)); e = html.escape
    for key, field, body in (("hook", "hook", '<div class="card n">{}</div>'), ("post", "posthook", '<div class="card a">{}</div>'), ("question", "question", '<div class="card q">{}</div><div class=pill>PICK A SIDE IN THE COMMENTS</div>')):
        r[key] = f"{out}/{key}.png"; shot(f"<div class=box>{body.format(e(d[field]))}</div>", r[key])
    return r
