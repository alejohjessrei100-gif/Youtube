"""Thumbnails for "What If the Asteroid Missed?" in the ERA SHIFT look: bright daylight, big googly eyes,
2-3 words (white + yellow punchline) with a heavy black outline, bottom-right corner kept clear for the timestamp.
A "NOT A COW": the ear-tagged farm duck-bill chewing grass in front of a red barn.
B "IT MISSED.": a shocked T. rex watching the asteroid fly past overhead."""
import sys, os
sys.path.insert(0, '../../scripts')
from render import key_green, add_eye
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance
import numpy as np
W, H = 1280, 720
IMG = '../img/'
TMP = '/tmp/claude-0/-home-user-Youtube/1b8fcd38-57c2-546b-8055-e1ce5fbd04c9/scratchpad/thumb/'
os.makedirs(TMP, exist_ok=True)
def F(s): return ImageFont.truetype('../../fonts/Montserrat-Black.ttf', s)

def backdrop(name, zoom=1.0, cx=0.5, cy=0.5, color=1.35):
    im = Image.open(IMG + name).convert('RGB'); s = max(W / im.width, H / im.height) * zoom
    im = im.resize((int(im.width * s) + 1, int(im.height * s) + 1), Image.LANCZOS)
    x = int((im.width - W) * cx); y = int((im.height - H) * cy); im = im.crop((x, y, x + W, y + H))
    im = ImageEnhance.Color(im).enhance(color); im = ImageEnhance.Contrast(im).enhance(1.12); im = ImageEnhance.Brightness(im).enhance(1.06)
    return im.convert('RGBA')
def cut(name, w, flip=False, rot=0):
    key_green(IMG + name + '.jpg', TMP + name + '.png')
    im = Image.open(TMP + name + '.png').convert('RGBA')
    im = ImageEnhance.Color(im).enhance(1.3); im = ImageEnhance.Contrast(im).enhance(1.12); im = ImageEnhance.Sharpness(im).enhance(1.5)
    sc = w / im.width; im = im.resize((w, int(im.height * sc)), Image.LANCZOS)
    if flip: im = im.transpose(Image.FLIP_LEFT_RIGHT)
    if rot: im = im.rotate(rot, expand=True, resample=Image.BICUBIC)
    return im, sc
def place(bg, im, x, y, shadow=True):
    big = Image.new('RGBA', (W, H), (0, 0, 0, 0)); big.paste(im, (x, y), im)
    if shadow:
        sh = Image.new('RGBA', (W, H), (0, 0, 0, 0)); sh.putalpha(big.split()[3].point(lambda v: int(v * 0.45)))
        bg.alpha_composite(sh.filter(ImageFilter.GaussianBlur(10)), (8, 12))
    bg.alpha_composite(big)
def word(bg, x, y, s, size, fill, stroke=14, anchor='la'):
    sh = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(sh).text((x + 6, y + 8), s, font=F(size), fill=(0, 0, 0, 170), stroke_width=stroke, stroke_fill=(0, 0, 0, 170), anchor=anchor)
    bg.alpha_composite(sh.filter(ImageFilter.GaussianBlur(5)))
    ImageDraw.Draw(bg).text((x, y), s, font=F(size), fill=fill, stroke_width=stroke, stroke_fill=(0, 0, 0), anchor=anchor)
def save(bg, tag):
    out = bg.convert('RGB'); out.save(f'thumbnail_{tag}.jpg', quality=93)
    out.resize((320, 180), Image.LANCZOS).save(f'preview_{tag}.png')

# ---------------------------------------------------------------- A: NOT A COW
bg = backdrop('bg_farm_dawn.jpg', zoom=1.25, cx=0.15, cy=0.75)
duck, sd = cut('duckbill_farm', 1080)                 # faces left: head + ear tag on the left half, body runs right
DX, DY = 300, 140
place(bg, duck, DX, DY)
add_eye(bg, DX + 180 * sd, DY + 113 * sd, 44, -0.5, 0.25)
# red ring + arrow on the yellow ear tag: the detail that sells "farm animal"
d = ImageDraw.Draw(bg)
tx, ty = DX + 248 * sd, DY + 128 * sd
d.ellipse([tx - 58, ty - 58, tx + 58, ty + 58], outline=(235, 40, 40), width=10)
word(bg, 40, 400, 'NOT A', 128, (255, 255, 255))
word(bg, 40, 540, 'COW', 150, (255, 222, 30))
save(bg, 'A')

# ---------------------------------------------------------------- B: IT MISSED.
bg = backdrop('bg_cretaceous.jpg', zoom=1.15, cx=0.55, cy=0.2)
# recolour the hazy sky to clean blue (only bright, low-saturation pixels near the top)
a = np.asarray(bg.convert('RGB')).astype(np.float32)
yy = np.arange(H)[:, None]
sky = np.array([30, 120, 235]) + (np.array([150, 205, 250]) - np.array([30, 120, 235])) * np.clip(yy / 380, 0, 1)[..., None]
luma = a.mean(2, keepdims=True); sat = (a.max(2, keepdims=True) - a.min(2, keepdims=True))
m = np.clip((luma - 150) / 50, 0, 1) * np.clip((40 - sat) / 25, 0, 1) * np.clip((460 - yy) / 120, 0, 1)[..., None]
m = np.asarray(Image.fromarray((m[..., 0] * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(3))).astype(np.float32)[..., None] / 255
bg = Image.fromarray((a * (1 - m) + sky * m).clip(0, 255).astype(np.uint8)).convert('RGBA')
rock, sa = cut('asteroid', 280, flip=True)          # flipped so the fiery trail points back down-left: it's flying away
AX, AY = 990, -30
# motion streaks behind the rock
st = Image.new('RGBA', (W, H), (0, 0, 0, 0)); sd_ = ImageDraw.Draw(st)
for i, off in enumerate([-60, -20, 25, 65]):
    sd_.line([(AX + 110 + off * 0.4, AY + 150 + off), (AX - 330 + off * 0.4, AY + 330 + off)], fill=(255, 190, 90, 200), width=14 - 2 * abs(i - 1))
bg.alpha_composite(st.filter(ImageFilter.GaussianBlur(3)))
place(bg, rock, AX, AY, shadow=False)
rex, sr = cut('trex_panting', 600)                    # mouth open, faces right: staring up at the rock
RX, RY = 470, 720 - rex.height + 110
place(bg, rex, RX, RY)
add_eye(bg, RX + 717 * sr, RY + 58 * sr, 36, 0.55, -0.6)
word(bg, 40, 60, 'IT', 170, (255, 255, 255))
word(bg, 40, 245, 'MISSED.', 150, (255, 222, 30))
save(bg, 'B')
print('ok')
