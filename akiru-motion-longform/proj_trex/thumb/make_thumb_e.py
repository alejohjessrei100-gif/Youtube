"""E: the polished "1 LION?" — blurred clean sunset (depth of field), whole T. rex head in frame, no X, one focal point."""
import sys; sys.argv = ['x']
exec(open('make_thumb_v2.py').read().split('# ---------------------------------------------------------------- C:')[0])
bg = cover(IMG + 'bg_savanna_sunset.jpg', W, H, 1.35, 0.75, 0.42)
bg = ImageEnhance.Color(bg).enhance(1.5); bg = ImageEnhance.Contrast(bg).enhance(1.15)
bg = bg.filter(ImageFilter.GaussianBlur(14)).convert('RGBA')                    # depth of field: no tree noise
g = Image.new('RGBA', (W, H), (0, 0, 0, 0)); ImageDraw.Draw(g).ellipse([250, 0, 1100, 760], fill=(255, 120, 40, 170))
bg.alpha_composite(g.filter(ImageFilter.GaussianBlur(120)))                      # hot backlight behind the clash
yy, xx = np.mgrid[0:H, 0:W]
v = np.clip(((xx - 640) / 820) ** 2 + ((yy - 340) / 480) ** 2, 0, 1) * 170
bg.alpha_composite(Image.fromarray(np.dstack([np.zeros((H, W, 3), np.uint8), v.astype(np.uint8)]), 'RGBA'))
rex = rim(cut('trex_bite', 1750), (255, 160, 80), 4, 16)
place(bg, rex, 640, -120)
lion = rim(cut('lion_leap', 560), (255, 210, 130), 4, 16)
place(bg, lion, 178, 300)
darken_corner(bg, rx=560, ry=320, amt=245)
shadow_text(bg, (44, 4), '1 LION?', 185, (255, 255, 255), 15)
save(bg, 'thumbnail_E')
print('ok')
