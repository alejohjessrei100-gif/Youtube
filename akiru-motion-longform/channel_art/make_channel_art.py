"""ERA SHIFT channel art: YouTube banner (2560x1440, key content inside the 1546x423 safe area) and profile picture (800x800).
Look matches the videos: real cutouts with googly eyes, bright saturated colors, white + yellow heavy-outline text.
The split background (prehistoric left, modern right) is the channel idea in one picture."""
import sys, os
sys.path.insert(0, '../scripts')
from render import key_green, add_eye
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance
import numpy as np
IMG = '../proj_asteroid/img/'
TMP = '/tmp/claude-0/-home-user-Youtube/1b8fcd38-57c2-546b-8055-e1ce5fbd04c9/scratchpad/art/'
os.makedirs(TMP, exist_ok=True)
FONT = '../fonts/Montserrat-Black.ttf'
def F(s): return ImageFont.truetype(FONT, s)

def cover(name, w, h, cx=0.5, cy=0.5):
    im = Image.open(IMG + name).convert('RGB'); s = max(w / im.width, h / im.height)
    im = im.resize((int(im.width * s) + 1, int(im.height * s) + 1), Image.LANCZOS)
    x = int((im.width - w) * cx); y = int((im.height - h) * cy)
    im = im.crop((x, y, x + w, y + h))
    im = ImageEnhance.Color(im).enhance(1.3); im = ImageEnhance.Contrast(im).enhance(1.1)
    return im
def cut(name, w, flip=False):
    key_green(IMG + name + '.jpg', TMP + name + '.png')
    im = Image.open(TMP + name + '.png').convert('RGBA')
    im = ImageEnhance.Color(im).enhance(1.25); im = ImageEnhance.Contrast(im).enhance(1.1); im = ImageEnhance.Sharpness(im).enhance(1.4)
    sc = w / im.width; im = im.resize((w, int(im.height * sc)), Image.LANCZOS)
    if flip: im = im.transpose(Image.FLIP_LEFT_RIGHT)
    return im, sc
def place(canvas, im, x, y, shadow=True):
    W, H = canvas.size
    big = Image.new('RGBA', (W, H), (0, 0, 0, 0)); big.paste(im, (x, y), im)
    if shadow:
        sh = Image.new('RGBA', (W, H), (0, 0, 0, 0)); sh.putalpha(big.split()[3].point(lambda v: int(v * 0.4)))
        canvas.alpha_composite(sh.filter(ImageFilter.GaussianBlur(12)), (10, 14))
    canvas.alpha_composite(big)
def outlined_text(canvas, xy, s, size, fill, stroke, anchor='mm'):
    W, H = canvas.size
    sh = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(sh).text((xy[0] + 8, xy[1] + 10), s, font=F(size), fill=(0, 0, 0, 170), stroke_width=stroke, stroke_fill=(0, 0, 0, 170), anchor=anchor)
    canvas.alpha_composite(sh.filter(ImageFilter.GaussianBlur(6)))
    ImageDraw.Draw(canvas).text(xy, s, font=F(size), fill=fill, stroke_width=stroke, stroke_fill=(0, 0, 0), anchor=anchor)
def split_bg(w, h, left, right, slant, lcx=0.5, rcx=0.5, lcy=0.6, rcy=0.6):
    a = np.asarray(cover(left, w, h, lcx, lcy)).astype(np.float32)
    b = np.asarray(cover(right, w, h, rcx, rcy)).astype(np.float32)
    yy, xx = np.mgrid[0:h, 0:w]
    edge = w / 2 + (yy - h / 2) * slant
    m = np.clip((xx - edge) / 6 + 0.5, 0, 1)[..., None]
    out = Image.fromarray((a * (1 - m) + b * m).astype(np.uint8)).convert('RGBA')
    d = ImageDraw.Draw(out)                     # bright seam where the eras meet
    top, bot = w / 2 - h / 2 * slant, w / 2 + h / 2 * slant
    d.line([(top, 0), (bot, h)], fill=(255, 222, 30), width=max(8, w // 220))
    return out

# ================================================================ BANNER 2560x1440
W, H = 2560, 1440
bn = split_bg(W, H, 'bg_cretaceous.jpg', 'bg_farm_dawn.jpg', slant=-0.35, lcx=0.3, rcx=0.55, lcy=0.55, rcy=0.62)
# a light vignette band through the middle keeps the text readable
band = Image.new('RGBA', (W, H), (0, 0, 0, 0)); ImageDraw.Draw(band).rectangle([0, 520, W, 920], fill=(0, 0, 0, 70))
bn.alpha_composite(band.filter(ImageFilter.GaussianBlur(60)))
# safe area: x 507..2053, y 509..932. Creatures flank the title inside it; extra scenery outside.
rex, sr = cut('trex_roar', 470)                                   # prehistoric side, roaring toward the title
RX, RY = 395, 960 - rex.height
place(bn, rex, RX, RY)
add_eye(bn, RX + 710 * sr, RY + 85 * sr, 24, 0.45, -0.1)
duck, sd = cut('duckbill_farm', 520)                              # modern side, ear-tagged farm duck-bill looking back
DX, DY = 1760, 975 - duck.height
place(bn, duck, DX, DY)
add_eye(bn, DX + 180 * sd, DY + 113 * sd, 19, -0.5, 0.1)
outlined_text(bn, (1265, 640), 'ERA', 165, (255, 255, 255), 15, anchor='rm')
outlined_text(bn, (1300, 640), 'SHIFT', 165, (255, 222, 30), 15, anchor='lm')
# tagline pill
tag = 'SAME EARTH. ONE CHANGE.'
tf = F(52); tw = tf.getlength(tag)
d = ImageDraw.Draw(bn)
d.rounded_rectangle([1280 - tw / 2 - 34, 775, 1280 + tw / 2 + 34, 865], 40, fill=(255, 222, 30), outline=(0, 0, 0), width=7)
d.text((1280, 820), tag, font=tf, fill=(20, 20, 24), anchor='mm')
bn.convert('RGB').save('banner.jpg', quality=93)
# preview with the safe areas marked (not for upload)
pv = bn.copy(); d = ImageDraw.Draw(pv)
d.rectangle([507, 509, 2053, 932], outline=(255, 0, 0), width=6)          # visible on every device
d.rectangle([0, 509, 2560, 932], outline=(0, 200, 255), width=4)          # desktop width
pv.convert('RGB').resize((1280, 720), Image.LANCZOS).save('banner_preview_safe_areas.jpg', quality=85)

# ================================================================ PROFILE PICTURE 800x800
S = 800
pf = split_bg(S, S, 'bg_cretaceous.jpg', 'bg_grassland.jpg', slant=-0.4, lcx=0.25, rcx=0.5, lcy=0.45, rcy=0.3)
head, sh_ = cut('trex_roar', 1150)
HX, HY = -470, 150                                              # head and jaws fill the circle, body crops off
place(pf, head, HX, HY)
add_eye(pf, HX + 710 * sh_, HY + 85 * sh_, 46, 0.45, -0.15)
pf.convert('RGB').save('profile.png')
pv = pf.copy(); m = Image.new('L', (S, S), 0); ImageDraw.Draw(m).ellipse([0, 0, S, S], fill=255)
circ = Image.new('RGBA', (S, S), (255, 255, 255, 255)); circ.paste(pv, (0, 0), m)
circ.convert('RGB').save('profile_preview_circle.png')
print('ok')
