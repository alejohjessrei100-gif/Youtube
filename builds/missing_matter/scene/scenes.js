// Missing Matter: every frame is built from t = (f-1)/30 alone.
// Seeded random only, no clock, no CSS animation. Cuts and pops come from words.json.
(function () {
'use strict';
const W = 1080, H = 1920, FPS = 30;
const C = {
  magenta: '#ce0b71', violet: '#8921be', indigo: '#4f2bc3', cyan: '#00f6fd', teal: '#14c8af',
  lemon: '#fcf453', yellow: '#f8bc43', orange: '#f17a06', red: '#db0023', mint: '#9decbe',
  skin: '#fcddec', skinD: '#f2b8cf', hair: '#2e0034', pinkL: '#eb2f7f', pinkM: '#ac0085', pinkD: '#490068',
  deep: '#0b0231', title: '#3b0581', crimson: '#bc004c', white: '#ffffff', ink: '#2e0034',
};
const KINDS = {
  space: ['#0b0231', '#210974'], body: ['#19005d', '#cc0076'], night: ['#4997f3', '#0c0335'],
  room: ['#0098a7', '#651970'], sky: ['#3c7bfd', '#00f6fd'], reaction: ['#9104f9', '#dd3bc4'],
  chart: ['#f7f099', '#73fdd3'],
};
const GLOWS = { lemon: C.lemon, orange: C.orange, magenta: C.magenta, cyan: C.cyan, teal: C.teal,
  violet: C.violet, white: '#ffffff', mint: C.mint, pink: C.pinkL, indigo: C.indigo, yellow: C.yellow };

// ---------- maths ----------
function rng(seed) { let a = seed >>> 0; return () => { a |= 0; a = a + 0x6D2B79F5 | 0;
  let t = Math.imul(a ^ a >>> 15, 1 | a); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t;
  return ((t ^ t >>> 14) >>> 0) / 4294967296; }; }
const clamp = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x));
const lerp = (a, b, t) => a + (b - a) * t;
const easeOut = t => 1 - Math.pow(1 - clamp(t), 3);
const easeInOut = t => { t = clamp(t); return t < .5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2; };
const back = t => { t = clamp(t); const c1 = 2.2, c3 = c1 + 1; return 1 + c3 * Math.pow(t - 1, 3) + c1 * Math.pow(t - 1, 2); };
// pop scale with overshoot; 0 before the word's frame (never before)
const popS = (f, pf, dur = 9) => (pf == null || f < pf) ? 0 : back((f - pf) / dur);
const prog = (f, pf, dur = 10) => (pf == null || f < pf) ? 0 : easeOut((f - pf) / dur);
const n2 = v => Math.round(v * 100) / 100;

// ---------- text measuring ----------
const mctx = document.createElement('canvas').getContext('2d');
const mcache = {};
function tw(str, size, weight = 900) {
  const k = str + '|' + size + '|' + weight;
  if (mcache[k] == null) { mctx.font = `${weight} ${size}px Nunito`; mcache[k] = mctx.measureText(str).width; }
  return mcache[k];
}
const esc = s => String(s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;');
function T(x, y, str, size, fill, o = {}) {
  const a = o.anchor || 'middle', w = o.weight || 900;
  const st = o.stroke ? ` stroke="${o.stroke}" stroke-width="${o.sw}" stroke-linejoin="round" paint-order="stroke"` : '';
  const op = o.op != null ? ` opacity="${o.op}"` : '';
  return `<text x="${n2(x)}" y="${n2(y)}" font-family="Nunito" font-weight="${w}" font-size="${size}" text-anchor="${a}" fill="${fill}"${st}${op}>${esc(str)}</text>`;
}

// ---------- per-frame defs ----------
let DEFS = [], UID = 0;
const uid = p => `${p}${++UID}`;
function clipCircle(cx, cy, r) { const id = uid('cc'); DEFS.push(`<clipPath id="${id}"><circle cx="${n2(cx)}" cy="${n2(cy)}" r="${n2(r)}"/></clipPath>`); return id; }
function clipRect(x, y, w, h) { const id = uid('cr'); DEFS.push(`<clipPath id="${id}"><rect x="${n2(x)}" y="${n2(y)}" width="${n2(w)}" height="${n2(h)}"/></clipPath>`); return id; }
function staticDefs() {
  let s = '';
  for (const [k, [a, b]] of Object.entries(KINDS))
    s += `<linearGradient id="bg_${k}" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="${a}"/><stop offset="1" stop-color="${b}"/></linearGradient>`;
  for (const [k, c] of Object.entries(GLOWS))
    s += `<radialGradient id="gl_${k}"><stop offset="0" stop-color="${c}" stop-opacity="1"/><stop offset=".45" stop-color="${c}" stop-opacity=".35"/><stop offset="1" stop-color="${c}" stop-opacity="0"/></radialGradient>`;
  s += `<radialGradient id="vig" cx=".5" cy=".5" r=".72"><stop offset=".55" stop-color="#0b0231" stop-opacity="0"/><stop offset="1" stop-color="#0b0231" stop-opacity=".62"/></radialGradient>`;
  return s;
}
const STATIC_DEFS = staticDefs();

// ---------- extras ----------
const glow = (x, y, r, g, op = 1) => r <= 0 || op <= 0 ? '' : `<circle cx="${n2(x)}" cy="${n2(y)}" r="${n2(r)}" fill="url(#gl_${g})" opacity="${n2(op)}"/>`;
function sparkle(x, y, s, color = '#fff', rot = 0, op = 1) {
  if (s <= 0) return '';
  const p = `M0,${-s} C${s * .14},${-s * .14} ${s * .14},${-s * .14} ${s},0 C${s * .14},${s * .14} ${s * .14},${s * .14} 0,${s} C${-s * .14},${s * .14} ${-s * .14},${s * .14} ${-s},0 C${-s * .14},${-s * .14} ${-s * .14},${-s * .14} 0,${-s}Z`;
  return `<path d="${p}" fill="${color}" opacity="${n2(op)}" transform="translate(${n2(x)},${n2(y)}) rotate(${n2(rot)})"/>`;
}
function starField(seed, n, t, o = {}) {
  const r = rng(seed); let s = '';
  for (let i = 0; i < n; i++) {
    const x = r() * W, y = r() * H, sz = .8 + r() * 2.6, ph = r() * 6.28, sp = .8 + r() * 2;
    const tw_ = .35 + .65 * (.5 + .5 * Math.sin(t * sp + ph));
    s += `<circle cx="${n2(x)}" cy="${n2(y)}" r="${n2(sz)}" fill="#fff" opacity="${n2(tw_ * (o.op || .8))}"/>`;
    if (sz > 3.1) s += sparkle(x, y, sz * 4 * tw_, '#fff', 0, .7 * tw_);
  }
  return s;
}
function sunburst(cx, cy, R, rot, op = 1, n = 16) {
  let s = `<g opacity="${n2(op)}"><circle cx="${n2(cx)}" cy="${n2(cy)}" r="${n2(R)}" fill="${C.magenta}" opacity=".55"/>`;
  for (let i = 0; i < n; i++) {
    const a0 = rot + i * 2 * Math.PI / n, a1 = a0 + Math.PI / n;
    s += `<path d="M${n2(cx)},${n2(cy)} L${n2(cx + R * Math.cos(a0))},${n2(cy + R * Math.sin(a0))} L${n2(cx + R * Math.cos(a1))},${n2(cy + R * Math.sin(a1))}Z" fill="${C.orange}" opacity=".75"/>`;
  }
  s += glow(cx, cy, R * .62, 'lemon', 1) + `<circle cx="${n2(cx)}" cy="${n2(cy)}" r="${n2(R * .16)}" fill="${C.lemon}" opacity=".9"/></g>`;
  return s;
}
function dustPuff(x, y, s, p, seed = 3) {
  if (p <= 0 || p >= 1) return '';
  const r = rng(seed); let o = '';
  for (let i = 0; i < 7; i++) { const a = r() * 6.28, d = s * (20 + 50 * p) * (0.6 + r() * .6);
    o += `<circle cx="${n2(x + Math.cos(a) * d)}" cy="${n2(y + Math.sin(a) * d * .6)}" r="${n2(s * (14 + r() * 10) * (1 - p * .6))}" fill="#fff" opacity="${n2(.55 * (1 - p))}"/>`; }
  return o;
}

// ---------- labels ----------
function pill(x, y, text, color, s, size = 54) {
  if (s <= 0) return '';
  const w = tw(text, size) + size * 1.15, h = size * 1.6;
  return `<g transform="translate(${n2(x)},${n2(y)}) scale(${n2(s)})"><rect x="${n2(-w / 2)}" y="${n2(-h / 2)}" width="${n2(w)}" height="${n2(h)}" rx="${n2(h / 2)}" fill="${color}"/>${T(0, size * .36, text, size, '#fff')}</g>`;
}
function tag(x, y, text, s, size = 46) {
  if (s <= 0) return '';
  const w = tw(text, size) + size * .9, h = size * 1.5;
  return `<g transform="translate(${n2(x)},${n2(y)}) scale(${n2(s)})"><rect x="${n2(-w / 2)}" y="${n2(-h / 2)}" width="${n2(w)}" height="${n2(h)}" rx="14" fill="#fff"/>${T(0, size * .36, text, size, C.ink)}</g>`;
}
function orangeLabel(x, y, main, sub, s, size = 70) {
  if (s <= 0) return '';
  const w = tw(main, size) + size * .9, h = size * 1.35;
  return `<g transform="translate(${n2(x)},${n2(y)}) scale(${n2(s)})"><rect x="${n2(-w / 2)}" y="${n2(-h / 2)}" width="${n2(w)}" height="${n2(h)}" fill="${C.orange}"/>${T(0, size * .36, main, size, '#fff')}` +
    (sub ? T(2, h / 2 + size * .82 + 3, sub, size * .66, C.deep, { op: .45 }) + T(0, h / 2 + size * .82, sub, size * .66, '#fff') : '') + `</g>`;
}
function bubble(x, y, text, s, size = 60, tail = -1) {
  if (s <= 0) return '';
  const w = tw(text, size) + size * 1.2, h = size * 1.75;
  const tx = tail * w * .22;
  return `<g transform="translate(${n2(x)},${n2(y)}) scale(${n2(s)})"><path d="M${n2(tx - 26)},${n2(h / 2 - 4)} L${n2(tx + tail * 10)},${n2(h / 2 + 52)} L${n2(tx + 30)},${n2(h / 2 - 4)}Z" fill="#fff"/><rect x="${n2(-w / 2)}" y="${n2(-h / 2)}" width="${n2(w)}" height="${n2(h)}" rx="${n2(h * .42)}" fill="#fff"/>${T(0, size * .36, text, size, C.ink)}</g>`;
}

// ---------- faces ----------
function objEyes(x, y, s, o = {}) {
  const look = o.look || [0, 0], blink = o.blink || 0, gap = (o.gap || 30) * s, r = 24 * s;
  let out = '';
  for (const sx of [-1, 1]) {
    const ex = x + sx * gap, sy = Math.max(.08, 1 - blink);
    out += `<g transform="translate(${n2(ex)},${n2(y)}) scale(1,${n2(sy)})"><circle r="${n2(r)}" fill="#fff"/><circle cx="${n2(look[0] * 7 * s)}" cy="${n2(look[1] * 7 * s)}" r="${n2(r * (o.iris || .66))}" fill="${C.ink}"/>` +
      sparkle(look[0] * 7 * s - 6 * s, look[1] * 7 * s - 7 * s, 7 * s, '#fff') +
      `<circle cx="${n2(look[0] * 7 * s + 6 * s)}" cy="${n2(look[1] * 7 * s + 6 * s)}" r="${n2(2.6 * s)}" fill="#fff"/></g>`;
  }
  return out;
}
function mouth(x, y, s, mood, col = C.ink) {
  if (mood === 'shocked') return `<ellipse cx="${n2(x)}" cy="${n2(y + 4 * s)}" rx="${n2(9 * s)}" ry="${n2(12 * s)}" fill="${col}"/><ellipse cx="${n2(x)}" cy="${n2(y + 8 * s)}" rx="${n2(5 * s)}" ry="${n2(5 * s)}" fill="${C.red}"/>`;
  if (mood === 'grin') return `<path d="M${n2(x - 16 * s)},${n2(y)} Q${n2(x)},${n2(y + 26 * s)} ${n2(x + 16 * s)},${n2(y)} Z" fill="${col}"/><path d="M${n2(x - 8 * s)},${n2(y + 10 * s)} Q${n2(x)},${n2(y + 18 * s)} ${n2(x + 8 * s)},${n2(y + 10 * s)} Z" fill="${C.red}"/>`;
  if (mood === 'worried') return `<path d="M${n2(x - 11 * s)},${n2(y + 8 * s)} Q${n2(x)},${n2(y - 2 * s)} ${n2(x + 11 * s)},${n2(y + 8 * s)} Q${n2(x)},${n2(y + 3 * s)} ${n2(x - 11 * s)},${n2(y + 8 * s)}Z" fill="${col}"/>`;
  if (mood === 'focus') return `<rect x="${n2(x - 9 * s)}" y="${n2(y + 2 * s)}" width="${n2(18 * s)}" height="${n2(5 * s)}" rx="${n2(2.5 * s)}" fill="${col}"/>`;
  return `<path d="M${n2(x - 12 * s)},${n2(y)} Q${n2(x)},${n2(y + 15 * s)} ${n2(x + 12 * s)},${n2(y)} Q${n2(x)},${n2(y + 7 * s)} ${n2(x - 12 * s)},${n2(y)}Z" fill="${col}"/>`;
}
function objFace(x, y, s, o = {}) {
  return objEyes(x, y, s, o) + mouth(x, y + 40 * s, s, o.mood || 'smile', o.mouthCol || C.ink);
}

// ---------- cast ----------
// person: (x, y) is the head centre; arms in degrees from straight down (positive = outward)
function person(x, y, s, o = {}) {
  const mood = o.mood || 'smile', look = o.look || [0, 0];
  const shirt = o.shirt || C.teal, shirtD = o.shirtD || '#0d8a79', pants = o.pants || C.indigo, pantsD = '#36198f';
  const la = (o.la ?? 18) * Math.PI / 180, ra = (o.ra ?? 18) * Math.PI / 180;
  let g = '';
  // legs
  for (const sx of [-1, 1]) {
    const hx = x + sx * 30 * s;
    g += `<line x1="${n2(hx)}" y1="${n2(y + 245 * s)}" x2="${n2(hx + sx * 6 * s)}" y2="${n2(y + 372 * s)}" stroke="${sx < 0 ? pants : pantsD}" stroke-width="${n2(40 * s)}" stroke-linecap="round"/>`;
    g += `<ellipse cx="${n2(hx + sx * 14 * s)}" cy="${n2(y + 386 * s)}" rx="${n2(30 * s)}" ry="${n2(15 * s)}" fill="${C.ink}"/>`;
  }
  // arms (behind torso edge)
  const arm = (sx, a) => {
    const shx = x + sx * 66 * s, shy = y + 118 * s, L = 138 * s;
    const ex = shx + sx * Math.sin(a) * L, ey = shy + Math.cos(a) * L;
    return `<line x1="${n2(shx)}" y1="${n2(shy)}" x2="${n2(ex)}" y2="${n2(ey)}" stroke="${sx < 0 ? shirt : shirtD}" stroke-width="${n2(34 * s)}" stroke-linecap="round"/><circle cx="${n2(ex)}" cy="${n2(ey)}" r="${n2(19 * s)}" fill="${C.skin}"/>`;
  };
  g += arm(-1, la) + arm(1, ra);
  // torso: base + shadow side
  g += `<path d="M${n2(x - 78 * s)},${n2(y + 96 * s)} Q${n2(x)},${n2(y + 78 * s)} ${n2(x + 78 * s)},${n2(y + 96 * s)} L${n2(x + 66 * s)},${n2(y + 262 * s)} L${n2(x - 66 * s)},${n2(y + 262 * s)}Z" fill="${shirt}"/>`;
  g += `<path d="M${n2(x + 22 * s)},${n2(y + 86 * s)} Q${n2(x + 60 * s)},${n2(y + 88 * s)} ${n2(x + 78 * s)},${n2(y + 96 * s)} L${n2(x + 66 * s)},${n2(y + 262 * s)} L${n2(x + 30 * s)},${n2(y + 262 * s)}Z" fill="${shirtD}"/>`;
  // head: shadow tone, then lit tone
  g += `<circle cx="${n2(x)}" cy="${n2(y)}" r="${n2(74 * s)}" fill="${C.skinD}"/><circle cx="${n2(x - 5 * s)}" cy="${n2(y - 5 * s)}" r="${n2(69 * s)}" fill="${C.skin}"/>`;
  // hair: one dark shape
  g += `<path d="M${n2(x - 76 * s)},${n2(y + 6 * s)} C${n2(x - 84 * s)},${n2(y - 96 * s)} ${n2(x + 84 * s)},${n2(y - 104 * s)} ${n2(x + 77 * s)},${n2(y + 4 * s)} Q${n2(x + 46 * s)},${n2(y - 44 * s)} ${n2(x + 8 * s)},${n2(y - 34 * s)} Q${n2(x - 30 * s)},${n2(y - 52 * s)} ${n2(x - 76 * s)},${n2(y + 6 * s)}Z" fill="${C.hair}"/>`;
  // cheeks
  g += `<circle cx="${n2(x - 44 * s)}" cy="${n2(y + 30 * s)}" r="${n2(13 * s)}" fill="${C.pinkL}" opacity=".35"/><circle cx="${n2(x + 44 * s)}" cy="${n2(y + 30 * s)}" r="${n2(13 * s)}" fill="${C.pinkL}" opacity=".35"/>`;
  // eyes: small black ovals with a white dot
  const big = mood === 'shocked' ? 1.3 : 1, bl = Math.max(.1, 1 - (o.blink || 0));
  for (const sx of [-1, 1]) {
    const ex = x + sx * 27 * s + look[0] * 6 * s, ey = y + 8 * s + look[1] * 5 * s;
    g += `<g transform="translate(${n2(ex)},${n2(ey)}) scale(1,${n2(bl)})"><ellipse rx="${n2(9.5 * s * big)}" ry="${n2(13.5 * s * big)}" fill="#1a0020"/><circle cx="${n2(3 * s)}" cy="${n2(-5 * s)}" r="${n2(3.6 * s)}" fill="#fff"/></g>`;
    if (mood === 'worried' || mood === 'shocked') g += `<rect x="${n2(ex - 13 * s)}" y="${n2(ey - 33 * s - (mood === 'shocked' ? 6 * s : 0))}" width="${n2(26 * s)}" height="${n2(6 * s)}" rx="${n2(3 * s)}" fill="${C.hair}" transform="rotate(${sx * (mood === 'worried' ? -14 : 8)} ${n2(ex)} ${n2(ey - 30 * s)})"/>`;
  }
  // mouth: small red
  if (mood === 'shocked') g += `<ellipse cx="${n2(x)}" cy="${n2(y + 47 * s)}" rx="${n2(11 * s)}" ry="${n2(15 * s)}" fill="${C.red}"/>`;
  else if (mood === 'worried') g += `<path d="M${n2(x - 13 * s)},${n2(y + 50 * s)} Q${n2(x)},${n2(y + 38 * s)} ${n2(x + 13 * s)},${n2(y + 50 * s)} Q${n2(x)},${n2(y + 44 * s)} ${n2(x - 13 * s)},${n2(y + 50 * s)}Z" fill="${C.red}"/>`;
  else if (mood === 'grin') g += `<path d="M${n2(x - 20 * s)},${n2(y + 36 * s)} Q${n2(x)},${n2(y + 66 * s)} ${n2(x + 20 * s)},${n2(y + 36 * s)}Z" fill="${C.red}"/>`;
  else g += `<path d="M${n2(x - 14 * s)},${n2(y + 38 * s)} Q${n2(x)},${n2(y + 56 * s)} ${n2(x + 14 * s)},${n2(y + 38 * s)} Q${n2(x)},${n2(y + 46 * s)} ${n2(x - 14 * s)},${n2(y + 38 * s)}Z" fill="${C.red}"/>`;
  return g;
}
function dog(x, y, s, t, o = {}) {
  const wag = Math.sin(t * 14) * 18;
  let g = '';
  g += `<path d="M${n2(x + 95 * s)},${n2(y + 40 * s)} q${n2(40 * s)},${n2(-30 * s)} ${n2(50 * s)},${n2(-80 * s)}" stroke="${C.orange}" stroke-width="${n2(18 * s)}" stroke-linecap="round" fill="none" transform="rotate(${n2(wag)} ${n2(x + 95 * s)} ${n2(y + 40 * s)})"/>`;
  for (const lx of [-60, -25, 35, 70]) g += `<line x1="${n2(x + lx * s)}" y1="${n2(y + 60 * s)}" x2="${n2(x + lx * s)}" y2="${n2(y + 125 * s)}" stroke="${lx > 0 ? C.orange : C.yellow}" stroke-width="${n2(22 * s)}" stroke-linecap="round"/>`;
  g += `<ellipse cx="${n2(x)}" cy="${n2(y + 40 * s)}" rx="${n2(100 * s)}" ry="${n2(55 * s)}" fill="${C.yellow}"/>`;
  g += `<path d="M${n2(x - 100 * s)},${n2(y + 45 * s)} Q${n2(x)},${n2(y + 120 * s)} ${n2(x + 100 * s)},${n2(y + 45 * s)} Q${n2(x)},${n2(y + 80 * s)} ${n2(x - 100 * s)},${n2(y + 45 * s)}Z" fill="${C.orange}"/>`;
  const hx = x - 92 * s, hy = y - 30 * s;
  g += `<ellipse cx="${n2(hx - 52 * s)}" cy="${n2(hy + 8 * s)}" rx="${n2(20 * s)}" ry="${n2(44 * s)}" fill="${C.hair}" transform="rotate(18 ${n2(hx - 52 * s)} ${n2(hy)})"/>`;
  g += `<circle cx="${n2(hx)}" cy="${n2(hy)}" r="${n2(62 * s)}" fill="${C.orange}"/><circle cx="${n2(hx - 5 * s)}" cy="${n2(hy - 5 * s)}" r="${n2(57 * s)}" fill="${C.yellow}"/>`;
  g += `<ellipse cx="${n2(hx + 52 * s)}" cy="${n2(hy + 8 * s)}" rx="${n2(20 * s)}" ry="${n2(44 * s)}" fill="${C.hair}" transform="rotate(-18 ${n2(hx + 52 * s)} ${n2(hy)})"/>`;
  g += `<ellipse cx="${n2(hx)}" cy="${n2(hy + 28 * s)}" rx="${n2(30 * s)}" ry="${n2(22 * s)}" fill="${C.lemon}"/><ellipse cx="${n2(hx)}" cy="${n2(hy + 16 * s)}" rx="${n2(11 * s)}" ry="${n2(8 * s)}" fill="${C.ink}"/>`;
  g += `<ellipse cx="${n2(hx + 4 * s)}" cy="${n2(hy + 50 * s)}" rx="${n2(9 * s)}" ry="${n2(12 * s)}" fill="${C.pinkL}"/>`;
  for (const sx of [-1, 1]) g += `<ellipse cx="${n2(hx + sx * 22 * s)}" cy="${n2(hy - 14 * s)}" rx="${n2(9 * s)}" ry="${n2(12 * s)}" fill="#1a0020"/><circle cx="${n2(hx + sx * 22 * s + 3 * s)}" cy="${n2(hy - 19 * s)}" r="${n2(3.4 * s)}" fill="#fff"/>`;
  return g;
}
function starChar(x, y, r, o = {}) {
  const pts = [], pr = [];
  for (let i = 0; i < 10; i++) { const a = -Math.PI / 2 + i * Math.PI / 5, rr = i % 2 ? r * .46 : r; pts.push([x + rr * Math.cos(a), y + rr * Math.sin(a)]); }
  const P = pts.map(p => `${n2(p[0])},${n2(p[1])}`).join(' ');
  const right = [[x, y - r], ...pts.slice(1, 6), [x, y + r * .46]].map(p => `${n2(p[0])},${n2(p[1])}`).join(' ');
  return glow(x, y, r * 2, 'yellow', .6) + `<polygon points="${P}" fill="${C.yellow}"/><polygon points="${right}" fill="${C.orange}" opacity=".85"/>` +
    `<ellipse cx="${n2(x - r * .25)}" cy="${n2(y - r * .4)}" rx="${n2(r * .1)}" ry="${n2(r * .18)}" fill="${C.lemon}" transform="rotate(30 ${n2(x - r * .25)} ${n2(y - r * .4)})"/>` +
    objFace(x, y - r * .02, r / 110, { mood: o.mood || 'smile', look: o.look, blink: o.blink });
}
// hero atom with a face. o.half: right half missing; o.t drives electrons
function atom(x, y, s, o = {}) {
  const t = o.t || 0;
  let g = glow(x, y, 330 * s, 'magenta', .55);
  const rings = [-32, 32, 90];
  let orb = '';
  rings.forEach((deg, k) => {
    orb += `<ellipse cx="${n2(x)}" cy="${n2(y)}" rx="${n2(235 * s)}" ry="${n2(78 * s)}" fill="none" stroke="${C.cyan}" stroke-width="${n2(9 * s)}" opacity=".8" transform="rotate(${deg} ${n2(x)} ${n2(y)})"/>`;
  });
  let el = '';
  rings.forEach((deg, k) => {
    const a = t * 1.7 + k * 2.1, rad = deg * Math.PI / 180;
    const ex = 235 * s * Math.cos(a), ey = 78 * s * Math.sin(a);
    const px = x + ex * Math.cos(rad) - ey * Math.sin(rad), py = y + ex * Math.sin(rad) + ey * Math.cos(rad);
    el += glow(px, py, 44 * s, 'cyan', .9) + `<circle cx="${n2(px)}" cy="${n2(py)}" r="${n2(15 * s)}" fill="#fff"/>`;
  });
  const nuc = `<circle cx="${n2(x)}" cy="${n2(y)}" r="${n2(108 * s)}" fill="${C.pinkD}"/><circle cx="${n2(x - 7 * s)}" cy="${n2(y - 7 * s)}" r="${n2(100 * s)}" fill="${C.pinkM}"/><circle cx="${n2(x - 30 * s)}" cy="${n2(y - 32 * s)}" r="${n2(60 * s)}" fill="${C.pinkL}"/>`;
  const fx = o.half ? x - 50 * s : x;
  const face = objFace(fx, y - 10 * s, s * 1.15, { mood: o.mood || 'smile', look: o.look || [0, 0], blink: o.blink || 0, gap: 28 });
  if (o.half) {
    const id = clipRect(0, 0, x + 2, H);
    g += `<g clip-path="url(#${id})">${orb}${nuc}${face}${el}</g>`;
    // the missing half drifting away as faint dots
    const r = rng(77);
    for (let i = 0; i < 46; i++) {
      const a = (r() - .5) * Math.PI, d = r() * 230 * s;
      const bx = x + Math.cos(a) * d, by = y + Math.sin(a) * d * .8;
      const dr = (t * (40 + r() * 60) + r() * 120) % 320;
      const op = .75 * (1 - dr / 320);
      g += `<circle cx="${n2(bx + dr * s)}" cy="${n2(by - dr * .3 * s * (r() - .4))}" r="${n2((4 + r() * 9) * s)}" fill="${[C.pinkL, C.cyan, C.lemon][i % 3]}" opacity="${n2(op)}"/>`;
    }
    g += `<rect x="${n2(x - 3)}" y="${n2(y - 250 * s)}" width="6" height="${n2(500 * s)}" fill="${C.lemon}" opacity=".0"/>`;
  } else {
    g += orb + nuc + face + el;
  }
  return g;
}
// glass jar with glowing dots; level 0..1. o.vanish: {from, p} dots above 'from' shrink by p
function jar(x, yTop, w, h, level, o = {}) {
  const r = rng(o.seed || 11);
  let g = `<rect x="${n2(x - w / 2)}" y="${n2(yTop)}" width="${n2(w)}" height="${n2(h)}" rx="${n2(w * .16)}" fill="#c9fbff" opacity=".16"/>`;
  const cell = 30, cols = Math.floor((w - 28) / cell), rows = Math.floor((h - 30) / cell);
  const cols_ = [C.lemon, C.cyan, C.mint, C.pinkL, '#fff'];
  let dots = '';
  for (let row = 0; row < rows; row++) {
    const frac = (row + .5) / rows;
    for (let c = 0; c < cols; c++) {
      const jx = (r() - .5) * 8, jy = (r() - .5) * 8, col = cols_[Math.floor(r() * cols_.length)];
      if (frac > level) continue;
      let sc = 1;
      if (o.vanish && frac > o.vanish.from) { const k = clamp((o.vanish.p * 1.4) - (rows - row) / rows * .4); sc = 1 - k; if (sc <= .02) continue; }
      const cx = x - w / 2 + 14 + (c + .5) * cell + jx, cy = yTop + h - 14 - (row + .5) * cell + jy;
      dots += `<circle cx="${n2(cx)}" cy="${n2(cy)}" r="${n2(10.5 * sc)}" fill="${col}"/>`;
    }
  }
  if (level > 0) g += glow(x, yTop + h - h * level / 2, Math.max(w, h * level) * .75, 'lemon', .35);
  g += dots;
  if (o.marks !== false) for (let i = 1; i < 10; i++) {
    const my = yTop + h - 14 - (h - 30) * i / 10;
    g += `<rect x="${n2(x + w / 2 - 34)}" y="${n2(my - 2.5)}" width="${i === 5 ? 26 : 16}" height="5" rx="2.5" fill="#fff" opacity=".7"/>`;
  }
  g += `<rect x="${n2(x - w / 2 + 16)}" y="${n2(yTop + 30)}" width="16" height="${n2(h - 70)}" rx="8" fill="#fff" opacity=".3"/>`;
  g += `<rect x="${n2(x - w / 2 - 14)}" y="${n2(yTop - 16)}" width="${n2(w + 28)}" height="34" rx="17" fill="${C.cyan}" opacity=".6"/>`;
  return g;
}
function magnifier(x, y, r, rot = 40, inner = '') {
  const a = rot * Math.PI / 180, hx = x + Math.cos(a) * (r + 14), hy = y + Math.sin(a) * (r + 14);
  const id = clipCircle(x, y, r);
  return `<line x1="${n2(hx)}" y1="${n2(hy)}" x2="${n2(hx + Math.cos(a) * r * 1.35)}" y2="${n2(hy + Math.sin(a) * r * 1.35)}" stroke="${C.ink}" stroke-width="${n2(r * .34)}" stroke-linecap="round"/>` +
    `<line x1="${n2(hx)}" y1="${n2(hy)}" x2="${n2(hx + Math.cos(a) * r * 1.35)}" y2="${n2(hy + Math.sin(a) * r * 1.35)}" stroke="${C.pinkD}" stroke-width="${n2(r * .12)}" stroke-linecap="round" transform="translate(${n2(-r * .05)},${n2(-r * .05)})"/>` +
    `<circle cx="${n2(x)}" cy="${n2(y)}" r="${n2(r + 22)}" fill="${C.indigo}"/><circle cx="${n2(x - 3)}" cy="${n2(y - 3)}" r="${n2(r + 14)}" fill="${C.violet}"/>` +
    `<circle cx="${n2(x)}" cy="${n2(y)}" r="${n2(r)}" fill="#e8fdff" opacity=".22"/><g clip-path="url(#${id})">${inner}</g>` +
    `<path d="M${n2(x - r * .7)},${n2(y - r * .15)} A${n2(r * .72)},${n2(r * .72)} 0 0 1 ${n2(x - r * .1)},${n2(y - r * .7)} L${n2(x - r * .06)},${n2(y - r * .55)} A${n2(r * .58)},${n2(r * .58)} 0 0 0 ${n2(x - r * .55)},${n2(y - r * .1)}Z" fill="#fff" opacity=".55"/>`;
}
function galaxy(x, y, s, rot, o = {}) {
  let g = glow(x, y, 240 * s, o.glow || 'violet', o.glowOp ?? .6);
  const cols = ['#fcddec', C.pinkL, C.violet, C.cyan, C.mint];
  for (let arm = 0; arm < 2; arm++) for (let i = 0; i < 36; i++) {
    const th = i * .21 + arm * Math.PI + rot, rr = (14 + i * 5.4) * s;
    const px = x + rr * Math.cos(th), py = y + rr * Math.sin(th) * .56;
    g += `<circle cx="${n2(px)}" cy="${n2(py)}" r="${n2(Math.max(1.5, (7.5 - i * .15)) * s)}" fill="${cols[(i + arm) % cols.length]}" opacity="${n2(.95 - i * .012)}"/>`;
  }
  g += glow(x, y, 80 * s, 'lemon', 1) + `<ellipse cx="${n2(x)}" cy="${n2(y)}" rx="${n2(30 * s)}" ry="${n2(20 * s)}" fill="${C.lemon}"/><ellipse cx="${n2(x)}" cy="${n2(y)}" rx="${n2(14 * s)}" ry="${n2(10 * s)}" fill="#fff"/>`;
  return g;
}
// a dark map of glowing galaxy dots with gaps; threads 0..1
function cosmicMap(seed, threads, t, o = {}) {
  const r = rng(seed), nodes = [];
  const void_ = o.void || [560, 900, 240];
  let tries = 0;
  while (nodes.length < 54 && tries < 2000) {
    tries++;
    const x = 40 + r() * (W - 80), y = 380 + r() * 1060;
    if (Math.hypot(x - void_[0], y - void_[1]) < void_[2]) continue;
    if (nodes.some(n => Math.hypot(n[0] - x, n[1] - y) < 70)) continue;
    nodes.push([x, y, r()]);
  }
  let g = '';
  if (threads > 0) {
    const used = new Set();
    nodes.forEach((a, i) => {
      const near = nodes.map((b, j) => [Math.hypot(a[0] - b[0], a[1] - b[1]), j]).filter(d => d[1] !== i).sort((p, q) => p[0] - q[0]).slice(0, 3);
      for (const [d, j] of near) {
        const key = i < j ? `${i}-${j}` : `${j}-${i}`;
        if (d > 240 || used.has(key)) continue;
        used.add(key);
        const b = nodes[j], wob = Math.sin(t * 1.3 + i) * 10;
        const mx = (a[0] + b[0]) / 2 + wob, my = (a[1] + b[1]) / 2 - wob;
        const d_ = `M${n2(a[0])},${n2(a[1])} Q${n2(mx)},${n2(my)} ${n2(b[0])},${n2(b[1])}`;
        g += `<path d="${d_}" fill="none" stroke="${C.teal}" stroke-width="22" stroke-linecap="round" opacity="${n2(.16 * threads)}"/>`;
        g += `<path d="${d_}" fill="none" stroke="${C.cyan}" stroke-width="5" stroke-linecap="round" opacity="${n2(.75 * threads)}"/>`;
      }
    });
  }
  nodes.forEach((n, i) => {
    const tw_ = .7 + .3 * Math.sin(t * 2 + i);
    g += glow(n[0], n[1], 34 + n[2] * 30, 'lemon', .55 * tw_) + `<circle cx="${n2(n[0])}" cy="${n2(n[1])}" r="${n2(5 + n[2] * 7)}" fill="${n[2] > .6 ? '#fff' : C.lemon}"/>`;
  });
  return g;
}
function satellite(x, y, s, rot, o = {}) {
  let g = `<g transform="translate(${n2(x)},${n2(y)}) rotate(${n2(rot)})">`;
  for (const sy of [-1, 1]) {
    g += `<rect x="${n2(-28 * s)}" y="${n2(sy > 0 ? 58 * s : -98 * s)}" width="${n2(14 * s)}" height="${n2(40 * s)}" fill="${C.ink}"/>`;
    g += `<rect x="${n2(-115 * s)}" y="${n2(sy > 0 ? 96 * s : -176 * s)}" width="${n2(190 * s)}" height="${n2(80 * s)}" rx="${n2(6 * s)}" fill="${C.teal}"/>`;
    g += `<rect x="${n2(-110 * s)}" y="${n2(sy > 0 ? 100 * s : -172 * s)}" width="${n2(180 * s)}" height="${n2(36 * s)}" rx="${n2(4 * s)}" fill="${C.cyan}"/>`;
    for (let k = 1; k < 4; k++) g += `<rect x="${n2(-115 * s + k * 47.5 * s)}" y="${n2(sy > 0 ? 96 * s : -176 * s)}" width="${n2(4 * s)}" height="${n2(80 * s)}" fill="#0d8a79"/>`;
  }
  g += `<rect x="${n2(-170 * s)}" y="${n2(-62 * s)}" width="${n2(290 * s)}" height="${n2(124 * s)}" rx="${n2(30 * s)}" fill="#33188f"/>`;
  g += `<rect x="${n2(-170 * s)}" y="${n2(-62 * s)}" width="${n2(290 * s)}" height="${n2(96 * s)}" rx="${n2(30 * s)}" fill="${C.indigo}"/>`;
  g += `<rect x="${n2(-150 * s)}" y="${n2(-52 * s)}" width="${n2(250 * s)}" height="${n2(30 * s)}" rx="${n2(15 * s)}" fill="${C.violet}"/>`;
  g += `<rect x="${n2(112 * s)}" y="${n2(-70 * s)}" width="${n2(44 * s)}" height="${n2(140 * s)}" rx="${n2(14 * s)}" fill="${C.ink}"/>`;
  g += `<ellipse cx="${n2(150 * s)}" cy="0" rx="${n2(10 * s)}" ry="${n2(52 * s)}" fill="${C.cyan}" opacity=".85"/>`;
  g += `</g>`;
  // face stays upright on the body
  const fa = rot * Math.PI / 180, fx = x + Math.cos(fa) * -35 * s, fy = y + Math.sin(fa) * -35 * s;
  g += objFace(fx, fy - 12 * s, s * (o.faceS || .95), { mood: o.mood || 'smile', look: o.look || [1, -.3], blink: o.blink || 0, gap: 30, iris: o.iris });
  return g;
}
function quasar(x, y, s, flare = 0, t = 0) {
  const f = 1 + flare * .9;
  let g = glow(x, y, 250 * s * f, 'lemon', .9) + glow(x, y, 120 * s * f, 'white', .9);
  for (const sg of [-1, 1]) {
    const a = -40 * Math.PI / 180, L = 300 * s * f, ww = 22 * s;
    const ex = x + sg * Math.cos(a) * L, ey = y + sg * Math.sin(a) * L;
    const nx = -Math.sin(a) * ww, ny = Math.cos(a) * ww;
    g += `<path d="M${n2(x + nx)},${n2(y + ny)} L${n2(ex)},${n2(ey)} L${n2(x - nx)},${n2(y - ny)}Z" fill="${C.cyan}" opacity=".75"/>`;
  }
  g += `<circle cx="${n2(x)}" cy="${n2(y)}" r="${n2(22 * s * f)}" fill="#fff"/>`;
  for (let i = 0; i < 4; i++) { const a = i * 1.57 + t * .6; g += sparkle(x + Math.cos(a) * 95 * s * f, y + Math.sin(a) * 95 * s * f, (14 + 6 * Math.sin(t * 4 + i)) * s * f, '#fff'); }
  return g;
}
function earth(x, y, r, o = {}) {
  const id = clipCircle(x, y, r);
  let g = glow(x, y, r * 1.6, 'cyan', .5) + `<circle cx="${n2(x)}" cy="${n2(y)}" r="${n2(r)}" fill="#2448c9"/><circle cx="${n2(x - r * .06)}" cy="${n2(y - r * .06)}" r="${n2(r * .94)}" fill="#3c7bfd"/>`;
  g += `<g clip-path="url(#${id})"><ellipse cx="${n2(x - r * .5)}" cy="${n2(y - r * .45)}" rx="${n2(r * .45)}" ry="${n2(r * .3)}" fill="${C.teal}" transform="rotate(-20 ${n2(x)} ${n2(y)})"/><ellipse cx="${n2(x + r * .55)}" cy="${n2(y + r * .35)}" rx="${n2(r * .42)}" ry="${n2(r * .32)}" fill="${C.teal}"/><ellipse cx="${n2(x - r * .35)}" cy="${n2(y + r * .65)}" rx="${n2(r * .3)}" ry="${n2(r * .16)}" fill="${C.mint}"/></g>`;
  g += objFace(x, y - r * .08, r / 140, { mood: o.mood || 'smile', look: o.look || [0, 0], blink: o.blink || 0 });
  return g;
}
function beam(x1, y1, x2, y2, p, w = 40) {
  if (p <= 0) return '';
  const ex = lerp(x1, x2, p), ey = lerp(y1, y2, p);
  return `<line x1="${n2(x1)}" y1="${n2(y1)}" x2="${n2(ex)}" y2="${n2(ey)}" stroke="${C.lemon}" stroke-width="${w}" stroke-linecap="round" opacity=".28"/>` +
    `<line x1="${n2(x1)}" y1="${n2(y1)}" x2="${n2(ex)}" y2="${n2(ey)}" stroke="#fff" stroke-width="${n2(w * .22)}" stroke-linecap="round" opacity=".85"/>` +
    (p < 1 ? glow(ex, ey, w * 2.2, 'white', .9) : '');
}
function gasThread(x1, y1, x2, y2, w, t, op = 1, color = 'teal', phase = 0) {
  if (op <= 0) return '';
  let pts = [];
  const L = Math.hypot(x2 - x1, y2 - y1), nx = -(y2 - y1) / L, ny = (x2 - x1) / L;
  for (let i = 0; i <= 24; i++) {
    const u = i / 24, off = Math.sin(u * 9 + t * 1.6 + phase) * w * .45;
    pts.push(`${n2(lerp(x1, x2, u) + nx * off)},${n2(lerp(y1, y2, u) + ny * off)}`);
  }
  const d = 'M' + pts.join(' L');
  const col = color === 'teal' ? C.teal : C.magenta;
  return `<path d="${d}" fill="none" stroke="${col}" stroke-width="${n2(w * 2.4)}" stroke-linecap="round" opacity="${n2(.18 * op)}"/>` +
    `<path d="${d}" fill="none" stroke="${col}" stroke-width="${n2(w)}" stroke-linecap="round" opacity="${n2(.5 * op)}"/>` +
    `<path d="${d}" fill="none" stroke="${C.mint}" stroke-width="${n2(w * .25)}" stroke-linecap="round" opacity="${n2(.7 * op)}"/>`;
}
const RAINBOW = [C.red, C.orange, C.yellow, C.lemon, C.mint, C.teal, C.cyan, C.indigo, C.violet, C.magenta];
function spectrum(x, y, w, h, lines = []) {
  let g = `<rect x="${n2(x - w / 2 - 16)}" y="${n2(y - h / 2 - 16)}" width="${n2(w + 32)}" height="${n2(h + 32)}" rx="22" fill="${C.deep}" opacity=".7"/>`;
  const bw = w / RAINBOW.length;
  RAINBOW.forEach((c, i) => g += `<rect x="${n2(x - w / 2 + i * bw)}" y="${n2(y - h / 2)}" width="${n2(bw + .6)}" height="${n2(h)}" fill="${c}"/>`);
  for (const ln of lines) if (ln.s > 0) {
    const lx = x - w / 2 + ln.pos * w;
    if (ln.flash > 0) g += glow(lx, y, h * 1.3, 'white', ln.flash);
    g += `<rect x="${n2(lx - 9)}" y="${n2(y - h / 2 * ln.s)}" width="18" height="${n2(h * ln.s)}" fill="${C.deep}"/>`;
  }
  return g;
}
function fingerprint(x, y, r, p) {
  if (p <= 0) return '';
  let g = '';
  for (let i = 0; i < 6; i++) {
    const rr = r * (.25 + i * .15), L = Math.PI * rr * 1.6, on = clamp(p * 1.6 - i * .12) * L;
    g += `<path d="M${n2(x - rr)},${n2(y + rr * .25)} A${n2(rr)},${n2(rr * 1.2)} 0 1 1 ${n2(x + rr * .9)},${n2(y + rr * .5)}" fill="none" stroke="${C.lemon}" stroke-width="9" stroke-linecap="round" stroke-dasharray="${n2(on)} ${n2(L * 2)}"/>`;
  }
  return glow(x, y, r * 1.8, 'lemon', .35 * p) + g;
}
function dish(x, y, s, o = {}) {
  const tilt = o.tilt ?? -24;
  let g = `<line x1="${n2(x - 70 * s)}" y1="${n2(y + 220 * s)}" x2="${n2(x)}" y2="${n2(y + 40 * s)}" stroke="${C.violet}" stroke-width="${n2(26 * s)}" stroke-linecap="round"/><line x1="${n2(x + 70 * s)}" y1="${n2(y + 220 * s)}" x2="${n2(x)}" y2="${n2(y + 40 * s)}" stroke="${C.indigo}" stroke-width="${n2(26 * s)}" stroke-linecap="round"/>`;
  g += `<g transform="rotate(${tilt} ${n2(x)} ${n2(y)})"><path d="M${n2(x - 170 * s)},${n2(y - 20 * s)} Q${n2(x)},${n2(y + 150 * s)} ${n2(x + 170 * s)},${n2(y - 20 * s)}Z" fill="#b8b0ff"/>` +
    `<path d="M${n2(x - 160 * s)},${n2(y - 22 * s)} Q${n2(x)},${n2(y + 128 * s)} ${n2(x + 160 * s)},${n2(y - 22 * s)} Q${n2(x)},${n2(y + 12 * s)} ${n2(x - 160 * s)},${n2(y - 22 * s)}Z" fill="#ece9ff"/>` +
    `<line x1="${n2(x)}" y1="${n2(y + 30 * s)}" x2="${n2(x)}" y2="${n2(y - 150 * s)}" stroke="${C.ink}" stroke-width="${n2(10 * s)}"/><circle cx="${n2(x)}" cy="${n2(y - 158 * s)}" r="${n2(18 * s)}" fill="${C.orange}"/></g>`;
  g += objFace(x, y + 50 * s, s * .8, { mood: o.mood || 'smile', look: o.look || [0, -1], blink: o.blink || 0, gap: 30 });
  return g;
}
function balance(x, y, s, ang, puff = 0, puffY = 0) {
  const a = ang * Math.PI / 180, L = 260 * s;
  const lx = x - Math.cos(a) * L, ly = y - Math.sin(a) * L, rx = x + Math.cos(a) * L, ry = y + Math.sin(a) * L;
  let g = `<rect x="${n2(x - 18 * s)}" y="${n2(y)}" width="${n2(36 * s)}" height="${n2(330 * s)}" fill="${C.orange}"/><rect x="${n2(x - 18 * s)}" y="${n2(y)}" width="${n2(18 * s)}" height="${n2(330 * s)}" fill="${C.yellow}"/>`;
  g += `<rect x="${n2(x - 120 * s)}" y="${n2(y + 320 * s)}" width="${n2(240 * s)}" height="${n2(40 * s)}" rx="${n2(14 * s)}" fill="${C.orange}"/>`;
  g += `<line x1="${n2(lx)}" y1="${n2(ly)}" x2="${n2(rx)}" y2="${n2(ry)}" stroke="${C.yellow}" stroke-width="${n2(24 * s)}" stroke-linecap="round"/><circle cx="${n2(x)}" cy="${n2(y)}" r="${n2(26 * s)}" fill="${C.lemon}"/>`;
  for (const [px, py, k] of [[lx, ly, 0], [rx, ry, 1]]) {
    const pb = py + 150 * s;
    g += `<line x1="${n2(px)}" y1="${n2(py)}" x2="${n2(px - 90 * s)}" y2="${n2(pb)}" stroke="#fff" stroke-width="${n2(5 * s)}" opacity=".8"/><line x1="${n2(px)}" y1="${n2(py)}" x2="${n2(px + 90 * s)}" y2="${n2(pb)}" stroke="#fff" stroke-width="${n2(5 * s)}" opacity=".8"/>`;
    g += `<path d="M${n2(px - 110 * s)},${n2(pb)} Q${n2(px)},${n2(pb + 70 * s)} ${n2(px + 110 * s)},${n2(pb)}Z" fill="${C.orange}"/><path d="M${n2(px - 110 * s)},${n2(pb)} Q${n2(px)},${n2(pb + 40 * s)} ${n2(px + 110 * s)},${n2(pb)}Z" fill="${C.yellow}"/>`;
    if (k === 0 && puff > 0) {
      const r = rng(5), cy = pb - 40 * s - puffY;
      for (let i = 0; i < 9; i++) g += `<circle cx="${n2(px + (r() - .5) * 150 * s)}" cy="${n2(cy + (r() - .5) * 50 * s)}" r="${n2((30 + r() * 26) * s * puff)}" fill="${i % 2 ? C.teal : C.mint}" opacity=".85"/>`;
      g += glow(px, cy, 140 * s * puff, 'teal', .6);
    }
  }
  return g;
}
function flash(x1, y1, x2, y2, p, len = .2, sz = 1) {
  if (p <= 0 || p > 1 + len) return '';
  let g = '';
  const at = u => [lerp(x1, x2, clamp(u)), lerp(y1, y2, clamp(u))];
  [[len, .2, 26], [len * .6, .45, 14], [len * .3, .9, 7]].forEach(([l, op, w]) => {
    const a = at(p - l), b = at(p);
    g += `<line x1="${n2(a[0])}" y1="${n2(a[1])}" x2="${n2(b[0])}" y2="${n2(b[1])}" stroke="${C.cyan}" stroke-width="${n2(w * sz)}" stroke-linecap="round" opacity="${op}"/>`;
  });
  if (p <= 1) { const h = at(p); g += glow(h[0], h[1], 60 * sz, 'cyan', 1) + `<circle cx="${n2(h[0])}" cy="${n2(h[1])}" r="${n2(11 * sz)}" fill="#fff"/>`; }
  return g;
}
function blip(x, y, w, amp, sigma, color = C.cyan) {
  let pts = [];
  for (let i = 0; i <= 120; i++) {
    const dx = -w / 2 + w * i / 120, env = Math.exp(-Math.pow(dx / sigma, 2));
    pts.push(`${n2(x + dx)},${n2(y - amp * env * Math.cos(dx / (sigma * .22)))}`);
  }
  return `<line x1="${n2(x - w / 2)}" y1="${n2(y)}" x2="${n2(x + w / 2)}" y2="${n2(y)}" stroke="#fff" stroke-width="3" opacity=".3"/><path d="M${pts.join(' L')}" fill="none" stroke="${color}" stroke-width="8" stroke-linejoin="round" stroke-linecap="round"/>`;
}
function telescopeTube(x, y, s, o = {}) {
  let g = `<line x1="${n2(x - 50 * s)}" y1="${n2(y + 160 * s)}" x2="${n2(x)}" y2="${n2(y + 30 * s)}" stroke="${C.ink}" stroke-width="${n2(16 * s)}" stroke-linecap="round"/><line x1="${n2(x + 50 * s)}" y1="${n2(y + 160 * s)}" x2="${n2(x)}" y2="${n2(y + 30 * s)}" stroke="${C.ink}" stroke-width="${n2(16 * s)}" stroke-linecap="round"/>`;
  g += `<g transform="rotate(-50 ${n2(x)} ${n2(y)})"><rect x="${n2(x - 120 * s)}" y="${n2(y - 42 * s)}" width="${n2(240 * s)}" height="${n2(84 * s)}" rx="${n2(20 * s)}" fill="#a3003f"/><rect x="${n2(x - 120 * s)}" y="${n2(y - 42 * s)}" width="${n2(240 * s)}" height="${n2(60 * s)}" rx="${n2(20 * s)}" fill="${C.magenta}"/><rect x="${n2(x + 100 * s)}" y="${n2(y - 52 * s)}" width="${n2(40 * s)}" height="${n2(104 * s)}" rx="${n2(12 * s)}" fill="${C.ink}"/></g>`;
  g += objFace(x - 10 * s, y + 10 * s, s * .75, { mood: o.mood || 'smile', look: o.look || [0, -1], blink: o.blink || 0, gap: 28 });
  return g;
}
function boltIcon(x, y, s) {
  if (s <= 0) return '';
  return glow(x, y, 70 * s, 'cyan', .9) + sparkle(x, y, 44 * s, C.cyan) + sparkle(x, y, 20 * s, '#fff');
}

// ---------- timeline ----------
let WORDS = null, SCRIPT = null, SC = [], TOTAL = 0, COUNTER = [];
const wf = i => WORDS[i].frame;
function buildTimeline() {
  SC = SCRIPT.scenes.map(s => ({ id: s.id, kind: s.kind, f0: wf(s.start_word), p: s.pops.map(p => wf(p.word_index)) }));
  SC.forEach((s, k) => { s.f1 = k + 1 < SC.length ? SC[k + 1].f0 : TOTAL + 1; s.dur = (s.f1 - s.f0) / FPS; });
  const P = (id, k) => SC[id - 1].p[k];
  COUNTER = [{ f: P(7, 0), v: '1 out of 10' }, { f: P(9, 0), v: '<2 out of 10' }, { f: P(10, 1), v: '6 out of 10' }, { f: P(22, 1), v: '10 out of 10' }];
}
function cam(content, lt, dur, o = {}) {
  const u = clamp(lt / Math.max(dur, .1));
  const e = o.ease ? easeInOut(u) : u;
  const z = lerp(o.z0 ?? 1, o.z1 ?? 1.06, e), cx = o.cx ?? 540, cy = o.cy ?? 900;
  const dx = lerp(o.x0 || 0, o.x1 || 0, e), dy = lerp(o.y0 || 0, o.y1 || 0, e);
  return `<g transform="translate(${n2(cx + dx)},${n2(cy + dy)}) scale(${n2(z)}) translate(${-cx},${-cy})">${content}</g>`;
}
function counterHUD(f, si) {
  if (si < 7 || si > 22 || !COUNTER.length || f < COUNTER[0].f) return '';
  let k = 0; COUNTER.forEach((c, i) => { if (f >= c.f) k = i; });
  const size = 58, w = tw('10 out of 10', size) + 56, h = 94;
  const s = k === 0 ? popS(f, COUNTER[0].f) : 1 + .14 * Math.sin(Math.PI * clamp((f - COUNTER[k].f) / 9));
  const rp = k > 0 ? easeOut((f - COUNTER[k].f) / 8) : 1;
  const id = clipRect(0, 0, w, h);
  let inner = T(w / 2, h / 2 + size * .36 + (1 - rp) * h, COUNTER[k].v, size, '#fff');
  if (k > 0 && rp < 1) inner += T(w / 2, h / 2 + size * .36 - rp * h, COUNTER[k - 1].v, size, '#fff');
  const done = k === COUNTER.length - 1;
  return `<g transform="translate(56,372) scale(${n2(s)})">` + (done ? glow(w / 2, h / 2, w * .9, 'lemon', .5 * rp) : '') +
    `<rect x="0" y="0" width="${n2(w)}" height="${h}" fill="${C.orange}"/><g clip-path="url(#${id})">${inner}</g>` +
    T(w / 2 + 2, h + 54, 'FOUND', 44, C.deep, { op: .45 }) + T(w / 2, h + 51, 'FOUND', 44, '#fff') + `</g>`;
}

// ---------- scenes ----------
// each: (f, lt, S, t) -> {world, hud}; world goes through the camera, hud does not
const SCENES = {};
SCENES[1] = (f, lt, S, t) => {
  const world = starField(101, 110, t) + sunburst(540, 1060, 760, t * .12, .55) +
    atom(540, 1060, 1.25, { half: true, t, mood: 'shocked', look: [1, 0], blink: 0 });
  const tt = (str, y, size, fill) => T(540, y + 10, str, size, '#4a0f9e') + T(540, y, str, size, fill, { stroke: '#fff', sw: size * .2 });
  const hud = tt('HALF', 520, 190, C.crimson) + tt('of all normal stuff', 610, 78, C.title) + tt('went missing', 700, 92, C.title);
  return { world: cam(world, lt, S.dur, { z0: 1, z1: 1.07, cy: 1060 }), hud };
};
SCENES[2] = (f, lt, S, t) => {
  const wave = Math.sin(t * 9) * 22;
  let w = starField(202, 40, t, { op: .5 });
  w += glow(420, 1000, 360, 'cyan', .35) + person(420, 820, 1.05, { mood: 'grin', ra: 150 + wave, la: 22, look: [.5, 0] });
  const twk = (x, y, n, sd) => { const r = rng(sd); let s = ''; for (let i = 0; i < n; i++) { const px = x + (r() - .5) * 180, py = y + (r() - .5) * 300, ph = r() * 6; s += sparkle(px, py, 10 + 8 * Math.sin(t * 5 + ph), i % 2 ? C.cyan : C.lemon, 0, .9); } return s; };
  w += twk(420, 1000, 12, 3);
  const ds = popS(f, S.p[0]);
  if (ds > 0) w += `<g transform="translate(760,1180) scale(${n2(ds)}) translate(-760,-1180)">${dog(760, 1180, .95, t)}</g>` + twk(740, 1200, 6, 4);
  const ss = popS(f, S.p[1]);
  if (ss > 0) w += `<g transform="translate(770,560) scale(${n2(ss)}) translate(-770,-560)">${starChar(770, 560, 110, { mood: 'grin', look: [-.6, .3] })}</g>` + twk(770, 560, 5, 5);
  return { world: cam(w, lt, S.dur, { z0: 1, z1: 1.07 }), hud: '' };
};
SCENES[3] = (f, lt, S, t) => {
  const bang = 1 + .18 * Math.sin(t * 10) + .6 * Math.max(0, 1 - (f - (S.p[0] ?? 1e9)) / 12) * (f >= S.p[0] ? 1 : 0);
  let w = starField(303, 50, t, { op: .5 }) + sunburst(300, 560, 280 * bang, t * .5, .9, 14) + `<circle cx="300" cy="560" r="${n2(60 * bang)}" fill="#fff"/>`;
  // stream of dots from the burst into the jar mouth
  const r = rng(31);
  for (let i = 0; i < 26; i++) {
    const u = ((t * .9 + i / 26) % 1), x = lerp(330, 680, u), y = lerp(600, 690, u) - Math.sin(u * Math.PI) * 160;
    w += `<circle cx="${n2(x)}" cy="${n2(y + (r() - .5) * 20)}" r="${n2(8 + r() * 6)}" fill="${[C.lemon, C.cyan, C.mint, '#fff'][i % 4]}"/>`;
  }
  const tFill = (S.p[1] - S.f0) || 1;
  const lvl = f < S.p[1] ? .85 * easeOut((f - S.f0) / tFill) : lerp(.85, 1, prog(f, S.p[1], 8));
  w += jar(680, 720, 330, 560, lvl, { seed: 33 });
  const hud = orangeLabel(330, 860, 'Big Bang', 'made this much', popS(f, S.p[0]), 66);
  return { world: cam(w, lt, S.dur, { z0: 1.02, z1: 1.08 }), hud };
};
SCENES[4] = (f, lt, S, t) => {
  const vp = prog(f, S.p[0], 14);
  let w = jar(560, 660, 380, 640, 1, { seed: 33, vanish: { from: .5, p: vp } });
  if (vp > 0 && vp < 1) { const r = rng(44); for (let i = 0; i < 10; i++) w += sparkle(400 + r() * 320, 680 + r() * 300, 20 * (1 - vp), '#fff', 0, 1 - vp); }
  const mood = f >= S.p[0] ? 'shocked' : 'worried';
  w += person(220, 1000, .95, { mood, ra: 120, la: 15, look: [1, -.4], shirt: C.teal });
  w += magnifier(500, 935, 60, 135);
  const hud = pill(560, 520, 'HALF GONE!', C.red, popS(f, S.p[0]), 64);
  return { world: cam(w, lt, S.dur, { z0: 1, z1: 1.06, cy: 960 }), hud };
};
SCENES[5] = (f, lt, S, t) => {
  let w = starField(505, 70, t) + glow(540, 1000, 420, 'violet', .5);
  w += jar(860, 980, 170, 300, .5, { seed: 33, marks: false });
  w += person(470, 860, 1.4, { mood: 'shocked', la: 150, ra: 150, look: [1, -.6] });
  const hud = bubble(540, 470, 'So where did it go?', popS(f, S.p[0], 8), 62, -1);
  return { world: cam(w, lt, S.dur, { z0: 1, z1: 1.16, cy: 900 }), hud };
};
const STARS6 = (() => { const r = rng(606); const a = []; for (let i = 0; i < 12; i++) a.push([90 + i * 80 + (r() - .5) * 30, 600 + r() * 560, 26 + r() * 22]); return a; })();
SCENES[6] = (f, lt, S, t) => {
  let w = starField(606, 90, t);
  const gasOn = prog(f, S.p[1], 14);
  const r = rng(61);
  for (let i = 0; i < 6; i++) { const x = 160 + i * 160 + (r() - .5) * 60, y = 760 + (r() - .5) * 400; w += glow(x, y, 150, i % 2 ? 'teal' : 'pink', .15 + .6 * gasOn); }
  const mx = lerp(110, 980, clamp(lt / S.dur)), my = 860 + Math.sin(lt * 2) * 120;
  STARS6.forEach(([x, y, s], i) => {
    w += glow(x, y, s * 3, 'yellow', .6) + sparkle(x, y, s * (1 + .15 * Math.sin(t * 4 + i)), C.lemon) + sparkle(x, y, s * .45, '#fff');
    if (f >= S.p[0] && x < mx - 40) {
      const crossF = S.f0 + (x - 110 - 40) / (980 - 110) * (S.f1 - S.f0);
      const k = popS(f, Math.max(S.p[0], Math.round(crossF)), 7);
      w += pill(x + 36, y - 46, '✓', '#13a36e', k * .7, 40);
    }
  });
  w += magnifier(mx, my, 120, 45);
  return { world: cam(w, lt, S.dur, { z0: 1.04, z1: 1.0, x0: 0, x1: -20 }), hud: '' };
};
SCENES[7] = (f, lt, S, t) => {
  let w = '';
  const r = rng(71);
  for (let i = 0; i < 9; i++) {
    const u = ((lt * .8 + i / 9) % 1), x = 420 + r() * 240, y = lerp(420, 1180, u);
    if (f < S.p[0] + 10) w += sparkle(x, y, 18, C.lemon, 0, .9);
  }
  const lvl = lerp(0, .1, prog(f, S.p[0], 10));
  w += jar(540, 620, 400, 680, lvl, { seed: 72 });
  return { world: cam(w, lt, S.dur, { z0: 1, z1: 1.05, cy: 960 }), hud: '' };
};
SCENES[8] = (f, lt, S, t) => {
  let w = starField(808, 80, t);
  const halo = prog(f, S.p[0], 16);
  w += glow(430, 880, 260 + 220 * halo, 'teal', .7 * halo) + galaxy(430, 880, 1.3, t * .25, { glow: 'violet' });
  if (halo > 0) { const r = rng(81); for (let i = 0; i < 14; i++) { const a = r() * 6.28, d = 230 + r() * 80; w += `<circle cx="${n2(430 + Math.cos(a) * d)}" cy="${n2(880 + Math.sin(a) * d * .6)}" r="${n2(26 * halo)}" fill="${C.teal}" opacity=".35"/>`; } }
  const grp = prog(f, S.p[1], 14);
  const GX = 1140, GY = 900;
  w += glow(GX, GY, 330 * (.3 + grp), 'magenta', .75 * grp);
  [[-90, -70, .45], [70, -100, .38], [0, 40, .55], [-120, 110, .35], [110, 90, .4], [20, -10, .3]].forEach(([dx, dy, sc], i) => w += galaxy(GX + dx, GY + dy, sc, t * .3 + i, { glowOp: .35 }));
  return { world: cam(w, lt, S.dur, { z0: 1, z1: .98, x0: 0, x1: -470, ease: true }), hud: '' };
};
SCENES[9] = (f, lt, S, t) => {
  let w = '';
  const r = rng(91);
  for (let i = 0; i < 5; i++) { const u = clamp((lt - i * .25) / .7); if (u > 0 && u < 1) w += `<circle cx="${n2(470 + r() * 140)}" cy="${n2(lerp(440, 1150, easeInOut(u)))}" r="11" fill="${C.cyan}"/>`; }
  const lvl = lerp(.1, .18, f < S.p[0] ? easeOut(lt / ((S.p[0] - S.f0) / FPS + .01)) * .6 : lerp(.6, 1, prog(f, S.p[0], 8)));
  w += jar(540, 620, 400, 680, lvl, { seed: 72 });
  return { world: cam(w, lt, S.dur, { z0: 1.05, z1: 1.0, cy: 960 }), hud: '' };
};
SCENES[10] = (f, lt, S, t) => {
  let w = '';
  const xs = [250, 540, 830];
  const startLvl = .18;
  const lvl = f < S.p[1] ? lerp(startLvl, .55, clamp((f - (S.p[0] ?? S.f0)) / ((S.p[1] - S.p[0]) || 1))) * (f >= S.p[0] ? 1 : 0) + (f < S.p[0] ? startLvl : 0) : lerp(.55, .6, prog(f, S.p[1], 6));
  w += jar(540, 470, 300, 520, lvl, { seed: 72 });
  xs.forEach((x, i) => {
    const on = f >= (S.p[0] + i * 5);
    if (on) {
      const r = rng(100 + i);
      w += `<line x1="${x}" y1="1050" x2="540" y2="560" stroke="${C.lemon}" stroke-width="30" stroke-linecap="round" opacity=".22"/>`;
      for (let k = 0; k < 6; k++) { const u = ((t * 1.3 + k / 6 + i * .2) % 1); w += `<circle cx="${n2(lerp(x, 540, u))}" cy="${n2(lerp(1050, 560, u))}" r="${n2(9 + r() * 4)}" fill="${[C.lemon, C.cyan, C.mint][k % 3]}"/>`; }
    }
    const mood = on ? 'grin' : 'smile';
    if (i === 0) w += dish(x, 1100, .55, { mood, tilt: 30, look: [1, -1] });
    if (i === 1) w += telescopeTube(x, 1130, .8, { mood, look: [0, -1] });
    if (i === 2) w += satellite(x, 1130, .55, -125, { mood, look: [-1, -1], faceS: .7 });
    if (on) w += glow(x, 1080, 120, 'lemon', .5 * (1 - clamp((f - S.p[0] - i * 5) / 14)));
  });
  return { world: cam(w, lt, S.dur, { z0: 1, z1: 1.05, cy: 900 }), hud: '' };
};
SCENES[11] = (f, lt, S, t) => {
  let w = cosmicMap(1111, 0, t, { void: [560, 900, 250] });
  const u = easeInOut(clamp(lt / 1.4));
  const mx = lerp(250, 560, u), my = lerp(620, 900, u);
  const q = popS(f, S.p[0], 9), bob = f >= S.p[0] ? Math.sin((f - S.p[0]) / 4) * 10 * Math.max(0, 1 - (f - S.p[0]) / 40) : 0;
  w += magnifier(mx, my, 160, 45, q > 0 ? tag(mx, my + bob, '?', q * 1.4, 70) : '');
  return { world: cam(w, lt, S.dur, { z0: 1, z1: 1.06 }), hud: '' };
};
SCENES[12] = (f, lt, S, t) => {
  const th = .1 + .4 * prog(f, S.p[0], 14) + .5 * prog(f, S.p[1], 14);
  const w = cosmicMap(1111, th, t, { void: [560, 900, 250] }) + (f >= S.p[0] ? glow(560, 900, 260, 'teal', .4 * th) + gasThread(380, 760, 760, 1050, 26, t, th) : '');
  const hud = tag(560, 610, 'super hot gas', popS(f, S.p[0]), 54);
  return { world: cam(w, lt, S.dur, { z0: 1, z1: 1.22, cx: 560, cy: 900 }), hud };
};
SCENES[13] = (f, lt, S, t) => {
  let w = starField(1313, 120, t);
  const fl = prog(f, S.p[1], 8) * (1 - .5 * clamp((f - S.p[1]) / 30));
  w += quasar(900, 620, .7, fl, t);
  const rot = lerp(-40, -22, easeInOut(clamp(lt / 1.6)));
  w += satellite(330, 900, 1.0, rot, { mood: 'smile', look: [1, -.6] });
  const hud = pill(330, 1180, 'X-ray telescope', C.violet, popS(f, S.p[0]), 50);
  return { world: cam(w, lt, S.dur, { z0: 1, z1: 1.06 }), hud };
};
SCENES[14] = (f, lt, S, t) => {
  let w = sunburst(540, 860, 820, t * .1, .35) + glow(540, 860, 420, 'white', .25);
  const r = rng(141);
  for (let i = 0; i < 8; i++) w += sparkle(120 + r() * 840, 420 + r() * 900, 16 + 10 * Math.sin(t * 5 + i), '#fff', 0, .9);
  const strain = Math.sin(t * 30) * 2;
  w += `<rect x="140" y="700" width="800" height="330" rx="110" fill="${C.indigo}"/><rect x="140" y="700" width="800" height="250" rx="110" fill="${C.violet}" opacity=".55"/>`;
  w += objEyes(540 + strain, 860, 3.4, { look: [1, -.2], iris: .74 }) + mouth(540, 975, 3, 'focus', C.ink);
  const n = f < S.p[0] ? 0 : Math.min(18, 1 + Math.floor((f - S.p[0]) / 1.6));
  const hud = (n > 0 ? orangeLabel(540, 1200, String(n), 'DAYS', popS(f, S.p[0]), 110) : '') + pill(560, 610, 'NEW RECORD!', C.red, popS(f, S.p[1], 9), 66);
  return { world: cam(w, lt, S.dur, { z0: 1.06, z1: 1.0, cy: 880 }), hud };
};
SCENES[15] = (f, lt, S, t) => {
  let w = starField(1515, 100, t);
  const Q = [900, 460], E = [240, 1220], X = .45;
  w += gasThread(80, 1000, 1000, 620, 30, t, 1);
  const p = f < S.p[0] ? lerp(0, X, clamp((f - S.f0) / ((S.p[0] - S.f0) || 1))) : f < S.p[1] ? lerp(X, 1, clamp((f - S.p[0]) / ((S.p[1] - S.p[0]) || 1))) : 1;
  w += quasar(Q[0], Q[1], .55, 0, t) + beam(Q[0], Q[1], E[0], E[1], p, 36);
  if (f >= S.p[0]) { const cx = lerp(Q[0], E[0], X), cy = lerp(Q[1], E[1], X); w += glow(cx, cy, 160, 'teal', .8 * (1 - .5 * clamp((f - S.p[0]) / 20))); }
  w += earth(E[0], E[1], 110, { mood: f >= S.p[1] ? 'grin' : 'smile', look: [1, -1] });
  return { world: cam(w, lt, S.dur, { z0: 1, z1: 1.05 }), hud: '' };
};
SCENES[16] = (f, lt, S, t) => {
  let w = starField(1616, 80, t, { op: .6 });
  w += gasThread(540, 600, 540, 920, 34, t, 1) + beam(40, 720, 1040, 720, 1, 34);
  const os = popS(f, S.p[0]);
  if (os > 0) w += `<g transform="translate(540,720) scale(${n2(os)}) translate(-540,-720)">${atom(540, 720, .38, { t, mood: 'grin', look: [0, 1] })}</g>`;
  const LX = .62, ls = prog(f, S.p[1], 8);
  w += spectrum(540, 1080, 880, 140, [{ pos: LX, s: ls }]);
  w += fingerprint(540 - 440 + LX * 880, 1080, 95, prog(f, S.p[2], 22));
  const zc = 540 - 440 + LX * 880;
  const z = f >= S.p[1] ? lerp(1, 1.35, easeInOut(clamp((f - S.p[1]) / 30))) : 1;
  const world = `<g transform="translate(${n2(zc)},1080) scale(${n2(z)}) translate(${n2(-zc)},-1080)">${w}</g>`;
  const hud = tag(540, 1330, 'oxygen was here!', popS(f, S.p[2]), 50);
  return { world: cam(world, lt, S.dur, { z0: 1, z1: 1.02 }), hud };
};
SCENES[17] = (f, lt, S, t) => {
  let w = starField(1717, 90, t);
  w += gasThread(330, 580, 330, 920, 30, t, 1) + gasThread(1000, 580, 1000, 920, 30, t, 1, 'teal', 2);
  w += beam(-200, 740, 1400, 740, 1, 34);
  w += atom(330, 740, .3, { t, mood: 'grin' });
  const s2 = popS(f, S.p[1]);
  if (s2 > 0) w += `<g transform="translate(1000,740) scale(${n2(s2)}) translate(-1000,-740)">${atom(1000, 740, .3, { t, mood: 'grin' })}</g>`;
  const fl = f >= S.p[0] ? Math.max(0, 1 - (f - S.p[0]) / 14) : 0;
  w += spectrum(660, 1110, 880, 130, [{ pos: .38, s: 1, flash: fl }, { pos: .78, s: prog(f, S.p[1], 8) }]);
  const hud = pill(780, 520, 'x2', '#13a36e', popS(f, S.p[1]), 70);
  return { world: cam(w, lt, S.dur, { z0: 1, z1: 1.0, x0: 0, x1: -180, ease: true }), hud };
};
SCENES[18] = (f, lt, S, t) => {
  let w = starField(1818, 130, t) + glow(540, 1050, 480, 'indigo', .6);
  const awake = f >= S.p[0];
  const bl = awake ? clamp(1 - (f - S.p[0]) / 6) : .85;
  w += dish(540, 1000, 1.4, { mood: awake ? 'grin' : 'smile', blink: bl, look: [0, -1] });
  if (!awake) w += T(700, 760 - (lt * 30) % 60, 'z', 60, '#fff', { op: .7 }) + T(760, 700 - (lt * 30) % 60, 'z', 44, '#fff', { op: .5 });
  const hud = orangeLabel(560, 620, '2020', null, popS(f, S.p[0]), 96);
  return { world: cam(w, lt, S.dur, { z0: 1, z1: 1.06 }), hud };
};
SCENES[19] = (f, lt, S, t) => {
  const land = S.p[0] + 9;
  const fallU = clamp((f - S.p[0]) / 9);
  const puffY = (1 - easeInOut(fallU)) * 420;
  let ang = 0;
  if (f >= land) { const k = (f - land) / FPS; ang = -14 * (1 - Math.exp(-k * 6) * Math.cos(k * 18)); }
  let w = glow(540, 900, 460, 'white', .2) + balance(540, 820, 1.2, ang, f >= S.p[0] ? 1 : 0, puffY);
  if (f >= land) w += dustPuff(540 - 312, 1000, 1.2, clamp((f - land) / 14));
  const hud = pill(560, 610, 'NEW WAY!', '#13a36e', popS(f, S.p[1]), 70);
  return { world: cam(w, lt, S.dur, { z0: 1, z1: 1.05 }), hud };
};
const GAL20 = [[180, 480, .45], [880, 430, .5], [600, 640, .35], [330, 760, .3]];
SCENES[20] = (f, lt, S, t) => {
  let w = starField(2020, 120, t);
  GAL20.forEach(([x, y, s], i) => w += galaxy(x, y, s, t * .3 + i, { glowOp: .45 }));
  w += dish(540, 1180, .95, { mood: f >= S.p[0] ? 'grin' : 'smile', look: [0, -1] });
  if (f >= S.p[0]) for (let k = 0; k < 6; k++) {
    const g = GAL20[k % 4], start = S.p[0] + k * 11, p = (f - start) / 16;
    w += flash(g[0], g[1], 540, 1060, p, .3, 1.1);
  }
  const hud = tag(300, 1000, 'radio flashes', popS(f, S.p[0]), 52);
  return { world: cam(w, lt, S.dur, { z0: 1, z1: 1.05 }), hud };
};
SCENES[21] = (f, lt, S, t) => {
  let w = '';
  w += glow(270, 760, 90, 'teal', .7) + `<circle cx="270" cy="760" r="40" fill="${C.teal}" opacity=".5"/>`;
  const r = rng(211);
  for (let i = 0; i < 16; i++) w += `<circle cx="${n2(810 + (r() - .5) * 360)}" cy="${n2(760 + (r() - .5) * 260)}" r="${n2(50 + r() * 50)}" fill="${i % 2 ? C.teal : C.mint}" opacity=".32"/>`;
  w += glow(810, 760, 300, 'teal', .7);
  const p = (f - S.p[0]) / 24;
  w += flash(270, 650, 270, 1080, p, .25, 1) + flash(810, 650, 810, 1080, p, .25, 1);
  const arrived = f >= S.p[0] + 24;
  const spread = prog(f, S.p[1], 18);
  if (arrived) {
    w += blip(270, 1230, 420, 90, 26, C.cyan);
    w += blip(810, 1230, 420, lerp(90, 40, spread), lerp(26, 120, spread), C.cyan);
  }
  w += `<rect x="538" y="560" width="4" height="860" fill="#fff" opacity=".9"/>`;
  const hud = tag(270, 600, 'a little gas', 1, 44) + tag(810, 600, 'lots of gas', 1, 44);
  return { world: cam(w, lt, S.dur, { z0: 1, z1: 1.03 }), hud };
};
SCENES[22] = (f, lt, S, t) => {
  let w = sunburst(540, 1000, 820, t * .2, .85);
  const lvl = f < S.p[1] ? .6 : lerp(.6, 1, prog(f, S.p[1], 14));
  w += jar(540, 740, 340, 540, lvl, { seed: 72 });
  for (let k = 0; k < 6; k++) w += boltIcon(190 + k * 140, 600, popS(f, S.p[0] + k * 4, 7) * .9);
  if (f >= S.p[2]) { const r = rng(221); const u = clamp((f - S.p[2]) / 24); for (let i = 0; i < 18; i++) { const a = r() * 6.28, d = 120 + u * (250 + r() * 200); w += sparkle(540 + Math.cos(a) * d, 1000 + Math.sin(a) * d, 26 * (1 - u), i % 2 ? C.lemon : '#fff'); } }
  return { world: cam(w, lt, S.dur, { z0: 1, z1: 1.06, cy: 1000 }), hud: '' };
};
SCENES[23] = (f, lt, S, t) => {
  const th = prog(f, S.p[0], 18);
  let w = starField(101, 110, t) + (th > 0 ? cosmicMap(2323, th, t, { void: [540, 1060, 330] }) : '') + sunburst(540, 1060, 760, t * .12, .55);
  const wink = f >= S.p[0] && f < S.p[0] + 10 ? 1 : 0;
  w += atom(540, 1060, 1.25, { t, mood: 'grin', look: [0, 0], blink: wink * .9 });
  const z = f < S.p[0] ? 1.07 : lerp(1.07, 1.0, easeInOut((f - S.p[0]) / 40));
  return { world: `<g transform="translate(540,1060) scale(${n2(z)}) translate(-540,-1060)">${w}</g>`, hud: '' };
};

// ---------- frame ----------
function sceneAt(f) { let k = 0; SC.forEach((s, i) => { if (f >= s.f0) k = i; }); return k; }
function renderFrame(f) {
  DEFS = []; UID = 0;
  const t = (f - 1) / FPS, k = sceneAt(f), S = SC[k], lt = (f - S.f0) / FPS;
  const out = SCENES[S.id](f, lt, S, t);
  const hud = out.hud + counterHUD(f, S.id);
  let flashOv = '';
  if (S.id === 22 && f >= S.p[2] && f < S.p[2] + 2) flashOv = `<rect width="${W}" height="${H}" fill="#fff"/>`;
  const svg = `<svg xmlns="http://www.w3.org/2000/svg" width="${W}" height="${H}" viewBox="0 0 ${W} ${H}"><defs>${STATIC_DEFS}${DEFS.join('')}</defs>` +
    `<rect width="${W}" height="${H}" fill="url(#bg_${S.kind})"/>${out.world}${hud}<rect width="${W}" height="${H}" fill="url(#vig)"/>${flashOv}</svg>`;
  document.getElementById('stage').innerHTML = svg;
  return { scene: S.id, f };
}

async function init() {
  const [w, s, rep] = await Promise.all(['../words.json', '../script.json', '../qa/voice_report.json'].map(u => fetch(u).then(r => r.json())));
  WORDS = w; SCRIPT = s; TOTAL = Math.round(rep.duration * FPS);
  await document.fonts.load('900 100px Nunito');
  await document.fonts.load('600 52px Nunito');
  await document.fonts.ready;
  buildTimeline();
  window.TOTAL_FRAMES = TOTAL;
  window.SCENE_TIMELINE = SC;
  window.renderFrame = renderFrame;
  renderFrame(1);
  window.ready = true;
}
init();
})();
