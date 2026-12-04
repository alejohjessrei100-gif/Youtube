"""F: Era-Swap-inspired "1 LION?!" — bright blue-sky daylight, big googly eyes, two characters reacting,
white + yellow punchline text with a heavy outline, small comic accents. Uses only this video's own cutouts."""
import sys, os
sys.path.insert(0, '../../scripts')
from render import key_green, add_eye
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance
import numpy as np
W, H = 1280, 720
FONT = '../../fonts/Montserrat-Black.ttf'
IMG = '../img/'
TMP = '/tmp/claude-0/-home-user-Youtube/1b8fcd38-57c2-546b-8055-e1ce5fbd04c9/scratchpad/'
def F(s): return ImageFont.truetype(FONT, s)
def smooth(x): x = np.clip(x, 0, 1); return x * x * (3 - 2 * x)

# ---- background: the savanna with a clean blue daytime sky (bright, saturated, sharp)
src = Image.open(IMG + 'bg_savanna_day.jpg').convert('RGB')
s = max(W / src.width, H / src.height) * 1.12
src = src.resize((int(src.width * s), int(src.height * s)), Image.LANCZOS)
x0 = int((src.width - W) * 0.2); y0 = int((src.height - H) * 0.55)
a = np.asarray(src.crop((x0, y0, x0 + W, y0 + H))).astype(np.float32)
hz = 300                                                    # horizon line in thumbnail pixels
yy = np.arange(H)[:, None]
sky_top, sky_low = np.array([30, 115, 235]), np.array([160, 210, 250])
sky = sky_top + (sky_low - sky_top) * np.clip(yy / hz, 0, 1)[..., None]
luma = a.mean(2, keepdims=True)
m = smooth((hz + 10 - yy) / 60)[..., None] * smooth((luma - 95) / 50)  # only the bright hazy sky, trees stay
a = a * (1 - m) + sky * m
bg = Image.fromarray(a.clip(0, 255).astype(np.uint8))
bg = ImageEnhance.Color(bg).enhance(1.3); bg = ImageEnhance.Contrast(bg).enhance(1.12); bg = ImageEnhance.Brightness(bg).enhance(1.08)
bg = bg.convert('RGBA')
# sun flare in the sky
fl = Image.new('RGBA', (W, H), (0, 0, 0, 0)); fd = ImageDraw.Draw(fl)


def cut(name, w, flip=False):
    key_green(IMG + name + '.jpg', TMP + name + '.png')
    im = Image.open(TMP + name + '.png').convert('RGBA')
    im = ImageEnhance.Color(im).enhance(1.3); im = ImageEnhance.Contrast(im).enhance(1.12); im = ImageEnhance.Brightness(im).enhance(1.08)
    im = ImageEnhance.Sharpness(im).enhance(1.5)
    sc = w / im.width
    im = im.resize((w, int(im.height * sc)), Image.LANCZOS)
    if flip: im = im.transpose(Image.FLIP_LEFT_RIGHT)
    return im, sc
def place(im, x, y, shadow=True):
    big = Image.new('RGBA', (W, H), (0, 0, 0, 0)); big.paste(im, (x, y), im)
    if shadow:
        sh = Image.new('RGBA', (W, H), (0, 0, 0, 0)); sh.putalpha(big.split()[3].point(lambda v: int(v * 0.45)))
        bg.alpha_composite(sh.filter(ImageFilter.GaussianBlur(10)), (8, 12))
    bg.alpha_composite(big)

# ---- the T. rex: head fills the right side, jaws open at the lion; smug googly eyes looking down at it
rex, sr = cut('trex_bite', 1650)
RX, RY = 640, -60
place(rex, RX, RY)
# ---- one lion leaping in, face right at the teeth, wide googly "uh-oh" eyes
lion, sl = cut('lion_leap', 540)
LX, LY = 175, 205
place(lion, LX, LY)
add_eye(bg, RX + 165 * sr, RY + 162 * sr, 46, -0.55, 0.45)           # T. rex eye: looking down at the lion
add_eye(bg, LX + 757 * sl, LY + 118 * sl, 27, 0.55, -0.15)          # lion eye: staring at the teeth

d = ImageDraw.Draw(bg)
# comic accents: surprise lines over the lion's head + a sweat drop
dx, dy = LX + 640 * sl, LY + 70 * sl
d.polygon([(dx, dy - 30), (dx - 15, dy), (dx + 15, dy)], fill=(120, 200, 255), outline=(0, 0, 0))
d.ellipse([dx - 16, dy - 14, dx + 16, dy + 18], fill=(120, 200, 255), outline=(0, 0, 0), width=4)
d.polygon([(dx - 13, dy - 4), (dx, dy - 29), (dx + 13, dy - 4)], fill=(120, 200, 255))
d.ellipse([dx - 7, dy - 4, dx - 1, dy + 4], fill=(240, 250, 255))

# ---- text: white "1" + yellow "LION?!", heavy black outline, top-left
def word(x, y, s, size, fill):
    sh = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(sh).text((x + 6, y + 8), s, font=F(size), fill=(0, 0, 0, 170), stroke_width=14, stroke_fill=(0, 0, 0, 170))
    bg.alpha_composite(sh.filter(ImageFilter.GaussianBlur(5)))
    ImageDraw.Draw(bg).text((x, y), s, font=F(size), fill=fill, stroke_width=14, stroke_fill=(0, 0, 0))
    return F(size).getlength(s)
size = 150
x = 40
x += word(x, 18, '1 ', size, (255, 255, 255))
word(x, 18, 'LION?!', size, (255, 222, 30))

out = bg.convert('RGB'); out.save('thumbnail_F.jpg', quality=93)
out.resize((320, 180), Image.LANCZOS).save('preview_F.png')
print('ok')
