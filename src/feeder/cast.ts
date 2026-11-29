// "Squirrel-Proof Feeder" cast: one human (the neighbour at the window, locked toon look) plus the squirrels and birds,
// which are built from code in world.tsx.
import type { CharacterSpec } from "../inkbeat/char/Character3D";
import { CLOTH, ELDER_BUILD, HAIR, SKIN } from "../inkbeat/char/family";

/** the neighbour: 60, a green cardigan over a striped shirt, round glasses, a grey comb-over, a coffee mug */
export const NEIGHBOR: CharacterSpec = {
  height: 1.7,
  build: { ...ELDER_BUILD, torso: "barrel" },
  look: { skin: SKIN.fair, outfit: "sweater", colors: { top: "#4a7a54", inner: "#e8e2d0", bottom: "#4a4a58", shoes: CLOTH.chestnut, accent: "#d8c8a0" }, hair: "sides", hairColor: HAIR.silver, glasses: "#2a2420", face: { blush: 0.3, brow: 1.4, lines: true }, seed: 1001 },
};
/** squirrel fur palettes: hero first, then 11 friends */
export const FUR: { fur: string; belly: string; tail: string }[] = [
  { fur: "#9a6a42", belly: "#f0dcb8", tail: "#b8855a" },
  { fur: "#7a7a82", belly: "#e8e4dc", tail: "#9a9aa4" },
  { fur: "#a8523a", belly: "#f4dcc0", tail: "#c46a48" },
  { fur: "#6a5444", belly: "#ecdcc0", tail: "#8a6e58" },
  { fur: "#b08a5a", belly: "#f6e8c8", tail: "#caa474" },
  { fur: "#8a8a8a", belly: "#f0ece4", tail: "#a8a8aa" },
  { fur: "#9a4a32", belly: "#f2d8b8", tail: "#b86448" },
  { fur: "#5e5a60", belly: "#e6e0d8", tail: "#7e7a84" },
  { fur: "#a87a4a", belly: "#f4e2c0", tail: "#c49a68" },
  { fur: "#7a5a3e", belly: "#ecd8b4", tail: "#9a7656" },
  { fur: "#b4a090", belly: "#f6f0e4", tail: "#ccbcae" },
  { fur: "#8e5e3a", belly: "#f0d8b0", tail: "#ae7e52" },
];
