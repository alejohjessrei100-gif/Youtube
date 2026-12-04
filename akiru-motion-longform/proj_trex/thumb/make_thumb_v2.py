"""Upgraded A/B thumbnails (after the CTR audit).
C "1 LION?": tight on the T. rex jaws, one lion leaping into them, red sunset, clean bottom-right.
D "30?": the T. rex buried under lions on a stormy sky, one giant number."""
import sys, os
sys.path.insert(0, '../../scripts')
from render import key_green
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance
import numpy as np
W, H = 1280, 720
FONT = '../../fonts/Anton-Regular.ttf'
IMG = '../img/'
TMP = '/tmp/claude-0/-home-user-Youtube/1b8fcd38-57c2-546b-8055-e1ce5fbd04c9/scratchpad/'
os.makedirs(TMP, exist_ok=True)
def F(s): return ImageFont.truetype(FONT, s)
def cover(path, w, h, zoom=1.0, cx=0.5, cy=0.5):
    im = Image.open(path).convert('RGB'); s = max(w / im.width, h / im.height) * zoom
    im = im.resize((int(im.width * s), int(im.height * s)), Image.LANCZOS)
    x = int((im.width - w) * cx); y = int((im.height - h) * cy); return im.crop((x, y, x + w, y + h))
def cut(name, w, flip=False, rot=0):
    key_green(IMG + name + '.jpg', TMP + name + '.png')
    im = Image.open(TMP + name + '.png').convert('RGBA')
    im = ImageEnhance.Contrast(im).enhance(1.15); im = ImageEnhance.Sharpness(im).enhance(1.4); im = ImageEnhance.Color(im).enhance(1.2)
    im = im.resize((w, int(im.height * w / im.width)), Image.LANCZOS)
    if flip: im = im.transpose(Image.FLIP_LEFT_RIGHT)
    if rot: im = im.rotate(rot, expand=True, resample=Image.BICUBIC)
    return im
def rim(im, col=(255, 190, 120), px=4, glow=14):
    """thin bright rim + soft warm glow so the subject pops off the background"""
    a = im.split()[3]
    edge = a.filter(ImageFilter.MaxFilter(px * 2 + 1))
    g = Image.new('RGBA', im.size, col + (0,)); g.putalpha(edge.filter(ImageFilter.GaussianBlur(glow)).point(lambda v: int(v * 0.9)))
    r = Image.new('RGBA', im.size, (255, 255, 255, 0)); r.putalpha(edge)
    pad = Image.new('RGBA', im.size, (0, 0, 0, 0)); pad.alpha_composite(g); pad.alpha_composite(r); pad.alpha_composite(im); return pad
def place(bg, im, x, y):
    big = Image.new('RGBA', bg.size, (0, 0, 0, 0)); big.paste(im, (x, y), im); bg.alpha_composite(big)
def shadow_text(bg, xy, s, size, fill, stroke=14, anchor='la'):
    sh = Image.new('RGBA', bg.size, (0, 0, 0, 0))
    ImageDraw.Draw(sh).text((xy[0] + 8, xy[1] + 10), s, font=F(size), fill=(0, 0, 0, 210), stroke_width=stroke, stroke_fill=(0, 0, 0, 210), anchor=anchor)
    bg.alpha_composite(sh.filter(ImageFilter.GaussianBlur(7)))
    ImageDraw.Draw(bg).text(xy, s, font=F(size), fill=fill, stroke_width=stroke, stroke_fill=(0, 0, 0), anchor=anchor)
def darken_corner(bg, cx=W, cy=H, rx=520, ry=300, amt=235):
    yy, xx = np.mgrid[0:H, 0:W]
    d = np.clip(1 - np.sqrt(((xx - cx) / rx) ** 2 + ((yy - cy) / ry) ** 2), 0, 1) ** 0.8 * amt
    bg.alpha_composite(Image.fromarray(np.dstack([np.zeros((H, W, 3), np.uint8), d.astype(np.uint8)]), 'RGBA'))
def backdrop(name, zoom, cx, cy, glow_box, glow_col):
    bg = cover(IMG + name, W, H, zoom, cx, cy)
    bg = ImageEnhance.Color(bg).enhance(1.45); bg = ImageEnhance.Contrast(bg).enhance(1.2); bg = bg.convert('RGBA')
    g = Image.new('RGBA', (W, H), (0, 0, 0, 0)); ImageDraw.Draw(g).ellipse(glow_box, fill=glow_col)
    bg.alpha_composite(g.filter(ImageFilter.GaussianBlur(110)))
    return bg
def save(bg, name):
    out = bg.convert('RGB'); out.save(name + '.jpg', quality=92)
    out.resize((320, 180), Image.LANCZOS).save('preview_' + name.split('_')[-1] + '.png')

# ---------------------------------------------------------------- C: "1 LION?"
bg = backdrop('bg_savanna_sunset.jpg', 1.2, 0.35, 0.45, [300, -100, 1300, 700], (255, 110, 40, 150))
rex = rim(cut('trex_bite', 1900), (255, 170, 90))          # faces left; head fills the right half, body runs off-frame
place(bg, rex, 610, -250)
lion = rim(cut('lion_leap', 600), (255, 200, 120))         # leaps right, face a hand's width from the teeth
place(bg, lion, 150, 215)
darken_corner(bg)
shadow_text(bg, (40, 6), '1 LION?', 170, (255, 255, 255))
d = ImageDraw.Draw(bg)
cx, cy, r = 600, 118, 58
d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(230, 30, 30), outline=(0, 0, 0), width=8)
d.line([cx - 26, cy - 26, cx + 26, cy + 26], fill='white', width=15); d.line([cx - 26, cy + 26, cx + 26, cy - 26], fill='white', width=15)
save(bg, 'thumbnail_C')

# ---------------------------------------------------------------- D: "30?"
bg = backdrop('bg_savanna_storm.jpg', 1.15, 0.6, 0.35, [380, 60, 1240, 760], (255, 170, 60, 120))
rex = rim(cut('trex_roar', 760), (255, 210, 140))           # faces right, roaring under the pile
place(bg, rex, 470, -10)
for name, w, flip, rot, x, y in [
        ('lion_leap', 430, False, 18, 500, 150),            # on its back
        ('lion_leap', 330, True, -25, 880, 120),             # hanging off the neck
        ('lion_male', 320, False, 0, 720, 360),              # grabbing the leg
        ('lion_charge', 300, False, 0, 470, 400),            # leaping at the belly
        ('lion_pride', 600, False, 0, 40, 450)]:            # the rest of the pride piling in
    place(bg, rim(cut(name, w, flip, rot), (255, 200, 120), 3, 10), x, y)
darken_corner(bg, rx=520, ry=300)
shadow_text(bg, (40, -20), '30?', 330, (255, 225, 40), 18)
save(bg, 'thumbnail_D')
print('ok')
