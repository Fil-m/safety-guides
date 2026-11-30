# -*- coding: utf-8 -*-
"""Тематичні фони 1080x1920 — процедурні, без стокових фото."""
import math, random, os
from PIL import Image, ImageDraw, ImageFilter

W, H = 1080, 1920
OUT = '/root/safety-guides/bg'
os.makedirs(OUT, exist_ok=True)
random.seed(7)

def base(c1=(8,9,13), c2=(22,24,32)):
    im = Image.new('RGB', (W, H), c1)
    d = ImageDraw.Draw(im)
    for y in range(H):
        t = y / H
        d.line([(0, y), (W, y)], fill=tuple(int(c1[i] + (c2[i]-c1[i])*t) for i in range(3)))
    return im

def vignette(im, strength=0.55):
    m = Image.new('L', (W, H), 0)
    d = ImageDraw.Draw(m)
    for i in range(40):
        r = 1 - i/40
        d.ellipse([W/2 - W*r*0.75, H/2 - H*r*0.62, W/2 + W*r*0.75, H/2 + H*r*0.62], fill=int(255*(1-r)*strength*2.5))
    m = m.filter(ImageFilter.GaussianBlur(90))
    black = Image.new('RGB', (W, H), (0,0,0))
    return Image.composite(black, im, m)

def save(im, name):
    vignette(im).save(f'{OUT}/{name}.jpg', quality=88, optimize=True)
    print(name)

def bleeding():
    im = base((14,7,8),(26,10,12)); d = ImageDraw.Draw(im, 'RGBA')
    for i in range(-14, 26):
        x = i*80
        d.line([(x, H), (x+520, 0)], fill=(150,20,26,28), width=34)
    for _ in range(60):
        x, y = random.randint(0,W), random.randint(200,H)
        r = random.randint(3,14); d.ellipse([x,y,x+r,y+r*1.5], fill=(170,26,32,90))
    save(im,'bleeding')

def burn():
    im = base((12,8,6),(30,14,8)); d = ImageDraw.Draw(im,'RGBA')
    for i in range(30):
        y = H - i*46
        d.ellipse([-200, y-260, W+200, y+40], fill=(230,110,30, max(4, 26-i)))
    for _ in range(250):
        x,y = random.randint(0,W), random.randint(H//2,H)
        s = random.randint(1,3); d.point((x,y), fill=(255,190,120,random.randint(40,140)))
    im = im.filter(ImageFilter.GaussianBlur(2)); save(im,'burn')

def airway():
    im = base((7,9,13),(14,20,28)); d = ImageDraw.Draw(im,'RGBA')
    for k in range(14):
        r = 120 + k*62
        d.arc([W/2-r, H*0.42-r, W/2+r, H*0.42+r], start=200, end=340, fill=(70,150,200,26), width=6)
    save(im,'airway')

def heart():
    im = base((6,8,12),(10,18,26)); d = ImageDraw.Draw(im,'RGBA')
    pts=[]
    for x in range(0, W, 4):
        t = x/W*6*math.pi
        y = H*0.55 - (110*math.sin(t) + 60*math.sin(3*t) + 25*math.sin(7*t))
        pts.append((x,y))
    d.line(pts, fill=(220,60,70,120), width=7, joint='curve')
    d.line([(p[0],p[1]+10) for p in pts], fill=(220,60,70,30), width=2)
    save(im,'heart')

def poison():
    im = base((6,11,9),(10,22,18)); d = ImageDraw.Draw(im,'RGBA')
    R = 46
    for row in range(-1, 26):
        for col in range(-1, 18):
            cx = col*R*1.75 + (R*0.9 if row%2 else 0); cy = row*R*1.5
            pts=[(cx+R*math.cos(math.pi/3*k), cy+R*math.sin(math.pi/3*k)) for k in range(6)]
            d.polygon(pts, outline=(60,190,140,22))
    save(im,'poison')

def child():
    im = base((10,9,14),(20,18,30)); d = ImageDraw.Draw(im,'RGBA')
    for _ in range(90):
        x,y = random.randint(0,W), random.randint(0,H); r = random.randint(6,26)
        d.ellipse([x,y,x+r,y+r], fill=(240,200,120,random.randint(6,20)))
    im = im.filter(ImageFilter.GaussianBlur(4)); save(im,'child')

def water():
    im = base((5,9,16),(8,18,30)); d = ImageDraw.Draw(im,'RGBA')
    for k in range(26):
        y0 = H*0.45 + k*26
        pts=[(x, y0 + 16*math.sin(x/70 + k/2)) for x in range(0,W,6)]
        d.line(pts, fill=(70,160,220, max(6, 30-k)), width=3)
    save(im,'water')

def road():
    im = base((8,8,10),(16,16,20)); d = ImageDraw.Draw(im,'RGBA')
    for i in range(-6, 8):
        d.line([(W/2 + i*34, H*0.45), (W/2 + i*300, H)], fill=(240,240,240,14), width=6)
    d.line([(W/2, H*0.45), (W/2, H)], fill=(230,220,140,40), width=10)
    for _ in range(40):
        x,y=random.randint(0,W), random.randint(H//2,H); d.line([(x,y),(x+random.randint(-8,8), y+random.randint(20,60))], fill=(200,220,255,18), width=2)
    save(im,'road')

def smoke():
    im = base((12,11,12),(26,22,22)); d = ImageDraw.Draw(im,'RGBA')
    for _ in range(26):
        x,y = random.randint(-100,W+100), random.randint(H//2,H)
        r = random.randint(160,420)
        d.ellipse([x-r,y-r,x+r,y+r], fill=(190,180,180,random.randint(4,12)))
    im = im.filter(ImageFilter.GaussianBlur(26)); save(im,'smoke')

def cold():
    im = base((8,10,16),(16,22,34)); d = ImageDraw.Draw(im,'RGBA')
    for _ in range(700):
        x,y = random.randint(0,W), random.randint(0,H)
        d.point((x,y), fill=(210,230,255,random.randint(20,90)))
    for _ in range(16):
        x,y = random.randint(0,W), random.randint(200,H); r=random.randint(40,120)
        for a in range(6):
            ang=a*math.pi/3
            d.line([(x,y),(x+r*math.cos(ang), y+r*math.sin(ang))], fill=(180,220,255,18), width=2)
    save(im,'cold')

def animal():
    im = base((7,10,7),(14,22,14)); d = ImageDraw.Draw(im,'RGBA')
    for k in range(18):
        x = k*70 - 40; h = 300 + (k*97 % 420)
        d.polygon([(x,H),(x+46,H),(x+23,H-h)], fill=(10,26,16,120))
    save(im,'animal')

def crowd():
    im = base((10,8,10),(24,14,16)); d = ImageDraw.Draw(im,'RGBA')
    for k in range(26):
        x = k*44 + random.randint(-8,8); h = random.randint(220,420)
        d.rounded_rectangle([x, H-h, x+30, H], radius=12, fill=(30,16,20,140))
        d.ellipse([x+2, H-h-26, x+28, H-h], fill=(30,16,20,140))
    save(im,'crowd')

def electric():
    im = base((6,8,14),(10,14,26)); d = ImageDraw.Draw(im,'RGBA')
    x, y = W*0.55, 250
    pts=[(x,y)]
    while y < H:
        x += random.randint(-70,70); y += random.randint(50,110); pts.append((x,y))
    d.line(pts, fill=(150,190,255,120), width=6)
    d.line(pts, fill=(255,255,255,60), width=2)
    for _ in range(120):
        px,py = random.choice(pts); d.point((px+random.randint(-80,80), py+random.randint(-60,60)), fill=(200,220,255,120))
    save(im,'electric')

def trauma():
    im = base((12,8,8),(26,14,14)); d = ImageDraw.Draw(im,'RGBA')
    for gy in range(0, 8):
        for gx in range(0, 5):
            x, y = gx*260+40, gy*260+200
            d.rounded_rectangle([x,y,x+150,y+46], radius=8, fill=(190,40,40,16))
            d.rounded_rectangle([x+52,y-52,x+98,y+98], radius=8, fill=(190,40,40,16))
    save(im,'trauma')

def kit():
    im = base((8,10,12),(16,20,24)); d = ImageDraw.Draw(im,'RGBA')
    for gy in range(0,9):
        for gx in range(0,6):
            x,y = gx*190+30, gy*220+120
            d.rounded_rectangle([x,y,x+150,y+170], radius=14, outline=(80,200,140,18), width=2)
    save(im,'kit')

def panic():
    im = base((8,9,14),(18,18,30)); d = ImageDraw.Draw(im,'RGBA')
    for k in range(22):
        r = 90 + k*46
        d.ellipse([W/2-r, H*0.5-r, W/2+r, H*0.5+r], outline=(140,120,220,max(5, 26-k)), width=3)
    save(im,'panic')

for f in (bleeding,burn,airway,heart,poison,child,water,road,smoke,cold,animal,crowd,electric,trauma,kit,panic):
    f()
