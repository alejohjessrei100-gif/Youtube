"""Thumbnail for "How Long Would Pre-Dinosaur Monsters Survive Today?" in the ERA SHIFT look: bright, big googly eyes,
2-3 words (white + yellow punchline) with a heavy black outline, bottom-right corner kept clear for the timestamp.
A "NOT A DINOSAUR": the googly-eyed Dimetrodon standing in a toy-store dinosaur aisle."""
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

# ---------------------------------------------------------------- A: NOT A DINOSAUR
# the same googly-eyed Dimetrodon cutout as the video, standing in a toy-store dinosaur aisle
bg = backdrop('bg_toy_aisle.jpg', zoom=1.1, cx=0.5, cy=0.5)
dim, sd = cut('dimetrodon_walk', 840)               # faces right
DX, DY = 410, 205
# feathered contact shadow (matches the video compositing)
sh = Image.new('RGBA', (W, H), (0, 0, 0, 0))
ImageDraw.Draw(sh).ellipse([DX + 120, DY + dim.height - 45, DX + dim.width - 40, DY + dim.height + 25], fill=(0, 0, 0, 120))
bg.alpha_composite(sh.filter(ImageFilter.GaussianBlur(18)))
place(bg, dim, DX, DY)
add_eye(bg, DX + 822 * sd, DY + 255 * sd, 27, 0.45, 0)
word(bg, 40, 30, 'NOT A', 120, (255, 255, 255))
word(bg, 40, 150, 'DINOSAUR', 132, (255, 222, 30))
save(bg, 'A')
import os as _o; print(_o.path.getsize('thumbnail_A.jpg'), Image.open('thumbnail_A.jpg').size)
