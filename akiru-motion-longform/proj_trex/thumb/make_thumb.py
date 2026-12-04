"""1280x720 YouTube thumbnails for "How Many Lions Would It Take to Kill a T. rex?".
A: giant roaring T. rex vs a wall of charging lions, "?? LIONS" in the middle.
B: one lion leaping at the T. rex, "1 LION?" with a red X stamp (for A/B testing)."""
import sys, os
sys.path.insert(0, '../../scripts')
from render import key_green
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance
import numpy as np
W, H = 1280, 720
A = '../../fonts/Anton-Regular.ttf'
IMG = '../img/'
TMP = '/tmp/claude-0/-home-user-Youtube/1b8fcd38-57c2-546b-8055-e1ce5fbd04c9/scratchpad/'
os.makedirs(TMP, exist_ok=True)
def F(s): return ImageFont.truetype(A, s)
def cover(path, w, h, zoom=1.0, cx=0.5, cy=0.5):
    im = Image.open(path).convert('RGB'); s = max(w / im.width, h / im.height) * zoom
    im = im.resize((int(im.width * s), int(im.height * s)), Image.LANCZOS)
    x = int((im.width - w) * cx); y = int((im.height - h) * cy); return im.crop((x, y, x + w, y + h))
def outlined(im, px, color=(0, 0, 0)):
    a = im.split()[3]; big = a.filter(ImageFilter.MaxFilter(px * 2 + 1))
    o = Image.new('RGBA', im.size, color + (0,)); o.putalpha(big); o.alpha_composite(im); return o
def cut(name, h=None, w=None, flip=False):
    key_green(IMG + name + '.jpg', TMP + name + '.png')
    im = Image.open(TMP + name + '.png').convert('RGBA')
    im = ImageEnhance.Contrast(im).enhance(1.12); im = ImageEnhance.Sharpness(im).enhance(1.4); im = ImageEnhance.Color(im).enhance(1.15)
    if h: im = im.resize((int(im.width * h / im.height), h), Image.LANCZOS)
    if w: im = im.resize((w, int(im.height * w / im.width)), Image.LANCZOS)
    if flip: im = im.transpose(Image.FLIP_LEFT_RIGHT)
    return outlined(outlined(im, 3, (255, 255, 255)), 5)
def text(d, xy, s, size, fill, stroke=10, anchor='la', sf=(0, 0, 0)):
    d.text(xy, s, font=F(size), fill=fill, stroke_width=stroke, stroke_fill=sf, anchor=anchor)
def backdrop(name, glow_box, glow_col=(255, 60, 20, 170), zoom=1.15, cx=0.5, cy=0.6):
    bg = cover(IMG + name, W, H, zoom, cx, cy)
    bg = ImageEnhance.Color(bg).enhance(1.4); bg = ImageEnhance.Contrast(bg).enhance(1.2); bg = bg.convert('RGBA')
    yy, xx = np.mgrid[0:H, 0:W]
    vig = np.clip(((xx - 640) / 900) ** 2 + ((yy - 380) / 520) ** 2, 0, 1) * 190
    bg.alpha_composite(Image.fromarray(np.dstack([np.zeros((H, W, 3), np.uint8), vig.astype(np.uint8)]), 'RGBA'))
    g = Image.new('RGBA', (W, H), (0, 0, 0, 0)); ImageDraw.Draw(g).ellipse(glow_box, fill=glow_col)
    bg.alpha_composite(g.filter(ImageFilter.GaussianBlur(90)))
    return bg
def shadow_text(bg, xy, s, size, fill, stroke=12, anchor='mm'):
    sh = Image.new('RGBA', (W, H), (0, 0, 0, 0)); ImageDraw.Draw(sh).text((xy[0] + 8, xy[1] + 10), s, font=F(size), fill=(0, 0, 0, 200), stroke_width=stroke, stroke_fill=(0, 0, 0, 200), anchor=anchor)
    bg.alpha_composite(sh.filter(ImageFilter.GaussianBlur(6)))
    text(ImageDraw.Draw(bg), xy, s, size, fill, stroke, anchor)

# ---------------------------------------------------------------- A: T. rex vs a wall of lions
bg = backdrop('bg_savanna_sunset.jpg', [-100, 80, 760, 900])
rex = cut('trex_roar', h=720)                              # faces right, toward the lions
bg.alpha_composite(rex, (-190, 40))
pride = cut('lion_pride', w=760, flip=True)              # running left, at the T. rex
bg.alpha_composite(pride, (W - pride.width + 40, H - pride.height + 10))
d = ImageDraw.Draw(bg)
shadow_text(bg, (930, 95), 'HOW MANY', 110, (255, 255, 255))
shadow_text(bg, (930, 255), '?? LIONS', 160, (255, 225, 40), 14)
out = bg.convert('RGB'); out.save('thumbnail_A.jpg', quality=92)
out.resize((320, 180), Image.LANCZOS).save('preview_A.png')

# ---------------------------------------------------------------- B: one lion vs the T. rex
bg = backdrop('bg_savanna_dust.jpg', [500, 0, 1400, 800], (255, 80, 30, 150))
rex = cut('trex_bite', w=1050)                            # faces left, jaws open at the lion
bg.alpha_composite(rex, (W - rex.width + 170, H - rex.height + 40))
lion = cut('lion_leap', w=470)                            # leaps right, into the jaws
bg.alpha_composite(lion, (60, 250))
d = ImageDraw.Draw(bg)
shadow_text(bg, (330, 120), '1 LION?', 170, (255, 255, 255), 14)
# red "X" stamp over the lion
cx, cy, r = 300, 470, 95
d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(230, 30, 30), outline=(0, 0, 0), width=10)
d.line([cx - 45, cy - 45, cx + 45, cy + 45], fill='white', width=24); d.line([cx - 45, cy + 45, cx + 45, cy - 45], fill='white', width=24)
d.rounded_rectangle([640, 610, 1250, 700], 26, fill=(255, 225, 40), outline=(0, 0, 0), width=7)
text(d, (945, 655), 'HOW MANY THEN?', 70, (0, 0, 0), 0, 'mm')
out = bg.convert('RGB'); out.save('thumbnail_B.jpg', quality=92)
out.resize((320, 180), Image.LANCZOS).save('preview_B.png')
print('ok')
