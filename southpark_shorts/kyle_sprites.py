"""Cut Kyle's body parts straight out of the reference sheet (04abaef8, 400x500) as RGBA sprites.

Pixels are the reference's own pixels (no redrawing). Each part's alpha is the silhouette of its
colour groups with holes filled. The eyes (white + pupils) and mouth are removed from the head
sprite and redrawn parametrically so they can blink, look and talk.

Sprite grid = reference pixels x SCALE. Rig units: u = (px - 200) * 2.056 ; y_u = (py - 493) * 2.056.
Run once:  python3 kyle_sprites.py  -> assets/kyle/*.png
"""
import os
from collections import deque
import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
REF = "/root/.claude/uploads/8aa376a1-1c99-5bbf-b444-fb139ba3ba3c/04abaef8-image.jpg"
OUT = os.path.join(HERE, "assets", "kyle")
SCALE = 3

PAL = {
    "bg": (255, 255, 255), "crown": (0x52, 0xC4, 0x24), "band": (0x25, 0x9C, 0x38),
    "orange": (0xFF, 0x62, 0x13), "skin": (0xFE, 0xDB, 0xB5), "pants": (0x39, 0x62, 0x5C),
    "ink": (25, 25, 25),
}
NAMES = list(PAL)
SKIN = np.array(PAL["skin"], np.float32)


def classify(im):
    P = np.array([PAL[n] for n in NAMES], float)
    d = ((im[:, :, None, :] - P[None, None]) ** 2).sum(-1)
    return np.argmin(d, -1)


def label(mask, name):
    return NAMES.index(name) if isinstance(name, str) else name


def fill_holes(mask):
    H, W = mask.shape
    bg = ~mask
    reach = np.zeros_like(mask)
    q = deque()
    for y in range(H):
        for x in (0, W - 1):
            if bg[y, x] and not reach[y, x]:
                reach[y, x] = True; q.append((y, x))
    for x in range(W):
        for y in (0, H - 1):
            if bg[y, x] and not reach[y, x]:
                reach[y, x] = True; q.append((y, x))
    while q:
        y, x = q.popleft()
        for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            ny, nx = y + dy, x + dx
            if 0 <= ny < H and 0 <= nx < W and bg[ny, nx] and not reach[ny, nx]:
                reach[ny, nx] = True; q.append((ny, nx))
    return mask | (bg & ~reach)


def dilate(m, r):
    out = m.copy()
    for _ in range(r):
        n = out.copy()
        n[1:, :] |= out[:-1, :]; n[:-1, :] |= out[1:, :]
        n[:, 1:] |= out[:, :-1]; n[:, :-1] |= out[:, 1:]
        out = n
    return out


def erode(m, r):
    return ~dilate(~m, r)


def close(m, r):
    return erode(dilate(m, r), r)


def hull_mask(c):
    """Convex hull of a binary blob -> filled mask (round mitten from a crescent of visible green)."""
    ys, xs = np.where(c)
    pts = sorted(set(zip(xs.tolist(), ys.tolist())))
    def cross(o, a, b):
        return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])
    lower, upper = [], []
    for p in pts:
        while len(lower) >= 2 and cross(lower[-2], lower[-1], p) <= 0: lower.pop()
        lower.append(p)
    for p in reversed(pts):
        while len(upper) >= 2 and cross(upper[-2], upper[-1], p) <= 0: upper.pop()
        upper.append(p)
    hull = np.array(lower[:-1] + upper[:-1], float)
    H, W = c.shape
    yy, xx = np.mgrid[0:H, 0:W]
    inside = np.ones((H, W), bool)
    n = len(hull)
    for i in range(n):
        a, b = hull[i], hull[(i + 1) % n]
        inside &= ((b[0] - a[0]) * (yy - a[1]) - (b[1] - a[1]) * (xx - a[0])) >= 0
    return inside


def components(mask):
    H, W = mask.shape
    seen = np.zeros_like(mask)
    out = []
    for y0 in range(H):
        for x0 in range(W):
            if mask[y0, x0] and not seen[y0, x0]:
                q = deque([(y0, x0)]); seen[y0, x0] = True; pts = []
                while q:
                    y, x = q.popleft(); pts.append((y, x))
                    for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                        ny, nx = y + dy, x + dx
                        if 0 <= ny < H and 0 <= nx < W and mask[ny, nx] and not seen[ny, nx]:
                            seen[ny, nx] = True; q.append((ny, nx))
                ys = np.array([p[0] for p in pts]); xs = np.array([p[1] for p in pts])
                c = np.zeros_like(mask); c[ys, xs] = True
                out.append((c, ys.mean(), xs.mean(), len(pts)))
    return out


def save_sprite(name, rgb, alpha):
    """rgb: HxWx3 float, alpha: HxW bool -> upscaled RGBA png."""
    H, W = alpha.shape
    a = Image.fromarray((alpha * 255).astype(np.uint8)).resize((W * SCALE, H * SCALE), Image.BILINEAR)
    c = Image.fromarray(np.clip(rgb, 0, 255).astype(np.uint8)).resize((W * SCALE, H * SCALE), Image.LANCZOS)
    c = c.convert("RGBA"); c.putalpha(a)
    os.makedirs(OUT, exist_ok=True)
    c.save(os.path.join(OUT, name + ".png"))
    return c


def main():
    im = np.asarray(Image.open(REF).convert("RGB")).astype(float)
    H, W = im.shape[:2]
    lab = classify(im)
    yy, xx = np.mgrid[0:H, 0:W]
    crown = lab == NAMES.index("crown")
    band = lab == NAMES.index("band")
    orange = lab == NAMES.index("orange")
    skin = lab == NAMES.index("skin")
    pants = lab == NAMES.index("pants")
    ink = lab == NAMES.index("ink")

    # --- mittens: green comps below the head (centroid y > 380), one per side
    mitts = []
    for c, cy, cx, n in components(crown):
        if cy > 380 and n > 300:
            mitts.append((c, cx))
    mitts.sort(key=lambda t: t[1])
    assert len(mitts) == 2, f"expected 2 mittens, found {len(mitts)}"
    mitt_masks = [hull_mask(m[0]) for m in mitts]
    mitt_any = mitt_masks[0] | mitt_masks[1]
    green = crown | band
    for name, mk in (("mitt_L", mitt_masks[0]), ("mitt_R", mitt_masks[1])):
        rgb = im.copy()
        rgb[mk & ~green] = np.array(PAL["crown"], float)
        save_sprite(name, rgb, mk)

    # --- hat: crown + band + flaps (above y 335, not the mittens)
    hat_raw = (crown | band) & (yy <= 335) & ~mitt_any
    hat = fill_holes(hat_raw)
    save_sprite("hat", im, hat)

    # --- head: skin + eyes + pupils + mouth, all inside the head silhouette; eyes/mouth are redrawn
    head_raw = (skin | (lab == NAMES.index("bg")) | ink) & (yy >= 110) & (yy <= 338) & (xx >= 40) & (xx <= 360)
    # the bg pixels inside the head are eye whites; take the connected head region only
    head_sil = fill_holes((skin | ink) & (yy >= 110) & (yy <= 346))   # eye whites are enclosed -> filled
    head_rgb = im.copy()
    inside = head_sil & ~skin
    head_rgb[inside] = SKIN
    head_rgb[skin & head_sil] = im[skin & head_sil]
    save_sprite("head", head_rgb, head_sil)

    # --- coat: orange + pocket/zip ink + dark-green collar, between head and pants (not the mittens)
    collar = band & (yy >= 315) & (yy <= 362)
    gap = (lab == NAMES.index("bg")) & (yy >= 316) & (yy <= 342) & (xx >= 100) & (xx <= 300)  # white under chin = collar
    coat_raw = (orange | ink | collar | mitt_any | gap) & (yy >= 315) & (yy <= 462) & (xx >= 40) & (xx <= 360)
    coat = fill_holes(coat_raw) & ~(skin & (yy < 333))
    coat_rgb = im.copy()
    coat_rgb[gap] = np.array(PAL["band"], float)
    coat_rgb[coat & ~(orange | ink | collar | gap)] = np.array(PAL["orange"], float)
    save_sprite("coat", coat_rgb, coat)

    # --- pants + shoes (dark band and black shoes at the bottom)
    pant_raw = (pants | ink) & (yy >= 455) & (xx >= 60) & (xx <= 340)
    pant = fill_holes(pant_raw)
    save_sprite("pants", im, pant)

    print("sprites:", sorted(os.listdir(OUT)))
    print("mitten x centroids:", [round(m[1], 1) for m in mitts])


if __name__ == "__main__":
    main()
