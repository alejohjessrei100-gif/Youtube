# Half of all normal stuff went missing.

Puzzle shape, in words a 10-year-old knows. 206 words, about 69.8 s of speech at 177 wpm, file about 70.8 s. Hinge question at about 10.8 s. 23 scenes.

Reading level: Flesch-Kincaid grade 2.5 (9.0 words per sentence). Longest words used: every, fingerprint, galaxies, galaxy, oxygen, somewhere, telescope.

Full data (caption chunks, say/show forms, scenes, pop cues): `script.json`, generated and rule-checked by `make_script.py`. Every claim and its two sources: `sources.md`.

## Script

Half of all normal stuff went missing. It's what you, your dog and every star are made of. The Big Bang made a known amount. But when we looked, half was gone. So where did it go? First, scientists counted every star and the gas between them. That's only about 1 out of 10. Add the gas around galaxies, and inside giant galaxy groups. Still less than 2 out of 10. Every other trick got to about 6 out of 10. The rest had to be hiding somewhere we couldn't see. The best guess: super hot gas, spread thin between galaxies. So a team aimed an X-ray telescope at a bright light, far away. They stared for 18 days, a new record. Its light passed through the hot gas on its way to us. Oxygen in the gas left a mark in the light, like a fingerprint. And it showed up not once, but twice. Then in 2020, scientists weighed the gas a whole new way. They used quick radio flashes from far away. The more gas a flash passes through, the more it gets spread out. Just 6 flashes found all of the missing stuff. It never went missing. It was hiding between the galaxies.

## Hook and retention

- 0.0 s: bold claim on screen from frame 1 (title = line 1, not captioned while shown)
- ~2.4 s: made personal and fun ('you, your dog and every star')
- ~6 s: impossible fact ('the Big Bang made a known amount ... half was gone')
- ~10.8 s: hinge question 'So where did it go?' (open loop)
- running counter top left climbs '1 out of 10' -> 'under 2' -> '6' -> '10 out of 10'
- three failed tries, the best guess, then two tests (X-ray telescope, radio flashes)
- payoff at ~63.4 s: counter hits 10 out of 10, white flash, sunburst
- last line flips the title ('It never went missing') and returns to the first picture to loop

## Scenes

| # | Start (s) | Length (s) | Starts on | What it shows | Pops |
|---|---|---|---|---|---|
| 1 | 0.0 | 2.4 | `half` | Hero atom with a face in the middle; its right half is missing (a clean flat cut, the missing half drawn as faint glowing dots drifting away). Shocked face. Title over it 18-35% down on sunburst rays. Slow push in. | none |
| 2 | 2.4 | 3.7 | `it's` | The 'you' person waves; tiny glowing atoms twinkle on them. | `dog`: a happy dog pops in beside them, atoms twinkle on it too; `star`: a smiling star with a face pops in above, atoms twinkle on it |
| 3 | 6.1 | 2.4 | `the` | A Big Bang burst at top left pours glowing dots into a tall glass jar. | `bang`: orange rectangle 'Big Bang' / white 'made this much'; `amount`: jar fills to the brim |
| 4 | 8.5 | 2.4 | `but` | The jar, full; the 'you' person peers in with a magnifier. | `half#2`: half the dots vanish from the jar; red pill 'HALF GONE' |
| 5 | 10.8 | 1.7 | `so` | The 'you' person, shocked, stares at the half-empty jar. Fast push in. | `so`: speech bubble 'So where did it go?' |
| 6 | 12.5 | 3.4 | `first` | Star field; a magnifier sweeps across; each star it passes gets a tick; gas clouds between the stars light up. | `counted`: ticks start appearing on stars; `gas`: gas clouds between stars glow |
| 7 | 15.9 | 2.4 | `that's` | The jar, empty; dots from the stars drop in. | `1`: jar level rises to the first of 10 marks; running counter top left '1 out of 10' / 'FOUND' |
| 8 | 18.3 | 3.4 | `add` | A spiral galaxy; a soft glow of gas grows around it; camera pans to a big group of galaxies wrapped in glowing gas. | `gas#2`: glow grows around the galaxy; `groups`: the group's gas glow appears |
| 9 | 21.7 | 2.4 | `still` | The jar; a few more dots drop in and stop below the second mark. | `2`: counter rolls to 'under 2 out of 10' |
| 10 | 24.1 | 3.4 | `every#3` | A row of different telescopes with faces fire beams that pour dots into the jar. | `trick`: telescopes light up one by one; `6`: counter rolls to '6 out of 10'; jar stops at the 6th mark |
| 11 | 27.5 | 3.4 | `the#4` | Dark map of glowing dots (galaxies) with big dark gaps; the magnifier checks an empty gap. | `hiding`: white tag '?' bounces inside the empty magnifier |
| 12 | 30.8 | 3.4 | `the#5` | Same map, camera pushes in; faint thin threads of gas appear between the galaxy dots. | `hot`: white tag 'super hot gas'; threads start to glow; `between#2`: threads glow fully between the galaxies |
| 13 | 34.2 | 4.4 | `so#2` | An X-ray telescope in space with big round eyes turns to point at a bright light (a glowing core with two jets) at the far right. | `x-ray`: purple pill 'X-ray telescope'; `bright`: the faraway light flares |
| 14 | 38.6 | 2.7 | `they` | Close-up of the telescope's eyes, staring hard; sparkles. | `18`: rolling counter 1 -> 18 'DAYS'; `record`: red pill 'NEW RECORD!' with overshoot |
| 15 | 41.4 | 4.1 | `its` | A beam of light leaves the faraway light, crosses a thin gas thread and heads for a small Earth with a face. | `passed`: beam reaches the gas thread and goes through; `us`: beam reaches Earth; Earth smiles |
| 16 | 45.4 | 3.4 | `oxygen` | Under the beam, a rainbow bar of the light's colours. | `oxygen`: an oxygen atom with a face pops onto the gas thread; `mark`: one dark line appears in the rainbow bar |
| 17 | 48.8 | 1.0 | `like` | Close-up of the dark line in the rainbow bar; it curls into a fingerprint shape. | `fingerprint`: fingerprint swirl completes; white tag 'oxygen was here!' |
| 18 | 49.8 | 2.7 | `and#4` | Camera pans along the beam to a second gas thread further on. | `once`: first dark line flashes; `twice`: second oxygen atom pops on; second dark line appears; green pill 'x2' |
| 19 | 52.5 | 3.7 | `then` | A radio dish with a face under the night sky; a balance scale beside it. | `2020`: orange rectangle '2020'; `weighed`: scale tips down |
| 20 | 56.3 | 2.7 | `they#2` | Faraway galaxies; quick flashes leave them and race toward the dish. | `radio`: first flash streaks in; white tag 'radio flashes' |
| 21 | 59.0 | 4.4 | `the#10` | Split screen, thin white divider. Left: a flash crosses a little gas and stays a short blip. Right: a flash crosses lots of gas. | `flash`: both flashes set off; `spread#2`: right flash stretches out long; left stays short |
| 22 | 63.4 | 3.1 | `just` | Six flashes arrive one by one; the jar fills to the top; sunburst rays behind it. | `6#2`: six flash icons tick in; `all#2`: counter rolls '6 out of 10' -> '10 out of 10'; jar full; `stuff#2`: 1-3 frame white flash, sunburst rays, sparkles |
| 23 | 66.4 | 4.4 | `it#4` | Back to the title picture: the hero atom, now whole and smiling; camera pulls back to show the glowing threads between the galaxies. | `hiding#2`: pull-back starts; threads glow |
