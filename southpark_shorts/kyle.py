"""Kyle Broflovski - FRONT view paper rig, measured 1:1 from the reference sheet (04abaef8, 400x500 px).

Measurements (reference px -> rig units, scale 2.056 u/px, feet at y=493px, x centre 200px):
  hat crown  x +-288, y -960..-781   | band x +-260, y -781..-678
  flaps      centre x +-339, y -790..-410, rx 50
  head       ellipse rx 288 ry 200, centre y -556, chin y -356
  eyes       white ovals rx 88 ry 95 at x +-90, y -600 (touching at the nose line)
  pupils     r ~16u, offset toward the nose line
  coat       superellipse rx 290 ry 137, centre y -205 (y -342..-68)
  zip        x 0 ; pockets 80x100u at x +-177, y -245..-140
  mittens    green 100x84u resting at x +-253, y -139 (in front of the coat)
  pants      y -90..-10, x +-214 ; shoes two black ovals y -30..0
Same interface as character.build(). Mouth = Eric's mouth shapes at Eric's scale (as requested).
"""
import math
import numpy as np
import os
from engine import T, Rot, Sc, pivot, apply, hexrgb as C, poly, line, ellipse, rrect, capsule, clip_poly, Sprite
from scene import GROUND_Y
import character as E

K = 0.62

CROWN, BAND = C("#52C424"), C("#259C38")
ORANGE, ORANGE_D = C("#FF6213"), C("#C44A0C")
COLLAR = C("#259C38")
MITT = C("#57C526")
PANTS = C("#39625C")
SKIN, SKIN_D = C("#FEDBB5"), C("#B88B63")
INK, WHITE = E.INK, E.WHITE
SEAM = E.SEAM

SHOULDER_L, SHOULDER_R = (-262.0, -300.0), (262.0, -300.0)
REST_MITT_X, REST_MITT_Y = 253.0, -139.0
MOUTH_ANCHOR = (2.0, -372.0)
MOUTH_SCALE = E.MOUTH_SCALE


def mouth_shapes(v, jitter=0.0):
    return E.mouth_shapes(v, jitter)


# ---------------------------------------------------------------------- mittens (green)
def mitten_shapes(kind, side):
    if kind == "Point":
        return [poly(MITT, ellipse(0, 60, 50, 54, 44)), poly(MITT, capsule((0, 90), (0, 168), 17)),
                poly(MITT, ellipse(side * 46, 52, 22, 30, 24))]
    if kind == "OpenPalm":
        return [poly(MITT, ellipse(0, 84, 56, 82, 44)), poly(MITT, ellipse(side * 56, 60, 26, 38, 26))]
    if kind == "Fist":
        return [poly(MITT, ellipse(0, 64, 56, 56, 44)), poly(MITT, ellipse(side * 34, 86, 24, 20, 22))]
    return [poly(MITT, rrect(0, 0, 100, 84, 34))]


def rest_mitten(side):
    """Relaxed: green mitten resting at the coat side, centred on (side*253, -139)."""
    M = T(side * REST_MITT_X, REST_MITT_Y)
    out = []
    for s in mitten_shapes("Relaxed", side):
        s = list(s); s[2] = apply(M, s[2]); out.append(tuple(s))
    return out


def gesture_arm(shoulder, ang, length, hand, side):
    sx, sy = shoulder
    d = (math.sin(math.radians(ang)), math.cos(math.radians(ang)))
    h = (sx + length * d[0], sy + length * d[1])
    sleeve = [poly(ORANGE, capsule((sx, sy), h, 52, 48))]
    M = T(*h) @ Rot(-ang) @ Sc(1.05)
    mt = []
    for s in mitten_shapes(hand, side):
        s = list(s); s[2] = apply(M, s[2]); mt.append(tuple(s))
    return sleeve, mt


# ---------------------------------------------------------------------- eyes / lids / brows
def eye_ell(cx, cy, rx, ry, grow=0.0):
    return ellipse(cx, cy, rx + grow, ry + grow, 64)


def eye_shapes(cx, cy, rx, ry, gaze, pr, inward):
    """Big white oval, NO outline; small pupil biased toward the nose line (as on the sheet)."""
    px = cx + inward * 41 + gaze[0] * 22
    py = cy + gaze[1] * 30
    pr = 16 * (pr / 11.0)
    return [poly(WHITE, eye_ell(cx, cy, rx, ry)), poly(INK, ellipse(px, py, pr, pr, 24))]


def lid_shapes(cx, cy, rx, ry, lid, inner_sign):
    kind = lid[0]
    big = eye_ell(cx, cy, rx, ry, grow=2.5)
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
    """Angry/surprised wedges sitting on the bottom edge of the dark band (no brows in the neutral sheet)."""
    if brows is None:
        return []
    out = []
    for sign, (dy, rot) in ((-1, brows[0]), (1, brows[1])):
        cx = sign * 80
        pts = [(sign * 50, -6), (-sign * 44, -9), (-sign * 50, 0), (-sign * 44, 9), (sign * 50, 4)]
        out.append(poly(INK, apply(T(cx, -668 + dy) @ Rot(rot), pts)))
    return out


# ---------------------------------------------------------------------- shapes
def _coat():
    t = np.linspace(0, 2 * math.pi, 120, endpoint=False)
    c, s = np.cos(t), np.sin(t)
    n = 2.6
    ex = np.sign(c) * np.abs(c) ** (2 / n)
    ey = np.sign(s) * np.abs(s) ** (2 / n)
    return np.stack([290 * ex, -205 + 137 * ey], 1)


COAT = _coat()



# ---- reference sprites (cut from the 1:1 sheet by kyle_sprites.py); rig-local -> sprite px
_SLOC = np.array([[3 / 2.056, 0, 600.0], [0, 3 / 2.056, 1479.0], [0, 0, 1.0]])
_SPR_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "assets", "kyle")
SPR = {n: Sprite(os.path.join(_SPR_DIR, n + ".png"), _SLOC) for n in ("hat", "head", "coat", "pants", "mitt_L", "mitt_R")}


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

    # pants + shoes: reference pixels
    add("pants", SPR["pants"], root, shadow=None, bevel=False)

    # gestures: sleeves go behind the coat; a relaxed hand is the reference mitten sprite
    gesture_mit = []
    for name, sh, a, side in (("armL", SHOULDER_L, p["near"], -1), ("armR", SHOULDER_R, p["far"], +1)):
        if a[2] == "Relaxed":
            continue
        sl, mt = gesture_arm((sh[0], sh[1] + pop), a[0], a[1], a[2], side)
        add(name, sl, shadow=SEAM)
        gesture_mit.append((name + "_mitten", mt))

    tM = root @ pivot(Sc(p["puff"]), 0, -205) @ T(0, pop * 0.5)
    add("coat", SPR["coat"], tM, shadow=SEAM, bevel=False)
    for side_name in ("mitt_L", "mitt_R"):
        if p["near"][2] == "Relaxed" and side_name == "mitt_L" or p["far"][2] == "Relaxed" and side_name == "mitt_R":
            add(side_name, SPR[side_name], tM, shadow=SEAM, bevel=False)
    for name, mt in gesture_mit:
        add(name, mt, tM, shadow=SEAM)

    # ---- head group: reference head + hat, eyes/mouth/brows parametric so they can move
    hM = root @ T(p["head_dx"], p["head_dy"] + pop * 0.6) @ pivot(Rot(p["head_tilt"]), 0, -340)
    add("head", SPR["head"], hM, shadow=SEAM, bevel=False)
    add("hat", SPR["hat"], hM, shadow=SEAM, bevel=False)

    e = p["eyes"]
    w = e.get("wide", 1.0)
    eL = (-90, -600, 88 * w, 95 * w)
    eR = (90, -600, 88 * w, 95 * w)
    add("eyeL", eye_shapes(*eL, e["gaze"], e["pr"], +1), hM, shadow=None, bevel=False)
    add("eyeR", eye_shapes(*eR, e["gaze"], e["pr"], -1), hM, shadow=None, bevel=False)
    add("lids", lid_shapes(*eL, e["lid"], +1) + lid_shapes(*eR, e["lid"], -1), hM, shadow=None, bevel=False)

    mx, my = MOUTH_ANCHOR
    add("mouth", mouth_shapes(p["mouth"], p.get("tongue_jit", 0)), hM @ T(mx, my) @ Sc(MOUTH_SCALE),
        shadow=None, bevel=False, grain=False)
    add("brows", brow_shapes(p["brows"]), hM, shadow=None, bevel=False)
    return parts
