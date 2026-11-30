"""Eric Cartman as a stack of flat paper pieces (3/4 view, facing screen-right).

Local units: origin = centre of the feet, y up is NEGATIVE, total height ~1060u.
Nothing here interpolates - every call is a hard pose from animate.py.
"""
import math
import numpy as np
from engine import (T, Rot, Sc, pivot, apply, hexrgb as C, poly, line, ellipse, rrect, capsule,
                    clip_poly, jagged_disc)
from scene import GROUND_Y

K = 0.38  # px per local unit in shot-1 camera units  (=> ~400px tall in a 1080 frame)

RED, RED_D = C("#D92B2B"), C("#7C1518")
CYAN, CYAN_D = C("#33B5E5"), C("#1C8DBA")
YEL, YEL_D = C("#F7C600"), C("#B99200")
SKIN, SKIN_D = C("#F2C9A0"), C("#CF9D70")
MITT, MITT_D = C("#7A4B28"), C("#4F2F18")
PANTS, SHOE = C("#E2B93A"), C("#15151A")
INK, WHITE = C("#17171A"), C("#FBFBF6")
MAROON, TONGUE, TEETH = C("#5B1822"), C("#E8788C"), C("#FFFFFB")
EYE_LINE = C("#3B3B3F")

NEAR_SH, FAR_SH = (-275.0, -440.0), (278.0, -440.0)
L_UP, L_FORE = 150.0, 140.0

# ---------------------------------------------------------------------- mouth
MOUTH_ANCHOR = (58.0, -590.0)


def _open_mouth(rx, ry, teeth_h, tongue=None, lower_teeth=0, cy=0.0, cx=0.0):
    out_ = ellipse(cx, cy, rx, ry, 56)
    s = [poly(INK, ellipse(cx, cy, rx + 5, ry + 5, 56)), poly(MAROON, out_)]
    if tongue:
        tcx, tcy, trx, try_ = tongue
        tg = ellipse(cx + tcx, cy + tcy, trx, try_, 36)
        # keep the tongue inside the mouth
        tg = clip_poly(tg, (0, cy + ry - 6), (0, 1))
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
    x = np.linspace(-62, 62, 30)
    if v == "REST":
        return [line(INK, np.stack([x, 4 - 11 * (1 - (x / 62) ** 2)], 1), 7)]
    if v == "MBP":
        xx = np.linspace(-72, 72, 20)
        return [line(INK, np.stack([xx, 2 - 3 * (1 - (xx / 72) ** 2)], 1), 10)]
    if v == "AH":
        return _open_mouth(58, 66, 22, tongue=(0, 36, 40, 26))
    if v == "EH":
        return _open_mouth(74, 40, 20, tongue=(0, 24, 34, 16))
    if v == "OO":
        return _open_mouth(31, 35, 0, cx=-4)
    if v == "EE":
        body = rrect(0, 0, 176, 54, 26)
        return [poly(INK, rrect(0, 0, 186, 64, 31)), poly(TEETH, body),
                line(INK, [(-84, 2), (84, 2)], 4)]
    if v == "FV":
        return [line(INK, np.stack([x, 12 - 9 * (1 - (x / 62) ** 2)], 1), 7),
                poly(INK, rrect(0, -4, 92, 36, 10)), poly(TEETH, rrect(0, -4, 84, 28, 8))]
    if v == "L_TH":
        s = _open_mouth(60, 44, 18)
        tg = ellipse(0, 4, 36, 24, 32)
        s.insert(2, poly(TONGUE, clip_poly(tg, (0, 38), (0, 1))))
        return s
    if v == "SCREAM":
        return _open_mouth(80, 96, 34, tongue=(jitter, 52, 50, 36), lower_teeth=28, cy=8)
    if v == "FROWN":
        pts = [(-66, -12), (-34, 8), (0, -6), (32, 10), (66, -16)]
        return [line(INK, pts, 8)]
    raise ValueError(v)


# ---------------------------------------------------------------------- hands
def mitten(kind, side):
    """Hand-local: wrist at origin, hand extends along +y.  side=+1 thumb on +x."""
    cuff = poly(MITT_D, rrect(0, 4, 96, 24, 9))
    if kind == "Relaxed":
        s = [poly(MITT, ellipse(0, 62, 46, 64, 40)), poly(MITT, ellipse(side * 40, 44, 24, 32, 24))]
    elif kind == "Fist":
        s = [poly(MITT, ellipse(0, 52, 58, 52, 40)), poly(MITT, ellipse(side * 16, 84, 30, 22, 24))]
    elif kind == "Point":
        s = [poly(MITT, ellipse(0, 42, 47, 50, 40)), poly(MITT, capsule((0, 62), (0, 142), 15)),
             poly(MITT, ellipse(side * 40, 36, 22, 28, 24))]
    elif kind == "OpenPalm":
        s = [poly(MITT, ellipse(0, 68, 58, 78, 40)), poly(MITT, ellipse(side * 54, 42, 26, 36, 24)),
             line(MITT_D, [(side * 28, 52), (side * 14, 86), (side * 6, 118)], 4)]
    else:
        raise ValueError(kind)
    return [cuff] + s


def place(shapes, pos, ang_deg):
    """Move hand-local shapes to character-local space; +y of the hand follows
    direction (sin a, cos a) just like the arm segments."""
    M = T(*pos) @ Rot(-ang_deg) @ Sc(1.3)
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
    sleeve = [poly(RED, capsule((sx, sy), e, 56)), poly(RED, capsule(e, h, 52)),
              poly(RED, ellipse(*e, 56, 56, 28)),
              line(RED_D, [(cuff0[0] - nx * 50, cuff0[1] - ny * 50), (cuff0[0] + nx * 50, cuff0[1] + ny * 50)], 5)]
    return sleeve, place(mitten(hand, side), h, fore)


# ---------------------------------------------------------------------- eyes
def eye_shapes(cx, cy, rx, ry, gaze, lid, pr, inner_sign):
    ell = ellipse(cx, cy, rx, ry, 64)
    s = [poly(WHITE, ell), line(EYE_LINE, ell, 3, True)]
    gx = cx + gaze[0] * (rx - pr - 10)
    gy = cy + gaze[1] * (ry - pr - 12)
    s.append(poly(INK, ellipse(gx, gy, pr, pr, 24)))
    return s


def lid_shapes(cx, cy, rx, ry, lid, inner_sign):
    """Skin-coloured eyelid cut-outs (drawn as their own piece so grain matches the head)."""
    kind = lid[0]
    s = []
    if kind == "blink":
        s.append(poly(SKIN, ellipse(cx, cy, rx + 3, ry + 3, 64)))
        s.append(line(INK, [(cx - rx * .92, cy), (cx, cy + 9), (cx + rx * .92, cy)], 6))
    elif kind in ("half", "angry"):
        frac = lid[1]
        yl = cy - ry + frac * 2 * ry
        th = 0.0 if kind == "half" else math.radians(lid[2]) * inner_sign
        d = np.array([math.cos(th), math.sin(th)])
        nrm = np.array([-d[1], d[0]])
        lidp = clip_poly(ellipse(cx, cy, rx + 3, ry + 3, 64), (cx, yl), nrm)
        if len(lidp):
            s.append(poly(SKIN, lidp))
            p0 = np.array([cx, yl])
            s.append(line(INK, [p0 - d * (rx + 2), p0 + d * (rx + 2)], 5))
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
    add("ground", [poly((40, 58, 92), ellipse(0, 0, 300 * gs, 48 * gs, 48))], gM,
        shadow=None, bevel=False, opacity=0.30, soft=10, grain=False)

    # far arm (behind torso)
    far = p["far"]
    fs = (FAR_SH[0], FAR_SH[1] + body_pop)
    sl, mt = arm_parts(fs, far[0], far[1], far[2], -1)
    add("far_arm", sl); add("far_mitten", mt, shadow=(0.36, 5, 10, 6))

    # legs + shoes (shoes planted; body hops above them)
    lift = p["hop"] * 0.45
    shM = root @ T(0, lift)
    add("legs", [poly(PANTS, rrect(-118, -105, 150, 135, 14)), poly(PANTS, rrect(138, -105, 150, 135, 14))])
    add("shoes", [poly(SHOE, ellipse(-128 + p["shoe"], 0, 108, 52, 40, math.pi, 2 * math.pi)),
                  poly(SHOE, ellipse(150 - p["shoe"], 0, 108, 52, 40, math.pi, 2 * math.pi))], shM,
        shadow=(0.3, 4, 6, 4))

    # torso + collar + zipper (puffs about its centre)
    puff = p["puff"]
    tM = root @ pivot(Sc(puff), 0, -330) @ T(0, body_pop * 0.5)
    add("torso", [poly(RED, ellipse(0, -330, 332, 215, 80)),
                  line(RED_D, [(40, -535), (70, -430), (84, -300), (88, -200), (80, -125)], 5),
                  line(RED_D, [(-200, -255), (-130, -238), (-70, -250)], 5),
                  line(RED_D, [(-70, -250), (-68, -196)], 5)], tM, shadow=(0.34, 6, 12, 8))
    add("collar", [poly(RED_D, ellipse(0, -508, 205, 70, 56)),
                   line(C("#4E0D10"), ellipse(0, -508, 205, 70, 56), 4, True)], tM, shadow=(0.30, 3, 8, 5))

    # near arm (in front of torso)
    near = p["near"]
    ns = (NEAR_SH[0], NEAR_SH[1] + body_pop)
    sl, mt = arm_parts(ns, near[0], near[1], near[2], +1)
    add("near_arm", sl, shadow=(0.34, 6, 11, 6)); add("near_mitten", mt, shadow=(0.38, 5, 10, 6))

    # ---- head group (pivot at the neck)
    hM = root @ T(p["head_dx"], p["head_dy"] + body_pop * 0.6) @ pivot(Rot(p["head_tilt"]), 0, -470)
    add("head", [poly(SKIN, ellipse(0, -690, 285, 205, 80)), poly(SKIN, ellipse(0, -575, 226, 112, 60)),
                 line(SKIN_D, ellipse(8, -540, 120, 52, 40, 0.7, 2.45), 3.5)], hM, shadow=(0.36, 7, 13, 8))
    add("ear", [poly(SKIN, ellipse(-262, -668, 44, 60, 32)), poly(SKIN_D, ellipse(-258, -664, 22, 36, 24))],
        hM, shadow=(0.28, 3, 6, 3))

    e = p["eyes"]
    wide = e.get("wide", 1.0)
    eL, eR = (-5, -705, 58 * wide, 72 * wide), (96, -705, 50 * wide, 70 * wide)
    add("eyeL", eye_shapes(*eL, e["gaze"], e["lid"], e["pr"], +1), hM, shadow=(0.14, 2, 4, 2), bevel=False)
    add("eyeR", eye_shapes(*eR, e["gaze"], e["lid"], e["pr"], -1), hM, shadow=(0.14, 2, 4, 2), bevel=False)
    add("lids", lid_shapes(*eL, e["lid"], +1) + lid_shapes(*eR, e["lid"], -1), hM, shadow=None, bevel=False)

    mx, my = MOUTH_ANCHOR
    mM = hM @ T(mx, my) @ Sc(0.95, 1.0)
    add("mouth", mouth_shapes(p["mouth"], p.get("tongue_jit", 0)), mM, shadow=None, bevel=False, grain=False)

    # hat: dome, knit band, pom
    dome = ellipse(0, -835, 302, 138, 60, math.pi, 2 * math.pi)
    ribs = [line(CYAN_D, [(300 * t, -838), (300 * t * 0.5, -835 - 130 * (1 - 0.5 * abs(t)))], 4) for t in (-.7, -.35, 0, .35, .7)]
    add("hat_dome", [poly(CYAN, dome)] + ribs, hM, shadow=(0.34, 5, 10, 6))
    band = [poly(YEL, rrect(0, -812, 646, 76, 36))]
    for i in range(-5, 6):
        band.append(line(YEL_D, [(i * 56 - 6, -846), (i * 56 + 6, -778)], 4))
    add("hat_band", band, hM, shadow=(0.38, 4, 10, 6))
    add("hat_pom", [poly(YEL, jagged_disc(0, -1012, 56, 12, 0.07)),
                    line(YEL_D, jagged_disc(0, -1012, 36, 7, 0.1), 3, True)], hM, shadow=(0.36, 4, 8, 5))

    # brows float above everything on the face
    bl, br = p["brows"]
    def brow(cx, dy, rot):
        pts = rrect(0, 0, 104, 16, 7)
        return poly(INK, apply(T(cx, -800 + dy) @ Rot(rot), pts))
    add("brows", [brow(-8, *bl), brow(92, *br)], hM, shadow=(0.20, 2, 4, 2), bevel=False)
    return parts
