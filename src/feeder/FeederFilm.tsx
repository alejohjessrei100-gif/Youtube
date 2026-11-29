// "Squirrel-Proof Feeder": a bird feeder, a squirrel, and an escalation that ends with the decoy. Data in shots.ts; places and
// parts in world.tsx.
import { Audio } from "@remotion/media";
import React from "react";
import { AbsoluteFill, staticFile, useCurrentFrame } from "remotion";
import { Character3D } from "../inkbeat/char/Character3D";
import { Captions, makeChunks } from "../inkbeat/core/captions";
import { CastLight } from "../inkbeat/core/castLight";
import { useFonts } from "../inkbeat/core/frame";
import { moodOf } from "../inkbeat/core/moods";
import { View } from "../inkbeat/core/View";
import { birds, nutAt, neighbor, S, sceneAt, squirrels } from "./shots";
import { Bird, Nut, Squirrel, Yard } from "./world";
import { DURATION, FPS, SECONDS, WORDS } from "./words";

const LAST = WORDS[WORDS.length - 1][2];
const CHUNKS = makeChunks(WORDS, SECONDS);
const ACCENT = new Set(["bag", "squirrel", "wire", "zipline,", "dome", "flips", "cone", "throws", "stick,", "wedges", "cage", "bird", "eleven", "chew", "pole", "butter.", "slide", "nothing", "fighting.", "peanuts.", "not", "squirrels.", "neighbor", "glaring", "Congratulations.", "squirrel-proof", "fortress."]);
export const FeederFilm: React.FC<{ audio?: boolean }> = ({ audio = true }) => {
  const ready = useFonts();
  const f = useCurrentFrame();
  if (!ready) return <AbsoluteFill style={{ background: "#0a0e18" }} />;
  const t = Math.min(f / FPS, SECONDS - 1e-3);
  const s = sceneAt(t);
  const cam = s.cam(t);
  const m = moodOf(s.mood);
  const dip = s.dip ? Math.max(0, 1 - (t - s.t0) / 0.25) : 0;
  const nb = neighbor(t);
  const nut = nutAt(t);
  return (
    <AbsoluteFill style={{ background: "#0a0e18" }}>
      <View mood={m} cam={cam} t={t} focus={s.focus(t)} blur={s.blur} sky fogK={0.18}>
        <Yard t={t} S={S} lights={t > S.lights ? 1 : 0} />
        {squirrels(t).map((q) => <Squirrel key={q.id} q={q} t={t} />)}
        {birds(t).map((b, i) => <Bird key={i} b={b} t={t} />)}
        {nut ? <Nut p={nut.p} r={nut.r} /> : null}
        {nb ? <Character3D {...nb.spec} position={nb.p} yaw={nb.yaw} t={t} face={nb.face} pose={nb.pose} /> : null}
        <CastLight at={[2.6, 2.6, 0.5]} cam={cam.pos} mood={m} k={0.35} />
      </View>
      {dip > 0 ? <AbsoluteFill style={{ background: "#000", opacity: dip }} /> : null}
      <Captions chunks={CHUNKS} t={t} until={LAST + 0.3} accent={ACCENT} accentColor="#ffd34d" />
      {audio ? <Audio src={staticFile("audio/feeder-mix.mp3")} /> : null}
    </AbsoluteFill>
  );
};
export const FEEDER_FRAMES = DURATION;
