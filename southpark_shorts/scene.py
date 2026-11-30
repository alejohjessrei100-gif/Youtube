"""Vertical (1080x1920) multi-plane South Park bus-stop set.

All scenery is FLAT matte paper: no drop shadows on sky, clouds, mountains, trees, houses, road or
snow.  Only the ground oval under the character (character.py) and 1-2px seams on the character.
Layer coordinates u: origin = frame centre of the shot-1 camera (screen = u + (540, 960)).
"""
import math
import numpy as np
from engine import (W, H, SS, T, Sc, Canvas, hexrgb as C, poly, line, text, ellipse, rrect)

GROUND_Y = 440      # u-y of the snow the character stands on  (screen y = 1400, < 1500 safe line)


class Cam:
    """Plane at depth ratio r (far<1, character=1, near>1) zooms by 1/(1 - r*(1 - 1/S))."""
    def __init__(self, S=1.0, cx=0.0, cy=0.0, fg_y=560):
        self.S, self.c, self.fg_y = S, np.array([cx, cy], float), fg_y

    def scale(self, r):
        return 1.0 / (1.0 - r * (1.0 - 1.0 / self.S))

    def layer(self, r=1.0):
        s = self.scale(r)
        return T(W / 2 * SS, H / 2 * SS) @ Sc(s * SS) @ T(*(-self.c * r))


SHOT1 = Cam(1.0, 0, 0, fg_y=585)        # medium-wide, torso ~54% of frame width
SHOT2 = Cam(1.62, 0, 2, fg_y=170)       # tight chest-up (snowbank hides everything below the belly)

SKY, SKY2, CLOUD = "#A9C4E2", "#B8CDE3", "#EEF4FA"
MTN_FAR, MTN_NEAR, CAP = "#748EA6", "#5B768F", "#EDF3F9"
SNOW, SNOW_SHADE = "#E6EEF5", "#C9D9E8"
ASPHALT, SIGN_WOOD = "#4A4F57", "#7A5230"


# ---------------------------------------------------------------- organic cut-paper shapes
def mountain(rng, xp, base, h, hw):
    """Stout jagged mountain: main peak + a smaller shoulder peak, slightly lopsided slopes."""
    pk = (xp, base - h)
    sh = (xp + hw * rng.uniform(0.35, 0.55), base - h * rng.uniform(0.62, 0.78))
    pts = [(xp - hw, base + 60), (xp - hw * 0.55 + rng.uniform(-14, 14), base - h * 0.55), pk,
           (xp + hw * 0.18, base - h * 0.82), sh, (xp + hw * 0.62, base - h * 0.34 + rng.uniform(-10, 10)),
           (xp + hw * 1.05, base + 60)]
    d = h * 0.30
    cap = [pk, (xp + hw * 0.18 + 6, base - h * 0.82 + d * 0.15), (sh[0] - 4, sh[1] + d * 0.45),
           (sh[0] + hw * 0.07, sh[1] + d * 0.95), (sh[0] + hw * 0.12, sh[1] + d * 0.42),
           (xp + hw * 0.16, base - h * 0.62), (xp + hw * 0.09, base - h + d * 1.2),
           (xp - hw * 0.1, base - h + d * 0.78), (xp - hw * 0.2, base - h + d * 1.28),
           (xp - hw * 0.3, base - h + d * 0.9), (xp - hw * 0.4, base - h + d * 1.1)]
    return pts, cap


def mountains(seed, x0, x1, base, hmin, hmax, wmul, col, step):
    rng = np.random.default_rng(seed)
    body, caps, x = [], [], x0
    while x < x1:
        h = rng.uniform(hmin, hmax); hw = h * wmul * rng.uniform(0.85, 1.15)
        pts, cap = mountain(rng, x + hw, base, h, hw)
        body.append(poly(C(col), pts)); caps.append(poly(C(CAP), cap))
        x += rng.uniform(*step)
    return body + caps


def pine(rng, x, base, h, col="#1E4D3B"):
    """Irregular layered boughs with ragged hems and lumpy snow - not a perfect triangle."""
    s = [poly(C("#4F3626"), [(x - 11, base), (x - 9, base - h * 0.22), (x + 10, base - h * 0.22), (x + 12, base)])]
    n = 4
    for i in range(n):
        y1 = base - h * (0.14 + i * 0.22)
        y0 = y1 - h * rng.uniform(0.36, 0.44)
        ww = h * 0.27 * (1 - i * 0.2) * rng.uniform(0.9, 1.12)
        lean = rng.uniform(-9, 9)
        hem = [(x + ww * (1 - k / 5 * 2), y1 + rng.uniform(-8, 12)) for k in range(6)]
        s.append(poly(C(col), [(x + lean, y0), (x + ww * 0.6 + rng.uniform(-5, 5), (y0 + y1) / 2 + 4)] + hem +
                      [(x - ww * 0.62 + rng.uniform(-5, 5), (y0 + y1) / 2 + 4)]))
        s.append(poly(C(CAP), [(x + lean, y0), (x + ww * 0.34, y0 + (y1 - y0) * 0.38),
                               (x + ww * 0.14, y0 + (y1 - y0) * 0.30), (x - ww * 0.06, y0 + (y1 - y0) * 0.5),
                               (x - ww * 0.22, y0 + (y1 - y0) * 0.36), (x - ww * 0.36, y0 + (y1 - y0) * 0.44)]))
    return s


def house(hx, hy, w, h, body, roof_col):
    """Muted pastel house, snow-laden roof, paned windows (warm yellow = lit)."""
    rh = h * 0.62
    s = [poly(C(body), rrect(hx, hy, w, h, 3)),
         poly(C(roof_col), [(hx - w / 2 - 16, hy - h / 2 + 4), (hx - 6, hy - h / 2 - rh), (hx + w / 2 + 16, hy - h / 2 + 4)]),
         poly(C(CAP), [(hx - w / 2 - 22, hy - h / 2 + 8), (hx - 6, hy - h / 2 - rh - 14), (hx + w / 2 + 22, hy - h / 2 + 8),
                       (hx + w / 2 + 6, hy - h / 2 + 2), (hx + w / 4, hy - h / 2 - rh * 0.28),
                       (hx - 6, hy - h / 2 - rh * 0.5), (hx - w / 4, hy - h / 2 - rh * 0.26), (hx - w / 2 - 6, hy - h / 2 + 2)])]
    for wx in (-w * 0.26, w * 0.26):
        s += [poly(C("#F2D16B"), rrect(hx + wx, hy - 4, w * 0.22, h * 0.34, 2)),
              line(C("#6A5A44"), [(hx + wx, hy - 4 - h * 0.17), (hx + wx, hy - 4 + h * 0.17)], 3),
              line(C("#6A5A44"), [(hx + wx - w * 0.11, hy - 4), (hx + wx + w * 0.11, hy - 4)], 3)]
    s.append(poly(C("#51443C"), rrect(hx, hy + h * 0.3, w * 0.16, h * 0.4, 3)))
    return s


def lumpy(y, amp, period, phase=0.0, x0=-3200, x1=3200, bottom=3200):
    xs = np.arange(x0, x1 + 1, 40)
    ys = y + amp * np.sin(xs / period * 2 * math.pi + phase) + amp * 0.55 * np.sin(xs / (period * 0.43) + phase * 2.3) \
        + amp * 0.25 * np.sin(xs / (period * 0.19) + phase * 0.7)
    return [(x, yy) for x, yy in zip(xs, ys)] + [(x1, bottom), (x0, bottom)]


# ---------------------------------------------------------------- background (flat!)
def build_background(cam, grain):
    cv = Canvas.solid(C(SKY), grain)
    FLAT = dict(shadow=None, bevel=False, ps=1)          # <- enforced for every scenery piece

    def piece(r, shapes):
        cv.piece(shapes, cam.layer(r), **FLAT)

    big = 3600
    piece(0.12, [poly(C(SKY2), [(-big, -1100), (big, -1100), (big, -330), (-big, -330)]),
                 poly(C(SKY), [(-big, -330), (big, -330), (big, 900), (-big, 900)])])
    clouds = []
    for (cx, cy, s) in ((-250, -700, 1.0), (300, -560, 0.8), (-60, -880, 0.65), (420, -820, 0.9)):
        for (dx, dy, rx, ry) in ((0, 0, 150, 38), (-80, 14, 100, 30), (95, 12, 110, 32), (10, -24, 90, 34)):
            clouds.append(poly(C(CLOUD), ellipse(cx + dx * s, cy + dy * s, rx * s, ry * s, 40)))
    piece(0.18, clouds)
    piece(0.30, mountains(3, -1500, 1500, -140, 330, 470, 0.9, MTN_FAR, (210, 330)))
    piece(0.46, mountains(11, -1500, 1500, -95, 220, 330, 1.0, MTN_NEAR, (230, 360)))

    rng = np.random.default_rng(21)
    pines = []
    for x, h in ((-520, 300), (-400, 240), (-610, 270), (440, 290), (520, 340), (610, 250), (330, 230)):
        pines += pine(rng, x, -62, h)
    piece(0.72, pines)
    piece(0.78, house(300, -158, 250, 140, "#C8A882", "#6B574A") + house(-215, -150, 210, 130, "#8A9BA8", "#57616B"))

    # snow field -> dark-gray snow-dusted street -> lumpy curb bank with a flat cool-blue contour
    piece(0.9, [poly(C(SNOW), lumpy(-92, 6, 700, 1.0))])
    road = [(-big, 40), (big, 40), (big, 150), (-big, 150)]
    dust = [poly(C("#EDF2F7"), ellipse(x, 48 + (i % 3) * 38, 60 + (i * 17) % 40, 6 + i % 3, 24))
            for i, x in enumerate(range(-900, 901, 170))]
    piece(0.95, [poly(C(ASPHALT), road),
                 poly(C(SNOW), [(-big, 36), (big, 36), (big, 52), (-big, 52)])] + dust)
    piece(0.98, [poly(C(SNOW_SHADE), lumpy(138, 10, 520, 0.5)), poly(C(SNOW), lumpy(152, 10, 520, 0.5))])

    # BUS STOP sign (brown wood, snow cap) - left, on the character plane
    sx, by = -425, GROUND_Y
    post = [poly(C(SIGN_WOOD), rrect(sx, by - 240, 40, 500, 5)),
            *[line(C("#5B3D22"), [(sx - 8 + i * 8, by - 470), (sx - 9 + i * 8, by - 20)], 2.4) for i in range(3)]]
    board = [poly(C("#8A6038"), rrect(sx, by - 430, 222, 104, 8)),
             text(C("#1E1209"), (sx - 88, by - 428), 37, "BUS STOP"),
             poly(C(CAP), [(sx - 122, by - 472), (sx - 90, by - 494), (sx - 40, by - 486), (sx + 20, by - 500),
                           (sx + 80, by - 488), (sx + 120, by - 472), (sx + 112, by - 462), (sx - 114, by - 462)])]
    piece(1.0, post + board)
    # the sign's own flat ground oval (grounded prop) on the snow
    cv.piece([poly((0, 0, 0), ellipse(sx + 6, by + 16, 100, 17, 40))], cam.layer(1.0), shadow=None, bevel=False,
             ps=1, opacity=0.18, grain=False)
    piece(1.0, [poly(C(CAP), ellipse(sx, by + 8, 64, 11, 32))])
    return cv


def draw_flakes(cv, cam, fp, n=30):
    """Stepped paper snowflakes (one fall step every 2 frames)."""
    rng = np.random.default_rng(5)
    xs = rng.uniform(-700, 700, n); ys0 = rng.uniform(-1000, 1000, n)
    sp = rng.uniform(8, 18, n); rad = rng.uniform(4, 9, n); ph = rng.uniform(0, 6.28, n)
    step = fp // 2
    shapes = []
    for i in range(n):
        y = (ys0[i] + sp[i] * step + 1000) % 2000 - 1000
        x = (xs[i] + 18 * math.sin(step * 0.35 + ph[i]) - 4 * step + 700) % 1400 - 700
        shapes.append(poly(C("#FFFFFF"), ellipse(x, y, rad[i], rad[i], 14)))
    cv.piece(shapes, cam.layer(0.85), shadow=None, bevel=False, ps=1, grain=False)


def draw_foreground(cv, cam):
    """Lumpy near snowbank (flat): hides the lower body in the close-up, frames the bottom of the wide."""
    cv.piece([poly(C(SNOW_SHADE), lumpy(cam.fg_y - 14, 16, 1500, 0.4)), poly(C(SNOW), lumpy(cam.fg_y, 16, 1500, 0.4))],
             cam.layer(1.5), shadow=None, bevel=False, ps=1)
