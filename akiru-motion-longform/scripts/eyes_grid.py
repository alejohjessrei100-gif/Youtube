#!/usr/bin/env python3
"""Key a creature image (flat green background) and save a gridded preview so you can read eye coordinates.

Usage: python eyes_grid.py creature.jpg out_grid.png
View out_grid.png: grid lines are labelled in *cutout pixel* coordinates (the same coordinates the plan's
"eyes" entries use: [x, y, radius, pupil_dx, pupil_dy]). Pupil dx/dy are -1..1 (direction the pupil looks).
"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from render import key_green
from PIL import Image, ImageDraw
src, out = sys.argv[1], sys.argv[2]
tmp = out + '.cut.png'
key_green(src, tmp)
im = Image.open(tmp).convert('RGBA')
bg = Image.new('RGBA', im.size, (200, 40, 160, 255)); bg.alpha_composite(im)
d = ImageDraw.Draw(bg)
step = 100
for x in range(0, im.size[0], step):
    d.line([x, 0, x, im.size[1]], fill=(255, 255, 255, 140), width=1); d.text((x + 3, 3), str(x), fill='white')
for y in range(0, im.size[1], step):
    d.line([0, y, im.size[0], y], fill=(255, 255, 255, 140), width=1); d.text((3, y + 3), str(y), fill='white')
bg.convert('RGB').save(out)
os.remove(tmp)
print('cutout size', im.size, '->', out)
