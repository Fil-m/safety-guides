# -*- coding: utf-8 -*-
import os, json, sys
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, '/root/safety-guides')
from data import P, caption

W, H = 1080, 1920
OUT = '/root/safety-guides'
IMG = OUT + '/img'
os.makedirs(IMG, exist_ok=True)

FB = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
FR = '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
FS = '/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf'

INK = (240, 242, 248)
MUTED = (150, 158, 176)
GREEN = (58, 200, 120)
RED = (232, 72, 72)
GOLD = (224, 186, 96)

def bg():
    im = Image.new('RGB', (W, H), (10, 11, 16))
    d = ImageDraw.Draw(im)
    for y in range(H):
        t = y / H
        r = int(10 + 10 * t); g = int(11 + 10 * t); b = int(16 + 18 * t)
        d.line([(0, y), (W, y)], fill=(r, g, b))
    # червоне світіння зверху
    glow = Image.new('RGB', (W, H), (0, 0, 0))
    gd = ImageDraw.Draw(glow)
    for i in range(9, 0, -1):
        r = 120 + i * 90
        gd.ellipse([W // 2 - r, -260 - i * 40, W // 2 + r, 260 + i * 40], fill=(38, 8, 10))
    im = Image.blend(im, Image.blend(im, glow, 0.55), 0.5)
    return im

def wrap(d, text, font, maxw):
    words, lines, cur = text.split(), [], ''
    for w in words:
        c = (cur + ' ' + w).strip()
        if d.textlength(c, font=font) <= maxw or not cur:
            cur = c
        else:
            lines.append(cur); cur = w
    if cur: lines.append(cur)
    return lines

def fit_title(d, text, maxw, maxh, start=74, low=50):
    size = start
    while size > low:
        f = ImageFont.truetype(FS, size)
        lines = wrap(d, text, f, maxw)
        lh = int(size * 1.22)
        if len(lines) * lh <= maxh and len(lines) <= 6:
            return f, lines, lh
        size -= 3
    f = ImageFont.truetype(FS, low)
    return f, wrap(d, text, f, maxw), int(low * 1.22)

def card(day, slot, title, do, dont, path):
    im = bg()
    d = ImageDraw.Draw(im)
    pad = 76
    maxw = W - pad - 190  # права зона під кнопки TikTok

    # верхня службова строка (нижче 300 px — безпечна зона)
    f_k = ImageFont.truetype(FB, 30)
    d.rectangle([pad, 296, pad + 64, 302], fill=RED)
    d.text((pad, 320), f"DAY {day:02d} · {slot}", font=f_k, fill=GOLD)
    lbl = "CRITICAL · 0–10 MIN"
    f_r = ImageFont.truetype(FB, 24)
    lw = d.textlength(lbl, font=f_r)
    d.text((W - 190 - lw, 324), lbl, font=f_r, fill=(150, 110, 110))

    # заголовок
    f_t, lines, lh = fit_title(d, title, maxw, 760)
    y = 390
    for ln in lines:
        d.text((pad, y), ln, font=f_t, fill=INK)
        y += lh
    y += 46

    # блок DO
    f_l = ImageFont.truetype(FB, 28)
    f_b = ImageFont.truetype(FR, 40)
    do_lines = wrap(d, do, f_b, maxw - 40)
    h_do = 96 + len(do_lines) * 50
    # попередній розрахунок висоти DON'T, щоб притиснути блоки донизу
    _dn = wrap(d, dont, f_b, maxw - 40)
    _h_dn = 96 + len(_dn) * 50
    bottom_limit = H - 560 - h_do - _h_dn - 26
    if y < bottom_limit:
        y = bottom_limit
    d.rounded_rectangle([pad - 18, y, W - 150, y + h_do], radius=22, fill=(14, 24, 18))
    d.rectangle([pad - 18, y, pad - 12, y + h_do], fill=GREEN)
    d.text((pad + 8, y + 20), "DO", font=f_l, fill=GREEN)
    yy = y + 62
    for ln in do_lines:
        d.text((pad + 8, yy), ln, font=f_b, fill=INK)
        yy += 50
    y += h_do + 26

    # блок DON'T
    dont_lines = wrap(d, dont, f_b, maxw - 40)
    h_dn = 96 + len(dont_lines) * 50
    d.rounded_rectangle([pad - 18, y, W - 150, y + h_dn], radius=22, fill=(28, 14, 16))
    d.rectangle([pad - 18, y, pad - 12, y + h_dn], fill=RED)
    d.text((pad + 8, y + 20), "DON'T", font=f_l, fill=RED)
    yy = y + 62
    for ln in dont_lines:
        d.text((pad + 8, yy), ln, font=f_b, fill=(226, 220, 222))
        yy += 50

    # футер — вище нижньої UI-зони
    f_f = ImageFont.truetype(FB, 30)
    d.text((pad, H - 480), "Save this. It buys minutes.", font=f_f, fill=GOLD)
    f_s = ImageFont.truetype(FR, 24)
    for i, ln in enumerate(wrap(d, "Not a substitute for emergency services. Call your local number.", f_s, maxw)):
        d.text((pad, H - 430 + i * 32), ln, font=f_s, fill=MUTED)

    im.convert('RGB').save(path, quality=90, optimize=True)

posts = []
for day, slot, title, do, dont in P:
    slug = f"d{day:02d}-{slot.lower()}"
    p = f"{IMG}/{slug}.jpg"
    card(day, slot, title, do, dont, p)
    posts.append(dict(slug=slug, day=day, slot=slot, title=title, do=do, dont=dont,
                      img=f"img/{slug}.jpg", caption=caption(title, do)))

json.dump(posts, open(OUT + '/posts.json', 'w'), ensure_ascii=False, indent=1)
print('rendered', len(posts))
