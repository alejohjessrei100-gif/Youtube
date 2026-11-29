// "Squirrel-Proof Feeder" places and parts. One backyard, built to grow: an oak with the feeder branch, a back fence, the
// neighbour's house with a window, our porch, a garden full of clutter. The feeder rig builds in stage by stage (every part
// drops in with a squash and a dust puff, never a bare pop): bag, wire feeder, dome, spinning cone, steel cage, the broken branch,
// the greased pole, the decoy feeder with its sign, the picnic table, the string lights, the flag. Squirrels and birds are code-built.
import React from "react";
import * as THREE from "three";
import { Tuft } from "../gull/world";
import { boxG, coneG, coreMat, cylG, Label, M, sphG, torG } from "../inkbeat/core/kit";
import type { V3 } from "../inkbeat/types";
import { FUR } from "./cast";

export type Box = { n: string; min: V3; max: V3 };
const PI = Math.PI;
export const h1 = (i: number) => { const x = Math.sin(i * 127.1 + 311.7) * 43758.5453; return x - Math.floor(x); };
const clamp = (v: number, a = 0, b = 1) => Math.min(b, Math.max(a, v));

// ------------------------------------------------------------------ layout (metres, origin = the oak's base)
export const FENCE_Z = -6.2;
export const BRANCH_Y = 3.5;
export const HANG: V3 = [2.6, 3.5, 0];
export const POLE: V3 = [2.6, 0, 0];
export const POLE_H = 2.0;
export const DECOY: V3 = [-5.6, 0, 2.2];
export const TABLE: V3 = [-7.0, 0, 3.6];
export const WINDOW: V3 = [-6.5, 2.9, -8.2];
export const NEIGHBOR_P: V3 = [-6.5, 1.25, -8.75];
export const BREAK_X = 1.8;

/** the moments the rig changes (seconds), set in shots.ts */
export type Stage = { bag: number; deflate: number; wire: number; dome: number; flip: number; swap: number; cone: number; stop: number; cage: number; brk: number; pole: number; butter: number; decoy: number; table: number; lights: number; flag: number; stick: number };

// ------------------------------------------------------------------ build-in
const Puff: React.FC<{ k: number; r?: number }> = ({ k, r = 0.5 }) => (k < 0 || k > 0.55 ? null : (
  <group>
    {Array.from({ length: 7 }, (_, i) => {
      const a = (i / 7) * PI * 2 + 0.4, d = r * (0.35 + 1.5 * k);
      return <mesh key={i} geometry={sphG(0.11 + 0.12 * k, 8)} position={[Math.cos(a) * d, 0.08 + 0.25 * k, Math.sin(a) * d]} material={coreMat("#f4ecd8", 0.9, 0.55 * (1 - k / 0.55))} userData={{ outline: false }} />;
    })}
  </group>
));
/** a part that DROPS in: falls from `from` m above in 0.3 s, squashes, settles, with a dust puff at its base. Gone after t1. */
export const Drop: React.FC<{ t: number; t0: number; t1?: number; from?: number; dust?: boolean; r?: number; children: React.ReactNode }> = ({ t, t0, t1, from = 1.4, dust = true, r = 0.5, children }) => {
  if (t < t0 || (t1 !== undefined && t >= t1)) return null;
  const u = clamp((t - t0) / 0.3), k = t - t0 - 0.3;
  const y = from * (1 - u * u);
  const s = k > 0 ? Math.exp(-k * 9) * Math.cos(k * 26) * 0.16 : 0;
  return (
    <group>
      <group position={[0, y, 0]} scale={[1 + s * 0.8, 1 - s, 1 + s * 0.8]}>{children}</group>
      {dust ? <Puff k={k} r={r} /> : null}
    </group>
  );
};

// ------------------------------------------------------------------ the squirrel
export type SqEyes = "open" | "wide" | "angry" | "swirl" | "closed" | "sad";
export type SqS = { p: V3; yaw: number; pitch: number; roll: number; run: number; tail: number; eat: number; arms: number; eyes: SqEyes; cheeks: number; stick: boolean; nut: boolean; sq: number; look: number; nod: number; s: number; vis: boolean; id: number };
export const SQ0: Omit<SqS, "id"> = { p: [0, 0, 0], yaw: 0, pitch: 0, roll: 0, run: 0, tail: 0.4, eat: 0, arms: 0, eyes: "open", cheeks: 0, stick: false, nut: false, sq: 0, look: 0, nod: 0, s: 1, vis: true };
/** body length about 0.36 m x s; forward = +z, up = +y (pitch -PI/2 = head up the trunk, +PI/2 = head down) */
export const Squirrel: React.FC<{ q: SqS; t: number }> = ({ q, t }) => {
  if (!q.vis) return null;
  const f = FUR[q.id % FUR.length];
  const run = q.run, bob = q.run ? Math.abs(Math.cos(run)) * 0.09 : 0;
  const wag = Math.sin(t * 3.1 + q.id) * (0.1 + 0.25 * q.tail);
  const blink = (Math.sin(t * 1.7 + q.id * 2.3) > 0.985 ? 1 : 0) * (q.eyes === "open" ? 1 : 0);
  const nod = q.nod + 0.22 * Math.sin(t * 17 + q.id) * q.eat - 0.12 * q.eat;
  const eye = (side: number) => {
    const x = side * 0.155;
    if (q.eyes === "closed" || blink) return <M g={boxG(0.14, 0.025, 0.02)} c="#2a1e18" p={[x, 0.1, 0.33]} cast={false} />;
    if (q.eyes === "swirl") return <mesh geometry={torG(0.065, 0.016)} position={[x, 0.1, 0.35]} rotation={[0, 0, t * 9 * side]} material={coreMat("#2a1e18", 0.5)} />;
    const w = q.eyes === "wide" ? 0.135 : 0.105;
    return (
      <group position={[x, 0.1, 0.27]}>
        <M g={sphG(w, 12)} c="#fffaf0" cast={false} />
        <M g={sphG(w * 0.52, 10)} c="#1a120e" p={[side * 0.01, q.eyes === "sad" ? -0.015 : 0, w * 0.82]} cast={false} />
        {q.eyes === "angry" ? <M g={boxG(0.17, 0.035, 0.03)} c="#2a1e18" p={[side * -0.01, w * 0.95, w * 0.5]} r={[0, 0, side * 0.5]} cast={false} /> : null}
        {q.eyes === "sad" ? <M g={boxG(0.15, 0.03, 0.03)} c="#2a1e18" p={[0, w * 1.1, w * 0.5]} r={[0, 0, side * -0.35]} cast={false} /> : null}
      </group>
    );
  };
  const arm = (side: number) => {
    const swing = q.run ? Math.sin(run + (side > 0 ? PI : 0)) * 0.9 : 0;
    const a = -q.arms * 2.3 + swing;
    return (
      <group position={[side * 0.3, 0.06, 0.38]} rotation={[a, 0, side * 0.12]}>
        <M g={cylG(0.07, 0.06, 0.34, 8)} c={f.fur} p={[0, -0.17, 0]} cast={false} />
        <M g={sphG(0.085, 8)} c={f.belly} p={[0, -0.36, 0.02]} cast={false} />
      </group>
    );
  };
  const leg = (side: number) => {
    const swing = q.run ? Math.sin(run + (side > 0 ? 0 : PI) + 0.8) * 0.9 : 0;
    return (
      <group position={[side * 0.3, -0.3, -0.22]} rotation={[swing, 0, 0]}>
        <M g={sphG(0.2, 10)} c={f.fur} s={[0.7, 1, 1.25]} cast={false} />
        <M g={sphG(0.12, 8)} c={f.belly} s={[0.8, 0.5, 1.6]} p={[0, -0.2, 0.17]} cast={false} />
      </group>
    );
  };
  return (
    <group position={q.p} rotation={[q.pitch, q.yaw, q.roll]} rotation-order="YXZ" scale={0.36 * q.s}>
      <group position={[0, bob, 0]} scale={[1 + q.sq * 0.4, 1 - q.sq, 1 + q.sq * 0.4]}>
        <M g={sphG(0.5, 18)} c={f.fur} s={[0.78, 0.82, 1.05]} />
        <M g={sphG(0.42, 14)} c={f.belly} s={[0.7, 0.78, 0.92]} p={[0, -0.1, 0.12]} cast={false} />
        <group position={[0, 0.34, 0.62]} rotation={[nod, q.look, 0]}>
          <M g={sphG(0.36, 16)} c={f.fur} />
          {[-1, 1].map((s) => <M key={s} g={sphG(0.15, 10)} c={f.belly} s={1 + 0.9 * q.cheeks} p={[s * (0.2 + 0.05 * q.cheeks), -0.08, 0.12]} cast={false} />)}
          <M g={sphG(0.14, 10)} c={f.belly} p={[0, -0.08, 0.3]} cast={false} />
          <M g={sphG(0.05, 8)} c="#2a1e1e" p={[0, -0.03, 0.43]} cast={false} />
          {[-1, 1].map((s) => <M key={s} g={boxG(0.05, 0.08, 0.02)} c="#fffaf0" p={[s * 0.03, -0.17, 0.4]} cast={false} />)}
          {eye(-1)}{eye(1)}
          {[-1, 1].map((s) => (
            <group key={s} position={[s * 0.21, 0.36, -0.02]} rotation={[0, 0, s * -0.25]}>
              <M g={coneG(0.1, 0.24, 8)} c={f.fur} cast={false} />
              <M g={coneG(0.06, 0.16, 8)} c="#e8a8a0" p={[0, -0.02, 0.05]} cast={false} />
            </group>
          ))}
          {q.stick ? (
            <group position={[0, -0.14, 0.4]} rotation={[0, 0, PI / 2]}>
              <M g={cylG(0.03, 0.035, 1.05, 6)} c="#6a4a2c" tex="wood" cast={false} />
              <M g={cylG(0.018, 0.022, 0.3, 5)} c="#6a4a2c" p={[0.12, 0.3, 0]} r={[0, 0, 0.7]} cast={false} />
            </group>
          ) : null}
          {q.nut ? (
            <group position={[0, -0.13, 0.43]}>
              <M g={sphG(0.075, 8)} c="#e8cf9a" p={[0, 0, -0.04]} s={[1, 0.9, 1.1]} cast={false} />
              <M g={sphG(0.07, 8)} c="#dcc088" p={[0, 0, 0.05]} s={[1, 0.9, 1.1]} cast={false} />
            </group>
          ) : null}
        </group>
        {arm(-1)}{arm(1)}{leg(-1)}{leg(1)}
        <group position={[0, 0.05, -0.55]} rotation={[-0.75 - 0.35 * q.tail, 0, wag]}>
          <M g={sphG(0.3, 12)} c={f.tail} s={[0.8, 1.9, 0.8]} p={[0, 0.45, -0.05]} cast={false} />
          <group position={[0, 0.85, -0.05]} rotation={[-0.55, 0, wag * 0.6]}>
            <M g={sphG(0.27, 12)} c={f.tail} s={[0.78, 1.5, 0.78]} p={[0, 0.35, 0]} cast={false} />
            <M g={sphG(0.2, 10)} c={f.belly} s={[0.8, 1, 0.8]} p={[0, 0.7, 0]} cast={false} />
          </group>
        </group>
      </group>
    </group>
  );
};

// ------------------------------------------------------------------ a small bird (hop, peck, flap)
export type BirdS = { p: V3; yaw: number; peck: number; flap: number; hop: number; tint?: number };
export const Bird: React.FC<{ b: BirdS; t: number }> = ({ b }) => {
  const body = b.tint === 1 ? "#d85a38" : "#3a7ac8", belly = b.tint === 1 ? "#f0d8b0" : "#f4d84a";
  const pk = b.peck * 0.45, fl = Math.sin(b.flap) * b.flap > 0 ? 0.9 * Math.sin(b.flap * 12) : 0;
  return (
    <group position={[b.p[0], b.p[1] + b.hop, b.p[2]]} rotation={[0, b.yaw, 0]} scale={1.15}>
      <M g={sphG(0.11, 10)} c={body} s={[0.95, 0.9, 1.25]} p={[0, 0.12, 0]} r={[pk * 0.4, 0, 0]} cast={false} />
      <M g={sphG(0.09, 10)} c={belly} s={[0.9, 0.8, 1.1]} p={[0, 0.1, 0.03]} cast={false} />
      <group position={[0, 0.2 - 0.07 * pk, 0.1 + 0.05 * pk]}>
        <M g={sphG(0.075, 10)} c={body} cast={false} />
        <M g={coneG(0.022, 0.07, 6)} c="#e8a030" p={[0, -0.01, 0.09]} r={[PI / 2, 0, 0]} cast={false} />
        {[-1, 1].map((s) => <M key={s} g={sphG(0.016, 6)} c="#1a120e" p={[s * 0.045, 0.02, 0.055]} cast={false} />)}
      </group>
      <M g={sphG(0.06, 8)} c={body} s={[0.7, 0.3, 1.9]} p={[0, 0.1, -0.17]} r={[0.25, 0, 0]} cast={false} />
      {[-1, 1].map((s) => <M key={s} g={sphG(0.08, 8)} c={body} s={[0.22, 0.55, 1.1]} p={[s * 0.1, 0.13, -0.01]} r={[0, 0, s * (0.15 + fl)]} cast={false} />)}
      {[-1, 1].map((s) => <M key={s} g={cylG(0.007, 0.007, 0.07, 4)} c="#8a5a30" p={[s * 0.03, 0.03, 0]} cast={false} />)}
    </group>
  );
};

// ------------------------------------------------------------------ the oak, branch, feeder rig
export const CANOPY: [number, number, number, number][] = [[0, 6.9, 0, 2.0], [-1.6, 6.2, 0.4, 1.5], [1.7, 6.4, -0.3, 1.6], [0.2, 7.9, 0.2, 1.3], [-1.3, 7.4, -0.6, 1.2], [2.9, 6.3, 0.9, 1.0], [-2.4, 5.9, -0.2, 1.1]];
const DOME_G = new THREE.SphereGeometry(0.36, 22, 10, 0, PI * 2, 0, PI / 2);
const Oak: React.FC<{ t: number; S: Stage }> = ({ t, S }) => {
  const sway = Math.sin(t * 0.9) * 0.012;
  // the outer branch swings down about the break after the chewing
  const bt = t - S.brk;
  const ang = bt < 0 ? 0 : bt < 0.7 ? 1.25 * (bt / 0.7) ** 2 : 1.25 + 0.06 * Math.exp(-(bt - 0.7) * 5) * Math.sin((bt - 0.7) * 12);
  const chew = clamp((t - (S.brk - 1.6)) / 1.4);
  return (
    <group>
      <M g={cylG(0.42, 0.62, 5.6, 14)} c="#6a4a32" tex="wood" ts={2} p={[0, 2.8, 0]} />
      <M g={cylG(0.72, 0.9, 0.5, 14)} c="#5a3e2a" tex="wood" p={[0, 0.2, 0]} />
      {[[-0.6, 0, 0.5], [0.55, 0, 0.5], [0.1, 0, -0.75]].map(([x, y, z], i) => <M key={i} g={cylG(0.14, 0.2, 1.2, 8)} c="#5a3e2a" tex="wood" p={[x, y + 0.1, z]} r={[z * 0.9, 0, -x * 0.9]} />)}
      <group rotation={[0, 0, sway]}>
        {CANOPY.map(([x, y, z, r], i) => (
          <M key={i} g={sphG(r, 14)} c={i % 2 ? "#3c7a3c" : "#4a8a44"} p={[x, y, z]} />
        ))}
      </group>
      {/* the feeder branch: stub to the break, then the outer part (hinged at the break) */}
      <M g={cylG(0.17, 0.2, BREAK_X + 0.3, 10)} c="#6a4a32" tex="wood" p={[(BREAK_X + 0.3) / 2 + 0.3, BRANCH_Y, 0]} r={[0, 0, PI / 2]} />
      {chew > 0 ? <M g={boxG(0.12, 0.28 * chew, 0.34)} c="#d8b880" p={[BREAK_X, BRANCH_Y + 0.12, 0]} cast={false} /> : null}
      <group position={[BREAK_X, BRANCH_Y, 0]} rotation={[0, 0, -ang]}>
        <M g={cylG(0.1, 0.13, 2.2, 10)} c="#6a4a32" tex="wood" p={[1.1, 0, 0]} r={[0, 0, PI / 2]} />
        <M g={sphG(0.12, 8)} c="#5a8a3a" p={[2.0, 0.1, 0]} />
        <M g={coneG(0.1, 0.34, 8)} c="#c8a070" p={[0.0, 0.02, 0]} r={[0, 0, PI / 2]} />
      </group>
    </group>
  );
};

/** the tube feeder with seeds, perch ring and a roof, centred on its axis (origin = the top of the tube) */
const Tube: React.FC<{ seeds?: number }> = ({ seeds = 1 }) => (
  <group>
    <M g={cylG(0.13, 0.13, 0.62, 14, true)} c="#d8e8f0" cast={false} side={THREE.DoubleSide} />
    <M g={cylG(0.115, 0.115, 0.5 * seeds + 0.02, 12)} c="#c8a050" p={[0, -0.3 + 0.25 * seeds - 0.02, 0]} cast={false} />
    <M g={cylG(0.15, 0.15, 0.04, 14)} c="#4a6a8a" tex="metal" p={[0, 0.32, 0]} />
    <M g={cylG(0.15, 0.15, 0.05, 14)} c="#4a6a8a" tex="metal" p={[0, -0.33, 0]} />
    <M g={cylG(0.012, 0.012, 0.34, 5)} c="#8a5a30" p={[0.2, -0.22, 0]} r={[0, 0, PI / 2]} />
    <M g={torG(0.18, 0.012)} c="#8a5a30" p={[0, -0.26, 0]} r={[PI / 2, 0, 0]} />
  </group>
);
export const FEED_Y = 2.25;
export const PERCH_R = 0.27;
export const Stick: React.FC<{ p: V3; r: V3; len?: number }> = ({ p, r, len = 0.75 }) => (
  <group position={p} rotation={r}>
    <M g={cylG(0.025, 0.03, len, 6)} c="#6a4a2c" tex="wood" cast={false} />
    <M g={cylG(0.014, 0.018, 0.24, 5)} c="#6a4a2c" p={[0.1, len * 0.22, 0]} r={[0, 0, 0.8]} cast={false} />
  </group>
);
export const Nut: React.FC<{ p: V3; r: V3 }> = ({ p, r }) => (
  <group position={p} rotation={r}>
    <M g={sphG(0.075, 8)} c="#e8cf9a" s={[1, 0.9, 1.15]} p={[0, 0, -0.045]} cast={false} />
    <M g={sphG(0.07, 8)} c="#dcc088" s={[1, 0.9, 1.15]} p={[0, 0, 0.05]} cast={false} />
  </group>
);
export const FeederRig: React.FC<{ t: number; S: Stage }> = ({ t, S }) => {
  const hx = HANG[0], hy = HANG[1];
  const dropT = S.brk + 0.2, restT = S.brk + 0.65;
  const fallU = clamp((t - dropT) / (restT - dropT));
  const restY = POLE_H + 0.45;
  const fy = t < dropT ? FEED_Y : t >= restT ? restY : FEED_Y + (restY - FEED_Y) * fallU * fallU;
  const swing = 0.03 * Math.sin(t * 2.2);
  const k = t - restT;
  const land = k > 0 && k < 0.6 ? Math.exp(-k * 8) * Math.cos(k * 30) * 0.08 : 0;
  const bagDef = clamp((t - S.deflate) / 0.9);
  const spin = t < S.cone ? 0 : t < S.stop ? 9 * (t - S.cone) : 9 * (S.stop - S.cone) + 9 * 0.17 * (1 - Math.pow(1 - clamp((t - S.stop) / 0.35), 2));
  const cy = fy + land; // the tube centre now
  const dk = t - S.swap; // the dome falls to the lawn when the cone replaces it
  return (
    <group>
      {/* the first bag */}
      <Drop t={t} t0={S.bag} t1={S.wire + 0.1} from={1.6} r={0.4}>
        <group position={[hx, hy, 0]} rotation={[0, 0, 0.04 * Math.sin(t * 2)]}>
          <M g={cylG(0.014, 0.014, 0.4, 5)} c="#a8864a" p={[0, -0.2, 0]} />
          <group position={[0, -0.62 + 0.1 * bagDef, 0]} scale={[1 - 0.25 * bagDef, 1 - 0.7 * bagDef, 1 - 0.25 * bagDef]}>
            <M g={sphG(0.24, 14)} c="#c8a468" tex="fabric" s={[1, 1.1, 1]} />
            <M g={cylG(0.05, 0.1, 0.12, 10)} c="#c8a468" tex="fabric" p={[0, 0.25, 0]} />
            <M g={boxG(0.2, 0.1, 0.01)} c="#f4ecd8" p={[0, 0, 0.24]} cast={false} />
          </group>
        </group>
      </Drop>
      {/* the tube feeder on its thin wire; after the branch breaks it falls onto the pole */}
      <Drop t={t} t0={S.wire} from={1.4} r={0.35}>
        <group position={[hx, 0, 0]}>
          {t < dropT ? <M g={cylG(0.008, 0.008, hy - (FEED_Y + 0.35), 5)} c="#aab0b8" tex="metal" p={[0, (hy + FEED_Y + 0.35) / 2, 0]} cast={false} /> : null}
          <group position={[0, cy, 0]} rotation={[0, 0, t < dropT ? swing : 0]}><Tube /></group>
        </group>
      </Drop>
      {/* the dome (flips, then falls off when the cone arrives) */}
      <Drop t={t} t0={S.dome} t1={S.swap} from={1.3} r={0.4}>
        <group position={[hx, 2.95, 0]} rotation={[0, 0, t > S.flip ? clamp((t - S.flip) / 0.55) * PI : 0]}>
          <M g={DOME_G} c="#e84a6a" s={[1, 0.8, 1]} p={[0, -0.05, 0]} side={THREE.DoubleSide} />
          <M g={torG(0.36, 0.022)} c="#c83a58" p={[0, -0.05, 0]} r={[PI / 2, 0, 0]} />
          <M g={sphG(0.045, 8)} c="#f4e8d0" p={[0, 0.25, 0]} />
        </group>
      </Drop>
      {dk > 0 ? (() => {
        const u = Math.min(1, dk / 0.55), x = hx + 0.9 * u, y = Math.max(0.1, 2.95 - 2.85 * u * u), bounce = dk > 0.55 ? Math.abs(Math.sin((dk - 0.55) * 9)) * 0.22 * Math.exp(-(dk - 0.55) * 4) : 0;
        return <group position={[x, y + bounce, 0.5 * u]} rotation={[0, 0, Math.min(1, dk / 0.7) * 2.2]}><M g={DOME_G} c="#e84a6a" s={[1, 0.8, 1]} side={THREE.DoubleSide} /></group>;
      })() : null}
      {/* the spinning cone */}
      <Drop t={t} t0={S.cone} from={1.3} r={0.4}>
        <group position={[hx, 3.05, 0]} rotation={[0, spin, 0]}>
          <M g={coneG(0.4, 0.3, 16)} c="#f2c230" p={[0, 0.1, 0]} />
          <M g={boxG(0.5, 0.025, 0.07)} c="#1a1a1a" cast={false} />
          <M g={cylG(0.02, 0.02, 0.18, 6)} c="#aab0b8" tex="metal" p={[0, 0.3, 0]} />
        </group>
      </Drop>
      {t >= S.stop && t < S.cage ? <Stick p={[hx + 0.1, 3.14, 0.1]} r={[0.2, 0.3, 1.25]} len={0.7} /> : null}
      {/* the steel cage follows the tube */}
      <Drop t={t} t0={S.cage} from={1.6} r={0.5}>
        <group position={[hx, cy, 0]}>
          {Array.from({ length: 12 }, (_, i) => {
            const a = (i / 12) * PI * 2;
            return <M key={i} g={cylG(0.011, 0.011, 0.92, 5)} c="#9aa0a8" tex="metal" p={[Math.cos(a) * PERCH_R, 0, Math.sin(a) * PERCH_R]} />;
          })}
          {[0.4, 0.13, -0.13, -0.4].map((y) => <M key={y} g={torG(PERCH_R, 0.011)} c="#9aa0a8" tex="metal" p={[0, y, 0]} r={[PI / 2, 0, 0]} />)}
          <M g={cylG(0.29, 0.29, 0.03, 14)} c="#7a8088" tex="metal" p={[0, 0.46, 0]} />
          <M g={cylG(0.29, 0.29, 0.03, 14)} c="#7a8088" tex="metal" p={[0, -0.46, 0]} />
          <M g={sphG(0.04, 8)} c="#c8ccd4" tex="metal" p={[0, 0.5, 0]} />
        </group>
      </Drop>
      {/* the pole + the butter */}
      {t >= S.pole ? (
        <group position={[POLE[0], 0, POLE[2]]}>
          <group scale={[1, Math.min(1, (t - S.pole) / 0.5) ** 0.5, 1]}>
            <M g={cylG(0.05, 0.06, POLE_H, 10)} c="#9aa0a8" tex="metal" p={[0, POLE_H / 2, 0]} />
            <M g={cylG(0.22, 0.26, 0.05, 12)} c="#7a8088" tex="metal" p={[0, 0.03, 0]} />
          </group>
          <Puff k={t - S.pole - 0.1} r={0.45} />
          {t >= S.butter ? (() => {
            const u = clamp((t - S.butter) / 0.8), h = (POLE_H - 0.15) * u;
            return (
              <group>
                <M g={cylG(0.075, 0.08, h, 10)} c="#f6d85a" p={[0, POLE_H - 0.1 - h / 2, 0]} cast={false} />
                {[0.3, 0.55, 0.8].map((v, i) => (v < u ? <M key={i} g={sphG(0.045, 6)} c="#f6d85a" s={[1, 1.5, 1]} p={[0.07 * (i % 2 ? 1 : -1), POLE_H - 0.1 - (POLE_H - 0.15) * v, 0.06]} cast={false} /> : null))}
                {u < 1 ? (
                  <group position={[0, POLE_H - 0.1 - h, 0]} rotation={[0, t * 3, 0]}>
                    <M g={boxG(0.3, 0.2, 0.15)} c="#fbe99a" />
                    <M g={boxG(0.31, 0.05, 0.16)} c="#f4f0e0" cast={false} />
                  </group>
                ) : null}
              </group>
            );
          })() : null}
        </group>
      ) : null}
      {/* the flag on the cage top */}
      <Drop t={t} t0={S.flag} from={1.0} r={0.3}>
        <group position={[POLE[0], restY + 0.5, POLE[2]]}>
          <M g={cylG(0.012, 0.012, 0.5, 5)} c="#4a3a2a" p={[0, 0.25, 0]} />
          <group position={[0.02, 0.4, 0]} rotation={[0, 0.15 * Math.sin(t * 5), 0]}>
            <M g={boxG(0.34, 0.2, 0.012)} c="#e84a6a" p={[0.17, 0, 0]} cast={false} />
            <Label text="FORT" p={[0.17, 0, 0.008]} w={0.3} h={0.1} fg="#ffffff" bg="#e84a6a" />
          </group>
        </group>
      </Drop>
      {t < S.stick ? <Stick p={[1.1, 0.05, 1.75]} r={[PI / 2, 0.4, 0.0]} len={0.75} /> : null}
      {/* the second feeder (decoy): a post, a platform, a bowl of peanuts, a sign */}
      <Drop t={t} t0={S.decoy} from={2.4} r={0.8}>
        <group position={DECOY}>
          <M g={boxG(0.12, 1.2, 0.12)} c="#8a6a40" tex="wood" p={[0, 0.6, 0]} />
          <M g={boxG(1.1, 0.07, 0.62)} c="#c89a58" tex="wood" p={[0, 1.22, 0]} />
          <M g={boxG(0.06, 0.12, 0.62)} c="#c89a58" tex="wood" p={[-0.52, 1.3, 0]} />
          <M g={boxG(0.06, 0.12, 0.62)} c="#c89a58" tex="wood" p={[0.52, 1.3, 0]} />
          <M g={boxG(1.1, 0.12, 0.06)} c="#c89a58" tex="wood" p={[0, 1.3, -0.3]} />
          {Array.from({ length: 22 }, (_, i) => <M key={i} g={sphG(0.05, 6)} c="#e8cf9a" s={[1, 0.85, 1.2]} p={[-0.42 + 0.84 * h1(i), 1.3 + 0.06 * h1(i + 5) + 0.05 * (i % 3), -0.22 + 0.28 * h1(i + 9)]} cast={false} />)}
          <M g={cylG(0.2, 0.15, 0.1, 12)} c="#8a5a30" tex="wood" p={[-0.25, 1.31, 0.05]} />
          {Array.from({ length: 12 }, (_, i) => <M key={i} g={sphG(0.05, 6)} c="#e8cf9a" s={[1, 0.85, 1.2]} p={[-0.25 + 0.14 * Math.cos(i * 2.1) * (i % 3) * 0.45, 1.4 + 0.03 * (i % 4), 0.05 + 0.14 * Math.sin(i * 2.1) * (i % 3) * 0.45]} cast={false} />)}
          <M g={boxG(0.06, 0.32, 0.06)} c="#8a6a40" tex="wood" p={[0.42, 1.55, -0.3]} />
          <M g={boxG(0.96, 0.3, 0.05)} c="#f4ecd8" p={[0.0, 1.8, -0.3]} />
          <Label text="SQUIRREL CAFE" p={[0, 1.8, -0.268]} w={0.9} h={0.24} fg="#a82a2a" bg="#f4ecd8" />
          <M g={boxG(0.06, 0.55, 0.06)} c="#8a6a40" tex="wood" p={[-0.45, 1.5, -0.3]} />
        </group>
      </Drop>
      {/* the tiny picnic table with a checked cloth, two benches */}
      <Drop t={t} t0={S.table} from={1.6} r={0.7}>
        <group position={TABLE}>
          <M g={boxG(1.1, 0.05, 0.62)} c="#c89a58" tex="wood" p={[0, 0.42, 0]} />
          <M g={boxG(1.12, 0.012, 0.64)} c="#d8402e" p={[0, 0.455, 0]} cast={false} />
          {[-0.35, 0, 0.35].map((x) => <M key={x} g={boxG(0.1, 0.012, 0.64)} c="#f4ecd8" p={[x, 0.46, 0]} cast={false} />)}
          {[-0.46, 0.46].map((z) => <M key={z} g={boxG(1.1, 0.04, 0.2)} c="#a07a44" tex="wood" p={[0, 0.24, z * 1.05]} />)}
          {[-0.45, 0.45].map((x) => <M key={x} g={boxG(0.06, 0.4, 0.5)} c="#a07a44" tex="wood" p={[x, 0.2, 0]} />)}
          <M g={cylG(0.06, 0.05, 0.1, 8)} c="#f4ecd8" p={[0.1, 0.51, 0.05]} />
          {[-0.3, 0.2, 0.35].map((x, i) => <M key={i} g={sphG(0.045, 6)} c="#e8cf9a" s={[1, 0.85, 1.2]} p={[x, 0.49, -0.1 + 0.1 * i]} cast={false} />)}
        </group>
      </Drop>
    </group>
  );
};

// ------------------------------------------------------------------ string lights (swag between the oak, the decoy post and the fence)
export const StringLights: React.FC<{ t: number; t0: number }> = ({ t, t0 }) => {
  if (t < t0) return null;
  const strands: [V3, V3, number][] = [[[0.0, 4.6, 0.3], [DECOY[0], 1.95, DECOY[2]], 1.3], [[0.0, 4.6, 0.3], [4.5, 2.7, -5.4], 1.1], [[DECOY[0], 1.95, DECOY[2]], [TABLE[0] + 0.6, 1.1, TABLE[2] - 0.4], 0.3]];
  return (
    <group>
      {strands.map(([a, b, sag], si) => {
        const n = 11;
        return Array.from({ length: n }, (_, i) => {
          const u = (i + 0.5) / n, lit = clamp((t - t0 - (si * 0.3 + u * 0.8)) / 0.2);
          const p: V3 = [a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u - sag * 4 * u * (1 - u), a[2] + (b[2] - a[2]) * u];
          return (
            <group key={`${si}-${i}`} position={p}>
              <mesh geometry={sphG(0.055, 8)} material={coreMat(i % 3 === 0 ? "#ffb870" : i % 3 === 1 ? "#ffe0a0" : "#ffc880", 0.5 + 3.2 * lit)} userData={{ outline: false }} />
              {lit > 0.5 ? <mesh geometry={sphG(0.16, 8)} material={coreMat("#ffd890", 1.0, 0.16)} userData={{ outline: false }} /> : null}
            </group>
          );
        });
      })}
      <pointLight position={[-2.5, 3.0, 1.4]} color="#ffc880" intensity={9} distance={9} decay={1.6} />
      <pointLight position={[-6.2, 1.9, 3.2]} color="#ffc880" intensity={6} distance={6} decay={1.6} />
    </group>
  );
};

// ------------------------------------------------------------------ the yard
const Gnome: React.FC<{ p: V3 }> = ({ p }) => (
  <group position={p}>
    <M g={cylG(0.14, 0.17, 0.4, 10)} c="#3a6ac8" p={[0, 0.2, 0]} />
    <M g={sphG(0.12, 10)} c="#f0cfb0" p={[0, 0.46, 0.02]} />
    <M g={sphG(0.11, 8)} c="#f4f4f0" s={[1.1, 0.8, 0.8]} p={[0, 0.38, 0.1]} />
    <M g={coneG(0.13, 0.34, 10)} c="#d83a32" p={[0, 0.7, 0]} />
    <M g={sphG(0.025, 6)} c="#e87a6a" p={[0, 0.47, 0.13]} />
  </group>
);
const Flowers: React.FC<{ x0: number; x1: number; z: number; seed: number; t: number }> = ({ x0, x1, z, seed, t }) => (
  <group>
    <M g={boxG(x1 - x0, 0.22, 0.7)} c="#5a3e2a" tex="wood" p={[(x0 + x1) / 2, 0.11, z]} />
    {Array.from({ length: Math.round((x1 - x0) * 2.2) }, (_, i) => {
      const x = x0 + 0.2 + ((x1 - x0 - 0.4) * i) / Math.round((x1 - x0) * 2.2), c = ["#e84a6a", "#f4d040", "#f08a3a", "#b86ae0", "#f4f4f0"][Math.floor(h1(i + seed) * 5)];
      const h = 0.35 + 0.3 * h1(i * 3 + seed), sw = Math.sin(t * 1.4 + i) * 0.04;
      return (
        <group key={i} position={[x, 0.2, z + (h1(i + seed + 4) - 0.5) * 0.4]} rotation={[0, 0, sw]}>
          <M g={cylG(0.008, 0.01, h, 4)} c="#3a7a3a" p={[0, h / 2, 0]} cast={false} />
          <M g={sphG(0.075, 8)} c={c} p={[0, h, 0]} cast={false} />
          <M g={sphG(0.03, 6)} c="#f4d040" p={[0, h, 0.06]} cast={false} />
        </group>
      );
    })}
  </group>
);
export const Yard: React.FC<{ t: number; S: Stage; lights: number }> = ({ t, S, lights }) => (
  <group>
    {/* ground and lawn */}
    <M g={boxG(46, 0.1, 34)} c="#5a9a44" tex="grass" ts={3} p={[0, -0.05, -2]} recv />
    <M g={boxG(7, 0.03, 2.2)} c="#b8a888" tex="stone" p={[5.6, 0.015, 4.4]} cast={false} />
    {Array.from({ length: 7 }, (_, i) => <M key={i} g={cylG(0.34, 0.36, 0.04, 12)} c="#b8b0a0" tex="stone" p={[-1.5 + i * 1.0, 0.02, 6.5 - 0.4 * Math.sin(i)]} cast={false} />)}
    {Array.from({ length: 70 }, (_, i) => <Tuft key={i} p={[-13 + 26 * h1(i), 0.04, -5.6 + 14 * h1(i + 77)]} s={0.8 + 0.5 * h1(i + 3)} seed={i} />)}
    <Oak t={t} S={S} />
    <FeederRig t={t} S={S} />
    {/* back fence */}
    <M g={boxG(28, 1.7, 0.12)} c="#c8a468" tex="planks" ts={1.4} p={[0, 0.85, FENCE_Z]} />
    {Array.from({ length: 15 }, (_, i) => <M key={i} g={boxG(0.16, 1.95, 0.16)} c="#a8844a" tex="wood" p={[-13 + 2 * i, 0.98, FENCE_Z + 0.04]} />)}
    <M g={boxG(28, 0.1, 0.22)} c="#a8844a" tex="wood" p={[0, 1.76, FENCE_Z]} />
    {/* flower beds */}
    <Flowers x0={-12.4} x1={-2.6} z={FENCE_Z + 0.65} seed={3} t={t} />
    <Flowers x0={5.5} x1={12.4} z={FENCE_Z + 0.65} seed={11} t={t} />
    {/* the neighbour's house, behind the fence, with a lit window and a flower box */}
    <M g={boxG(5.7, 6.5, 0.4)} c="#d8c8a0" tex="plaster" p={[-10.15, 3.25, -8.4]} recv={false} />
    <M g={boxG(4.4, 6.5, 0.4)} c="#d8c8a0" tex="plaster" p={[-3.5, 3.25, -8.4]} recv={false} />
    <M g={boxG(1.6, 2.15, 0.42)} c="#d8c8a0" tex="plaster" p={[-6.5, 1.075, -8.4]} recv={false} />
    <M g={boxG(1.6, 2.7, 0.42)} c="#d8c8a0" tex="plaster" p={[-6.5, 5.15, -8.4]} recv={false} />
    <M g={boxG(11.7, 0.3, 4.0)} c="#7a3a2e" p={[-7.15, 6.6, -9.4]} recv={false} />
    <M g={boxG(1.82, 0.1, 0.5)} c="#f4efe6" p={[WINDOW[0], 2.1, -8.0]} />
    <M g={boxG(0.1, 1.6, 0.18)} c="#f4efe6" p={[WINDOW[0] - 0.8, 2.9, -8.17]} />
    <M g={boxG(0.1, 1.6, 0.18)} c="#f4efe6" p={[WINDOW[0] + 0.8, 2.9, -8.17]} />
    <M g={boxG(1.7, 0.1, 0.18)} c="#f4efe6" p={[WINDOW[0], 3.72, -8.17]} />
    <M g={boxG(1.4, 0.3, 0.3)} c="#8a5a3a" tex="wood" p={[WINDOW[0], 1.95, -7.85]} />
    {Array.from({ length: 7 }, (_, i) => <M key={i} g={sphG(0.1, 8)} c={["#e84a6a", "#f4d040", "#f08a3a"][i % 3]} p={[WINDOW[0] - 0.55 + 0.18 * i, 2.18, -7.85]} cast={false} />)}
    <M g={boxG(1.5, 0.05, 1.8)} c="#c8a878" p={[WINDOW[0], 1.2, -9.5]} />
    <M g={boxG(3.2, 2.9, 0.1)} c="#e8d8b8" p={[WINDOW[0], 1.5, -11.1]} />
    <mesh geometry={boxG(1.5, 1.45, 0.03)} position={[WINDOW[0], 2.9, -10.9]} material={coreMat("#ffe0a8", 0.7 + 0.7 * lights)} userData={{ outline: false }} />
    <M g={boxG(0.34, 1.5, 0.05)} c="#a8402e" tex="fabric" p={[WINDOW[0] - 0.62, 2.95, -8.02]} cast={false} />
    <M g={boxG(0.34, 1.5, 0.05)} c="#a8402e" tex="fabric" p={[WINDOW[0] + 0.62, 2.95, -8.02]} cast={false} />
    {/* our house on the right: wall, porch, door, windows, a grill and two chairs */}
    <M g={boxG(0.4, 5.2, 12)} c="#e8d8b8" tex="plaster" p={[13.4, 2.6, 0.5]} recv={false} />
    <M g={boxG(3.6, 0.15, 12.6)} c="#7a3a2e" p={[12.2, 5.3, 0.5]} />
    <M g={boxG(2.8, 0.3, 3.4)} c="#9a7a5a" tex="wood" p={[11.9, 0.15, 3.6]} />
    <M g={boxG(0.18, 2.4, 0.18)} c="#f4efe6" p={[10.7, 1.5, 5.1]} />
    <M g={boxG(0.18, 2.4, 0.18)} c="#f4efe6" p={[10.7, 1.5, 2.1]} />
    <M g={boxG(0.06, 2.1, 1.0)} c="#6a4a2e" tex="wood" p={[13.17, 1.35, 3.6]} />
    <mesh geometry={boxG(0.03, 1.2, 1.4)} position={[13.18, 2.8, -1.2]} material={coreMat("#a8c8e8", 0.9)} userData={{ outline: false }} />
    <M g={cylG(0.3, 0.3, 0.8, 12)} c="#2a2e34" tex="metal" p={[11.2, 0.7, 1.8]} />
    <M g={boxG(0.5, 0.4, 0.5)} c="#4a4e56" tex="metal" p={[11.2, 1.3, 1.8]} />
        {/* clutter: bird bath, gnome, shed, wheelbarrow, watering can, lawn chairs, hose, bushes, tool leaning, a ball */}
    <group position={[5.4, 0, 3.8]}>
      <M g={cylG(0.12, 0.2, 0.8, 10)} c="#b8b0a0" tex="stone" p={[0, 0.4, 0]} />
      <M g={cylG(0.5, 0.2, 0.18, 16)} c="#c8c0b0" tex="stone" p={[0, 0.86, 0]} />
      <M g={cylG(0.42, 0.42, 0.02, 16)} c="#6ab0e0" p={[0, 0.94, 0]} cast={false} />
    </group>
    <Gnome p={[-8.6, 0, -4.4]} />
    <Gnome p={[7.4, 0, -4.0]} />
    <group position={[9.4, 0, -4.4]}>
      <M g={boxG(2.6, 2.2, 2.0)} c="#a8584a" tex="planks" p={[0, 1.1, 0]} />
      <M g={boxG(2.9, 0.15, 2.3)} c="#5a4a3a" p={[0, 2.28, 0]} r={[0, 0, 0.0]} />
      <M g={boxG(0.9, 1.7, 0.06)} c="#f4efe6" p={[0, 0.85, 1.02]} />
    </group>
    <group position={[-9.8, 0, 2.2]} rotation={[0, 0.5, 0]}>
      <M g={boxG(0.9, 0.04, 0.6)} c="#4a6a8a" tex="metal" p={[0, 0.36, 0]} />
      <M g={boxG(0.9, 0.3, 0.04)} c="#4a6a8a" tex="metal" p={[0, 0.5, 0.3]} r={[0.3, 0, 0]} />
      <M g={cylG(0.18, 0.18, 0.04, 12)} c="#2a2a30" p={[0, 0.2, 0.34]} r={[0, 0, PI / 2]} />
    </group>
    <group position={[6.6, 0, 3.2]} rotation={[0, -0.4, 0]}>
      <M g={cylG(0.16, 0.12, 0.3, 10)} c="#3a8a6a" tex="metal" p={[0, 0.15, 0]} />
      <M g={boxG(0.5, 0.04, 0.04)} c="#3a8a6a" tex="metal" p={[0.3, 0.26, 0]} r={[0, 0, 0.4]} />
    </group>
    <M g={torG(0.25, 0.04)} c="#2a8a4a" p={[-1.2, 0.05, 5.4]} r={[PI / 2, 0, 0]} />
    {[[-10.6, -4.6, 1.0], [-11.8, -3.6, 0.8], [11.0, -4.4, 1.1], [-2.0, -5.0, 0.7], [3.6, -5.2, 0.9], [-9.2, 5.2, 0.9], [8.6, 6.4, 0.9]].map(([x, z, s], i) => (
      <group key={i} position={[x, 0, z]}>
        {[[0, 0.5, 0, 0.55], [0.45, 0.4, 0.1, 0.4], [-0.4, 0.38, -0.05, 0.42]].map(([bx, by, bz, br], j) => <M key={j} g={sphG((br as number) * (s as number), 12)} c={(i + j) % 2 ? "#2e6a3a" : "#3a7a42"} p={[(bx as number) * (s as number), (by as number) * (s as number), (bz as number) * (s as number)]} />)}
      </group>
    ))}
    {/* the hose, a ball, a toolbox, a rake against the fence */}
    <M g={sphG(0.14, 10)} c="#e8402e" p={[3.8, 0.14, 5.2]} />
    <M g={boxG(0.6, 0.25, 0.3)} c="#c83a32" tex="metal" p={[-11.4, 0.13, 3.4]} />
    <M g={boxG(0.05, 1.5, 0.05)} c="#8a6a40" tex="wood" p={[-3.2, 0.75, FENCE_Z + 0.2]} r={[-0.12, 0, 0]} />
    <M g={boxG(0.4, 0.04, 0.12)} c="#8a8a90" tex="metal" p={[-3.2, 0.06, FENCE_Z + 0.4]} />
    <StringLights t={t} t0={S.lights} />
  </group>
);

/** the checker's solids (world coordinates; the yard sits at the origin) */
export const YARD_BOXES: Box[] = [
  { n: "back fence", min: [-14, 0, FENCE_Z - 0.12], max: [14, 1.85, FENCE_Z + 0.12] },
  { n: "neighbour wall L", min: [-13, 0, -8.7], max: [-7.3, 6.6, -8.1] },
  { n: "neighbour wall R", min: [-5.7, 0, -8.7], max: [-1.3, 6.6, -8.1] },
  { n: "neighbour sill wall", min: [-7.3, 0, -8.7], max: [-5.7, 2.2, -8.1] },
  { n: "neighbour lintel", min: [-7.3, 3.7, -8.7], max: [-5.7, 6.6, -8.1] },
  { n: "window box", min: [WINDOW[0] - 0.7, 1.8, -8.0], max: [WINDOW[0] + 0.7, 2.25, -7.7] },
  { n: "our house", min: [13.2, 0, -5.5], max: [13.7, 5.3, 6.5] },
  { n: "porch deck", min: [10.5, 0, 1.9], max: [13.3, 0.32, 5.3] },
  { n: "shed", min: [8.1, 0, -5.4], max: [10.7, 2.4, -3.4] },
  { n: "trunk", min: [-0.6, 0, -0.6], max: [0.6, 5.6, 0.6] },
  { n: "bird bath", min: [4.9, 0, 3.3], max: [5.9, 1.0, 4.3] },
  { n: "gnome L", min: [-8.8, 0, -4.6], max: [-8.4, 0.95, -4.2] },
  { n: "gnome R", min: [7.2, 0, -4.2], max: [7.6, 0.95, -3.8] },
  { n: "grill", min: [10.9, 0, 1.5], max: [11.5, 1.55, 2.1] },
  { n: "decoy post", min: [DECOY[0] - 0.65, 0, DECOY[2] - 0.35], max: [DECOY[0] + 0.65, 2.0, DECOY[2] + 0.35] },
  { n: "pole", min: [POLE[0] - 0.12, 0, POLE[2] - 0.12], max: [POLE[0] + 0.12, POLE_H + 1.0, POLE[2] + 0.12] },
  ...[[-10.6, -4.6], [-11.8, -3.6], [11.0, -4.4], [-2.0, -5.0], [3.6, -5.2], [-9.2, 5.2], [8.6, 6.4]].map(([x, z], i) => ({ n: `bush ${i}`, min: [x - 0.8, 0, z - 0.8] as V3, max: [x + 0.8, 1.0, z + 0.8] as V3 })),
];
export const TABLE_BOX: Box = { n: "picnic table", min: [TABLE[0] - 0.6, 0, TABLE[2] - 0.6], max: [TABLE[0] + 0.6, 0.5, TABLE[2] + 0.6] };
