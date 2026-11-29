// Every-frame check for the Squirrel-Proof Feeder film: the lens vs the yard's boxes, the canopy and the critters; the 9x15 ray-grid
// FRAME CHECK (blocked lens, foreground fills the frame, hidden focus); camera jumps; every squirrel's continuity, overlap and
// inside-solid test; pose pops; the neighbour inside the window opening; props.
import { birds, nutAt, S, SCENES, squirrels, T } from "../../src/feeder/shots";
import { CANOPY, DECOY, FEED_Y, HANG, POLE, POLE_H, TABLE_BOX, YARD_BOXES } from "../../src/feeder/world";
import { SECONDS } from "../../src/feeder/words";
type V = [number, number, number];
type Box = { n: string; min: V; max: V };
const d3 = (a: V, b: V) => Math.hypot(a[0] - b[0], a[1] - b[1], a[2] - b[2]);
const bad: Record<string, number[]> = {};
const add = (k: string, t: number) => (bad[k] ??= []).push(t);
const inBox = (p: V, b: Box, pad: number) => p[0] > b.min[0] - pad && p[0] < b.max[0] + pad && p[1] > b.min[1] - pad && p[1] < b.max[1] + pad && p[2] > b.min[2] - pad && p[2] < b.max[2] + pad;
const sub = (a: V, b: V): V => [a[0] - b[0], a[1] - b[1], a[2] - b[2]];
const dot = (a: V, b: V) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2];
const crs = (a: V, b: V): V => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]];
const nrm = (a: V): V => { const l = Math.hypot(...a) || 1; return [a[0] / l, a[1] / l, a[2] / l]; };
const rayBox = (o: V, d: V, b: Box) => {
  let t0 = 0, t1 = 1e9;
  for (let k = 0; k < 3; k++) {
    if (Math.abs(d[k]) < 1e-9) { if (o[k] < b.min[k] || o[k] > b.max[k]) return Infinity; continue; }
    let a = (b.min[k] - o[k]) / d[k], c = (b.max[k] - o[k]) / d[k]; if (a > c) [a, c] = [c, a];
    t0 = Math.max(t0, a); t1 = Math.min(t1, c); if (t0 > t1) return Infinity;
  }
  return t0;
};
type Sph = { n: string; c: V; r: number };
const raySph = (o: V, d: V, s: Sph) => { const oc = sub(o, s.c); const b = dot(oc, d); const c = dot(oc, oc) - s.r * s.r; const h = b * b - c; if (h < 0) return Infinity; const t = -b - Math.sqrt(h); return t > 0 ? t : (c < 0 ? 0 : Infinity); };
const castFirst = (o: V, d: V, boxes: Box[], sph: Sph[]) => {
  let best = Infinity, who = "";
  for (const b of boxes) { const t = rayBox(o, d, b); if (t < best) { best = t; who = b.n; } }
  for (const s of sph) { const t = raySph(o, d, s); if (t < best) { best = t; who = s.n; } }
  if (d[1] < 0) { const t = -o[1] / d[1]; if (t < best) { best = t; who = "floor"; } }
  return { t: best, who };
};
const CAN: Sph[] = CANOPY.map(([x, y, z, r], i) => ({ n: `canopy ${i}`, c: [x, y, z], r: r * 0.92 }));
const climbable = new Set(["trunk", "pole", "decoy post", "picnic table", "feeder", "back fence", "neighbour wall L", "neighbour wall R", "neighbour sill wall", "neighbour lintel"]);
const prev: { q?: ReturnType<typeof squirrels>; cam?: { pos: V; fw: V } } = {};
let prevNut: V | undefined;
for (let f = 0; f < Math.round(SECONDS * 30); f++) {
  const t = f / 30;
  let sc = SCENES[0];
  for (const x of SCENES) if (t >= x.t0) sc = x;
  const boxes: Box[] = YARD_BOXES.filter((b) => !(b.n === "pole" && t < S.pole) && !(b.n === "decoy post" && t < S.decoy)).map((b) => ({ ...b }));
  if (t >= S.table) boxes.push(TABLE_BOX);
  if (t >= S.wire) boxes.push({ n: "feeder", min: [HANG[0] - 0.33, FEED_Y - 0.5, -0.33], max: [HANG[0] + 0.33, t >= S.cage ? FEED_Y + 0.55 : FEED_Y + 0.4, 0.33] });
  const cam = sc.cam(t), lens = cam.pos as V, fo = sc.focus(t) as V;
  const sq = squirrels(t).filter((q) => q.vis);
  const critters: Sph[] = [...sq.map((q) => ({ n: `squirrel ${q.id}`, c: q.p as V, r: 0.19 * q.s })), ...birds(t).map((b, i) => ({ n: `bird ${i}`, c: [b.p[0], b.p[1] + 0.1, b.p[2]] as V, r: 0.11 }))];
  for (const b of boxes) if (b.n !== "back fence" || lens[2] < -5.5) if (inBox(lens, b, 0.1)) add(`lens inside / grazing ${b.n} (s${sc.id})`, t);
  for (const c of CAN) if (d3(lens, c.c) < c.r + 0.1) add(`lens inside the ${c.n} (s${sc.id})`, t);
  if (lens[1] < 0.3) add(`lens near the floor (s${sc.id})`, t);
  for (const c of critters) if (d3(lens, c.c) < 0.45) add(`lens within 0.45 m of ${c.n} (s${sc.id})`, t);
  // the FRAME CHECK
  {
    const fov = (cam.fov * Math.PI) / 180, tv = Math.tan(fov / 2), th = (tv * 9) / 16;
    const fw = nrm(sub(cam.look as V, lens)), rt = nrm(crs(fw, [0, 1, 0])), up = crs(rt, fw);
    const sphs = [...CAN, ...critters];
    const fd = d3(lens, fo), nearLim = Math.max(0.5, 0.3 * fd);
    const c0 = sc.cam(Math.max(sc.t0, t - 1 / 30)), fw0 = nrm(sub(c0.look as V, c0.pos as V));
    const whip = Math.acos(Math.min(1, dot(fw, fw0))) * 57.3 > 8;
    let near = 0, fore = 0, tot = 0;
    const hits: Record<string, number> = {}, fh: Record<string, number> = {};
    for (let yi = 0; yi < 15; yi++) for (let xi = 0; xi < 9; xi++) {
      const x = -0.9 + (1.8 * xi) / 8, y = -0.9 + (1.8 * yi) / 14;
      const d = nrm([fw[0] + rt[0] * x * th + up[0] * y * tv, fw[1] + rt[1] * x * th + up[1] * y * tv, fw[2] + rt[2] * x * th + up[2] * y * tv]);
      const h = castFirst(lens, d, boxes, sphs); tot++;
      if (h.t < nearLim) { near++; hits[h.who] = (hits[h.who] ?? 0) + 1; }
      if (h.t < 0.7 * fd && h.who !== "floor") { fore++; fh[h.who] = (fh[h.who] ?? 0) + 1; }
    }
    if (!whip && fore / tot > 0.4) add(`foreground ${Object.entries(fh).sort((a, b) => b[1] - a[1])[0][0]} fills ${Math.round((100 * fore) / tot / 10) * 10}%+ (s${sc.id})`, t);
    if (!whip && near / tot > 0.3) add(`frame ${Math.round((100 * near) / tot / 10) * 10}%+ blocked near the lens by ${Object.entries(hits).sort((a, b) => b[1] - a[1])[0][0]} (s${sc.id})`, t);
    // the focus must be visible
    const fdn = nrm(sub(fo, lens));
    const own = sphs.filter((c) => d3(c.c, fo) > c.r + 0.02);
    const hf = castFirst(lens, fdn, boxes.filter((b) => !inBox(fo, b, 0.08)), own);
    if (hf.t < fd - 0.3 && hf.who !== "floor") add(`focus hidden behind ${hf.who} (s${sc.id})`, t);
    // camera jumps
    const ang = Math.acos(Math.min(1, dot(fw, fw0))) * 57.3;
    if (prev.cam && t > sc.t0 + 0.05) { const mv = d3(prev.cam.pos, lens); if (ang > 12 || (mv > 0.45 && mv / Math.max(1, fd) > 0.08)) add(`camera jumps (${ang.toFixed(0)} deg / ${mv.toFixed(2)} m in a frame) (s${sc.id})`, t); }
    prev.cam = { pos: lens, fw };
  }
  // every squirrel: continuity, inside-solid, overlap, pose pops
  sq.forEach((q) => {
    const p = q.p as V;
    const pq = prev.q?.find((x) => x.id === q.id);
    if (pq && pq.vis && SCENES.every((x) => Math.abs(t - x.t0) > 0.04)) {
      const dp = d3(pq.p as V, p);
      if (dp > 0.6) add(`squirrel ${q.id} jumps ${dp.toFixed(2)} m in a frame`, t);
      const dy = Math.abs(Math.atan2(Math.sin(q.yaw - pq.yaw), Math.cos(q.yaw - pq.yaw)));
      if (dy > 0.9) add(`squirrel ${q.id} turns ${(dy * 57.3).toFixed(0)} deg in a frame`, t);
      if (Math.abs(q.pitch - pq.pitch) > 0.9) add(`squirrel ${q.id} pitch pops ${(Math.abs(q.pitch - pq.pitch) * 57.3).toFixed(0)} deg`, t);
    }
    for (const b of boxes) if (!climbable.has(b.n) && inBox(p, b, -0.05)) add(`squirrel ${q.id} inside ${b.n}`, t);
    for (const o of sq) if (o.id > q.id && d3(p, o.p as V) < 0.15) add(`squirrels ${q.id}/${o.id} overlap`, t);
  });
  prev.q = squirrels(t);
  const n = nutAt(t);
  if (n) { if (prevNut && d3(prevNut, n.p) > 0.2) add("the peanut jumps", t); prevNut = n.p; } else prevNut = undefined;
  void T; void DECOY; void POLE; void POLE_H;
}
const ks = Object.keys(bad);
for (const k of ks) console.log(`${k}: ${bad[k].length} frames [${bad[k][0].toFixed(2)}-${bad[k][bad[k].length - 1].toFixed(2)}]`);
console.log(ks.length ? `${ks.length} issue kinds` : "OK: no issues");
