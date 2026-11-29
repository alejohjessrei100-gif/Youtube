// "Squirrel-Proof Feeder" as DATA. Two scenes: the backyard by day (the whole escalation, one continuous keyed lens whose every
// move lands on a "but" / "so you"), then the same yard at dusk (the string lights, the neighbour, the payoff).
// Squirrels are keyed paths (see `trk`): position, heading, climb/hang pitch, tail, eating, cheeks, expression, a stick or a nut.
import type { FaceState, Pose as BodyPose } from "../inkbeat/char/Character3D";
import { window01 } from "../inkbeat/anim/acting";
import type { Cam } from "../inkbeat/core/rig";
import type { V3 } from "../inkbeat/types";
import { C, keyed, lerpAng, look, smooth, yawTo } from "../crow/shots";
import { NEIGHBOR } from "./cast";
import { BirdS, BREAK_X, DECOY, FENCE_Z, FEED_Y, HANG, NEIGHBOR_P, POLE, POLE_H, SQ0, SqS, Stage, TABLE, WINDOW } from "./world";
import { SECONDS, WORDS } from "./words";

const PI = Math.PI;
const norm = (w: string) => w.toLowerCase().replace(/[^a-z0-9':-]/g, "");
export const W = (word: string, nth = 1) => {
  let k = 0;
  for (const [w, a] of WORDS) if (norm(w) === norm(word) && ++k === nth) return a;
  throw new Error(`word not found: ${word} #${nth}`);
};
const clamp = (v: number, a = 0, b = 1) => Math.min(b, Math.max(a, v));
const lerpV = (a: V3, b: V3, u: number): V3 => [a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u, a[2] + (b[2] - a[2]) * u];
const dist = (a: V3, b: V3) => Math.hypot(a[0] - b[0], a[1] - b[1], a[2] - b[2]);
const h1 = (i: number) => { const x = Math.sin(i * 127.1 + 311.7) * 43758.5453; return x - Math.floor(x); };

export const T = {
  bag: W("bag"), seeds: W("seeds"), feeder1: W("feeder", 1), squirrel: W("squirrel", 1), eats: W("eats"), wire: W("wire", 1), wire2: W("wire", 2),
  slides: W("slides"), zipline: W("zipline"), dome: W("dome", 1), flips: W("flips"), drops: W("drops"), cone: W("cone", 1), throws: W("throws"), grass: W("grass"),
  spinner: W("spinner"), stick: W("stick"), wedges: W("wedges"), climbs2: W("climbs", 2), cage: W("cage"), holes: W("holes"), bird: W("bird", 2),
  armored: W("armored"), eleven: W("eleven"), friends: W("friends"), chew: W("chew"), branch3: W("branch", 3), plant: W("plant"), pole: W("pole"),
  grease: W("grease"), butter: W("butter"), slide1: W("slide", 1), come: W("come"), slide2: W("slide", 2), nothing: W("nothing"), neighborhood: W("neighborhood"),
  stop: W("stop"), fighting: W("fighting"), second: W("second"), yard: W("yard"), peanuts: W("peanuts"), not: W("not"), birds: W("birds"), feedThe: W("feed", 2),
  squirrels: W("squirrels"), add: W("add"), tiny: W("tiny"), table: W("table"), string: W("string"), lights: W("lights"), neighbor: W("neighbor", 1), glaring: W("glaring"),
  window: W("window"), congrats: W("congratulations"), proof: W("squirrel-proof"), fortress: W("fortress"),
};
export const S: Stage = {
  bag: T.bag - 0.1, deflate: T.eats + 0.2, wire: T.wire - 0.4, dome: T.dome - 0.35, flip: T.flips, swap: 15.55, cone: 15.85, stop: 21.2, cage: T.cage - 0.3,
  brk: 30.8, pole: 30.9, butter: T.grease - 0.1, decoy: T.second - 0.25, table: T.tiny - 0.1, lights: T.string - 0.1, flag: T.fortress - 0.35, stick: 19.7,
};
const S2_T0 = T.add - 0.12;

// ------------------------------------------------------------------ squirrel tracks
type Pose = Partial<Omit<SqS, "id" | "p">>;
type K = { t: number; p: V3; o?: Pose; arc?: number; w?: boolean };
type R = { t: number; p: V3; o: Pose; arc: number; w: boolean; cum: number };
const resolve = (keys: K[]): R[] => {
  const out: R[] = [];
  let o: Pose = {}, cum = 0;
  keys.forEach((k, i) => {
    o = { ...o, ...k.o };
    if (i > 0 && k.w) cum += dist(out[i - 1].p, k.p);
    out.push({ t: k.t, p: k.p, o: { ...o }, arc: k.arc ?? 0, w: !!k.w, cum });
  });
  return out;
};
const NUM = ["yaw", "pitch", "roll", "tail", "eat", "arms", "cheeks", "sq", "look", "nod", "s"] as const;
const sample = (R: R[], t: number, id: number): SqS => {
  const f = R[0];
  if (t < f.t) return { ...SQ0, ...f.o, id, p: f.p, vis: false } as SqS;
  let i = 0;
  while (i + 1 < R.length && R[i + 1].t <= t) i++;
  const a = R[i], b = R[i + 1];
  const base = { ...SQ0, ...a.o, id } as SqS;
  if (!b) return { ...base, p: a.p, run: 0 };
  const u = clamp((t - a.t) / (b.t - a.t)), su = smooth(u);
  const p = lerpV(a.p, b.p, b.w ? u : su);
  if (b.arc) p[1] += 4 * b.arc * u * (1 - u);
  const o = { ...base } as Record<string, unknown>;
  for (const k of NUM) {
    const x = (a.o as Record<string, number | undefined>)[k] ?? (SQ0 as unknown as Record<string, number>)[k];
    const y = (b.o as Record<string, number | undefined>)[k] ?? x;
    o[k] = k === "yaw" ? lerpAng(x, y, su) : x + (y - x) * su;
  }
  const run = b.w ? ((a.cum + u * dist(a.p, b.p)) * 2 * PI) / 0.45 : 0;
  return { ...(o as unknown as SqS), p, run };
};
/** two keys that hold one pose from t0 to t1 */
const H = (t0: number, t1: number, p: V3, o: Pose = {}): K[] => [{ t: t0, p, o }, { t: t1, p, o }];
const BX = (x: number, z = 0.04): V3 => [x, 3.85, z];
const trunkR = (y: number) => 0.74 - 0.034 * y;
const trunk = (y: number, phi: number): V3 => [trunkR(y) * Math.sin(phi), y, trunkR(y) * Math.cos(phi)];
const onTrunk = (phi: number): Pose => ({ pitch: -PI / 2, yaw: phi + PI, arms: 1 });
const pole = (y: number, phi: number): V3 => [POLE[0] + 0.13 * Math.sin(phi), y, POLE[2] + 0.13 * Math.cos(phi)];
const onPole = (phi: number): Pose => ({ pitch: -PI / 2, yaw: phi + PI, arms: 1 });
const G = 0.19; // a squirrel's centre height standing on the lawn

// ---- the hero
const hero = (): K[] => [
  ...H(2.8, 3.1, [1.3, 6.2, 0.3], { yaw: 2.0, tail: 0.6, vis: true }),
  { t: 3.55, p: BX(1.1), arc: 1.1, o: { yaw: PI / 2, pitch: 0.45 } },
  { t: 3.66, p: BX(1.1), o: { pitch: 0, sq: 0.25 } },
  { t: 3.8, p: BX(1.18), o: { sq: 0 } },
  { t: 4.4, p: BX(2.3), w: true, o: { eyes: "wide", tail: 0.8 } },
  { t: 4.62, p: [2.92, 3.1, 0.04], arc: 0.1, o: { yaw: -PI / 2, pitch: 0.85, arms: 1, eyes: "closed", tail: 0.5 } },
  ...H(4.62, 5.4, [2.92, 3.1, 0.04], { eat: 1, cheeks: 0.9 }),
  { t: 5.5, p: [2.92, 3.1, 0.04], o: { eat: 0 } },
  { t: 5.9, p: BX(3.05), arc: 0.4, o: { yaw: 0, pitch: 0, arms: 0, eyes: "open", tail: 0.4 } },
  ...H(5.9, 6.5, BX(3.05), {}),
  ...H(6.65, 6.95, BX(3.05), { eyes: "wide" }),
  ...H(7.2, 8.65, BX(3.05), { eyes: "angry" }),
  { t: 8.85, p: [2.6, 3.55, -0.12], arc: 0.15, o: { yaw: 0, pitch: -1.45, arms: 1, eyes: "wide" } },
  { t: 10.3, p: [2.6, 2.84, -0.12], o: { eyes: "wide", tail: 0.9 } },
  { t: 10.5, p: [2.6, 2.77, 0.0], arc: 0.05, o: { yaw: -PI / 2, pitch: 0.7, arms: 1, eyes: "closed" } },
  ...H(10.5, 11.05, [2.6, 2.77, 0.0], { eat: 1, cheeks: 0.8 }),
  { t: 11.15, p: [2.6, 2.77, 0.0], o: { eat: 0 } },
  { t: 11.4, p: BX(3.05), arc: 0.8, o: { yaw: 0, pitch: 0, arms: 0, eyes: "angry", cheeks: 0.2 } },
  ...H(11.4, 12.2, BX(3.05), {}),
  { t: 12.35, p: BX(2.75, 0.1), w: true, o: { yaw: -PI / 2 } },
  { t: 12.75, p: [2.6, 3.28, 0.0], arc: 0.35, o: { yaw: 0, eyes: "open", tail: 0.8 } },
  { t: 12.96, p: [2.6, 3.28, 0.0], o: { arms: 1, eyes: "wide" } },
  { t: 13.236, p: [2.25, 2.95, 0.04], o: { roll: PI / 2 } },
  { t: 13.51, p: [2.6, 3.0, 0.02], o: { roll: PI, eyes: "swirl" } },
  { t: 13.77, p: [2.6, 3.0, 0.02], o: { roll: PI } },
  { t: 14.35, p: [2.6, 2.78, 0.0], arc: 0.3, o: { roll: 2 * PI, eyes: "wide", yaw: -PI / 2, pitch: 0.7 } },
  { t: 14.45, p: [2.6, 2.78, 0.0], o: { eyes: "closed", eat: 1, cheeks: 0.7 } },
  ...H(14.45, 15.15, [2.6, 2.78, 0.0], { eat: 1 }),
  { t: 15.3, p: [2.6, 2.78, 0.0], o: { eat: 0 } },
  { t: 15.65, p: BX(3.05), arc: 0.9, o: { yaw: 0, pitch: 0, arms: 0, eyes: "wide", cheeks: 0 } },
  ...H(15.65, 16.3, BX(3.05), {}),
  { t: 16.5, p: [2.6, 3.5, 0.0], arc: 0.5, o: { eyes: "open", tail: 0.9 } },
  ...H(16.5, 16.62, [2.6, 3.5, 0.0], {}),
  { t: 17.3, p: [1.6, G, 1.2], arc: 2.1, o: { yaw: 0.5, pitch: 0.2, roll: 2 * PI + 4 * PI, eyes: "wide", arms: 1 } },
  { t: 17.4, p: [1.6, G, 1.2], o: { sq: 0.4 } },
  { t: 17.55, p: [1.6, G, 1.2], o: { sq: 0.05, pitch: -0.25, eyes: "swirl", arms: 0, tail: 0.2 } },
  ...H(17.55, 19.1, [1.6, G, 1.2], {}),
  { t: 19.3, p: [1.6, G, 1.2], o: { eyes: "open", pitch: 0 } },
  { t: 19.55, p: [1.3, G, 1.55], w: true, o: { yaw: -0.78 } },
  { t: 19.72, p: [1.14, G, 1.66], o: { stick: true } },
  { t: 20.05, p: [0.85, G, 0.55], w: true, o: { yaw: -2.5, eyes: "angry" } },
  { t: 20.15, p: trunk(0.4, PI / 2), o: onTrunk(PI / 2) },
  { t: 20.6, p: trunk(3.7, PI / 2), w: true },
  { t: 20.8, p: BX(1.2, 0.0), w: true, o: { yaw: PI / 2, pitch: 0, arms: 0 } },
  { t: 20.98, p: BX(2.4, 0.0), w: true },
  { t: 21.12, p: [2.6, 3.5, 0.0], arc: 0.3, o: { arms: 1 } },
  { t: 21.3, p: [2.6, 3.5, 0.0], o: { stick: false, yaw: 0 } },
  { t: 21.6, p: [2.95, 3.2, 0.05], o: { eyes: "wide" } },
  { t: 22.0, p: [2.6, 2.78, 0.0], arc: 0.2, o: { yaw: -PI / 2, pitch: 0.7, eyes: "closed", eat: 1, cheeks: 1 } },
  ...H(22.0, 22.75, [2.6, 2.78, 0.0], { eat: 1 }),
  { t: 22.85, p: [2.6, 2.78, 0.0], o: { eat: 0 } },
  { t: 23.15, p: BX(3.05), arc: 1.0, o: { yaw: 0, pitch: 0, arms: 0, eyes: "wide", cheeks: 0.2 } },
  ...H(23.15, 23.9, BX(3.05), {}),
  { t: 24.05, p: [3.07, 2.55, 0.0], arc: 0.5, o: { yaw: -PI / 2, pitch: -1.2, arms: 1, eyes: "wide", cheeks: 0 } },
  ...H(24.05, 24.6, [3.07, 2.55, 0.0], {}),
  { t: 24.8, p: [3.07, 2.5, 0.0], o: { eyes: "angry", look: -0.35 } },
  ...H(24.8, 25.5, [3.07, 2.5, 0.0], {}),
  { t: 25.9, p: [3.07, 2.45, 0.0], o: { eyes: "sad", look: 0, arms: 0.5 } },
  { t: 26.5, p: [3.07, 1.9, 0.0], o: { eyes: "sad" } },
  ...H(26.5, 28.5, [3.07, 1.9, 0.0], {}),
  { t: 29.0, p: BX(3.72), arc: 1.2, o: { yaw: -PI / 2, pitch: 0, arms: 0, eyes: "angry", look: 0 } },
  ...H(29.2, 30.4, BX(3.72), { eat: 1 }),
  { t: 30.72, p: BX(3.72), o: { eat: 0, eyes: "wide" } },
  { t: 31.3, p: [3.5, G, 1.5], arc: 1.0, o: { yaw: 0, pitch: 0.2, eyes: "wide" } },
  { t: 31.5, p: [3.5, G, 1.5], o: { sq: 0.3 } },
  { t: 31.7, p: [3.5, G, 1.5], o: { sq: 0, pitch: 0, nod: -0.5, arms: 0 } },
  ...H(31.7, 33.5, [3.5, G, 1.5], { nod: -0.5, eyes: "wide" }),
  { t: 33.85, p: pole(0.25, 0.3), w: true, o: { ...onPole(0.3), nod: 0, eyes: "open" } },
  { t: 34.42, p: pole(1.88, 0.3), w: true },
  { t: 34.5, p: pole(1.86, 0.3), o: { eyes: "wide", tail: 0.9 } },
  { t: 34.85, p: pole(0.25, 0.3), o: { eyes: "wide" } },
  { t: 35.2, p: OUT1[0], arc: 0.4, o: { yaw: 0, pitch: 0.2, arms: 0, eyes: "swirl", sq: 0 } },
  { t: 35.33, p: OUT1[0], o: { pitch: 0 } },
  { t: 35.55, p: pole(0.25, 0.3), w: true, o: { ...onPole(0.3), eyes: "open" } },
  { t: 36.0, p: pole(1.88, 0.3), w: true },
  { t: 36.1, p: pole(1.86, 0.3), o: { eyes: "wide" } },
  { t: 36.5, p: pole(0.25, 0.3), o: { eyes: "wide" } },
  { t: 36.85, p: OUT2[0], arc: 0.5, o: { yaw: 0, pitch: 0.2, arms: 0, eyes: "swirl" } },
  { t: 36.98, p: OUT2[0], o: { pitch: -0.2, sq: 0.1 } },
  ...H(36.98, 37.9, OUT2[0], { eyes: "swirl", sq: 0.05 }),
  ...H(38.2, 41.5, OUT2[0], { eyes: "sad", pitch: 0, sq: 0, nod: 0.3 }),
  { t: 41.75, p: OUT2[0], o: { yaw: -PI / 2, nod: 0, eyes: "wide" } },
  { t: 43.1, p: [-4.4, G, 3.45], w: true, o: { yaw: -PI / 2, eyes: "wide", tail: 1 } },
  { t: 43.4, p: [-4.4, G, 3.45], o: { yaw: -0.3, arms: 1 } },
  { t: 44.45, p: [-4.4, G, 3.45], o: { nut: true, eyes: "closed", eat: 1, cheeks: 0.9, arms: 1 } },
  ...H(44.45, 47.6, [-4.4, G, 3.45], { eat: 1, cheeks: 1 }),
  { t: S2_T0 - 0.01, p: [-4.4, G, 3.45], o: { eat: 0 } },
  // dusk: a seat at the picnic table (far bench, facing the lens)
  { t: S2_T0 + 0.01, p: [TABLE[0] - 0.45, 0.42, TABLE[2] - 0.52], o: { yaw: 0, pitch: 0, arms: 1, eyes: "open", nut: true, eat: 0, cheeks: 0.6 } },
  ...H(S2_T0 + 0.01, 52.0, [TABLE[0] - 0.45, 0.42, TABLE[2] - 0.52], { nut: true, eat: 1 }),
  { t: 52.15, p: [TABLE[0] - 0.45, 0.42, TABLE[2] - 0.52], o: { eat: 0, arms: 1, eyes: "closed" } },
  ...H(52.15, 55.9, [TABLE[0] - 0.45, 0.42, TABLE[2] - 0.52], { arms: 1, nut: true, eyes: "closed" }),
];

// ---- the eleven friends
const OUT1: V3[] = [[1.5, G, 1.3], [1.9, G, 1.0], [1.2, G, 1.9], [2.0, G, 1.7]];
const OUT2: V3[] = [[3.8, G, 2.5], [3.5, G, 1.3], [4.3, G, 1.5], [3.4, G, 1.9]];
const friend = (i: number): K[] => {
  const A = 27.55 + 0.08 * i, xf = 4.9 + 0.3 * i, phi = -0.9 + 1.8 * (i / 10), bx = 3.3 - 0.255 * i, bz = i % 2 ? 0.13 : -0.13;
  const base: V3 = [1.15 * Math.sin(phi), G, 1.15 * Math.cos(phi)];
  const yawB = yawTo([xf, 0, FENCE_Z], base);
  const tBr = A + 2.1, tw = tBr + Math.max(0.1, (bx - 0.85) / 4.5);
  const ks: K[] = [
    { t: A - 0.25, p: [xf, 1.35, FENCE_Z - 0.1], o: { yaw: 0, vis: true, eyes: "wide", tail: 0.7 } },
    { t: A, p: [xf, 1.99, FENCE_Z], o: {} },
    { t: A + 0.5, p: [xf - 0.3, G, -4.7], arc: 1.3, o: { pitch: 0.4, yaw: yawB } },
    { t: A + 0.58, p: [xf - 0.3, G, -4.7], o: { pitch: 0, sq: 0.3 } },
    { t: A + 0.68, p: [xf - 0.35, G, -4.6], o: { sq: 0 } },
    { t: A + 1.2, p: base, w: true, o: { yaw: yawB, tail: 1 } },
    { t: A + 1.45, p: trunk(0.5, phi), o: onTrunk(phi) },
    { t: A + 1.85, p: trunk(3.6, phi), w: true },
    { t: tBr, p: BX(0.85, bz), o: { yaw: PI / 2, pitch: 0, arms: 0 } },
    { t: tw, p: BX(bx, bz), w: true, o: { yaw: i % 2 ? PI / 2 : -PI / 2 } },
  ];
  ks.push(...H(tw + 0.01, 30.7, BX(bx, bz), { eat: 1, eyes: "angry" }));
  // leave the branch when it cracks and land around the pole
  const fa = -1.4 + 2.8 * (i / 10), fr = 1.35 + 0.4 * (i % 3);
  const gx = POLE[0] + fr * Math.sin(fa), gz = fr * Math.cos(fa) + 0.2;
  ks.push({ t: 30.72, p: BX(bx, bz), o: { eat: 0, eyes: "wide" } });
  ks.push({ t: 31.25 + 0.02 * i, p: [gx, G, gz], arc: 1.0, o: { yaw: 0, pitch: 0.2, eyes: "wide" } });
  ks.push({ t: 31.45 + 0.02 * i, p: [gx, G, gz], o: { sq: 0.3 } });
  ks.push({ t: 31.65 + 0.02 * i, p: [gx, G, gz], o: { sq: 0, pitch: 0, nod: -0.5 } });
  ks.push({ t: 33.5, p: [gx, G, gz], o: { nod: -0.5 } });
  // sliders: friends 1, 3, 5 go up the pole with the hero (twice); the rest watch
  const slider = i === 0 || i === 2 || i === 4;
  const sphi = [-1.0, 1.5, -2.0][[0, 2, 4].indexOf(i)] ?? 0;
  if (slider) {
    const j = [0, 2, 4].indexOf(i);
    const up = (t0: number, t1: number, t2: number, t3: number, out: V3, first: boolean): K[] => [
      { t: t0, p: pole(0.25 + 0.4 * (j + 1), sphi), w: true, o: { ...onPole(sphi), nod: 0, eyes: "open" } },
      { t: t1, p: pole(1.62 - 0.0 * j, sphi), w: true },
      { t: t2, p: pole(1.56, sphi), o: { eyes: "wide", tail: 0.9 } },
      { t: t3, p: pole(0.25 + 0.4 * (j + 1), sphi), o: { eyes: "wide" } },
      { t: t3 + 0.35, p: out, arc: 0.4, o: { yaw: 0, pitch: 0.2, arms: 0, eyes: "swirl" } },
      { t: t3 + 0.48, p: out, o: { pitch: first ? 0 : -0.2 } },
    ];
    ks.push({ t: 33.78, p: [POLE[0] + (sphi > 0 ? 0.9 : -0.9), G, 0.9], w: true, o: { yaw: yawTo([gx, 0, gz], POLE), nod: 0 } });
    ks.push(...up(33.95, 34.42, 34.5, 34.85, OUT1[j + 1], true));
    ks.push(...up(35.55, 36.0, 36.1, 36.5, OUT2[j + 1], false));
    const out2: V3 = OUT2[j + 1];
    ks.push(...H(36.98, 38.0, out2, { eyes: "swirl" }));
    ks.push(...H(38.3, 41.5, out2, { eyes: "sad", pitch: 0, nod: 0.3 }));
    ks.push({ t: 41.9, p: out2, o: { yaw: -PI / 2, nod: 0, eyes: "wide" } });
    return finishFriend(ks, i, out2);
  }
  ks.push(...H(33.5, 41.5, [gx, G, gz], { eyes: "sad", nod: 0.3 }));
  return finishFriend(ks, i, [gx, G, gz]);
};
const finishFriend = (ks: K[], i: number, from: V3): K[] => {
  const ring: V3 = [DECOY[0] + 1.5 * Math.sin(-1.0 + 2.0 * (i / 10)) + 0.3, G, DECOY[2] + 0.35 + 0.5 * Math.cos(-1.0 + 2.0 * (i / 10)) + 0.12 * (i % 3)];
  const run0 = 42.0 + 0.06 * i;
  ks.push({ t: run0, p: from, o: { yaw: yawTo(from, ring), nod: 0, eyes: "wide" } });
  ks.push({ t: run0 + 1.3, p: ring, w: true, o: { yaw: yawTo(from, ring), tail: 1, eyes: "wide" } });
  ks.push({ t: run0 + 1.55, p: ring, o: { yaw: 0.2 * (h1(i) - 0.5) * 2, arms: 1, nut: i % 3 !== 1, eyes: "closed", eat: 1, cheeks: 0.9 } });
  ks.push(...H(run0 + 1.55, 47.6, ring, { eat: 1, cheeks: 1 }));
  if (i < 5) {
    // dusk: a seat at the table (the far bench, then the ends)
    const seats: V3[] = [[TABLE[0] - 0.15, 0.42, TABLE[2] - 0.52], [TABLE[0] + 0.15, 0.42, TABLE[2] - 0.52], [TABLE[0] + 0.45, 0.42, TABLE[2] - 0.52], [TABLE[0] + 0.78, 0.42, TABLE[2]], [TABLE[0] - 0.78, 0.42, TABLE[2]]];
    const yaws = [0, 0, 0, -PI / 2, PI / 2];
    ks.push({ t: S2_T0 + 0.01, p: seats[i], o: { yaw: yaws[i], pitch: 0, eat: 0, arms: 1, nut: true, eyes: "open", cheeks: 0.6 } });
    ks.push(...H(S2_T0 + 0.01, 52.0, seats[i], { nut: true, eat: 1 }));
    ks.push({ t: 52.15, p: seats[i], o: { eat: 0, arms: 1, eyes: "closed" } });
    ks.push(...H(52.15, 55.9, seats[i], { arms: 1, nut: true, eyes: "closed" }));
  } else {
    // the rest stay at the decoy (some on the platform edge)
    const onPlat: V3 = [DECOY[0] - 0.45 + 0.3 * (i - 5), 1.47, DECOY[2] + 0.2];
    ks.push({ t: S2_T0 + 0.01, p: onPlat, o: { yaw: 0, pitch: 0, eat: 0, arms: 1, nut: true, eyes: "open", cheeks: 0.8 } });
    ks.push(...H(S2_T0 + 0.01, 52.0, onPlat, { nut: true, eat: 1, cheeks: 1 }));
    ks.push({ t: 52.15, p: onPlat, o: { eat: 0, eyes: "closed" } });
    ks.push(...H(52.15, 55.9, onPlat, { arms: 1, nut: true, eyes: "closed" }));
  }
  return ks;
};
const TRACKS: R[][] = [resolve(hero()), ...Array.from({ length: 11 }, (_, i) => resolve(friend(i)))];
export const squirrels = (t: number): SqS[] => TRACKS.map((r, i) => sample(r, t, i));
export const heroAt = (t: number): V3 => sample(TRACKS[0], t, 0).p;

// ------------------------------------------------------------------ the peanut that rolls to the hero (the handoff) + birds
const NUT_A = T.peanuts + 0.05, LIP: V3 = [DECOY[0] + 0.5, 1.34, DECOY[2] + 0.35], FLOOR: V3 = [DECOY[0] + 0.7, 0.07, DECOY[2] + 0.75], HERO_PAW: V3 = [-4.4, 0.1, 3.85];
export const nutAt = (t: number): { p: V3; r: V3 } | undefined => {
  if (t < NUT_A || t >= 44.5) return undefined;
  if (t < NUT_A + 0.5) { const u = (t - NUT_A) / 0.5; return { p: [LIP[0] + (FLOOR[0] - LIP[0]) * u, LIP[1] + (FLOOR[1] - LIP[1]) * u * u, LIP[2] + (FLOOR[2] - LIP[2]) * u], r: [u * 3, 0.4, u] }; }
  const u = clamp((t - NUT_A - 0.5) / (44.4 - NUT_A - 0.5)), e = 1 - (1 - u) * (1 - u);
  return { p: lerpV(FLOOR, HERO_PAW, e), r: [3 + e * 14, 0.4, 1] };
};
const bird = (p: V3, yaw: number, t: number, seed: number, tint = 0): BirdS => {
  const c = Math.sin(t * 1.9 + seed * 2.1);
  return { p, yaw, peck: Math.max(0, c) ** 4, flap: 0, hop: Math.max(0, Math.sin(t * 3.3 + seed)) ** 6 * 0.05, tint };
};
const flyIn = (a: V3, b: V3, t0: number, t1: number, t: number, yaw: number, seed: number, tint = 0): BirdS => {
  const u = clamp((t - t0) / (t1 - t0)), e = u * u * (3 - 2 * u);
  const p = lerpV(a, b, e);
  p[1] += 4 * 0.6 * u * (1 - u);
  return { p, yaw: Math.atan2(b[0] - a[0], b[2] - a[2]), peck: 0, flap: u < 1 && u > 0 ? t * 30 + seed : 0, hop: 0, tint };
};
export const birds = (t: number): BirdS[] => {
  const out: BirdS[] = [];
  out.push(bird([-3.2, 1.97, FENCE_Z], 0.2, t, 1), bird([6.8, 1.97, FENCE_Z], -0.3, t, 2, 1), bird([-9.5, 1.97, FENCE_Z], 0.4, t, 3));
  if (t > 1.9 && t < 2.95) out.push(bird([HANG[0] + 0.16, 2.95, 0.12], -PI / 2, t, 4));
  else if (t >= 2.95 && t < 3.6) out.push(flyIn([HANG[0] + 0.16, 2.95, 0.12], [5.5, 5.0, -2.0], 2.95, 3.6, t, 0, 4));
  if (t > 24.9 && t < 25.4) out.push(flyIn([4.8, 3.2, 0.9], [2.66, FEED_Y - 0.24, 0.05], 24.9, 25.4, t, 0, 5));
  else if (t >= 25.4 && t < 27.85) out.push(bird([2.66, FEED_Y - 0.24, 0.05], PI / 2, t, 5));
  else if (t >= 27.85 && t < 28.5) out.push(flyIn([2.66, FEED_Y - 0.24, 0.05], [7, 5.0, 3.0], 27.85, 28.5, t, 0, 5));
  if (t > 43.7 && t < 44.2) out.push(flyIn([6.5, 3.2, 1.2], [POLE[0] + 0.07, POLE_H + 0.45 - 0.24, 0.05], 43.7, 44.2, t, 0, 6));
  else if (t >= 44.2) out.push(bird([POLE[0] + 0.07, POLE_H + 0.45 - 0.24, 0.05], PI / 2, t, 6));
  if (t > 44.0 && t < 44.5) out.push(flyIn([6.5, 3.6, -0.8], [POLE[0], POLE_H + 0.45 + 0.52, 0], 44.0, 44.5, t, 0, 7, 1));
  else if (t >= 44.5) out.push(bird([POLE[0], POLE_H + 0.45 + 0.52, 0], 0.5, t, 7, 1));
  return out;
};

// ------------------------------------------------------------------ the neighbour at the window
export type NActor = { spec: typeof NEIGHBOR; p: V3; yaw: number; pose: BodyPose; face: FaceState };
const REST: BodyPose = { armL: [14, 10], armLFwd: 10, armR: [14, 10], armRFwd: 10 };
export const neighbor = (t: number): NActor | undefined => {
  if (t < T.neighbor - 0.15) return undefined;
  const lean = smooth((t - (T.neighbor - 0.1)) / 0.5);
  let pose: BodyPose = { ...REST, lean: 6 * lean, headNod: 6 };
  pose = { ...pose, ...look(NEIGHBOR, NEIGHBOR_P, 0, [-1.5, 1.6, 4], 0), armL: [70 * lean, 80], armR: [70 * lean, 80], armLFwd: 20, armRFwd: 20 };
  const face: FaceState = { eyes: "glare", mouth: "frown", brows: "furious" };
  return { spec: NEIGHBOR, p: NEIGHBOR_P, yaw: 0, pose, face };
};

// ------------------------------------------------------------------ cameras
type Win = [number, number, (t: number) => V3];
const withFollow = (base: (t: number) => Cam, wins: Win[]) => (t: number): Cam => {
  const c = base(t);
  let look = c.look as V3;
  for (const [a, b, fn] of wins) {
    const w = window01(t, a, b, 0.25, 0.3);
    if (w > 0) look = lerpV(look, fn(t), w);
  }
  return { ...c, look };
};
const s1Base = keyed([
  [0, C([5.5, 2.4, 9.5], [1.8, 3.2, 0], 50)],
  [0.9, C([5.2, 2.5, 8.2], [2.0, 3.2, 0], 48), "inout"],
  [T.feeder1 - 0.5, C([3.9, 2.8, 4.6], [2.6, 3.0, 0], 42), "inout"],
  [T.squirrel + 0.0, C([5.2, 3.0, 8.8], [1.8, 4.2, 0], 46), "linear"],
  [T.squirrel + 0.55, C([3.6, 3.5, 6.2], [1.5, 4.3, 0], 48), "inout"],
  [4.3, C([3.6, 3.7, 4.2], [2.0, 3.7, 0], 40), "inout"],
  [4.85, C([3.7, 3.2, 2.0], [2.7, 3.1, 0], 34), "inout"],
  [5.6, C([3.8, 3.2, 2.1], [2.8, 3.2, 0], 35), "linear"],
  [T.wire + 0.3, C([4.4, 2.9, 5.4], [2.8, 3.0, 0], 46), "inout"],
  [T.wire2, C([4.3, 2.8, 5.0], [2.7, 3.0, 0], 44), "linear"],
  [T.slides + 0.05, C([1.5, 1.5, 2.8], [2.6, 3.0, 0], 50), "inout"],
  [10.4, C([1.9, 2.0, 2.6], [2.6, 2.75, 0], 44), "linear"],
  [T.dome - 0.1, C([4.2, 3.0, 3.8], [2.6, 3.0, 0], 40), "inout"],
  [12.3, C([4.3, 3.2, 3.6], [2.6, 3.0, 0], 38), "linear"],
  [T.flips + 0.05, C([3.9, 3.4, 2.5], [2.6, 3.0, 0], 34), "inout"],
  [14.3, C([3.9, 3.3, 2.5], [2.6, 2.9, 0], 33), "linear"],
  [14.7, C([3.6, 2.5, 2.5], [2.6, 2.7, 0], 33), "inout"],
  [15.5, C([1.3, 2.9, 3.4], [2.6, 3.0, 0], 40), "inout"],
  [16.3, C([1.2, 3.0, 3.3], [2.6, 3.1, 0], 38), "linear"],
  [16.75, C([0.4, 1.8, 4.6], [2.2, 2.0, 0.6], 54), "inout"],
  [17.6, C([-0.2, 1.1, 3.8], [1.6, 0.5, 1.2], 38), "inout"],
  [19.0, C([-0.3, 1.0, 3.6], [1.5, 0.5, 1.3], 36), "linear"],
  [19.9, C([0.5, 1.2, 3.6], [1.0, 0.8, 1.2], 46), "inout"],
  [20.4, C([2.1, 2.2, 3.7], [0.8, 2.2, 0.3], 52), "inout"],
  [20.95, C([3.1, 3.8, 3.6], [2.2, 3.6, 0], 42), "inout"],
  [21.3, C([3.7, 3.4, 2.3], [2.6, 3.1, 0], 31), "inout"],
  [22.4, C([3.8, 3.2, 2.4], [2.6, 2.9, 0], 32), "linear"],
  [23.1, C([4.6, 2.9, 5.0], [2.6, 2.6, 0], 42), "inout"],
  [24.0, C([4.0, 2.6, 2.1], [2.9, 2.4, 0], 30), "inout"],
  [25.0, C([3.9, 2.55, 2.0], [2.8, 2.3, 0], 28), "linear"],
  [25.6, C([2.2, 2.7, 3.0], [2.75, 2.2, 0], 28), "inout"],
  [27.3, C([2.3, 2.65, 3.1], [2.75, 2.2, 0], 29), "linear"],
  [T.eleven - 0.2, C([-2.2, 2.0, 6.6], [5.2, 1.7, -3.4], 60), "inout"],
  [28.9, C([0.5, 2.0, 7.2], [2.2, 1.6, -1.4], 58), "inout"],
  [29.7, C([4.4, 3.2, 6.6], [1.6, 3.4, 0], 52), "inout"],
  [30.5, C([2.9, 3.3, 3.2], [1.8, 3.7, 0], 34), "inout"],
  [30.9, C([3.7, 2.4, 4.4], [2.4, 2.5, 0], 40), "inout"],
  [32.4, C([4.0, 2.2, 4.6], [2.6, 2.3, 0], 40), "linear"],
  [T.grease + 0.1, C([1.9, 1.4, 2.9], [2.6, 1.6, 0], 40), "inout"],
  [33.9, C([4.3, 1.8, 4.6], [2.6, 1.2, 0.3], 44), "inout"],
  [36.8, C([4.2, 1.7, 4.8], [2.6, 1.1, 0.5], 44), "linear"],
  [37.5, C([1.4, 1.0, 6.2], [3.0, 0.7, 2.0], 44), "inout"],
  [39.6, C([2.4, 0.7, 4.0], [3.2, 0.4, 2.0], 32), "inout"],
  [T.second - 0.6, C([2.5, 0.7, 4.1], [3.3, 0.4, 1.9], 31), "linear"],
  [41.8, C([-0.8, 1.6, 8.6], [-3.4, 1.2, 2.5], 52), "inout"],
  [43.1, C([-0.8, 1.5, 8.6], [-4.6, 0.9, 3.1], 34), "inout"],
  [T.peanuts + 0.2, C([-0.8, 1.5, 8.6], [-4.7, 0.6, 3.1], 20), "inout"],
  [44.35, C([-0.8, 1.5, 8.6], [-4.6, 0.6, 3.1], 19), "linear"],
  [44.95, C([-0.5, 1.5, 8.4], [2.6, 2.4, 0.2], 24), "inout"],
  [46.0, C([-0.4, 1.5, 8.4], [2.6, 2.4, 0.2], 23), "linear"],
  [46.7, C([-0.8, 1.5, 8.6], [-4.6, 0.8, 3.0], 30), "inout"],
  [47.65, C([-0.8, 1.5, 8.6], [-4.7, 0.8, 3.0], 28), "linear"],
]);
const s1Cam = withFollow(s1Base, [
  [3.0, 3.95, (t) => heroAt(t)], [4.0, 5.6, (t) => heroAt(t)], [8.7, 10.5, (t) => heroAt(t)], [16.5, 17.7, (t) => heroAt(t)], [19.5, 21.2, (t) => heroAt(t)],
  [T.eleven + 0.5, 29.6, () => [1.2, 1.6, 0]], [33.8, 36.6, (t) => lerpV([2.6, 1.0, 0.3], heroAt(t), 0.5)], [T.peanuts + 0.15, 44.4, (t) => nutAt(t)?.p ?? HERO_PAW],
]);
const s2Cam = keyed([
  [S2_T0, C([-3.1, 1.2, 7.0], [-6.5, 0.9, 3.0], 44)],
  [T.table + 0.3, C([-4.2, 1.0, 5.4], [-6.9, 0.55, 3.6], 32), "inout"],
  [T.string - 0.1, C([-4.3, 1.0, 5.3], [-6.9, 0.6, 3.5], 33), "linear"],
  [T.string + 0.8, C([-2.4, 0.9, 3.8], [-1.6, 3.6, 0.4], 58), "inout"],
  [T.lights + 0.3, C([-2.5, 0.9, 3.7], [-2.2, 3.4, 0.3], 58), "linear"],
  [T.neighbor + 0.3, C([-4.3, 2.1, -3.1], [WINDOW[0], 2.8, -8.2], 24), "inout"],
  [T.window - 0.5, C([-5.4, 2.4, -3.8], [WINDOW[0], 2.85, -8.3], 19), "inout"],
  [T.congrats - 0.1, C([-5.5, 2.4, -3.9], [WINDOW[0], 2.85, -8.3], 19), "linear"],
]);
const s3Cam = keyed([
  [T.congrats - 0.05, C([-2.5, 4.8, 16.5], [-2.5, 1.5, 0.5], 64)],
  [T.proof - 0.2, C([-1.6, 4.5, 15.2], [-1.8, 1.6, 0.5], 62), "linear"],
  [T.fortress + 0.15, C([5.8, 2.9, 5.6], [2.6, 2.5, 0], 38), "inout"],
  [SECONDS, C([5.6, 2.9, 5.3], [2.6, 2.5, 0], 36), "linear"],
]);

// ------------------------------------------------------------------ scenes
export type Extra = { lights: number };
export type Scene = { id: number; t0: number; mood: string; blur: number; cam: (t: number) => Cam; focus: (t: number) => V3; dip?: boolean };
const sub = (t: number): V3 => {
  if (t < 3.0) return [HANG[0], 3.0, 0];
  if (t < 19.3) return heroAt(t);
  if (t < 19.5) return [1.2, 0.3, 1.5];
  if (t < 22.9) return heroAt(t);
  if (t < 23.9) return [2.6, 2.4, 0];
  if (t < 27.8) return [2.85, 2.35, 0];
  if (t < 31.0) return [1.8, 3.6, 0];
  if (t < 33.7) return [2.6, 2.2, 0];
  if (t < 37.0) return lerpV([2.6, 1.0, 0.3], heroAt(t), 0.4);
  if (t < 41.5) return heroAt(t);
  if (t < 44.45) return nutAt(t)?.p ?? heroAt(t);
  if (t < 46.3) return [2.6, 2.4, 0];
  if (t < S2_T0) return heroAt(t);
  if (t < T.neighbor - 0.2) return [TABLE[0], 0.6, TABLE[2]];
  if (t < T.congrats) return [WINDOW[0], 2.7, -8.5];
  if (t < T.fortress) return [-0.5, 1.2, 1.0];
  return [2.6, 2.5, 0];
};
export const SCENES: Scene[] = [
  { id: 1, t0: 0, mood: "day", blur: 1.0, cam: s1Cam, focus: sub },
  { id: 2, t0: S2_T0, mood: "dusk", blur: 1.0, cam: s2Cam, focus: sub, dip: true },
  { id: 3, t0: T.congrats - 0.05, mood: "dusk", blur: 1.0, cam: s3Cam, focus: sub, dip: true },
];
export const sceneAt = (t: number) => { let s = SCENES[0]; for (const x of SCENES) if (t >= x.t0) s = x; return s; };
export const FEEDER_EVENTS = () => ({
  ...T, ...S, cuts: SCENES.map((s) => s.t0), brk: S.brk, nutA: NUT_A, friendsA: Array.from({ length: 11 }, (_, i) => 27.85 + 0.07 * i), breakX: BREAK_X,
});
export const feederSteps = (): { i: number; t: number }[] => {
  const out: { i: number; t: number }[] = [];
  const prev: (number | undefined)[] = [];
  for (let t = 0; t < SECONDS; t += 1 / 240) {
    TRACKS.forEach((r, i) => {
      const q = sample(r, t, i);
      const ph = q.vis && q.run ? q.run : undefined;
      if (ph !== undefined && prev[i] !== undefined && Math.floor(ph / PI) > Math.floor(prev[i]! / PI)) out.push({ i, t: +t.toFixed(3) });
      prev[i] = ph;
    });
  }
  return out;
};
