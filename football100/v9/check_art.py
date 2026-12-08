#!/usr/bin/env python3
"""Check Codex v9 art: v9/art/NNN/{_sheet.png,cover.png,sXkY/fNNNN.png} against v9/plan.json.
  check_art.py [NNN ...] [--fix]      --fix flattens alpha and resizes 9:16 images to 1080x1920
Fails on: missing/extra frames, wrong size, identical neighbours, a still image only pushed/panned (no real pose change), flat low-detail art."""
import json, os, sys
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from PIL import Image, ImageFilter
H = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); W, Hh = 1080, 1920
MOVE = 0.012
FIX = "--fix" in sys.argv; P = json.load(open(f"{H}/v9/plan.json"))
def load(p):
    im = Image.open(p); im.load()
    if FIX and (im.mode != "RGB" or im.size != (W, Hh)) and abs(im.width / im.height - 9 / 16) < 0.01:
        if im.mode != "RGB":
            rgba = im.convert("RGBA"); bg = Image.new("RGBA", rgba.size, (255, 255, 255, 255)); bg.alpha_composite(rgba); im = bg.convert("RGB")
        im = im.resize((W, Hh), Image.LANCZOS); im.save(p)
    return im
def detail(g):
    a = np.asarray(g.resize((270, 480)), np.float32); gx = np.abs(np.diff(a, axis=1))[:-1, :]; gy = np.abs(np.diff(a, axis=0))[:, :-1]
    return float(((gx + gy) > 24).mean())
def flat_share(im):
    """share of 8x8 blocks with no texture at all (540x960): code-drawn dolls are above 0.70, most finished art is below"""
    g = np.asarray(im.convert("L").resize((540, 960), Image.BILINEAR), np.float32)[:, :536]
    return float((g.reshape(120, 8, 67, 8).std((1, 3)) < 1.5).mean())
def colour_count(im):
    """number of 4-bit-per-channel colours covering more than 0.02% of the picture: flat dolls have under 90"""
    a = np.asarray(im.convert("RGB").resize((540, 960), Image.BILINEAR)) >> 4
    h = np.bincount((a[..., 0].astype(int) * 256 + a[..., 1] * 16 + a[..., 2]).ravel(), minlength=4096)
    return int((h > h.sum() * 0.0002).sum())
def residual(a, b):
    """share of pixels still different after the best global zoom + shift of b onto a (108x192 images)"""
    a = a.filter(ImageFilter.BoxBlur(0.7)); b = b.filter(ImageFilter.BoxBlur(0.7)); A = np.asarray(a, np.float32)
    ones = Image.new("L", b.size, 255); cx, cy = 54, 96
    def score(s, dx, dy):
        M = (s, 0, cx - s * cx + dx, 0, s, cy - s * cy + dy)
        w = np.asarray(b.transform(b.size, Image.AFFINE, M, Image.BILINEAR), np.float32)
        ok = np.asarray(ones.transform(b.size, Image.AFFINE, M, Image.NEAREST)) > 0
        ok[:6] = ok[-6:] = False; ok[:, :4] = ok[:, -4:] = False
        if ok.mean() < 0.5: return (1e9, 1.0)
        d = np.abs(A - w)[ok]; return (float(np.minimum(d, 60).mean()), float((d > 30).mean()))
    best = (1e9, 1.0, 1.0, 0.0, 0.0); FA = np.fft.rfft2(A - A.mean())
    for sc in np.arange(0.84, 1.17, 0.02):   # per zoom, phase correlation finds the shift (any pan length)
        z = np.asarray(b.transform(b.size, Image.AFFINE, (sc, 0, cx - sc * cx, 0, sc, cy - sc * cy), Image.BILINEAR), np.float32)
        R = FA * np.conj(np.fft.rfft2(z - z.mean())); c = np.fft.irfft2(R / (np.abs(R) + 1e-6), s=A.shape)
        for idx in np.argsort(c, axis=None)[-3:]:
            py, px = np.unravel_index(idx, c.shape); py = py - A.shape[0] if py > A.shape[0] // 2 else py; px = px - A.shape[1] if px > A.shape[1] // 2 else px
            dx, dy = -sc * px, -sc * py; r = score(sc, dx, dy) + (sc, dx, dy)
            if r[0] < best[0]: best = r
        r = score(sc, 0, 0) + (sc, 0, 0)
        if r[0] < best[0]: best = r
    for step_s, step in ((0.007, 1.0), (0.0025, 0.35)):
        s0, x0, y0 = best[2:]
        best = min([best] + [score(s0 + i * step_s, x0 + j * step, y0 + k * step) + (s0 + i * step_s, x0 + j * step, y0 + k * step) for i in (-2, -1, 0, 1, 2) for j in (-2, -1, 0, 1, 2) for k in (-2, -1, 0, 1, 2)], key=lambda x: x[0])
    return best[1]
def check(job):
    try: return _check(job)
    except Exception as ex: return job, [f"unreadable file: {ex!r}"[:200]]
def _check(job):
    n, sid, N = job; d = f"{H}/v9/art/{n}/{sid}"; want = [f"f{i:04d}.png" for i in range(1, N + 1)]
    have = sorted(x for x in os.listdir(d) if not x.startswith(".")) if os.path.isdir(d) else []
    miss = [w for w in want if w not in have]
    if miss: return job, [f"missing {len(miss)}/{N}"]
    e = [f"extra files {sorted(set(have) - set(want))[:3]}"] if set(have) - set(want) else []
    small = []; det = []; flat = []; col = []
    for i, w in enumerate(want):
        im = load(f"{d}/{w}")
        if im.size != (W, Hh) or im.mode != "RGB": return job, e + [f"{w} {im.size} {im.mode} (need 1080x1920 RGB)"]
        g = im.convert("L"); small.append(g.resize((108, 192)))
        if i % 12 == 0: det.append(detail(g)); flat.append(flat_share(g)); col.append(colour_count(im))
    arr = [np.asarray(x, np.float32) for x in small]
    dup = sum(1 for i in range(N - 1) if np.abs(arr[i] - arr[i + 1]).max() < 2)
    if dup: e.append(f"{dup} identical neighbour frames")
    # real action: after removing the best global zoom/shift, part of the picture must still differ in at least one pair
    moved = 0.0
    for i, j in ((0, N // 2), (0, N // 3), (N // 3, 2 * N // 3), (2 * N // 3, N - 1)):
        moved = max(moved, residual(small[i], small[j]))
        if moved >= MOVE: break
    if moved < MOVE: e.append(f"no real action: only a push or pan on one still picture (residual {moved:.4f}, need {MOVE})")
    # flat/simple art needs BOTH few edges and large textureless areas (a rich close-up has few edges too)
    md, mf, mc = float(np.median(det)), float(np.median(flat)), float(np.median(col))
    if md < 0.04 or (md < 0.15 and mf > 0.69 and mc < 100): e.append(f"art too flat/simple (edge detail {md:.3f}, textureless area {mf:.2f}, colours {mc:.0f}; need rich shaded art)")
    return job, e
if __name__ == "__main__":
    ids = [x for x in sys.argv[1:] if x.isdigit()] or list(P)
    jobs = [(n, sh["id"], sh["frames"]) for n in ids for s in P[n]["scenes"] for sh in s["shots"]]
    with ProcessPoolExecutor(max(2, (os.cpu_count() or 4) - 2)) as ex: res = list(ex.map(check, jobs))
    bad = [(j, e) for j, e in res if e]
    for n in ids:
        p = f"{H}/v9/art/{n}/cover.png"
        if not os.path.exists(p) or load(p).size != (W, Hh): bad.append(((n, "cover.png", 1), ["missing or not 1080x1920"]))
        p = f"{H}/v9/art/{n}/_sheet.png"   # reference sheet: any shape, never resized
        if not os.path.exists(p) or min(Image.open(p).size) < 1000: bad.append(((n, "_sheet.png", 1), ["missing or shorter side under 1000 px"]))
    for (n, sid, N), e in bad: print(f"FAIL {n}/{sid}: " + "; ".join(e))
    okf = sum(j[2] for j, e in res if not e)
    print(f"{sum(1 for j, e in res if not e)}/{len(res)} shots pass ({okf}/{sum(j[2] for j in jobs)} frames)" + ("" if bad else " - all good"))
    sys.exit(1 if bad else 0)
