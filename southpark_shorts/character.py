"""Eric Cartman as a stack of flat paper pieces (3/4 view, facing screen-right).

Local units: origin = centre of the feet, y up is NEGATIVE, total height ~1060u.
Nothing here interpolates - every call is a hard pose from animate.py.
"""
import math
import numpy as np
from engine import (T, Rot, Sc, pivot, apply, hexrgb as C, poly, line, ellipse, rrect, capsule,
                    clip_poly, jagged_disc)
from scene import GROUND_Y

K = 0.78  # px per local unit (shot-1 camera) => ~820px tall, torso ~585px wide in a 1080x1920 frame

RED, RED_D = C("#D92B2B"), C("#7C1518")
CYAN, CYAN_D = C("#33B5E5"), C("#1C8DBA")
YEL, YEL_D = C("#F7C600"), C("#B99200")
SKIN, SKIN_D = C("#F2C9A0"), C("#CF9D70")
MITT, MITT_D = C("#7A4B28"), C("#4F2F18")
PANTS, SHOE = C("#E2B93A"), C("#15151A")
INK, WHITE = C("#17171A"), C("#FBFBF6")
MAROON, TONGUE, TEETH = C("#5B1822"), C("#E8788C"), C("#FFFFFB")
EYE_LINE = C("#3B3B3F")

NEAR_SH, FAR_SH = (-262.0, -440.0), (262.0, -440.0)
L_UP, L_FORE = 100.0, 90.0
SEAM = (0.34, 2, 4, 0.7)   # crisp 1-2px contact seam, never a fuzzy shadow

# ---------------------------------------------------------------------- mouth
MOUTH_ANCHOR = (46.0, -560.0)


def _open_mouth(rx, ry, teeth_h, tongue=None, lower_teeth=0, cy=0.0, cx=0.0):
    out_ = ellipse(cx, cy, rx, ry, 56)
    s = [poly(MAROON, out_)]
    if tongue:
        tcx, tcy, trx, try_ = tongue
        tg = clip_poly(ellipse(cx + tcx, cy + tcy, trx, try_, 36), (0, cy + ry - 4), (0, 1))
        s.append(poly(TONGUE, tg))
    if teeth_h:
        up = clip_poly(out_, (0, cy - ry + teeth_h), (0, 1))
        if len(up):
            s.append(poly(TEETH, up))
    if lower_teeth:
        lo = clip_poly(out_, (0, cy + ry - lower_teeth), (0, -1))
        if len(lo):
            s.append(poly(TEETH, lo))
    return s


def mouth_shapes(v, jitter=0.0):
    """Compact visemes: ~18-22% of the 600u face width (SCREAM excepted), no pill border."""
    x = np.linspace(-55, 55, 30)
    if v == "REST":      # Cartman's resting scowl: corners pulled down
        return [line(INK, np.stack([x, 4 - 11 * (1 - (x / 55) ** 2)], 1), 3.4)]
    if v == "MBP":
        xx = np.linspace(-64, 64, 20)
        return [line(INK, np.stack([xx, 1 - 3 * (1 - (xx / 64) ** 2)], 1), 4.6)]
    if v == "AH":
        return _open_mouth(52, 56, 17, tongue=(0, 30, 32, 22))
    if v == "EH":
        return _open_mouth(62, 33, 15, tongue=(0, 18, 28, 13))
    if v == "OO":
        return _open_mouth(26, 30, 0, cx=-3)
    if v == "EE":
        return [poly(TEETH, rrect(0, 0, 128, 38, 18)), line(INK, rrect(0, 0, 128, 38, 18), 2.4, True),
                line(INK, [(-62, 1), (62, 1)], 2.6)]
    if v == "FV":
        return [line(INK, np.stack([x, 10 - 8 * (1 - (x / 55) ** 2)], 1), 3.4),
                poly(TEETH, rrect(0, -3, 74, 24, 7)), line(INK, rrect(0, -3, 74, 24, 7), 2.2, True)]
    if v == "L_TH":
        s = _open_mouth(52, 36, 14)
        s.insert(1, poly(TONGUE, clip_poly(ellipse(0, 4, 30, 20, 32), (0, 33), (0, 1))))
        return s
    if v == "SCREAM":
        return _open_mouth(62, 84, 28, tongue=(jitter, 46, 40, 30), lower_teeth=22, cy=6)
    if v == "FROWN":
        return [line(INK, [(-55, -9), (-28, 7), (0, -5), (27, 8), (56, -13)], 4.6)]
    raise ValueError(v)


# ---------------------------------------------------------------------- hands
def mitten(kind, side):
    """Hand-local: wrist at origin, hand extends along +y.  Smooth brown oval + tiny thumb bump."""
    cuff = poly(MITT_D, rrect(0, 4, 84, 20, 8))
    if kind == "Relaxed":
        s = [poly(MITT, ellipse(0, 52, 40, 54, 40)), poly(MITT, ellipse(side * 34, 40, 14, 19, 20))]
    elif kind == "Fist":
        s = [poly(MITT, ellipse(0, 44, 48, 44, 40)), poly(MITT, ellipse(side * 14, 70, 22, 15, 20))]
    elif kind == "Point":
        s = [poly(MITT, ellipse(0, 38, 40, 44, 40)), poly(MITT, capsule((0, 54), (0, 120), 13)),
             poly(MITT, ellipse(side * 34, 32, 14, 19, 20))]
    elif kind == "OpenPalm":
        s = [poly(MITT, ellipse(0, 58, 48, 64, 40)), poly(MITT, ellipse(side * 44, 40, 16, 24, 20))]
    else:
        raise ValueError(kind)
    return [cuff] + s


def place(shapes, pos, ang_deg):
    """Move hand-local shapes to character-local space; +y of the hand follows
    direction (sin a, cos a) just like the arm segments."""
    M = T(*pos) @ Rot(-ang_deg) @ Sc(1.1)
    out = []
    for s in shapes:
        s = list(s); s[2] = apply(M, s[2]); out.append(tuple(s))
    return out


def arm_parts(shoulder, up, fore, hand, side):
    sx, sy = shoulder
    e = (sx + L_UP * math.sin(math.radians(up)), sy + L_UP * math.cos(math.radians(up)))
    h = (e[0] + L_FORE * math.sin(math.radians(fore)), e[1] + L_FORE * math.cos(math.radians(fore)))
    cuff0 = (e[0] + 0.78 * (h[0] - e[0]), e[1] + 0.78 * (h[1] - e[1]))
    nx, ny = math.cos(math.radians(fore)), -math.sin(math.radians(fore))
    sleeve = [poly(RED, capsule((sx, sy), e, 60)), poly(RED, capsule(e, h, 56)),
              poly(RED, ellipse(*e, 60, 60, 28)),
              line(RED_D, [(cuff0[0] - nx * 50, cuff0[1] - ny * 50), (cuff0[0] + nx * 50, cuff0[1] + ny * 50)], 5)]
    return sleeve, place(mitten(hand, side), h, fore)


# ---------------------------------------------------------------------- eyes
def eye_ell(cx, cy, rx, ry, tilt, grow=0.0):
    return apply(T(cx, cy) @ Rot(tilt) @ T(-cx, -cy), ellipse(cx, cy, rx + grow, ry + grow, 64))


def eye_shapes(cx, cy, rx, ry, tilt, gaze, pr):
    """White oval sclera - NO outline - plus a small black dot pupil."""
    gx = cx + gaze[0] * (rx - pr - 10)
    gy = cy + gaze[1] * (ry - pr - 12)
    return [poly(WHITE, eye_ell(cx, cy, rx, ry, tilt)), poly(INK, ellipse(gx, gy, pr, pr, 24))]


def lid_shapes(cx, cy, rx, ry, tilt, lid, inner_sign):
    """Skin-coloured eyelid masks (own piece so the paper grain lines up with the head)."""
    kind = lid[0]
    big = eye_ell(cx, cy, rx, ry, tilt, grow=2.5)
    s = []
    if kind == "blink":
        s.append(poly(SKIN, big))
        s.append(line(INK, [(cx - rx * .9, cy), (cx, cy + 7), (cx + rx * .9, cy)], 4))
    elif kind in ("half", "angry"):
        yl = cy - ry + lid[1] * 2 * ry
        th = 0.0 if kind == "half" else math.radians(lid[2]) * inner_sign
        d = np.array([math.cos(th), math.sin(th)])
        lidp = clip_poly(big, (cx, yl), np.array([-d[1], d[0]]))
        if len(lidp):
            p0 = np.array([cx, yl])
            s += [poly(SKIN, lidp), line(INK, [p0 - d * (rx + 2), p0 + d * (rx + 2)], 3.6)]
    return s


# ---------------------------------------------------------------------- assemble
def build(pose, shot_cam_layer):
    """Return ordered list of (name, shapes, matrix, options) for the character at `pose`."""
    p = pose
    k = K * p["scale"]
    root = shot_cam_layer @ T(p["x"], GROUND_Y - p["hop"] * k) @ Rot(p["rot"]) @ Sc(k)
    body_pop = p.get("shrug", 0) * -14
    parts = []

    def add(name, shapes, M=root, **kw):
        parts.append((name, shapes, M, kw))

    # ground contact shadow (soft, flattens as the body hops)
    hop = p["hop"]
    gs = 1.0 - hop * 0.0011
    gM = shot_cam_layer @ T(p["x"], GROUND_Y + 8) @ Sc(k)
    add("ground", [poly((0, 0, 0), ellipse(0, 0, 290 * gs, 44 * gs, 48))], gM,
        shadow=None, bevel=False, opacity=0.18, soft=0, grain=False)

    # far arm (behind torso)
    far = p["far"]
    fs = (FAR_SH[0], FAR_SH[1] + body_pop)
    sl, mt = arm_parts(fs, far[0], far[1], far[2], -1)
    add("far_arm", sl); add("far_mitten", mt, shadow=SEAM)

    # legs + shoes (shoes planted; body hops above them)
    lift = p["hop"] * 0.45
    shM = root @ T(0, lift)
    add("legs", [poly(PANTS, rrect(-112, -85, 150, 100, 12)), poly(PANTS, rrect(132, -85, 150, 100, 12))])
    add("shoes", [poly(SHOE, ellipse(-128 + p["shoe"], 0, 108, 52, 40, math.pi, 2 * math.pi)),
                  poly(SHOE, ellipse(150 - p["shoe"], 0, 108, 52, 40, math.pi, 2 * math.pi))], shM,
        shadow=SEAM)

    # torso + collar + zipper (puffs about its centre)
    puff = p["puff"]
    tM = root @ pivot(Sc(puff), 0, -330) @ T(0, body_pop * 0.5)
    _t = np.linspace(0, 2 * math.pi, 96, endpoint=False)
    pear = np.stack([np.cos(_t) * (300 + 80 * (0.5 + 0.5 * np.sin(_t))), -330 + 215 * np.sin(_t)], 1)
    add("torso", [poly(RED, pear),
                  line(RED_D, [(40, -535), (70, -430), (84, -300), (88, -200), (80, -125)], 5),
                  line(RED_D, [(-200, -255), (-130, -238), (-70, -250)], 5),
                  line(RED_D, [(-70, -250), (-68, -196)], 5)], tM, shadow=SEAM)
    add("collar", [poly(RED_D, ellipse(0, -520, 225, 70, 56))], tM, shadow=SEAM)

    # near arm (in front of torso)
    near = p["near"]
    ns = (NEAR_SH[0], NEAR_SH[1] + body_pop)
    sl, mt = arm_parts(ns, near[0], near[1], near[2], +1)
    add("near_arm", sl, shadow=SEAM); add("near_mitten", mt, shadow=SEAM)

    # ---- head group (pivot at the neck)
    hM = root @ T(p["head_dx"], p["head_dy"] + body_pop * 0.6) @ pivot(Rot(p["head_tilt"]), 0, -470)
    add("head", [poly(SKIN, ellipse(0, -680, 300, 240, 90)),                         # squat 1.25:1 oval
                 line(SKIN_D, ellipse(6, -548, 112, 42, 40, 0.35, 2.8), 3.2)],            # curved double-chin line
        hM, shadow=SEAM)

    e = p["eyes"]
    wide = e.get("wide", 1.0)
    eL, eR = (-14, -700, 60 * wide, 72 * wide, -9), (94, -700, 54 * wide, 70 * wide, 9)
    add("eyeL", eye_shapes(*eL, e["gaze"], e["pr"]), hM, shadow=None, bevel=False)
    add("eyeR", eye_shapes(*eR, e["gaze"], e["pr"]), hM, shadow=None, bevel=False)
    add("lids", lid_shapes(*eL, e["lid"], +1) + lid_shapes(*eR, e["lid"], -1), hM, shadow=None, bevel=False)

    mx, my = MOUTH_ANCHOR
    mM = hM @ T(mx, my) @ Sc(0.95, 1.0)
    add("mouth", mouth_shapes(p["mouth"], p.get("tongue_jit", 0)), mM, shadow=None, bevel=False, grain=False)

    # hat: dome, knit band (low, just above the eyes), soft bumpy oval pom-pom
    dome = ellipse(0, -842, 318, 130, 60, math.pi, 2 * math.pi)
    ribs = [line(CYAN_D, [(310 * t, -846), (310 * t * 0.5, -842 - 120 * (1 - 0.5 * abs(t)))], 3.5) for t in (-.7, -.35, 0, .35, .7)]
    add("hat_dome", [poly(CYAN, dome)] + ribs, hM, shadow=SEAM)
    band = [poly(YEL, rrect(0, -802, 690, 84, 38))]
    for i in range(-5, 6):
        band.append(line(YEL_D, [(i * 60 - 6, -836), (i * 60 + 6, -768)], 3.5))
    add("hat_band", band, hM, shadow=SEAM)
    pom = jagged_disc(0, 0, 1.0, 7, 0.05) * np.array([66.0, 50.0]) + np.array([0.0, -1002.0])
    add("hat_pom", [poly(YEL, pom)], hM, shadow=SEAM)

    # brows float above everything on the face
    bl, br = p["brows"]
    def brow(cx, dy, rot):
        pts = rrect(0, 0, 74, 12, 5)
        return poly(INK, apply(T(cx, -768 + dy) @ Rot(rot), pts))
    add("brows", [brow(-20, *bl), brow(96, *br)], hM, shadow=SEAM, bevel=False)
    return parts
