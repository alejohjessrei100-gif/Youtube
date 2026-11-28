"""Contact sheets: python sheet.py OUT.jpg [--crop] [--cols 6] [--width 300] img1 img2 ...
Each tile is labelled with its frame number and time; --crop draws the 7:8 box (y 343-1577)."""
import argparse, os, re
from PIL import Image, ImageDraw, ImageFont

ap = argparse.ArgumentParser()
ap.add_argument("out"); ap.add_argument("imgs", nargs="+")
ap.add_argument("--crop", action="store_true"); ap.add_argument("--cols", type=int, default=6)
ap.add_argument("--width", type=int, default=300); ap.add_argument("--caption", action="store_true")
ap.add_argument("--step", type=float, default=0); ap.add_argument("--start", type=int, default=0)
a = ap.parse_args()
tw = a.width; th = int(tw * 1920 / 1080); pad = 36
rows = (len(a.imgs) + a.cols - 1) // a.cols
sheet = Image.new("RGB", (a.cols * tw, rows * (th + pad)), (20, 10, 40))
font = ImageFont.truetype(os.path.join(os.path.dirname(__file__), "fonts/Nunito.ttf"), 22)
d = ImageDraw.Draw(sheet)
for i, p in enumerate(a.imgs):
    im = Image.open(p).convert("RGB")
    if a.crop:
        dd = ImageDraw.Draw(im)
        dd.rectangle([0, 343, 1079, 1577], outline=(0, 255, 120), width=8)
        dd.line([0, int(1920 * .74), 1080, int(1920 * .74)], fill=(255, 60, 60), width=4)
    im = im.resize((tw, th), Image.LANCZOS)
    x, y = (i % a.cols) * tw, (i // a.cols) * (th + pad)
    sheet.paste(im, (x, y + pad))
    m = re.search(r"(\d+)", os.path.basename(p))
    fr = int(m.group(1)) if m else 0
    if a.step:
        tt = (a.start + i) * a.step
        d.text((x + 6, y + 6), f"#{a.start+i+1}  {tt:.1f}s", fill=(255, 255, 255), font=font)
    else:
        d.text((x + 6, y + 6), f"#{i+1}  f{fr}  {(fr-1)/30:.2f}s", fill=(255, 255, 255), font=font)
sheet.save(a.out, quality=88)
print(a.out, sheet.size)
