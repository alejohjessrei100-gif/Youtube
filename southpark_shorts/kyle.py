"""Kyle Broflovski - FRONT view paper rig, copied from the reference sheets (colours sampled from them).

Same interface as character.build(): pose dict in, list of (name, shapes, matrix, opts) out.
Mouth shapes are Eric's (character.mouth_shapes) at the same scale, as requested.
Local units: origin = centre of the feet, y up is NEGATIVE, total height ~960u.
"""
import math
import numpy as np
from engine import T, Rot, Sc, pivot, apply, hexrgb as C, poly, line, ellipse, rrect, capsule, clip_poly
from scene import GROUND_Y
import character as E          # Eric: mouth shapes, shared SEAM / INK / SKIN / WHITE constants

K = 0.62

HAT_L, HAT_D = C("#52C424"), C("#259C38")     # light crown + flaps, dark-green front band
ORANGE, ORANGE_D = C("#FF6213"), C("#C44A0C")
GREEN_TRIM = C("#2FA33A")                      # collar / hood trim
MITT = C("#57C526")
PANTS = C("#39625C")
SKIN, SKIN_D = C("#FEDBB5"), C("#B88B63")
INK, WHITE = E.INK, E.WHITE
SEAM = E.SEAM

SHOULDER_L, SHOULDER_R = (-230.0, -370.0), (230.0, -370.0)
MOUTH_ANCHOR = (0.0, -482.0)
MOUTH_SCALE = E.MOUTH_SCALE            # same mouth size as Eric (follow Eric)


def mouth_shapes(v, jitter=0.0):
    return E.mouth_shapes(v, jitter)


# ---------------------------------------------------------------------- mittens (green)
def mitten(kind, side):
    if kind == "Point":
        return [poly(MITT, ellipse(0, 62, 52, 56, 44)), poly(MITT, capsule((0, 92), (0, 170), 18)),
                poly(MITT, ellipse(side * 48, 52, 24, 32, 24))]
    if kind == "OpenPalm":
        return [poly(MITT, ellipse(0, 86, 58, 84, 44)), poly(MITT, ellipse(side * 58, 62, 28, 40, 26))]
    if kind == "Fist":
        return [poly(MITT, ellipse(0, 66, 60, 58, 44)), poly(MITT, ellipse(side * 36, 88, 26, 22, 22))]
    # Relaxed: round green mitten with thumb bump (model sheet)
    return [poly(MITT, ellipse(0, 74, 54, 72, 44)), poly(MITT, ellipse(side * 46, 52, 22, 30, 24))]


def arm(shoulder, ang, length, hand, side):
    sx, sy = shoulder
    d = (math.sin(math.radians(ang)), math.cos(math.radians(ang)))
    h = (sx + length * d[0], sy + length * d[1])
    sleeve = [poly(ORANGE, capsule((sx, sy), h, 54, 50))]
    M = T(*h) @ Rot(-ang) @ Sc(1.05)
    mt = []
    for s in mitten(hand, side):
        s = list(s); s[2] = apply(M, s[2]); mt.append(tuple(s))
    return sleeve, mt


# ---------------------------------------------------------------------- eyes / lids / brows
def eye_ell(cx, cy, rx, ry, tilt, grow=0.0):
    return apply(T(cx, cy) @ Rot(tilt) @ T(-cx, -cy), ellipse(cx, cy, rx + grow, ry + grow, 64))


def eye_shapes(cx, cy, rx, ry, gaze, pr, inward):
    gx = cx + max(-1, min(1, gaze[0] + inward)) * (rx - pr - 12)
    gy = cy + gaze[1] * (ry - pr - 14)
    return [poly(WHITE, eye_ell(cx, cy, rx, ry, 0)), poly(INK, ellipse(gx, gy, pr, pr, 24))]


def lid_shapes(cx, cy, rx, ry, lid, inner_sign):
    kind = lid[0]
    big = eye_ell(cx, cy, rx, ry, 0, grow=2.5)
    if kind == "blink":
        return [poly(SKIN, big), line(SKIN_D, [(cx - rx * .85, cy - 4), (cx, cy + 8), (cx + rx * .85, cy - 4)], 3.4)]
    if kind in ("half", "angry"):
        yl = cy - ry + lid[1] * 2 * ry
        th = 0.0 if kind == "half" else math.radians(lid[2]) * inner_sign
        d = np.array([math.cos(th), math.sin(th)])
        lidp = clip_poly(big, (cx, yl), np.array([-d[1], d[0]]))
        if len(lidp):
            p0 = np.array([cx, yl])
            return [poly(SKIN, lidp), line(INK, [p0 - d * (rx + 1), p0 + d * (rx + 1)], 3.6)]
    return []


def brow_shapes(brows):
    if brows is None:
        return []
    out = []
    for sign, (dy, rot) in ((-1, brows[0]), (1, brows[1])):
        cx = sign * 74
        pts = [(sign * 50, -6), (-sign * 44, -9), (-sign * 50, 0), (-sign * 44, 9), (sign * 50, 4)]
        out.append(poly(INK, apply(T(cx, -652 + dy) @ Rot(rot), pts)))
    return out


# ---------------------------------------------------------------------- assemble
def _coat():
    t = np.linspace(0, 2 * math.pi, 120, endpoint=False)
    c, s = np.cos(t), np.sin(t)
    n = 2.6
    ex = np.sign(c) * np.abs(c) ** (2 / n)
    ey = np.sign(s) * np.abs(s) ** (2 / n)
    return np.stack([232 * ex, -262 + 150 * ey], 1)


COAT = _coat()


def build(pose, shot_cam_layer):
    p = pose
    k = K * p["scale"]
    root = shot_cam_layer @ T(p["x"], GROUND_Y - p["hop"] * k) @ Rot(p["rot"]) @ Sc(k)
    pop = p.get("shrug", 0) * -12
    parts = []

    def add(name, shapes, M=root, **kw):
        parts.append((name, shapes, M, kw))

    gs = 1.0 - p["hop"] * 0.0012
    gM = shot_cam_layer @ T(p["x"], GROUND_Y + 6) @ Sc(k)
    add("ground", [poly((0, 0, 0), ellipse(0, 0, 330 * gs, 40 * gs, 56))], gM,
        shadow=None, bevel=False, opacity=0.18, grain=False)

    shM = root @ T(0, p["hop"] * 0.45)
    add("pants", [poly(PANTS, rrect(0, -70, 290, 150, 16))], root, shadow=SEAM)
    add("shoes", [poly(E.SHOE, ellipse(-86 + p["shoe"], -4, 84, 24, 36)),
                  poly(E.SHOE, ellipse(86 - p["shoe"], -4, 84, 24, 36))], shM, shadow=SEAM)

    mittens = []
    for name, sh, a, side in (("armL", SHOULDER_L, p["near"], -1), ("armR", SHOULDER_R, p["far"], +1)):
        sl, mt = arm((sh[0], sh[1] + pop), a[0], a[1], a[2], side)
        add(name, sl, shadow=SEAM)
        mittens.append((name + "_mitten", mt))

    tM = root @ pivot(Sc(p["puff"]), 0, -262) @ T(0, pop * 0.5)
    add("coat", [poly(ORANGE, COAT),
                 poly(GREEN_TRIM, ellipse(0, -372, 118, 26, 40)),                 # green collar
                 line(ORANGE_D, [(0, -350), (0, -128)], 4.0),                      # zip line
                 *[line(INK, rrect(sx * 84, -236, 86, 76, 6), 4.0, True) for sx in (-1, 1)],   # pocket squares
                 *[line(INK, [(sx * 84 - 26, -218), (sx * 84, -250), (sx * 84 + 26, -218)], 3.2) for sx in (-1, 1)]],
        tM, shadow=SEAM)
    for name, mt in mittens:
        add(name, mt, shadow=SEAM)

    # ---- head (round, 1:1.05), pivots at the neck
    hM = root @ T(p["head_dx"], p["head_dy"] + pop * 0.6) @ pivot(Rot(p["head_tilt"]), 0, -350)
    # ear flaps behind the head
    add("flaps", [poly(HAT_L, ellipse(-236, -598, 46, 98, 36)), poly(HAT_L, ellipse(236, -598, 46, 98, 36))],
        hM, shadow=SEAM)
    add("head", [poly(SKIN, ellipse(0, -560, 250, 238, 96))], hM, shadow=SEAM)

    # hat: light-green crown + dark-green front band across the forehead
    add("hat_crown", [poly(HAT_L, rrect(0, -762, 286, 128, 30))], hM, shadow=SEAM)
    add("hat_band", [poly(HAT_D, rrect(0, -664, 306, 84, 22))], hM, shadow=SEAM)

    e = p["eyes"]
    w = e.get("wide", 1.0)
    eL = (-66, -560, 80 * w, 90 * w)
    eR = (66, -560, 80 * w, 90 * w)
    add("eyeL", eye_shapes(*eL, e["gaze"], e["pr"], +0.34), hM, shadow=None, bevel=False)
    add("eyeR", eye_shapes(*eR, e["gaze"], e["pr"], -0.34), hM, shadow=None, bevel=False)
    add("lids", lid_shapes(*eL, e["lid"], +1) + lid_shapes(*eR, e["lid"], -1), hM, shadow=None, bevel=False)

    mx, my = MOUTH_ANCHOR
    add("mouth", mouth_shapes(p["mouth"], p.get("tongue_jit", 0)), hM @ T(mx, my) @ Sc(MOUTH_SCALE),
        shadow=None, bevel=False, grain=False)
    add("brows", brow_shapes(p["brows"]), hM, shadow=None, bevel=False)
    return parts
