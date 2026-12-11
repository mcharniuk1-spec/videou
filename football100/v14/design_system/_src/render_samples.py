#!/usr/bin/env python3
"""Render v14 LUX-NEON DOT sample frames (1080x1920 PNG) from tokens.json with PIL.
Run: python3 v14/design_system/_src/render_samples.py   (needs Pillow)"""
import json, os
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance
DS = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
T = json.load(open(f'{DS}/tokens.json'))
C = {k: v for k, v in T['color'].items()}
F = f'{DS}/fonts'
IMPACT = os.path.join(os.path.dirname(os.path.dirname(DS)), 'v13/gfx/fonts/Impact.ttf')
W, H = 1080, 1920
OUT = f'{DS}/samples'; os.makedirs(OUT, exist_ok=True)
def font(name, size): return ImageFont.truetype(f'{F}/{name}' if not name.startswith('/') else name, size)
ANTON = lambda s: font('Anton-Regular.ttf', s)
POP_M = lambda s: font('Poppins-Medium.ttf', s)
POP_SB = lambda s: font('Poppins-SemiBold.ttf', s)
POP_B = lambda s: font('Poppins-Bold.ttf', s)
POP_XB = lambda s: font('Poppins-ExtraBold.ttf', s)
BARLOW = lambda s: font('BarlowCondensed-Bold.ttf', s)
def hx(h, a=255): h = h.lstrip('#'); return tuple(int(h[i:i+2], 16) for i in (0, 2, 4)) + (a,)

def bg(name='bg_07.png', dim=0.55, desat=0.0):
    p = f'{DS}/_src/{name}'
    im = Image.open(p).convert('RGB').resize((W, H)) if os.path.exists(p) else Image.new('RGB', (W, H), hx(C['ink'])[:3])
    if desat: im = ImageEnhance.Color(im).enhance(1 - desat)
    im = ImageEnhance.Brightness(im).enhance(1 - dim)
    im = im.convert('RGBA')
    # vertical scrim: darker top & bottom (Shorts UI legibility)
    sc = Image.new('RGBA', (W, H)); d = ImageDraw.Draw(sc)
    for y in range(H):
        a = int(150 * max(0, 1 - y / 520)) + int(170 * max(0, (y - 1300) / 620))
        d.line([(0, y), (W, y)], fill=(5, 6, 8, min(a, 220)))
    return Image.alpha_composite(im, sc)

def tracked(d, xy, text, f, fill, track=0.0, anchor='la'):
    x, y = xy
    if anchor == 'ma':
        tw = sum(d.textlength(ch, font=f) + f.size * track for ch in text) - f.size * track; x -= tw / 2
    for ch in text:
        d.text((x, y), ch, font=f, fill=fill); x += d.textlength(ch, font=f) + f.size * track
    return x

def glow_text(base, xy, text, f, core, glow, r=(22, 7), strength=(0.75, 0.95), anchor='la', stroke=0):
    lay = Image.new('RGBA', base.size); d = ImageDraw.Draw(lay)
    d.text(xy, text, font=f, fill=hx(glow), anchor=anchor, stroke_width=stroke, stroke_fill=hx(glow))
    out = base
    for rad, s in zip(r, strength):
        g = lay.filter(ImageFilter.GaussianBlur(rad)); a = g.split()[3].point(lambda v: int(v * s)); g.putalpha(a)
        out = Image.alpha_composite(out, g)
    d2 = ImageDraw.Draw(out); d2.text(xy, text, font=f, fill=hx(core), anchor=anchor)
    return out

def glow_shape(base, draw_fn, color, r=(18, 5)):
    lay = Image.new('RGBA', base.size); draw_fn(ImageDraw.Draw(lay), hx(color))
    out = base
    for rad, s in zip(r, (0.7, 0.9)):
        g = lay.filter(ImageFilter.GaussianBlur(rad)); a = g.split()[3].point(lambda v: int(v * s)); g.putalpha(a); out = Image.alpha_composite(out, g)
    return Image.alpha_composite(out, lay)

def furniture(im, topic='9 DEC 2026 · ARSENAL 2-4 MADRID', beat='03 / 08'):
    d = ImageDraw.Draw(im)
    tracked(d, (72, 150), 'ABOUT FOOTBALL', POP_SB(22), hx(C['mute'], 200), 0.18)
    f = POP_SB(22); w = sum(d.textlength(ch, font=f) + 22 * 0.18 for ch in topic)
    tracked(d, (W - 72 - w, 150), topic, f, hx(C['mute'], 200), 0.18)
    tracked(d, (72, 1452), beat, POP_SB(24), hx(C['ivory'], 200), 0.12)
    d.ellipse([72 + 118, 1460, 72 + 132, 1474], fill=hx(C['dot']))
    return im

def pill(im, x, y, text, color):
    d = ImageDraw.Draw(im); f = POP_SB(26); tw = d.textlength(text, font=f) + 26 * 0.14 * len(text)
    d.rounded_rectangle([x, y, x + tw + 64, y + 52], radius=26, outline=hx(color), width=3, fill=hx(C['ink'], 190))
    d.ellipse([x + 20, y + 19, x + 34, y + 33], fill=hx(color))
    tracked(d, (x + 46, y + 9), text, f, hx(C['ivory']), 0.14)
    return im

def safe_overlay(im):
    d = ImageDraw.Draw(im)
    for box, col in [((0, 0, W, 140), (255, 0, 0, 40)), ((0, 1500, W, H), (255, 0, 0, 40)), ((960, 900, W, 1700), (255, 120, 0, 40))]:
        d.rectangle(box, fill=col)
    d.rectangle([60, 150, 1020, 1480], outline=(0, 255, 160, 120), width=2)
    d.rectangle([60, 1160, 960, 1420], outline=(90, 200, 255, 140), width=2)
    for y, t in [(110, 'UNSAFE: status bar / YT top'), (1530, 'UNSAFE: title, channel, music, buttons'), (930, 'UNSAFE: action rail')]:
        d.text((70 if y != 930 else 965, y), t, font=POP_M(20), fill=(255, 255, 255, 200))
    d.text((70, 1170), 'caption band y 1160–1420', font=POP_M(20), fill=(140, 220, 255, 220))
    return im

# 1 hook title -------------------------------------------------------------
def s_hook():
    im = furniture(bg('bg_01.png', 0.5)); d = ImageDraw.Draw(im)
    im = pill(im, 72, 230, 'CONFIRMED', C['status_confirmed'])
    y = 330
    for i, line in enumerate(['MBAPPÉ', 'NEEDED FOUR', 'MINUTES']):
        im = glow_text(im, (72, y), line, ANTON(168), C['ivory'], C['dot'] if i == 0 else C['ink'], r=(26, 8), strength=(0.55 if i == 0 else 0.0, 0.0 if i else 0.4))
        y += 172
    d = ImageDraw.Draw(im)
    dx = 72 + d.textlength('MINUTES', font=ANTON(168)) + 10
    im = glow_shape(im, lambda dr, c: dr.ellipse([dx, y - 52, dx + 34, y - 18], fill=c), C['dot'])
    d = ImageDraw.Draw(im); d.rectangle([72, y + 50, 72 + 110, y + 54], fill=hx(C['dot']))
    d.text((72, y + 72), 'Champions League · ESPN · 9 Dec 2026', font=POP_M(30), fill=hx(C['mute']))
    im.save(f'{OUT}/01_hook_title.png')
    safe_overlay(im.copy()).save(f'{OUT}/00_safe_zones_on_hook.png')

# 2 hero number -------------------------------------------------------------
def s_hero():
    im = furniture(bg('bg_07.png', 0.6)); d = ImageDraw.Draw(im)
    d.text((72, 300), 'Minute four', font=POP_M(38), fill=hx(C['mute']))
    # ghost echoes
    for k, a in [(2, 40), (1, 80)]:
        lay = Image.new('RGBA', im.size); dl = ImageDraw.Draw(lay)
        dl.text((72, 350 + k * 34), '2-0', font=ANTON(300), fill=(0, 0, 0, 0), stroke_width=2, stroke_fill=hx(C['ivory'], a)); im = Image.alpha_composite(im, lay)
    im = glow_text(im, (72, 350), '2-0', ANTON(300), C['ivory'], C['dot'], r=(30, 9), strength=(0.6, 0.5))
    d = ImageDraw.Draw(im); d.ellipse([72 + d.textlength('2-0', font=ANTON(300)) + 14, 610, 72 + d.textlength('2-0', font=ANTON(300)) + 50, 646], fill=hx(C['dot']))
    d.rectangle([72, 700, 162, 704], fill=hx(C['dot']))
    d.text((72, 724), 'Mbappé · Diomande · ESPN · 9 Dec 2026', font=POP_M(30), fill=hx(C['mute']))
    im.save(f'{OUT}/02_hero_number.png')

# 3 quiz card ---------------------------------------------------------------
def s_quiz(phase='ask'):
    im = bg('bg_07.png', 0.72); d = ImageDraw.Draw(im)
    x0, y0, x1, y1 = 60, 340, 1020, 1130
    panel = Image.new('RGBA', im.size); dp = ImageDraw.Draw(panel)
    dp.rounded_rectangle([x0, y0, x1, y1], radius=28, fill=hx(C['ink'], 228)); im = Image.alpha_composite(im, panel)
    im = glow_shape(im, lambda dr, c: dr.rounded_rectangle([x0, y0, x1, y1], radius=28, outline=c, width=3), C['dot'], r=(16, 4))
    d = ImageDraw.Draw(im)
    tracked(d, (x0 + 48, y0 + 40), 'ABOUT FOOTBALL · QUIZ', POP_SB(24), hx(C['dot']), 0.2)
    yy = y0 + 92
    for line in ['WHEN DID ARSENAL LAST', 'CONCEDE 4 IN A HOME', 'FIRST HALF?']:
        d.text((x0 + 48, yy), line, font=ANTON(84), fill=hx(C['ivory'])); yy += 92
    opts = [('A', '1987'), ('B', '2008'), ('C', '1963')]
    yy += 30
    for k, t in opts:
        correct = (k == 'C' and phase == 'reveal')
        faded = phase == 'reveal' and not correct
        a = 90 if faded else 255
        if correct:
            im = glow_shape(im, lambda dr, c, yy=yy: dr.rounded_rectangle([x0 + 40, yy, x1 - 40, yy + 104], radius=52, fill=c), C['dot'], r=(20, 6)); d = ImageDraw.Draw(im)
        else:
            d.rounded_rectangle([x0 + 40, yy, x1 - 40, yy + 104], radius=52, outline=hx(C['ivory'], int(a * 0.5)), width=2)
        d.ellipse([x0 + 56, yy + 14, x0 + 132, yy + 90], outline=hx(C['ink'] if correct else C['dot'], a), width=4)
        d.text((x0 + 94, yy + 52), k, font=POP_XB(44), fill=hx(C['ink'] if correct else C['dot'], a), anchor='mm')
        d.text((x0 + 160, yy + 52), t, font=POP_B(60), fill=hx(C['ink'] if correct else C['ivory'], a), anchor='lm')
        if correct: d.line([(x1 - 100, yy + 54), (x1 - 84, yy + 70), (x1 - 56, yy + 36)], fill=hx(C['ink']), width=9, joint='curve')
        yy += 128
    if phase == 'reveal':
        d.text((x0 + 48, yy + 6), 'ESPN · 9 Dec 2026', font=POP_M(28), fill=hx(C['mute']))
    im.save(f'{OUT}/03_quiz_card_{phase}.png')

def s_pill():
    im = furniture(bg('bg_07.png', 0.45), beat='04 / 08'); d = ImageDraw.Draw(im)
    d.rounded_rectangle([60, 196, 760, 258], radius=31, fill=hx(C['ink'], 200), outline=hx(C['dot'], 220), width=2)
    tracked(d, (90, 208), 'Q · ARSENAL: LAST TIME? · A B C', POP_SB(28), hx(C['ivory']), 0.08)
    im.save(f'{OUT}/04_quiz_pill_story.png')

def s_think():
    im = bg('bg_07.png', 0.75); d = ImageDraw.Draw(im)
    cx, cy, r = 540, 760, 190
    d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=hx(C['ivory'], 60), width=10)
    im = glow_shape(im, lambda dr, c: dr.arc([cx - r, cy - r, cx + r, cy + r], start=-90, end=150, fill=c, width=10), C['dot'])
    d = ImageDraw.Draw(im); d.text((cx, cy), '2', font=ANTON(220), fill=hx(C['ivory']), anchor='mm')
    tracked(d, (cx, 1010), 'A 1987   ·   B 2008   ·   C 1963', POP_SB(40), hx(C['ivory'], 210), 0.04, anchor='ma')
    im.save(f'{OUT}/05_quiz_think_countdown.png')

# 4 caption band ------------------------------------------------------------
def s_caption():
    im = furniture(bg('bg_07.png', 0.35), beat='05 / 08'); d = ImageDraw.Draw(im)
    f = ImageFont.truetype(IMPACT, 96) if os.path.exists(IMPACT) else ANTON(96)
    for i, (txt, y) in enumerate([('MBAPPÉ OUTRAN', 1200), ('KONSA', 1305)]):
        d.text((540, y), txt, font=f, fill=hx(C['ivory']), anchor='ma', stroke_width=8, stroke_fill=(0, 0, 0, 255))
    im.save(f'{OUT}/06_caption_band.png')

# 5 banner / lower third -----------------------------------------------------
def s_lower():
    im = furniture(bg('bg_01.png', 0.35), beat='06 / 08'); d = ImageDraw.Draw(im)
    x, y = 60, 1010
    panel = Image.new('RGBA', im.size); dp = ImageDraw.Draw(panel)
    dp.rounded_rectangle([x, y, 860, y + 128], radius=20, fill=hx(C['ink'], 215)); im = Image.alpha_composite(im, panel)
    im = glow_shape(im, lambda dr, c: dr.rectangle([x, y + 18, x + 6, y + 110], fill=c), C['dot'])
    d = ImageDraw.Draw(im)
    tracked(d, (x + 34, y + 14), 'REAL MADRID 4-2 ARSENAL', BARLOW(56), hx(C['ivory']), 0.04)
    d.text((x + 34, y + 80), 'Champions League · ESPN · 9 Dec 2026', font=POP_M(28), fill=hx(C['mute']))
    # banner (top status ribbon)
    d.rectangle([0, 214, W, 276], fill=hx(C['ink'], 230))
    d.rectangle([0, 214, 230, 276], fill=hx(C['amber']))
    tracked(d, (30, 226), 'REPORTED', POP_XB(30), hx(C['ink']), 0.12)
    tracked(d, (258, 228), 'THE ATHLETIC VIA SKY · 11 DEC 2026 · ARSENAL DROP VINÍCIUS MOVE', POP_SB(26), hx(C['ivory']), 0.06)
    # ball marker
    cx, cy = 600, 760
    im = glow_shape(im, lambda dr, c: dr.ellipse([cx - 44, cy - 44, cx + 44, cy + 44], outline=c, width=4), C['dot'])
    d = ImageDraw.Draw(im); d.ellipse([cx - 9, cy - 9, cx + 9, cy + 9], fill=hx(C['dot'])); d.line([cx, cy - 44, cx, cy - 120], fill=hx(C['ivory'], 200), width=2)
    d.rounded_rectangle([cx - 150, cy - 190, cx + 150, cy - 120], radius=14, fill=hx(C['ink'], 220))
    tracked(d, (cx, cy - 180), 'KYLIAN MBAPPÉ', BARLOW(40), hx(C['ivory']), 0.06, anchor='ma')
    im.save(f'{OUT}/07_lower_third_banner_marker.png')

# 6 end card ----------------------------------------------------------------
def s_end():
    im = Image.new('RGBA', (W, H), hx(C['ink'])); d = ImageDraw.Draw(im)
    for gx in range(90, W, 60):
        for gy in range(300, 1500, 60): d.ellipse([gx - 2, gy - 2, gx + 2, gy + 2], fill=hx(C['ivory'], 26))
    im = glow_text(im, (540, 620), 'ABOUT', ANTON(190), C['ivory'], C['dot'], anchor='ma', strength=(0.35, 0.2))
    im = glow_text(im, (540, 810), 'FOOTBALL', ANTON(190), C['ivory'], C['dot'], anchor='ma', strength=(0.35, 0.2))
    d = ImageDraw.Draw(im); tw = d.textlength('FOOTBALL', font=ANTON(190))
    im = glow_shape(im, lambda dr, c: dr.ellipse([540 + tw / 2 + 8, 960, 540 + tw / 2 + 46, 998], fill=c), C['dot'])
    d = ImageDraw.Draw(im)
    d.text((540, 1080), 'Did you pick C?', font=POP_SB(48), fill=hx(C['ivory']), anchor='ma')
    tracked(d, (540, 1160), 'NEXT QUIZ TOMORROW', POP_SB(28), hx(C['mute']), 0.2, anchor='ma')
    im.save(f'{OUT}/08_end_card.png')

# 7 style swatches: 10 variants (thumbnail sheet) ---------------------------------
def s_sheet():
    V = T['variants']; tw, th = 360, 640; sheet = Image.new('RGBA', (tw * 5 + 60, th * 2 + 140), hx(C['ink']))
    ds = ImageDraw.Draw(sheet)
    for i, v in enumerate(V):
        acc = C[v['accent_token']]
        theme_paper = v.get('theme') == 'paper'
        im = Image.new('RGBA', (W, H), hx(C['paper'] if theme_paper else C['ink']))
        if not theme_paper:
            b = bg('bg_07.png' if i % 2 else 'bg_01.png', 0.55, desat=0.95 if v['id'] == 'S2' else 0)
            im = b
        d = ImageDraw.Draw(im)
        core = C['ink'] if theme_paper else C['ivory']
        if v['id'] == 'S2':
            im = glow_shape(im, lambda dr, c: dr.ellipse([300, 620, 780, 1100], outline=c, width=8), acc, r=(26, 8))
        if v['id'] == 'S3':
            for k, dg in enumerate('988'):
                d.rounded_rectangle([140 + k * 270, 700, 380 + k * 270, 1060], radius=20, fill=hx('#1A1D22'), outline=hx(C['chrome']), width=3)
                d.text((260 + k * 270, 880), dg, font=ANTON(300), fill=hx(C['chrome']), anchor='mm')
            d.rectangle([1000, 300, 1012, 1400], fill=hx(C['ivory'], 50)); d.rectangle([1000, 420, 1012, 1400], fill=hx(C['dot']))
        if v['id'] == 'S4':
            for r_ in range(4):
                for k in range(6):
                    d.rounded_rectangle([90 + k * 150, 640 + r_ * 160, 220 + k * 150, 780 + r_ * 160], radius=10, fill=hx('#11161C'))
                    d.line([90 + k * 150, 710 + r_ * 160, 220 + k * 150, 710 + r_ * 160], fill=hx(C['ink']), width=4)
                    d.text((155 + k * 150, 710 + r_ * 160), '41GOAL'[k] if r_ == 0 else '·', font=ANTON(90), fill=hx(acc), anchor='mm')
        if v['id'] == 'S5':
            import math
            for k in range(60):
                hgt = 30 + abs(math.sin(k * 0.55)) * 150
                d.rounded_rectangle([60 + k * 16, 1300 - hgt / 2, 70 + k * 16, 1300 + hgt / 2], radius=5, fill=hx(acc))
            d.rectangle([0, 600, 539, 1150], fill=hx('#15171C')); d.rectangle([541, 600, W, 1150], fill=hx('#1C1E24'))
            d.text((270, 875), 'KANE', font=ANTON(120), fill=hx(C['ivory']), anchor='mm'); d.text((810, 875), 'RICE', font=ANTON(120), fill=hx(C['ivory']), anchor='mm')
            d.rounded_rectangle([200, 1020, 880, 1120], radius=8, outline=hx(acc), width=6); d.text((540, 1070), 'TOO OLD', font=ANTON(80), fill=hx(acc), anchor='mm')
        if v['id'] == 'S6':
            d.text((80, 520), '“', font=ANTON(400), fill=hx(acc))
            d.line([540, 1100, 540, 1450], fill=hx(C['ink']), width=3)
            d.text((300, 1270), 'BIRMINGHAM', font=BARLOW(70), fill=hx(C['ink']), anchor='mm'); d.text((800, 1270), 'LONDON', font=BARLOW(70), fill=hx(C['ink']), anchor='mm')
        if v['id'] == 'S7':
            for k, (hgt, lab) in enumerate([(620, 'YAMAL'), (620, '?'), (560, ''), (520, ''), (460, '')]):
                d.rectangle([90 + k * 185, 1400 - hgt, 230 + k * 185, 1400], fill=hx(acc if k < 2 else C['mute'], 255 if k < 2 else 120))
            d.text((160, 740), '€220M', font=ANTON(64), fill=hx(C['ivory']), anchor='mm')
        if v['id'] == 'S8':
            d.rectangle([0, 0, W, 960], fill=hx(acc, 70)); d.rectangle([0, 960, W, H], fill=hx(C['ink'], 180))
            d.polygon([(380, 720), (400, 520), (470, 620), (540, 480), (610, 620), (680, 520), (700, 720)], fill=hx(C['ink'])); d.rectangle([380, 735, 700, 775], fill=hx(C['ink']))
            d.text((540, 1250), '19th', font=ANTON(220), fill=hx(C['dot']), anchor='mm')
        if v['id'] == 'S9':
            im = Image.new('RGBA', (W, H), hx(C['dot'])); d = ImageDraw.Draw(im)
            d.text((540, 960), 'SPRAYED.', font=ANTON(190), fill=hx(C['ink']), anchor='mm')
            d.rounded_rectangle([340, 1500, 740, 1570], radius=35, outline=hx(C['ink']), width=4); d.text((540, 1535), 'NOT AN AD', font=POP_XB(34), fill=hx(C['ink']), anchor='mm')
        if v['id'] == 'S10':
            d.rectangle([0, 1380, W, 1450], fill=hx(acc)); d.text((30, 1390), 'LIVE · BUS BLOCKED · CARRINGTON · 5 DEC', font=POP_XB(40), fill=hx(C['ink']))
            d.text((540, 820), '95:00', font=ANTON(260), fill=hx(acc), anchor='mm')
            d.ellipse([70, 306, 96, 332], fill=hx(C['dot'])); d.text((110, 300), 'REC  CAM 02  19:47:12', font=POP_SB(34), fill=hx(C['ivory'], 200))
            for y in range(0, H, 6): d.line([0, y, W, y], fill=(0, 0, 0, 22))
        if v['id'] == 'S1':
            im = glow_text(im, (72, 330), 'MBAPPÉ', ANTON(220), C['ivory'], acc, strength=(0.6, 0.4)); d = ImageDraw.Draw(im)
            d.text((72, 900), '1963', font=ANTON(330), fill=hx(C['ivory'], 60))
        d = ImageDraw.Draw(im)
        d.text((60, 160), v['id'] + ' ' + v['name'], font=POP_XB(44), fill=hx(C['ink'] if v['id'] in ('S6', 'S8', 'S9') else C['ivory']))
        th_im = im.convert('RGB').resize((tw, th))
        sx, sy = 10 + (i % 5) * (tw + 10), 70 + (i // 5) * (th + 60)
        sheet.paste(th_im, (sx, sy)); ds.text((sx, sy + th + 8), f"{v['story']} · {v['accent_token']}", font=POP_SB(22), fill=hx(C['ivory']))
    ds.text((10, 20), 'v14 LUX-NEON DOT — 10 style variants (one brand system)', font=POP_XB(30), fill=hx(C['ivory']))
    sheet.save(f'{OUT}/09_style_variants_sheet.png')

if __name__ == '__main__':
    s_hook(); s_hero(); s_quiz('ask'); s_quiz('reveal'); s_pill(); s_think(); s_caption(); s_lower(); s_end(); s_sheet()
    print(sorted(os.listdir(OUT)))
