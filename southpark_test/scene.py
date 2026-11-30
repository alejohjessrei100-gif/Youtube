"""Multi-plane South Park bus-stop set + stepped snow, drawn as paper pieces on Z-planes."""
import math
import numpy as np
from engine import (W, H, SS, T, Sc, Canvas, hexrgb as C, poly, line, text, ellipse, rrect)

GROUND_Y = 312      # world y of the street/snow the characters stand on (shot-1 camera units)


class Cam:
    """Perspective-style zoom: plane at depth ratio r (far<1, character=1, near>1)
    scales by S_r = 1/(1 - r*(1 - 1/S)) so far planes zoom less than the character."""
    def __init__(self, S=1.0, cx=0.0, cy=0.0):
        self.S, self.c = S, np.array([cx, cy], float)

    def scale(self, r):
        return 1.0 / (1.0 - r * (1.0 - 1.0 / self.S))

    def layer(self, r=1.0):
        s = self.scale(r)
        return T(W / 2 * SS, H / 2 * SS) @ Sc(s * SS) @ T(*(-self.c * r))


SHOT1 = Cam(1.0, 0, 0)
SHOT2 = Cam(2.7, -14, 62)       # chest-up 3/4 medium


# ---------------------------------------------------------------- helpers
def mountains(seed, x0, x1, base_y, hmin, hmax, wscale, color, cap=None, step=(170, 290)):
    rng = np.random.default_rng(seed)
    shapes, x = [], x0
    while x < x1:
        h = rng.uniform(hmin, hmax)
        hw = h * wscale * rng.uniform(0.8, 1.2)
        xp = x + hw * 0.6
        peak = (xp, base_y - h)
        shapes.append(poly(color, [(xp - hw, base_y + 40), peak, (xp + hw, base_y + 40)]))
        x += rng.uniform(*step)
    caps = []
    if cap:
        rng = np.random.default_rng(seed)
        x = x0
        while x < x1:
            h = rng.uniform(hmin, hmax); hw = h * wscale * rng.uniform(0.8, 1.2)
            xp = x + hw * 0.6; x += rng.uniform(*step)
            d = h * 0.34
            e = lambda t: hw * t / h
            caps.append(poly(cap, [(xp, base_y - h), (xp + e(d), base_y - h + d),
                                   (xp + e(d) * 0.55, base_y - h + d * 0.78),
                                   (xp + e(d) * 0.15, base_y - h + d * 1.1),
                                   (xp - e(d) * 0.3, base_y - h + d * 0.8),
                                   (xp - e(d) * 0.62, base_y - h + d * 1.05),
                                   (xp - e(d), base_y - h + d)]))
    return shapes, caps


def pine(x, base_y, h, col, snow):
    w = h * 0.42
    shapes = [poly(C("#5a3d2b"), [(x - 9, base_y), (x - 9, base_y - h * 0.2), (x + 9, base_y - h * 0.2), (x + 9, base_y)])]
    for i in range(3):
        y1 = base_y - h * (0.12 + i * 0.27)
        y0 = y1 - h * 0.42
        ww = w * (1 - i * 0.26)
        shapes.append(poly(col, [(x, y0), (x + ww, y1), (x - ww, y1)]))
        shapes.append(poly(snow, [(x, y0), (x + ww * 0.42, y0 + (y1 - y0) * 0.42),
                                  (x + ww * 0.1, y0 + (y1 - y0) * 0.36), (x - ww * 0.18, y0 + (y1 - y0) * 0.5),
                                  (x - ww * 0.42, y0 + (y1 - y0) * 0.42)]))
    return shapes


def wavy_top(y, amp, period, x0=-3200, x1=3200, phase=0.0, bottom=1800):
    xs = np.arange(x0, x1 + 1, 60)
    ys = y + amp * np.sin(xs / period * 2 * math.pi + phase) + amp * 0.4 * np.sin(xs / (period * 0.37) + phase * 2)
    return [(x, yy) for x, yy in zip(xs, ys)] + [(x1, bottom), (x0, bottom)]


def build_background(cam, grain, ps=1):
    """Everything BEHIND the character, as a Canvas."""
    cv = Canvas.solid(C("#A9C4E2"), grain)
    bigx = 3600
    def piece(r, shapes, **kw):
        cv.piece(shapes, cam.layer(r), ps=ps, **kw)

    # sky: flat paper + two layered paper bands + clouds
    piece(0.12, [poly(C("#B9D0EA"), [(-bigx, -90), (bigx, -90), (bigx, 600), (-bigx, 600)])], shadow=(0.10, 0, 6, 10), bevel=False)
    clouds = []
    for (cx, cy, s) in ((-620, -330, 1.0), (330, -400, 1.25), (800, -250, 0.8), (-60, -450, 0.7)):
        for (dx, dy, rx, ry) in ((0, 0, 150, 38), (-80, 14, 100, 30), (95, 12, 110, 32), (10, -24, 90, 34)):
            clouds.append(poly(C("#EAF2FB"), ellipse(cx + dx * s, cy + dy * s, rx * s, ry * s, 40)))
    piece(0.18, clouds, shadow=(0.16, 3, 7, 6))
    # mountains: far (pale, snow capped) -> near (dark blue-gray)
    sh, caps = mountains(3, -2600, 2600, 20, 190, 330, 0.95, C("#7F9DB8"), cap=C("#EEF4FA"))
    piece(0.30, sh + caps, shadow=(0.20, 3, 8, 7))
    sh, caps = mountains(11, -2600, 2600, 40, 130, 235, 1.05, C("#4A6B82"), cap=C("#DDE8F3"), step=(200, 330))
    piece(0.46, sh + caps, shadow=(0.24, 3, 8, 7))
    # pines + two houses on the horizon plane
    pines = []
    for x, h in ((-880, 190), (-760, 150), (-690, 215), (-1080, 170), (-420, 160), (560, 175), (690, 230), (800, 160),
                 (1000, 205), (1130, 150), (-1250, 195), (1330, 180)):
        pines += pine(x, 62, h, C("#2F5543"), C("#EDF3F9"))
    piece(0.70, pines, shadow=(0.26, 3, 7, 6))
    houses = []
    for hx, hc in ((130, "#B5775A"), (-280, "#8E8DA8")):
        houses += [poly(C(hc), rrect(hx, 20, 210, 120, 4)),
                   poly(C("#5D4A47"), [(hx - 125, -36), (hx, -105), (hx + 125, -36)]),
                   poly(C("#F1F6FB"), [(hx - 125, -36), (hx, -105), (hx + 125, -36), (hx + 100, -36), (hx, -88), (hx - 100, -36)]),
                   poly(C("#FFD66B"), rrect(hx - 48, 12, 44, 46, 3)),
                   poly(C("#FFD66B"), rrect(hx + 48, 12, 44, 46, 3)),
                   poly(C("#4B3A38"), rrect(hx, 42, 40, 62, 3))]
    piece(0.78, houses, shadow=(0.26, 3, 7, 6))
    # snow field (horizon), street, kerb
    piece(0.9, [poly(C("#DCE6F2"), wavy_top(58, 5, 700, phase=1.0))], shadow=(0.22, 0, -4, 7), bevel=True)
    road = [(-bigx, 150), (bigx, 150), (bigx, 232), (-bigx, 232)]
    piece(0.95, [poly(C("#8F9EB0"), road),
                 poly(C("#EFF5FB"), [(-bigx, 143), (bigx, 143), (bigx, 156), (-bigx, 156)]),
                 *[poly(C("#E2B73C"), rrect(x, 192, 120, 9, 2)) for x in range(-1800, 1801, 230)]],
          shadow=(0.20, 0, 5, 5))
    # bus-stop sign (wood) - left of frame, on the character plane
    sx = -560
    post = [poly(C("#8A5A34"), rrect(sx, GROUND_Y - 160, 40, 330, 4)),
            *[line(C("#6B4426"), [(sx - 8 + i * 8, GROUND_Y - 300), (sx - 9 + i * 8, GROUND_Y - 20)], 2.2) for i in range(3)]]
    board = [poly(C("#B98550"), rrect(sx, GROUND_Y - 330, 270, 112, 8)),
             line(C("#8B5E34"), rrect(sx, GROUND_Y - 330, 250, 92, 6), 3, True),
             text(C("#2E1C10"), (sx - 112, GROUND_Y - 330), 40, "BUS STOP"),
             poly(C("#6B4426"), ellipse(sx - 118, GROUND_Y - 372, 5, 5, 12)),
             poly(C("#6B4426"), ellipse(sx + 118, GROUND_Y - 372, 5, 5, 12))]
    piece(1.0, post + board, shadow=(0.30, 6, 9, 5))
    piece(1.0, [poly(C("#F4F8FC"), ellipse(sx, GROUND_Y + 14, 110, 20, 40))], shadow=(0.2, 0, 5, 4))
    # near snow bank behind the feet
    piece(1.08, [poly(C("#EAF1F9"), wavy_top(GROUND_Y + 62, 9, 900, phase=2.0))], shadow=(0.26, 0, -5, 8))
    return cv


def draw_flakes(cv, cam, fp, n=34):
    """Stepped paper snowflakes (one fall step every 2 frames)."""
    rng = np.random.default_rng(5)
    xs = rng.uniform(-1500, 1500, n); ys0 = rng.uniform(-700, 700, n)
    sp = rng.uniform(5, 11, n); rad = rng.uniform(3, 7, n); ph = rng.uniform(0, 6.28, n)
    step = fp // 2
    shapes = []
    for i in range(n):
        y = (ys0[i] + sp[i] * step + 700) % 1400 - 700
        x = xs[i] + 14 * math.sin(step * 0.35 + ph[i]) - 3 * step
        x = (x + 1500) % 3000 - 1500
        shapes.append(poly(C("#FFFFFF"), ellipse(x, y, rad[i], rad[i], 14)))
    cv.piece(shapes, cam.layer(0.85), shadow=(0.10, 1, 2, 1.2), bevel=False, ps=1, grain=False)


def draw_foreground(cv, cam):
    """Near snow mounds (plane r>1): they occlude the lowest edge of the frame."""
    cv.piece([poly(C("#FAFCFF"), wavy_top(GROUND_Y + 175, 20, 640, phase=0.4))],
             cam.layer(1.5), shadow=(0.28, 0, -6, 9), ps=1)
