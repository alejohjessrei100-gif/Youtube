# SFX library (from mixkit.co, "Mixkit Sound Effects Free License": free for commercial video use, no attribution required)

Previews downloaded from assets.mixkit.co and converted to mono 44.1 kHz WAV. Originals are in `raw/`. Each file is peak-normalized at load time, so levels are consistent; loudness is set globally with `meta.sfx_gain` (default 0.45).

## Automatic (no plan changes needed)
Auto-pops now use real samples: label/cal/big -> `label_click`, other stickers -> `pop_soft`, `ding:true` -> `ding_service`, big+`stamp` -> `stamp`, red X icon -> `neg_tap`.
Set `"sfx_real": false` in `meta` to go back to the old synthesized sounds.

## Use any file in a plan
- global list: `{"kind":"file","file":"camera","t":12.3,"gain":0.8,"dur":0.5,"start":0}`  (`dur`/`start` trim; `gain` multiplies)
- on an item: `"sfx":"fish_flap"` (+ optional `"sfx_dur"`, `"sfx_gain"`) replaces that item's auto-pop.
- old kinds (`pop`, `bloop`, `blips`, `thud`, `ding`, `boop`) in the sfx list also map to real files.

## Files by use
| Beat | Files |
|---|---|
| sticker / label pops | pop, pop_soft, pop_cluster, label_click, select_click |
| bubbles, underwater | bubble, bubbles, water_bubble, splash, sea_splash, fish_flap |
| impacts / bites / hits | thud, impact, deep_hit, punch, body_hit, stamp, boing |
| stopwatch, calendar, time | tick (11.7 s, trim with dur), countdown, camera, page_turn, paper_slide, scribble |
| verdict / score | ding, ding_service, correct, level_win, win_small, applause, crowd_laugh |
| death / fail / X | buzzer_wrong, neg_tap, fail, game_over, sad_trombone |
| reveals / suspense | reveal, reveal_musical, ominous, suspense (41 s), heartbeat |
| ambience beds | sea_loop (48 s, loop it with several file entries, gain ~0.15), typing |

Keep SFX short and quiet under the voice; no whooshes (user preference in SKILL.md).
