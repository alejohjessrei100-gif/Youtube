"""Beat sheet -> CONSTANT (stepped) keyframes, evaluated only on even frames (12 poses/sec @ 24fps).

pose(f) never interpolates: it takes the base pose and applies every key with frame <= pose-frame.
"""
import copy

FPS, N_FRAMES = 24, 120
CUT_1 = 32          # 1.3s  -> chest-up 3/4 medium
BEAT_3 = 68         # 2.8s  -> brows up / wide eyes
HOLD = 116          # 4.8s  -> deadpan hold (speech tail ends ~4.88s)

# arm poses: (upper deg, forearm deg, hand).  angle 0 = straight down, + swings toward +x (screen right)
NEAR_HANG, FAR_HANG = (-14, -6, "Relaxed"), (14, 6, "Relaxed")
NEAR_POINT = (-80, 190, "Point")         # raised pointing mitten ("Respect my authoritah!")
NEAR_POINT_JAB = (-80, 202, "Point")
NEAR_HIP = (-55, 70, "Fist")             # mitten resting on belly/hip
NEAR_SHRUG_A, FAR_SHRUG_A = (-40, -125, "OpenPalm"), (40, 125, "OpenPalm")
NEAR_SHRUG_B, FAR_SHRUG_B = (-50, -140, "OpenPalm"), (50, 140, "OpenPalm")

EYE_COCKY = dict(lid=("angry", 0.30, 13), gaze=(0.25, -0.05), pr=12, wide=1.0)
EYE_SMUG = dict(lid=("half", 0.42), gaze=(0.30, 0.10), pr=12, wide=1.0)
EYE_WIDE = dict(lid=("open",), gaze=(0.15, 0.0), pr=7, wide=1.12)
EYE_BORED = dict(lid=("half", 0.30), gaze=(0.20, 0.05), pr=12, wide=1.0)
BLINK = dict(lid=("blink",), gaze=(0, 0), pr=12, wide=1.0)

BASE = dict(
    shot=1, x=-250.0, hop=0.0, rot=5.0, scale=0.92, shoe=0.0, puff=1.0, shrug=0,
    head_dx=0.0, head_dy=0.0, head_tilt=0.0,
    eyes=EYE_COCKY, brows=((-16, -9), (6, -14)),    # (dy, rot) per brow - cocky, angled
    near=NEAR_HANG, far=FAR_HANG, mouth="REST", tongue_jit=0,
)


def _hop_keys():
    """Two 6-frame hops (3 stepped poses each, +-5deg Z-rock, no knee bend) from x=-250 to 0."""
    keys, x = [], -250.0
    arcs = [(0, 80, 40), (0, 80, 40)]
    f = 0
    for i, arc in enumerate(arcs):
        rock = 5.0 if i == 0 else -5.0
        for j, h in enumerate(arc):
            sc = 0.92 + 0.08 * (f / 12.0)
            keys.append((f, dict(x=x, hop=h, rot=rock, scale=round(sc, 3), shoe=14 if h else 0,
                                 near=(-14 + (8 if i else -8) * (h > 0), -6, "Relaxed"),
                                 far=(14 + (-8 if i else 8) * (h > 0), 6, "Relaxed"))))
            x += 125.0 / 3
            f += 2
    keys.append((12, dict(x=0.0, hop=0, rot=0.0, scale=1.0, shoe=0, near=NEAR_HANG, far=FAR_HANG)))
    return keys


KEYS = _hop_keys() + [
    # ---- 0.0-1.3s  "What's up motherfuckers?"
    (14, dict(near=NEAR_POINT)),                         # mitten snaps to Mitten_Point on "mother-"
    (18, dict(head_tilt=-2.5, head_dy=-12)),             # accent "FUCK-"
    (20, dict(near=NEAR_POINT_JAB, head_tilt=-1.0, head_dy=0)),
    (22, dict(near=NEAR_POINT)),
    (26, dict(eyes=BLINK)), (28, dict(eyes=EYE_COCKY)),  # blink #1 (2 frames closed)
    # ---- 1.3-2.8s  "This is Eric Cartman speaking."  (hard cut, chest-up)
    (CUT_1, dict(shot=2, x=0.0, scale=1.0, near=NEAR_HIP, far=FAR_HANG, eyes=EYE_SMUG,
                 brows=((-10, -4), (4, -8)), head_tilt=0.0, head_dy=0.0)),
    (44, dict(head_tilt=1.5, puff=1.04, head_dy=-8)),    # puffs up on "Eric Cartman" (+1.5deg)
    (46, dict(head_dy=0)),
    (52, dict(head_dy=-8)), (54, dict(head_dy=0)),
    (58, dict(head_tilt=0.0, puff=1.0)),
    # ---- 2.8-4.8s  "This is a shit test run of my animation."
    (BEAT_3, dict(eyes=EYE_WIDE, brows=((-36, -10), (-34, 10)))),   # snap brows up + wide eyes
    (78, dict(near=NEAR_SHRUG_A, far=FAR_SHRUG_A, shrug=1)),        # Mitten_OpenPalm shrug
    (88, dict(near=NEAR_SHRUG_B, far=FAR_SHRUG_B, head_dy=-14, head_tilt=2.0, puff=1.02)),   # "SHIT"
    (90, dict(head_dy=0, head_tilt=0)),
    (94, dict(head_dy=-14, head_tilt=-2.0)),                         # "TEST"
    (96, dict(head_dy=0, head_tilt=0)),
    (108, dict(head_dy=-12, head_tilt=1.5)),                         # "ANI-"
    (110, dict(head_dy=0, head_tilt=0)),
    (114, dict(head_dy=-14, head_tilt=-1.5)),                        # "-TION"
    # ---- 4.8-5.0s  deadpan hold: dead still, REST mouth, one 2-frame blink
    (HOLD, dict(head_dy=0, head_tilt=0, puff=1.0, eyes=BLINK, brows=((4, 0), (4, 0)))),
    (118, dict(eyes=EYE_BORED)),
]
KEYS.sort(key=lambda k: k[0])


def pose_at(f, viseme_track, levels, auto_accent=True):
    fp = f - (f % 2)                      # stepped on twos
    p = copy.deepcopy(BASE)
    for kf, upd in KEYS:
        if kf <= fp:
            for k, v in upd.items():
                p[k] = v
    p["mouth"] = viseme_track[fp]
    p["tongue_jit"] = [-5, 4, -3, 5][(fp // 2) % 4]
    # automatic stressed-syllable pop (1-4px) on loud windows, never in the dead-still hold
    if auto_accent and fp < HOLD and levels.get(fp, 0) > 0.62 and levels.get(fp - 2, 0) < levels.get(fp, 0):
        p["head_dy"] = min(p["head_dy"], -8)
    p["hop"] = float(p["hop"])
    return p
