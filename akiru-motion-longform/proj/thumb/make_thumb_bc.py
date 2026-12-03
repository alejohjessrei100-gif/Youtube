"""Variants B (split-screen contrast) and C (survival clock) for the thumbnail A/B/C test."""
import sys, random
sys.path.insert(0, '../../scripts')
from render import key_green
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance, ImageOps
import numpy as np
W, H = 1280, 720
A = '../../fonts/Anton-Regular.ttf'; IMG = '../img/'
TMP = '/tmp/claude-0/-home-user-Youtube/1b8fcd38-57c2-546b-8055-e1ce5fbd04c9/scratchpad/'
def F(s): return ImageFont.truetype(A, s)
def cover(path, w, h, zoom=1.0, cx=0.5, cy=0.5):
    im = Image.open(path).convert('RGB'); s = max(w / im.width, h / im.height) * zoom
    im = im.resize((int(im.width * s), int(im.height * s)), Image.LANCZOS)
    x = int((im.width - w) * cx); y = int((im.height - h) * cy); return im.crop((x, y, x + w, y + h))
def cut(name):
    key_green(IMG + name + '.jpg', TMP + name + '.png'); return Image.open(TMP + name + '.png').convert('RGBA')
def outlined(im, px, color=(0, 0, 0)):
    big = im.split()[3].filter(ImageFilter.MaxFilter(px * 2 + 1))
    o = Image.new('RGBA', im.size, color + (0,)); o.putalpha(big); o.alpha_composite(im); return o
def fitw(im, w): return im.resize((w, int(im.height * w / im.width)), Image.LANCZOS)
def text(d, xy, s, size, fill, stroke=10, anchor='la', sf=(0, 0, 0)):
    d.text(xy, s, font=F(size), fill=fill, stroke_width=stroke, stroke_fill=sf, anchor=anchor)
def vignette(img, strength=170, cx=640, cy=380):
    yy, xx = np.mgrid[0:H, 0:W]
    v = (np.clip(((xx - cx) / 900) ** 2 + ((yy - cy) / 560) ** 2, 0, 1) * strength).astype(np.uint8)
    img.alpha_composite(Image.fromarray(np.dstack([np.zeros((H, W, 3), np.uint8), v]), 'RGBA'))
def save(img, name):
    o = img.convert('RGB'); o.save(name + '.jpg', quality=92); o.save(name + '.png')

# ---------------- B: frozen vs thriving
L = cover(IMG + 'bg_siberia_ice.jpg', W, H, 1.2, 0.3)
L = ImageEnhance.Color(L).enhance(0.6); L = Image.blend(L, Image.new('RGB', (W, H), (120, 180, 255)), 0.25)
Rr = cover(IMG + 'bg_amazon_river.jpg', W, H, 1.15, 0.6)
Rr = ImageEnhance.Color(Rr).enhance(1.4); Rr = ImageEnhance.Brightness(Rr).enhance(1.1)
mask = Image.new('L', (W, H), 0); ImageDraw.Draw(mask).polygon([(0, 0), (700, 0), (580, H), (0, H)], fill=255)
img = Rr.copy(); img.paste(L, (0, 0), mask); img = img.convert('RGBA')
# frozen spino (left, facing left)
fz = cut('spino_tq'); fz = ImageEnhance.Color(fz).enhance(0.4); fz = ImageEnhance.Contrast(fz).enhance(1.3)
tint = Image.new('RGBA', fz.size, (170, 215, 255, 0)); tint.putalpha(fz.split()[3].point(lambda v: v * 0.3)); fz.alpha_composite(tint)
fz = outlined(outlined(fitw(fz, 640), 4, (230, 245, 255)), 6)
img.alpha_composite(fz, (10, 330))
# thriving spino (right, facing right)
hp = cut('spino_side'); hp = ImageEnhance.Contrast(hp).enhance(1.1)
hp = outlined(outlined(fitw(hp, 800), 4, (255, 255, 255)), 6)
img.alpha_composite(hp, (500, 380))
d = ImageDraw.Draw(img)
# zig-zag divider
zz = [(700, 0)]; 
for i in range(1, 13): zz.append((700 - 120 * i / 12 + (18 if i % 2 else -18), H * i / 12))
d.line(zz, fill=(0, 0, 0), width=22, joint='curve'); d.line(zz, fill=(255, 255, 255), width=10, joint='curve')
# snowflakes on the frozen side
r = random.Random(2)
for i in range(60):
    x, y, s = r.randint(0, 600), r.randint(0, H), r.randint(2, 6)
    d.ellipse([x - s, y - s, x + s, y + s], fill=(255, 255, 255, 200))
text(d, (300, 40), 'DEAD IN', 96, (255, 255, 255), 10, 'ma')
text(d, (300, 140), '6 DAYS', 150, (255, 70, 60), 12, 'ma')
text(d, (990, 60), 'YEARS?!', 170, (120, 255, 110), 13, 'ma')
# "SAME DINO" pill on the divider
d.rounded_rectangle([520, 330, 780, 400], 34, fill=(255, 225, 40), outline=(0, 0, 0), width=6)
text(d, (650, 365), 'SAME DINO', 46, (0, 0, 0), 0, 'mm')
save(img, 'thumbnail_B')

# ---------------- C: the survival clock
img = cover(IMG + 'bg_atlantic_deep.jpg', W, H, 1.1).convert('RGBA')
img = Image.fromarray(np.array(img)).convert('RGBA')
glow = Image.new('RGBA', (W, H), (0, 0, 0, 0)); ImageDraw.Draw(glow).ellipse([200, 260, 1100, 900], fill=(40, 140, 255, 120))
img.alpha_composite(glow.filter(ImageFilter.GaussianBlur(100)))
# orca silhouette lurking
oc = cut('orca_cut'); oc = fitw(oc, 820)
oc = fitw(oc, 1000); sil = Image.new('RGBA', oc.size, (2, 6, 14, 0)); sil.putalpha(oc.split()[3].point(lambda v: int(v * 0.9)))
img.alpha_composite(sil.filter(ImageFilter.GaussianBlur(1)), (420, 250))
# sinking spino, tilted nose-down
sp = cut('spino_side'); sp = ImageEnhance.Brightness(sp).enhance(0.9)
sp = outlined(outlined(fitw(sp, 700), 4, (255, 255, 255)), 6).rotate(-13, expand=True, resample=Image.BICUBIC)
img.alpha_composite(sp, (60, 205))
d = ImageDraw.Draw(img)
# bubbles rising from the snout
r = random.Random(5)
for i in range(22):
    x = 735 + r.randint(-30, 50); y = 440 - i * 8 + r.randint(-8, 8); s = r.randint(5, 14)
    d.ellipse([x - s, y - s, x + s, y + s], outline=(220, 240, 255), width=3)
vignette(img, 190)
d = ImageDraw.Draw(img)
# giant red HUD clock
cx0, cy0, cw, ch = 140, 34, 1000, 220
d.rounded_rectangle([cx0 + 8, cy0 + 10, cx0 + cw + 8, cy0 + ch + 10], 40, fill=(0, 0, 0))
d.rounded_rectangle([cx0, cy0, cx0 + cw, cy0 + ch], 40, fill=(18, 14, 16), outline=(255, 70, 60), width=10)
ccx, ccy, rr = cx0 + 120, cy0 + ch / 2, 70
d.ellipse([ccx - rr, ccy - rr, ccx + rr, ccy + rr], outline=(255, 70, 60), width=14)
d.line([ccx, ccy, ccx, ccy - 44], fill=(255, 70, 60), width=12); d.line([ccx, ccy, ccx + 32, ccy + 20], fill=(255, 70, 60), width=12)
d.text((cx0 + 600, ccy + 4), '4D 00:00', font=F(176), fill=(255, 80, 70), anchor='mm')
text(d, (640, 700), 'THE OCEAN WON', 104, (255, 255, 255), 12, 'md')
save(img, 'thumbnail_C')

# ---------------- comparison sheet (full + phone-size previews)
ims = [Image.open(f) for f in ('thumbnail.png', 'thumbnail_B.png', 'thumbnail_C.png')]
sheet = Image.new('RGB', (3 * 640 + 40, 360 + 200 + 90), (245, 245, 245)); sd = ImageDraw.Draw(sheet)
for i, (im, lab) in enumerate(zip(ims, ['A · 5 WORLDS. 1 SURVIVES.', 'B · DEAD IN 6 DAYS / YEARS?!', 'C · THE OCEAN WON'])):
    x = 10 + i * 650
    sheet.paste(im.resize((640, 360), Image.LANCZOS), (x, 50)); sd.text((x, 12), lab, font=F(30), fill=(20, 20, 20))
    sheet.paste(im.resize((320, 180), Image.LANCZOS), (x, 430)); sd.text((x + 330, 500), 'phone size', font=F(26), fill=(120, 120, 120))
sheet.save('ab_test_sheet.jpg', quality=90)
print('ok')
