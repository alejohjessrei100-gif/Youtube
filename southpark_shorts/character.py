"""Eric Cartman - FRONT view paper rig, matched to the canonical model sheets.

Local units: origin = centre of the feet, y up is NEGATIVE, total height ~965u.
  * head: wide oval (600 x 510), sits IN FRONT of the coat's upper third, ~59% of total height
  * hat: cyan dome + thin curved yellow brim strip + flat tufty yellow pom
  * eyes: big touching white ovals tucked right under the brim, pupils near the inner edges
  * small mouth inside a wide cheek-to-cheek chin arc
  * coat: very wide boxy-round red shape (~1.45x head width), centre seam + 3 buttons
  * yellow mittens sticking straight out of the coat sides (sleeves only show when raised)
  * brown pants band + flat black shoes
"""
import math
import numpy as np
from engine import (T, Rot, Sc, pivot, apply, hexrgb as C, poly, line, ellipse, rrect, capsule,
                    clip_poly)
from scene import GROUND_Y

K = 0.62  # px per local unit in the shot-1 camera (coat ~540px = 50% of the 1080 frame width)

RED, RED_D = C("#D32038"), C("#6C0A12")
CYAN, CYAN_D = C("#29A6BC"), C("#1D8799")
YEL, YEL_D = C("#F2C70F"), C("#C49A08")
MITT, MITT_D = C("#F2C70F"), C("#C49A08")
SKIN, SKIN_D = C("#F1C79C"), C("#2E2622")
PANTS, SHOE = C("#7A3F1F"), C("#1F1D1F")
INK, WHITE = C("#17171A"), C("#FFFFFF")
MAROON, TONGUE, TEETH = C("#5A1216"), C("#E87A82"), C("#FFFFFB")

SEAM = (0.34, 2, 4, 0.7)        # crisp 1-2px contact seam, never a fuzzy shadow
SHOULDER_L, SHOULDER_R = (-300.0, -330.0), (300.0, -330.0)
MOUTH_ANCHOR = (0.0, -378.0)
MOUTH_SCALE = 0.58


# ---------------------------------------------------------------------- mouth (compact, no border)
def _open_mouth(rx, ry, teeth_h, tongue=None, lower_teeth=0, cy=0.0, cx=0.0):
    out_ = ellipse(cx, cy, rx, ry, 56)
    s = [poly(MAROON, out_)]
    if tongue:
        tcx, tcy, trx, try_ = tongue
        s.append(poly(TONGUE, clip_poly(ellipse(cx + tcx, cy + tcy, trx, try_, 36), (0, cy + ry - 4), (0, 1))))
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
    x = np.linspace(-48, 48, 30)
    if v == "REST":      # small resting scowl, corners down
        return [line(INK, np.stack([x, 3 - 9 * (1 - (x / 48) ** 2)], 1), 4.6)]
    if v == "MBP":
        xx = np.linspace(-58, 58, 20)
        return [line(INK, np.stack([xx, 1 - 3 * (1 - (xx / 58) ** 2)], 1), 6)]
    if v == "AH":
        return _open_mouth(50, 54, 17, tongue=(0, 30, 32, 22))
    if v == "EH":
        return _open_mouth(60, 33, 15, tongue=(0, 18, 28, 13))
    if v == "OO":
        return _open_mouth(26, 30, 0)
    if v == "EE":
        return [poly(INK, rrect(0, 0, 128, 40, 18)), poly(TEETH, rrect(0, -4, 116, 22, 9)),
                line(INK, [(-52, -4), (52, -4)], 2.6)]
    if v == "FV":
        return [line(INK, np.stack([x, 10 - 8 * (1 - (x / 48) ** 2)], 1), 4.6),
                poly(TEETH, rrect(0, -3, 72, 24, 7)), line(INK, rrect(0, -3, 72, 24, 7), 2.4, True)]
    if v == "L_TH":
        s = _open_mouth(50, 36, 14)
        s.insert(1, poly(TONGUE, clip_poly(ellipse(0, 4, 30, 20, 32), (0, 33), (0, 1))))
        return s
    if v == "SCREAM":
        return _open_mouth(62, 84, 26, tongue=(jitter, 46, 40, 30), lower_teeth=22, cy=6)
    if v == "FROWN":
        return [line(INK, [(-50, -8), (-25, 7), (0, -4), (25, 8), (50, -12)], 5)]
    raise ValueError(v)


# ---------------------------------------------------------------------- mittens
def mitten(kind, side):
    """Hand-local: wrist at origin, mitten extends along +y.  side=+1 puts the thumb on +x."""
    if kind == "Relaxed":
        return [poly(MITT, rrect(0, 82, 116, 156, 56)), poly(MITT, ellipse(side * 52, 54, 30, 40, 28)),
                line(MITT_D, [(side * 28, 40), (side * 32, 82)], 3.5)]
    if kind == "Fist":
        return [poly(MITT, ellipse(0, 70, 66, 64, 48)), poly(MITT, ellipse(side * 40, 92, 30, 24, 24))]
    if kind == "Point":
        return [poly(MITT, ellipse(0, 62, 56, 60, 48)), poly(MITT, capsule((0, 96), (0, 178), 20)),
                poly(MITT, ellipse(side * 50, 50, 26, 34, 28))]
    if kind == "OpenPalm":
        return [poly(MITT, ellipse(0, 92, 64, 92, 48)), poly(MITT, ellipse(side * 62, 64, 32, 44, 28)),
                line(MITT_D, [(side * 32, 48), (side * 36, 92)], 3.5)]
    raise ValueError(kind)


def arm(shoulder, ang, length, hand, side):
    """One short sleeve stub from inside the coat side + a mitten. ang: 0 = down, + toward +x."""
    sx, sy = shoulder
    d = (math.sin(math.radians(ang)), math.cos(math.radians(ang)))
    h = (sx + length * d[0], sy + length * d[1])
    sleeve = [poly(RED, capsule((sx, sy), h, 62, 58))]
    M = T(*h) @ Rot(-ang)
    mt = []
    for s in mitten(hand, side):
        s = list(s); s[2] = apply(M, s[2]); mt.append(tuple(s))
    return sleeve, mt


# ---------------------------------------------------------------------- eyes / lids / brows
def eye_ell(cx, cy, rx, ry, tilt, grow=0.0):
    return apply(T(cx, cy) @ Rot(tilt) @ T(-cx, -cy), ellipse(cx, cy, rx + grow, ry + grow, 64))


def eye_shapes(cx, cy, rx, ry, tilt, gaze, pr, inward):
    """White oval, NO outline; small dot pupil biased toward the nose bridge (the model-sheet look)."""
    gx = cx + max(-1, min(1, gaze[0] + inward)) * (rx - pr - 12)
    gy = cy + gaze[1] * (ry - pr - 14)
    return [poly(WHITE, eye_ell(cx, cy, rx, ry, tilt)), poly(INK, ellipse(gx, gy, pr, pr, 24))]


def lid_shapes(cx, cy, rx, ry, tilt, lid, inner_sign):
    kind = lid[0]
    big = eye_ell(cx, cy, rx, ry, tilt, grow=2.5)
    if kind == "blink":   # skin over the eye + one thin seam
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
    """Short black wedges at the brim edge, thick end toward the nose.  None = no brows (neutral)."""
    if brows is None:
        return []
    out = []
    for sign, (dy, rot) in ((-1, brows[0]), (1, brows[1])):
        cx = sign * 76
        # wedge: thin outer end, thick inner end
        pts = [(sign * 52, -6), (-sign * 44, -9), (-sign * 50, 0), (-sign * 44, 9), (sign * 52, 4)]
        out.append(poly(INK, apply(T(cx, -596 + dy) @ Rot(rot), pts)))
    return out


# ---------------------------------------------------------------------- assemble
def _coat():
    t = np.linspace(0, 2 * math.pi, 120, endpoint=False)
    c, s = np.cos(t), np.sin(t)
    n = 2.7                                            # boxy-round superellipse
    ex = np.sign(c) * np.abs(c) ** (2 / n)
    ey = np.sign(s) * np.abs(s) ** (2 / n)
    rx = 436 - 20 * np.clip(s, 0, 1)                   # boxy-round, near-flat hem
    return np.stack([rx * ex, -272 + 188 * ey], 1)


COAT = _coat()


def build(pose, shot_cam_layer):
    p = pose
    k = K * p["scale"]
    root = shot_cam_layer @ T(p["x"], GROUND_Y - p["hop"] * k) @ Rot(p["rot"]) @ Sc(k)
    pop = p.get("shrug", 0) * -12
    parts = []

    def add(name, shapes, M=root, **kw):
        parts.append((name, shapes, M, kw))

    # flat translucent ground oval (rgba 0,0,0,.18), shrinks while airborne
    gs = 1.0 - p["hop"] * 0.0012
    gM = shot_cam_layer @ T(p["x"], GROUND_Y + 6) @ Sc(k)
    add("ground", [poly((0, 0, 0), ellipse(0, 0, 460 * gs, 48 * gs, 56))], gM,
        shadow=None, bevel=False, opacity=0.18, grain=False)

    # pants + shoes (shoes stay planted-ish while the body hops)
    shM = root @ T(0, p["hop"] * 0.45)
    add("pants", [poly(PANTS, rrect(0, -62, 790, 104, 18))], root, shadow=SEAM)
    add("shoes", [poly(SHOE, ellipse(-200 + p["shoe"], -2, 210, 26, 40)),
                  poly(SHOE, ellipse(200 - p["shoe"], -2, 210, 26, 40))], shM, shadow=SEAM)

    # sleeves live BEHIND the coat (only show when raised); mittens sit IN FRONT of the coat edge
    mittens = []
    for name, sh, a, side in (("armL", SHOULDER_L, p["near"], -1), ("armR", SHOULDER_R, p["far"], +1)):
        sl, mt = arm((sh[0], sh[1] + pop), a[0], a[1], a[2], side)
        add(name, sl, shadow=SEAM)
        mittens.append((name + "_mitten", mt))

    tM = root @ pivot(Sc(p["puff"]), 0, -272) @ T(0, pop * 0.5)
    add("coat", [poly(RED, COAT),
                 line(RED_D, [(6, -300), (8, -200), (6, -90)], 4.5),
                 *[poly(INK, ellipse(-14, y, 10, 10, 20)) for y in (-250, -190, -130)]], tM, shadow=SEAM)
    for name, mt in mittens:
        add(name, mt, shadow=SEAM)

    # ---- head group (pivots at the chin/neck)
    hM = root @ T(p["head_dx"], p["head_dy"] + pop * 0.6) @ pivot(Rot(p["head_tilt"]), 0, -300)
    add("head", [poly(SKIN, ellipse(0, -500, 300, 228, 96)),
                 line(SKIN_D, ellipse(0, -378, 208, 52, 48, 0.2, math.pi - 0.2), 2.8)],  # cheek-to-cheek chin arc
        hM, shadow=SEAM)

    e = p["eyes"]
    w = e.get("wide", 1.0)
    eL = (-70, -508, 72 * w, 88 * w, -6)
    eR = (70, -508, 72 * w, 88 * w, 6)
    add("eyeL", eye_shapes(*eL, e["gaze"], e["pr"], +0.32), hM, shadow=None, bevel=False)
    add("eyeR", eye_shapes(*eR, e["gaze"], e["pr"], -0.32), hM, shadow=None, bevel=False)
    add("lids", lid_shapes(*eL, e["lid"], +1) + lid_shapes(*eR, e["lid"], -1), hM, shadow=None, bevel=False)

    mx, my = MOUTH_ANCHOR
    add("mouth", mouth_shapes(p["mouth"], p.get("tongue_jit", 0)), hM @ T(mx, my) @ Sc(MOUTH_SCALE),
        shadow=None, bevel=False, grain=False)

    # hat: cyan dome (a touch wider than the head), thin curved yellow brim strip, flat tufty pom
    xs = np.linspace(-318, 318, 40)
    brim = np.stack([xs, -618 + 26 * (xs / 318) ** 2], 1)          # ends droop like the model sheet
    top = ellipse(0, -612, 312, 218, 60, math.pi, 2 * math.pi)
    dome = np.concatenate([top, brim[::-1]])
    add("hat_dome", [poly(CYAN, dome),
                     line(CYAN_D, [(-150, -630), (-112, -790)], 3), line(CYAN_D, [(150, -630), (112, -790)], 3)],
        hM, shadow=SEAM)
    add("hat_brim", [poly(YEL, np.concatenate([brim + (0, -11), (brim + (0, 12))[::-1]]))], hM, shadow=SEAM)
    # soft lumpy tuft built from overlapping rounded blobs (never a star / crown)
    tuft = [poly(YEL, ellipse(x, y, rx, ry, 32)) for x, y, rx, ry in
            ((-52, -828, 46, 20), (0, -836, 54, 24), (52, -828, 44, 19), (22, -852, 34, 15), (-26, -850, 32, 14))]
    add("hat_pom", tuft, hM, shadow=SEAM)

    add("brows", brow_shapes(p["brows"]), hM, shadow=None, bevel=False)
    return parts
