"""Cut the long video into vertical 1080x1920 Shorts (one per zone).
Layout: blurred zoomed copy of the frame as background, the full 16:9 frame in the middle,
hook title above, word-by-word captions below (from words.json), end card in the last 2.5 s.
Usage: python make_shorts.py [--no-captions] [name ...]"""
import sys, os, json, subprocess, re
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, '..', 'spino_gauntlet.mp4')
WORDS = json.load(open(os.path.join(HERE, '..', 'words.json')))
FONT = os.path.join(HERE, '..', '..', 'fonts', 'Anton-Regular.ttf')
W, H, FW, FH, FY = 1080, 1920, 1080, 608, 640          # canvas, main frame size and its top y
FPS = 30
CAPTIONS = '--no-captions' not in sys.argv

# name, start, end (seconds in the long video), title line 1, title line 2
SHORTS = [
    ('short1_everglades', 26.12, 98.45, 'SPINOSAURUS', 'vs THE EVERGLADES'),
    ('short2_atlantic', 98.45, 157.67, 'SPINOSAURUS', 'vs THE OPEN OCEAN'),
    ('short3_siberia', 157.67, 201.60, 'SPINOSAURUS', 'vs SIBERIA'),
    ('short4_tokyo', 201.60, 244.97, 'SPINOSAURUS', 'vs TOKYO BAY'),
    ('short5_amazon', 244.97, 295.62, 'SPINOSAURUS', 'vs THE AMAZON'),
]

def F(s): return ImageFont.truetype(FONT, s)
def rgba_layer(draw_fn):
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0)); draw_fn(ImageDraw.Draw(im)); a = np.array(im)
    ys, xs = np.where(a[:, :, 3] > 0)
    if len(ys) == 0: return None
    y0, y1 = ys.min(), ys.max() + 1
    rgb = a[y0:y1, :, 2::-1].astype(np.float32); al = a[y0:y1, :, 3:4].astype(np.float32) / 255
    return (y0, y1, rgb, al)
def comp(canvas, layer):
    if layer is None: return
    y0, y1, rgb, al = layer
    canvas[y0:y1] = (canvas[y0:y1] * (1 - al) + rgb * al).astype(np.uint8)
def stext(d, xy, s, size, fill, stroke=9, anchor='mm'):
    d.text(xy, s, font=F(size), fill=fill, stroke_width=stroke, stroke_fill=(0, 0, 0), anchor=anchor)

def fit_size(text, maxw, start):
    s = start
    while s > 40 and F(s).getlength(text) > maxw: s -= 4
    return s

def title_layer(l1, l2):
    def f(d):
        stext(d, (W / 2, 190), l1, fit_size(l1, 980, 150), (255, 255, 255), 10)
        stext(d, (W / 2, 350), l2, fit_size(l2, 1000, 130), (255, 225, 40), 10)
        d.rounded_rectangle([170, 470, 910, 560], 45, fill=(230, 40, 40), outline=(0, 0, 0), width=6)
        stext(d, (W / 2, 515), 'HOW LONG DOES IT SURVIVE?', 50, (255, 255, 255), 0)
    return rgba_layer(f)

def endcard_layer(final=False):
    l1, l2 = ('SEE HOW THE OTHER', '4 ZONES WENT') if final else ('WHERE DOES IT', 'ACTUALLY SURVIVE?')
    def f(d):
        stext(d, (W / 2, 230), l1, fit_size(l1, 980, 120), (255, 255, 255), 10)
        stext(d, (W / 2, 370), l2, fit_size(l2, 980, 112), (255, 225, 40), 10)
        d.rounded_rectangle([140, 470, 940, 565], 48, fill=(255, 225, 40), outline=(0, 0, 0), width=6)
        stext(d, (W / 2, 518), 'FULL VIDEO: ALL 5 ZONES', 54, (0, 0, 0), 0)
    return rgba_layer(f)

def chunks(t0, t1):
    """Group transcript words into caption chunks of <= 3 words, breaking on punctuation and pauses."""
    ws = [w for w in WORDS if t0 - 0.05 <= w[0] < t1 - 0.1]
    out, cur = [], []
    for i, w in enumerate(ws):
        cur.append(w)
        gap = ws[i + 1][0] - w[1] if i + 1 < len(ws) else 9
        if len(cur) >= 3 or re.search(r'[.,?!;:]$', w[2]) or gap > 0.35:
            out.append(cur); cur = []
    if cur: out.append(cur)
    res = []
    for j, c in enumerate(out):
        end = min(out[j + 1][0][0] if j + 1 < len(out) else t1, c[-1][1] + 0.5)
        res.append((c[0][0], end, c))
    return res

_capcache = {}
def caption_layer(chunk, hi):
    key = (tuple((w[0], w[2]) for w in chunk), hi)   # key by content: object ids get reused between shorts
    if key in _capcache: return _capcache[key]
    words = [re.sub(r'^[^\w\'%°-]+|[^\w\'%°?!-]+$', '', w[2]).upper().replace(' -', '-') for w in chunk]
    def f(d):
        size = fit_size(' '.join(words), 960, 110)
        font = F(size); space = font.getlength(' ')
        total = sum(font.getlength(w) for w in words) + space * (len(words) - 1)
        x = W / 2 - total / 2; y = 1560
        for i, w in enumerate(words):
            col = (255, 225, 40) if i == hi else (255, 255, 255)
            d.text((x, y), w, font=font, fill=col, stroke_width=10, stroke_fill=(0, 0, 0), anchor='lm')
            x += font.getlength(w) + space
    _capcache[key] = rgba_layer(f); return _capcache[key]

def background(frame):
    small = cv2.resize(frame, (427, 240), interpolation=cv2.INTER_AREA)
    s = cv2.resize(small, (int(427 * 480 / 240), 480))
    x0 = (s.shape[1] - 270) // 2
    s = cv2.GaussianBlur(s[:, x0:x0 + 270], (0, 0), 6)
    bg = cv2.resize(s, (W, H), interpolation=cv2.INTER_LINEAR)
    return (bg * 0.45).astype(np.uint8)

def make(name, t0, t1, l1, l2):
    dur = t1 - t0; out = os.path.join(HERE, name + '.mp4')
    dec = subprocess.Popen(['ffmpeg', '-v', 'error', '-ss', f'{t0:.3f}', '-t', f'{dur:.3f}', '-i', SRC, '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-'],
                           stdout=subprocess.PIPE, stdin=subprocess.DEVNULL)
    enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                            '-ss', f'{t0:.3f}', '-t', f'{dur:.3f}', '-i', SRC, '-map', '0:v', '-map', '1:a',
                            '-af', f'afade=t=in:d=0.08,afade=t=out:st={dur - 0.25:.3f}:d=0.25',
                            '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '20', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '160k',
                            '-movflags', '+faststart', '-shortest', out], stdin=subprocess.PIPE)
    title, endc = title_layer(l1, l2), endcard_layer(final='amazon' in name)
    caps = chunks(t0, t1) if CAPTIONS else []
    shadow = np.zeros((FH + 24, FW, 3), np.uint8)
    n, ci = 0, 0
    fsz = 1920 * 1080 * 3
    while True:
        buf = dec.stdout.read(fsz)
        if len(buf) < fsz: break
        fr = np.frombuffer(buf, np.uint8).reshape(1080, 1920, 3)
        t = t0 + n / FPS
        cv = background(fr)
        cv[FY - 6:FY + FH + 18] = (cv[FY - 6:FY + FH + 18] * 0.5).astype(np.uint8)    # soft shadow band
        cv[FY:FY + FH] = cv2.resize(fr, (FW, FH), interpolation=cv2.INTER_AREA)
        comp(cv, endc if t > t1 - 2.5 else title)
        while ci < len(caps) and t >= caps[ci][1]: ci += 1
        if ci < len(caps) and caps[ci][0] <= t < caps[ci][1]:
            c = caps[ci][2]; hi = max([i for i, w in enumerate(c) if w[0] <= t] or [0])
            comp(cv, caption_layer(c, hi))
        enc.stdin.write(cv.tobytes()); n += 1
    enc.stdin.close(); enc.wait(); dec.wait()
    print(name, f'{dur:.1f}s', n, 'frames ->', out, flush=True)

if __name__ == '__main__':
    pick = [a for a in sys.argv[1:] if not a.startswith('--')]
    for s in SHORTS:
        if not pick or s[0] in pick: make(*s)
