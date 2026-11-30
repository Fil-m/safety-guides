# -*- coding: utf-8 -*-
import os, json, sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance
sys.path.insert(0, '/root/safety-guides')
from data2 import P2

W, H = 1080, 1920
ROOT = '/root/safety-guides'
IMG = ROOT + '/img'
os.makedirs(IMG, exist_ok=True)

FB = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
FR = '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
FS = '/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf'

INK=(241,243,249); MUTED=(158,166,184); GREEN=(62,205,126); RED=(236,78,78); GOLD=(226,188,98)

def wrap(d, text, font, maxw):
    words, lines, cur = text.split(), [], ''
    for w in words:
        c = (cur+' '+w).strip()
        if d.textlength(c, font=font) <= maxw or not cur: cur = c
        else: lines.append(cur); cur = w
    if cur: lines.append(cur)
    return lines

def fit(d, text, maxw, maxh, start=70, low=46, font=FS):
    size = start
    while size > low:
        f = ImageFont.truetype(font, size)
        ls = wrap(d, text, f, maxw); lh = int(size*1.2)
        if len(ls)*lh <= maxh and len(ls) <= 4: return f, ls, lh
        size -= 3
    f = ImageFont.truetype(font, low)
    return f, wrap(d, text, f, maxw), int(low*1.2)

def background(cat):
    p = f'{ROOT}/bg/{cat}.jpg'
    if not os.path.exists(p): p = f'{ROOT}/bg/trauma.jpg'
    im = Image.open(p).convert('RGB')
    r = max(W/im.width, H/im.height)
    im = im.resize((int(im.width*r)+1, int(im.height*r)+1), Image.LANCZOS)
    x=(im.width-W)//2; y=(im.height-H)//2
    im = im.crop((x,y,x+W,y+H))
    im = ImageEnhance.Brightness(im).enhance(0.72)
    im = ImageEnhance.Color(im).enhance(1.15)
    im = ImageEnhance.Contrast(im).enhance(1.3)
    grad = Image.new('L',(1,H))
    for yy in range(H):
        # темніше зверху під заголовок і знизу під футер
        t = min(1, max(0, (yy-260)/520))*1.0
        b = 1 - min(1, max(0, (yy-(H-700))/500))
        v = int(235*max(0.15, min(1, 1 - 0.88*max(0, 1-t)) ))
        v = int(min(230, 25 + 150*(1-b) + 95*(1-t)))
        grad.putpixel((0,yy), min(245, v))
    dark = Image.new('RGB',(W,H),(6,7,11))
    return Image.composite(dark, im, grad.resize((W,H)))

def card(day, slot, cat, title, steps, never, path):
    im = background(cat); d = ImageDraw.Draw(im)
    pad = 74; maxw = W - pad - 186

    f_k = ImageFont.truetype(FB, 29)
    d.rectangle([pad, 300, pad+62, 306], fill=RED)
    d.text((pad, 322), f"DAY {day:02d} · {slot}", font=f_k, fill=GOLD)
    f_r = ImageFont.truetype(FB, 23)
    lab = "THE FIRST 10 MINUTES"; lw = d.textlength(lab, font=f_r)
    d.text((W-186-lw, 326), lab, font=f_r, fill=(168,128,128))

    f_t, tl, lh = fit(d, title, maxw, 340)
    y = 388
    for ln in tl:
        d.text((pad, y), ln, font=f_t, fill=INK); y += lh
    y += 26

    f_s = ImageFont.truetype(FR, 35)
    f_n = ImageFont.truetype(FB, 33)
    for i, st in enumerate(steps, 1):
        for j, ln in enumerate(wrap(d, st, f_s, maxw-72)):
            if j == 0:
                d.text((pad, y), f"{i}", font=f_n, fill=GOLD)
            d.text((pad+46, y), ln, font=f_s, fill=(232,236,244))
            y += 46
        y += 12

    y += 14
    f_l = ImageFont.truetype(FB, 26)
    f_b = ImageFont.truetype(FR, 30)
    nl = wrap(d, never, f_b, maxw-40)
    hb = 74 + len(nl)*40
    d.rounded_rectangle([pad-16, y, W-170, y+hb], radius=18, fill=(30,12,14))
    d.rectangle([pad-16, y, pad-10, y+hb], fill=RED)
    d.text((pad+8, y+16), "NEVER", font=f_l, fill=RED)
    yy = y+52
    for ln in nl:
        d.text((pad+8, yy), ln, font=f_b, fill=(238,226,228)); yy += 40

    f_f = ImageFont.truetype(FB, 28)
    d.text((pad, H-370), "Save this. It buys minutes.", font=f_f, fill=GOLD)
    f_ss = ImageFont.truetype(FR, 22)
    d.text((pad, H-322), "Not a substitute for emergency services.", font=f_ss, fill=MUTED)

    im.save(path, quality=88, optimize=True)

TAGS = "#firstaid #safety #emergency #savealife #health"
posts=[]
for day, slot, cat, title, steps, never in P2:
    slug = f"d{day:02d}-{slot.lower()}"
    p = f"{IMG}/{slug}.jpg"
    card(day, slot, cat, title, steps, never, p)
    cap = title + "\n\n" + "\n".join(f"{i}. {s}" for i,s in enumerate(steps,1)) + "\n\nNEVER: " + never + "\n\nSave this — it buys minutes.\n" + TAGS
    posts.append(dict(slug=slug, day=day, slot=slot, cat=cat, title=title, steps=steps, never=never,
                      img=f"img/{slug}.jpg", caption=cap))

json.dump(posts, open(ROOT+'/posts.json','w'), ensure_ascii=False, indent=1)
print('rendered', len(posts))
