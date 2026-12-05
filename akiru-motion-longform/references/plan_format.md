# plan.json format

One JSON file describes the whole video. `scripts/render.py` reads it. Start by copying
`examples/dunkleosteus_plan.json` and editing it. All times are seconds on the voiceover timeline.
Canvas is 1920x1080, 30 fps. Coordinates are screen pixels (x right, y down) and refer to the centre of an object.

Keep the top-right corner (x > 1450, y < 170) free: the survival clock lives there.

## meta
| key | meaning |
|---|---|
| title | free text, not rendered |
| voiceover | path to the mp3 (relative to plan.json) |
| workdir | folder for outputs (`work`) |
| hud_name | name shown in the clock, e.g. `DUNKLEOSTEUS` (shown as `YOU · NAME`) |
| hud_in / hud_out | when the clock slides in / out |
| hud_red_at | clock turns red and freezes (the moment the animal dies) |
| bubbles | [t0, t1] window for rising underwater bubbles (use [0,0] for land scenes) |
| title_lines | `[[text, font_size, [r,g,b], y_offset], ...]` three lines drawn over the opening |
| title_end | seconds the opening title stays (default 2.2) |
| auto_pops | true: every sticker pops with a soft pop SFX |
| ambience | volume of the faint hum (0.035 default, 0 to disable) |

## backgrounds / cutouts
```
"backgrounds": {"ocean": "open_ocean.jpg", ...}              # any 16:9 image; the key is reused in "bg"
"cutouts": {
  "side":  {"src": "dunk_side.jpg", "eyes": [[x, y, r, dx, dy]]},   # creature on FLAT GREEN
  "blue_f": {"flip_of": "blue"}                                    # mirrored copy
}
```
`src` images must have a plain green background (they are chroma-keyed automatically). `eyes` are in
cutout coordinates (use `scripts/eyes_grid.py`). Googly eye: centre x,y, radius r, pupil direction dx,dy in -1..1.
Use two entries for a front view.

## hud: one clock per animal (multi-animal videos)
Instead of `hud_name/hud_in/hud_out/hud_red_at` in meta and the top-level `hud_keys`, give a list:
`"hud": [{"name": "MEGALODON", "in": 12.4, "out": 60.0, "red_at": 58.0, "keys": [[12.4,0],[58.0,9000]]}, {"name": "ELASMOSAURUS", ...}]`
Each entry is one clock that slides in at `in`, turns red/freezes at `red_at` and slides out at `out`. Start the next clock after the previous one has slid out.

## bg: background segments
`[t0, t1, key, zoom0, zoom1, pan0, pan1]`. Zoom 1.0 shows the whole image; 1.2 is a slow push-in.
Pan is a fraction of the width (-0.05..0.05). Segments crossfade 0.3 s. Use zoom 1.0/1.0 when stickers must line
up with things in the image (labels on a painted scene).

## dark: darkness over the background only
`[[t, amount 0..1], ...]` linear keys. Use it to fade the title in, dim for the death scene, go near-black for the result card.

## hud_keys: survival clock
`[[t, simulated_minutes], ...]`. The clock shows `D HH:MM`. Pace it to the story: hour one at ~60, day 3 at 4320, etc.

## tracks: creature motion
```
{"c": "side", "t0": 8.9, "t1": 21.5,
 "keys": [[t, x, y, width_px, rotation_deg], ...],     # smooth interpolation between keys
 "wob": [bob_px, bob_hz, tilt_deg],                      # constant swim wobble
 "fade_in": 0.2, "fade_out": 0.2,                        # seconds (0 = no fade)
 "streaks": true,                                        # speed lines (fast passes)
 "tangle": {"t": 66.8, "amp": 26, "rate": 1.6, "rot": 7}}   # stronger wobble after t (net scene)
```
Width is the on-screen width of the cutout. A pop-in is a first key with a small width. A creature facing left that
should travel right needs a `flip_of` cutout.

Motion options (all optional):
- `"swim": {"amp": px, "rate": Hz, "tail": "left"|"right", "waves": 1.0}`: travelling body wave, still at the head and full amplitude at the tail, so the animal swims instead of sliding. `tail` is the side the tail is on in the cutout (a right-facing cutout has `"tail": "left"`). amp ~ 3-6% of the width, rate ~ 0.8-1.5.
- `"feather": px`: soft fade on the sprite's edges; use it for cropped close-ups that would otherwise show a hard edge.
- Keys may be `[t, x, y, width]` (rotation 0) or `[t, x, y, width, rot]`.

## items: stickers and graphics (all pop in at t0 and shrink out at t1)
Common: `k, t0, t1, x, y, rot`. Optional `nopop` (no SFX).
| k | extra fields |
|---|---|
| label | `text` (use \n for two lines), `bg` [r,g,b], `fg`, `size`, optional `icon`: "check" or "x" (x plays a soft boop) |
| big | `text`, `fill`, `size`, optional `stamp: true` (overshoot pop). Outlined headline like THE CATCH |
| cal | `word` (DAY/WEEK), `num` : calendar tear-off |
| watch | animated stopwatch (hand spins from t0) |
| map | `place` text, `preset`: "gulf" or "generic"; pin drops in |
| gauge | `label`, `ramp` [t0,t1] needle sweep, `shake` [t0,t1] |
| score | `left`, `right`, `score`; set `ding: true` for the bell. Names shrink to fit (left ~16 chars, right ~12 are readable) |
| bubble | `text` speech bubble pointing down-left |
| ruler | grows left to right; add a label item for its caption |

Palette used: yellow [255,205,60], green [150,225,130], blue [130,210,255], orange [255,150,90], red [235,70,70] with white text, pink [255,200,200], ink text [22,22,28].

## Length
Nothing assumes a duration: the video is as long as the voiceover. Every time in the plan is absolute seconds. Rendering is chunked (20 s per chunk, `SEV_CHUNK` env var to change) so long videos can be resumed with `render.py plan.json resume`.

## net (optional)
A fishing net sweeps in: `{"t0","settle","end","from_x","x","y"}`. Use it only for the net ending.

## sfx: extra sound effects
`{"t":9.55,"kind":"bloop|blips|thud|ding|boop|pop","gain":0.7}`; thud takes `f` (Hz), `dur`, `amp`. No whooshes: they were too loud for this user.

---
# v2 features (multi-shot, animation, infographics)

## Eyes that blink and look around (automatic)
Any cutout with `eyes` now gets variants (open, blink, double-blink, 6 look directions, suspicious half-lid, wide). The renderer picks one per frame
from a deterministic timer, so every creature blinks every ~3 s and glances around. Per-cutout: `"blink": false` = old static eyes.
Per-track override: `"emote": [[t0, t1, "wide"|"sus"|"closed"|"blink"], ...]` (wide = scared/surprised, sus = suspicious) and `"eyes": "static"`.

## Pose switching (multi-shot creatures)
A track's `c` may be a list: `"c": [[0,"side"],[3.2,"tq"],[5.0,"front"]]` = hard switch of cutout at those times while the keys keep moving it.
Give every pose the same rough on-screen width so it doesn't jump, or key the width at the switch.

## bg: styles and hard cuts
Besides lists you can use dicts: `{"t0":4,"t1":6.5,"key":"deep","style":"punch","xf":0}`.
Styles: push, pull, still, panl, panr, punch (fast zoom), drift. Optional z0,z1,p0,p1 override. `xf` = crossfade seconds (0 = hard cut, default 0.3).
List form still works and can take an 8th number as xf. Aim for a new image/layout every 1.5-3 s: alternate hard cuts and crossfades, vary style.

## shakes
`"shakes": [[t, amplitude_px, duration]]` camera shake for bites, impacts.

## pages: full-screen layouts drawn over the background (`"pages": [...]`)
Common: `t0,t1,mode` ("paper" = grid paper, "space" = starfield), `title`, `fade`.
- `kind:"scale"`: dark silhouette of cutout `cut` with a measuring bar that draws across and a `label` ("18 METERS"). Fields: width, y.
- `kind:"bars"`: bar chart `bars:[{name,value,unit,cut,color}]`, bars grow one after another, with silhouette icons.

## new item kinds
| k | fields |
|---|---|
| globe | spinning Earth drawn in code. `x,y,size, lat0, lon0, spin` (deg/s) or `focus:[[t,lat,lon],...]` to fly to places; `pins:[{lat,lon,t,label,cut}]`, `arcs:[{from:[lat,lon],to:[lat,lon],t0,t1,color}]`, `ocean`, `land` colors |
| photo | polaroid of a background image: `src` (bg key), `w`, `ratio` (4:3/wide/square), `caption`, `person:[x_frac,y_frac,height_frac]` stick figure for scale |
| card | trading card: `img` (cutout or bg key), `name`, `crop:[x0,y0,x1,y1]` fractions, `slots` (n dark "?" cards to the right), `slot_text` |
| think | thought bubble with spinner then green check: `text`, `t_done`, `done_text` |
| dash | dashed animated path (not popped): `pts:[[x,y],...]`, `draw` seconds, `wave` amplitude (sniff/scent trails), `color`, `end:"arrow"`, `t0,t1` |

Test any of it with `render.py plan.json frames t1 t2 ...` before a full render. Globe frames are slower (~0.3 s/frame).

---
# v4 features (from the five reference videos; code in `scripts/extras2.py`)

Every item below needs the common fields `k, t0, t1, x, y` (x,y = centre, screen pixels) and may use `rot`, `nopop`. They pop in/out like the older stickers unless noted. Keep the top-right clock area free. Test with `render.py plan.json frames T`. `examples/v4_demo_plan.json` uses every one of them once.

## Maps: `regionmap`
Real land shapes drawn from `assets/land.json` (countries, coasts, peninsulas, islands). **There are no state/province borders**: for "California" or "Queensland" use a `zones` circle, or give a map image as a `photo`.
| field | meaning |
|---|---|
| `bbox` | `[lat_min, lat_max, lon_min, lon_max]` of the area to show (required) |
| `place` | caption under the map ("FLORIDA") |
| `w` | card width px (640), `ratio` map height/width (0.66), `land` [r,g,b] |
| `pins` | `[{lat, lon, label?, t?, bg?}]` pins pop in one after another; `label` makes a yellow tag ("YOU") |
| `zones` | `[{lat, lon, km, color?}]` translucent circle (range, territory, danger zone) |
| `route` | `[[lat,lon],...]` dashed blue path that draws itself; `route_t` (delay 0.6), `route_dur` (1.6) |
| `scale_km` | draws a scale bar with "N KM" |
| `stamp_text` | red stamp slammed over the card (`stamp_t` delay 1.6, `stamp_color`, `stamp_size`, `stamp_rot`), e.g. "BEATEN BY COLD" |

## `stamp`
Red rubber stamp: `text` (\n allowed), `color`, `size` (84), `srot` (tilt inside the image). Add `"stamp": true` for the overshoot slam. Use it for the verdict ("BEATEN BY A TOAD", "THE CATCH", "NUISANCE").

## `table` (the Survival Record)
`style` `"clipboard"` (default, brown board + clip + dark title bar) or `"paper"`; `title` (default "SURVIVAL RECORD" for clipboard), `cols` header row (optional), `rows` `[[name, value, note], ...]`, `empty` blank rows left at the bottom, `hl` index of the highlighted (yellow) row, `reveal` seconds between rows (0.45), `icons` list of cutout keys shown as round thumbnails, `w` (560), `row_h` (58), `fracs` column widths. Show it after each chapter with one more row, then once more at the end; also used for logs ("RADIO TRACKING", "RANGER LOG").

## `popup`, `form`
- `popup`: alert window. `head`, `body` (\n lines), `tone` yellow|red|blue, `sign` ("!"), `type` seconds to type the body, `w`.
- `form`: card "SPECIES FORM". `title`, `fields` `[[label, value], ...]` typed one after another (`type` seconds each, 0.9), `checkbox` `[label, checked]` (`check_t` = seconds after t0 when the tick appears), `photo` (cutout or bg key, small picture top-right), `w`.

## `badge`, `ticket`, `stars`, `counter`
- `badge`: `"badge": "live"` pulsing red dot + counting number (`from`, `to`, `dur`, `size`); any other value is a plain pill with `text`, `bg`, `fg`, `size`.
- `ticket`: yellow admit-one ticket: `text`, `sub`, `stub` ("$"), `w`, `h`, `color`.
- `stars`: rating, `n` filled of `of` (5), `title`, `size`; stars fill in one by one.
- `counter`: big number counting `from` -> `to` over `dur` (starts 0.2 s after t0): `prefix`, `suffix`, `decimals`, `fill`, `size`. For "844,036", "17 TONS", "1,938 TEETH".

## `scatter`
`shape` tooth|fish|egg|star|dot, `n` (at most 420 are drawn: put the true count in a `counter`), `w`, `h`, `spread` seconds over which the icons drop in, `icon_size`, `seed`.

## `icon`
`name`: hourglass, heart, sun, moon, sparkle, qmark, excl, star, snow, drop; `size` (110). Reactions and time-of-day cues.

## `prop` (flat vector props, same sticker style as the engine's other graphics)
`name`: tree, cloud, car, truck, boat, tank, person, hardhat, crown, santa, flask, sign, fish, tooth, egg. `size` = width px, `color` [r,g,b] override, `flip: true`, `text` (sign), `hat` for `person` (hardhat|cap|hat). Use them for scale (person, car, tank), jokes (hat or crown on the creature: place the prop on its head with a normal `x,y,rot`) and flat scenes with `kind:"horizon"`.

## `ring`
Circle/ellipse that draws itself around a detail: `w`, `h`, `color` (yellow), `width` (9), `draw` seconds (0.5).

## `credit`
Small outlined caption for source/credit ("Illustration", "Photo: Wikimedia"). Bottom-left (x~170,y~1040). Not a narration caption.

## New page modes and kinds (`pages`)
- `mode`: `cream` (flat cream), `wood` (dark brown, for map/record cards), `blueprint` (blue grid), `sunburst` (red rays), `sky` (flat sky). Title text turns white on dark modes.
- `mode: "blur"`: blurs (and with `dim` 0..1 darkens) everything beneath it; put a map card or ticket on top. `amount` blur px (16).
- `kind: "horizon"`: flat scene: `sky`, `ground` colours, `y` horizon height 0..1 (0.64), `wave` px, `flow`. Add `prop` items (tree, person, sun icon) for the flat illustrated scenes the references use.
- Existing `kind: "scale"` and `"bars"` work on every mode.

## Real sound effects (Mixkit) — added after v4
`sfx` list: `{"kind":"file","file":"stamp","t":12.3,"gain":0.8,"dur":0.6,"start":0}` plays `sfx/<file>.wav`. Item key `"sfx":"camera"` (+ `sfx_dur`, `sfx_gain`) replaces that item's auto-pop. `meta`: `sfx_real` (default true: auto-pops and old kinds use real samples), `sfx_gain` (default 0.45), `sfx_dir` (default `../sfx`). Library and licence: `sfx/SFX_GUIDE.md`.

## v5 visual & compositing upgrade (`scripts/fx.py`)
- **Despill.** Every green-screen cutout is despilled (`g = min(g, 0.5r + 0.5b)`, like ffmpeg `despill=type=green:mix=0.5`). Set `"despill": false` on a cutout spec for green subjects (frogs, leaves).
- **Ambient tint.** All tracks get a 10–15% tint toward the background colour (`meta.tint`, default 0.13). Per track: `"tint": 0.25` (cold or night scenes), `0` for none.
- **Contact shadow.** `"shadow": true` on a track (`walk()` and `stand()` set it) draws a feathered ellipse with alpha 0.35 under the feet.
- **Thermal.** `"thermal": "hot"` makes a white-hot silhouette; `"cold"` makes a dark grey one. Use them in drone/thermal POVs.
- **Idle motion.** Static tracks without `wob` bob and breathe automatically. Use `"idle": false` for sinking or dead creatures.
- **Sensors.** `PLAN.sensors` is a list of `{kind, t0, t1, ...}`, where kind is one of:
  - `drone_hud` (`tag`, `alt`, `hdg`, `lat`, `lon`, `zoom`, `thermal`)
  - `trailcam_hud` (`cam`, `clock`, `date`, `temp`, `label`; green night vision)
  - `dashcam_hud` (`speed` keys, `gps`, `date`, `clock`)
  - `sonar_hud` (`depth` keys, `kn`, `blips`, `temp`)
  - `phone_cam` (a vertical frame-in-frame with handheld shake, `label`)

  A sensor POV must appear in the first 15 s.
- **HUD v5.** The default `hud` is a dark pill, "YOU · CREATURE", with a monospace clock and a pulsing dot.
  - `states: [[t, "SURVIVING"|"CATCH"|"STOPPED"], ...]` sets the pulse colour: green, amber or red. STOPPED also freezes the clock.
  - `record: {text, beat}` adds a "RECORD TO BEAT" micro-pill, which flashes gold "NEW RECORD!" from `beat`.
- **New item kinds.**
  - `you`: a red circle + arrow + "YOU" pill (`r`, `side` tl/tr/bl/br, `follow` a track cutout, `fx`/`fy`).
  - `tag`: a tilted bold rectangular label card (`text` with `\n`, `bg`, `fg`, `size`, `rot`).
- **Page mode `darkmap`.** A 2.5 s dark navy map transition between runs: `bbox`, `route` (dashed), `pin` (drops at 1.1 s), `label`, `run` pill, `sub`, typed GPS readout.
- **Motion rule.** Background holds longer than 4.8 s are auto-split into ~3.6 s Ken Burns chunks with alternating styles (see `proj_predino/build_plan.py`).
- **No more cream or wood engagement slides.** `check_plan` warns on them and on `bubble` items.
