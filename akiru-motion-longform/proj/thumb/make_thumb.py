"""1280x720 YouTube thumbnail for the Spinosaurus gauntlet video."""
import sys, os
sys.path.insert(0, '../../scripts')
from render import key_green
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance
import numpy as np
W, H = 1280, 720
A = '../../fonts/Anton-Regular.ttf'
IMG = '../img/'
def F(s): return ImageFont.truetype(A, s)
def cover(path, w, h, zoom=1.0, cx=0.5, cy=0.5):
    im = Image.open(path).convert('RGB'); s = max(w / im.width, h / im.height) * zoom
    im = im.resize((int(im.width * s), int(im.height * s)), Image.LANCZOS)
    x = int((im.width - w) * cx); y = int((im.height - h) * cy); return im.crop((x, y, x + w, y + h))
def outlined(im, px, color=(0, 0, 0)):
    a = im.split()[3]; big = a.filter(ImageFilter.MaxFilter(px * 2 + 1))
    o = Image.new('RGBA', im.size, color + (0,)); o.putalpha(big); o.alpha_composite(im); return o
def text(d, xy, s, size, fill, stroke=10, anchor='la', sf=(0, 0, 0)):
    d.text(xy, s, font=F(size), fill=fill, stroke_width=stroke, stroke_fill=sf, anchor=anchor)

# background: Tokyo container port, punchy + dark vignette, red glow behind creature
bg = cover(IMG + 'bg_tokyo_port.jpg', W, H, 1.25, 0.15, 0.55)
bg = ImageEnhance.Color(bg).enhance(1.35); bg = ImageEnhance.Contrast(bg).enhance(1.15)
bg = bg.convert('RGBA')
yy, xx = np.mgrid[0:H, 0:W]
vig = np.clip(((xx - 450) / 900) ** 2 + ((yy - 380) / 560) ** 2, 0, 1) * 200
bg.alpha_composite(Image.fromarray(np.dstack([np.zeros((H, W, 3), np.uint8), vig.astype(np.uint8)]), 'RGBA'))
glow = Image.new('RGBA', (W, H), (0, 0, 0, 0)); gd = ImageDraw.Draw(glow)
gd.ellipse([60, 260, 860, 900], fill=(255, 50, 20, 170)); glow = glow.filter(ImageFilter.GaussianBlur(90)); bg.alpha_composite(glow)

# creature: front pose, huge, bursting up from the bottom edge
key_green(IMG + 'spino_front.jpg', '/tmp/claude-0/-home-user-Youtube/1b8fcd38-57c2-546b-8055-e1ce5fbd04c9/scratchpad/sf.png')
sp = Image.open('/tmp/claude-0/-home-user-Youtube/1b8fcd38-57c2-546b-8055-e1ce5fbd04c9/scratchpad/sf.png').convert('RGBA')
sp = ImageEnhance.Contrast(sp).enhance(1.12); sp = ImageEnhance.Sharpness(sp).enhance(1.4)
h = 835; sp = sp.resize((int(sp.width * h / sp.height), h), Image.LANCZOS)
sp = outlined(outlined(sp, 4, (255, 255, 255)), 6)
bg.alpha_composite(sp, (440 - sp.width // 2, 33))
# right column: the 5 zones, 4 failed, 1 mystery
tiles = [('bg_atlantic_surface.jpg', '4 DAYS'), ('bg_siberia_ice.jpg', '6 DAYS'), ('bg_tokyo_bay.jpg', '11 DAYS'),
         ('bg_glades_dry.jpg', '24 DAYS'), ('bg_amazon_aerial.jpg', '???')]
tw, th, x0, y0, gap = 300, 118, 950, 34, 16
d = ImageDraw.Draw(bg)
for i, (f, lab) in enumerate(tiles):
    y = y0 + i * (th + gap)
    t = cover(IMG + f, tw, th, 1.3).convert('RGBA')
    last = lab == '???'
    if not last: t = Image.blend(t, Image.new('RGBA', t.size, (0, 0, 0, 255)), 0.45)
    m = Image.new('L', t.size, 0); ImageDraw.Draw(m).rounded_rectangle([0, 0, tw - 1, th - 1], 16, fill=255)
    bg.paste((0, 0, 0), (x0 - 6, y - 6, x0 + tw + 6, y + th + 6), Image.new('L', (tw + 12, th + 12), 0).point(lambda v: 0))
    d.rounded_rectangle([x0 - 7, y - 7, x0 + tw + 7, y + th + 7], 20, fill=(255, 215, 0) if last else (0, 0, 0))
    bg.paste(t, (x0, y), m)
    if last:
        text(d, (x0 + tw / 2, y + th / 2), '???', 86, (255, 225, 40), 8, 'mm')
    else:
        text(d, (x0 + 24, y + th / 2), lab, 52, (255, 255, 255), 6, 'lm')
        cx, cy, rr = x0 + tw - 46, y + th / 2, 30
        d.ellipse([cx - rr, cy - rr, cx + rr, cy + rr], fill=(230, 30, 30), outline=(0, 0, 0), width=5)
        d.line([cx - 13, cy - 13, cx + 13, cy + 13], fill='white', width=8); d.line([cx - 13, cy + 13, cx + 13, cy - 13], fill='white', width=8)

# headline (top-left), white + yellow, heavy outline
text(d, (36, 10), '5 WORLDS.', 150, (255, 255, 255), 12)
text(d, (36, 168), '1 SURVIVES.', 118, (255, 225, 40), 12)

# red arrow pointing at the mystery tile
ay = y0 + 4 * (th + gap) + th / 2
pts = [(700, ay - 22), (868, ay - 22), (868, ay - 52), (930, ay), (868, ay + 52), (868, ay + 22), (700, ay + 22)]
d.polygon([(px + 4, py + 6) for px, py in pts], fill=(0, 0, 0, 160))
d.polygon(pts, fill=(235, 30, 30), outline=(0, 0, 0), width=6)

out = bg.convert('RGB'); out.save('thumbnail.jpg', quality=92); out.save('thumbnail.png')
out.resize((320, 180), Image.LANCZOS).save('thumbnail_small_preview.png')
print('ok')
