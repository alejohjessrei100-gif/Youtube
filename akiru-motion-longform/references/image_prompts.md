# Image pack: what to generate and the prompt for each

When the user gives a script (or a topic), read it and produce the **image pack**: a numbered list of every image they must generate, each with a filename, what it is used for, and a complete copy-paste prompt (style and background spec included inside every prompt; never say "same as above"). Deliver the pack in one message, before the voiceover/video work, so they can go generate. Then tell them to send back the images (named as listed), the voiceover mp3 and the script.

Ask which image generator they use only if the prompt wording must change; otherwise just deliver the prompts.

## What to include, derived from the script
Walk the script beat by beat and list a visual for each thing that must be a picture:

| Need | When | Count |
|---|---|---|
| Skull/replica museum photo | cold open, if the animal has a famous skull/fossil | 1 (optional) |
| Creature, side view on green | always | 1 |
| Creature, front view mouth open, on green | when the script has a bite/strength beat | 1 |
| Creature, three-quarter lunging view, on green | when the script has a chase/ambush/fight beat | 1 |
| Rival / modern comparison animal on green | each animal the script names as faster, bigger, a threat, or prey | 1 each |
| Start-location background | always | 1 |
| Second environment background | when the story moves or the scene changes (open water, deep, river, plains...) | 1 per distinct place |
| Era painting | outro (and the "back then" shot) | 1 |
| A different animal as the killer or a scene partner | only when the script has one (e.g. a predator attack) | 1 each, on green |
| Extra creature poses | only when the script has a beat the existing poses cannot show | as needed |

Do NOT ask for images of things the renderer draws itself: maps, calendars, stopwatch, bite gauge, scoreboard, labels, speech bubbles, rulers, the fishing net, the survival clock, googly eyes.

For multi-animal videos, repeat the creature set for each animal (side is the minimum; add front/three-quarter only for the animals that need them) and list shared backgrounds once.

## New asset quality rules
- Generate at least two useful angles for the main animal when the story includes both explanation and action. Add a close-up or action pose only when the script needs it.
- Keep the same anatomy, color pattern, scale language and rendering style across all poses. Use a reference image to reduce species drift.
- Avoid tiny full-body subjects: the creature should be large enough to read clearly when composited at 1080p.
- Backgrounds should be colorful and location-specific, not blurred generic blue gradients. Include depth and contextual details while leaving enough compositing space.
- Ask for prey, predator or human/boat scale references when they matter to the story.
- For action scenes, generate a pose that visibly expresses the action (turning, lunging, biting, recoiling, fleeing); do not expect the renderer to invent anatomy or a new pose from a static cutout.
- Do not generate text, arrows, labels, clocks or watermarks inside images; use the renderer's graphics so they remain editable and crisp.

## Prompt building blocks
STYLE_BRIGHT (default for new videos): `High-end realistic 3D CGI / polished digital illustration, scientifically grounded anatomy, rich natural textures, expressive readable eyes, vibrant saturated colors, bright cinematic natural lighting, crisp detail, 16:9 aspect ratio, no text, no watermark. The look should feel like a polished modern animal documentary with a playful expressive edge, not flat clip-art or a horror poster.`

STYLE_CLASSIC (the approved Dunkleosteus look; use when the user asks for classic/photoreal): `Photorealistic, scientifically accurate reconstruction, natural lighting, sharp detail, 16:9 aspect ratio, no text, no watermark, not cartoon.`

`{STYLE}` in every prompt below means whichever of the two the user's look calls for. Write it out in full inside each prompt (never "same as above").

ANATOMY LINE: one sentence of the animal's defining features, from your own knowledge (body plan, armor/plates, jaws or teeth, size, skin/feather/scale texture, colour). Tell the user to compare with a reference image, because generators often get fossil animals wrong.

GREEN: `Isolated on a solid flat pure chroma-key green background (RGB 0,177,64), evenly lit with no shadow or gradient on the background, no other objects, whole animal inside the frame with clear space around it. Keep the animal's own eyes anatomically placed and expressive but natural; the Python renderer may add eye overlays, so do not add oversized googly eyes in the generated image.`

### Creature cutout prompts
- Side: `{STYLE} {animal}, full body, side profile facing RIGHT, mouth closed, alert natural swimming/walking pose, strong readable silhouette. {ANATOMY LINE} {GREEN}`
- Front: `{STYLE} {animal}, head-on front view, mouth wide open showing accurate teeth/jaws, expressive intense eyes, centered, dramatic but anatomically believable pose. {ANATOMY LINE} {GREEN}`
- Three-quarter: `{STYLE} {animal}, three-quarter view facing LEFT, mid-lunge toward the camera, mouth open, dynamic body angle and clear silhouette. {ANATOMY LINE} {GREEN}`
- Rival: `{STYLE} {modern animal}, full body, side profile facing LEFT, relaxed. {GREEN}`

### Background prompts (empty centre so the creature can be placed on top)
`{STYLE} Environment-only establishing shot of {place description}, no main creature and no text. Compose a vivid, believable scene with foreground, midground and background depth, clear environmental storytelling and a clean central or side area where the creature cutout can be composited. Do not make the environment empty or generic; include relevant rocks, coral, vegetation, surface reflections, distant boats, ice, debris or other location details as appropriate.`
Ready place descriptions: shallow tropical sea with sunlight rays and a sandy floor / open blue ocean with light shafts, empty / deep dark ocean, dim blue / murky river with muddy banks / freshwater lake shore at dawn / swamp with mist and cypress trees / dry badlands plain under a big sky / grassland with scattered trees / forest floor, dappled light / rocky coast with waves / night version: same place, moonlit, blue tint.

### Special images
- Skull: `Photograph of a {animal} skull replica on a metal stand in a dark museum hall, single spotlight, shallow depth of field, 16:9, no people, no text.`
- Era painting: `Painterly paleo-art illustration of a {period} {habitat} with a {animal} in the foreground and its contemporaries in the background, rich colour, dramatic light shafts, 16:9, no text.`

## Delivery format (what the user sees)
```
IMAGE PACK for "<title>"  (generate each 3-4 times and keep the most accurate one)

1. dunk_side.jpg: main cutout, used all through the video
   <full prompt>

2. ...
```
Group them as: cutouts first, then backgrounds, then special images. Mark optional ones. State the total count.

After they generate: files must be named exactly as listed (or tell you the mapping). Cutouts must have a flat green background; if a generator cannot do green, ask for "bright green screen" and check the keying on the first frame.

## Real photos and footage (MIX look, v4)
The reference videos use many real photos and stock-footage frames as full-screen backgrounds, plus small evidence images. These are NOT generated: give the user a "photos/footage to source" list, one line each, with the search phrase, what must be visible, and the credit text to put in a `credit` item. Ask the user to use images they have the rights to use (own footage, licensed stock, public-domain or open-licence museum/Wikimedia images with attribution).

| Need | Typical examples | Used as |
|---|---|---|
| Modern-world location | sea surface from a boat, harbour with ferry, city waterfront at sunset, farm field, road, river bank, desert dunes | `backgrounds` (16:9, creature placement area clear) |
| Everyday life | whale-watching boat, fishing boat, people on a dock, cattle, camels, trucks | `backgrounds` or `photo` polaroid |
| Modern animals for comparison | real photo of the rival (orca, crocodile, python) | cutout on green if it must move, otherwise `photo`/`card` |
| Evidence | museum skull/fossil photo, old engraving or illustration of the animal, journal-paper header | `photo` (add `credit` "Illustration"/"Photo: ...") |
| Satellite / terrain | river flood from above, lagoon, coast | `backgrounds` (user supplies; the engine does not draw satellite maps) |
| Scale actors | none to source: use `prop` person/car/tank/boat | engine |

Flat illustrated scenes (cream pages with a tree, truck, sun...) are drawn by the engine with `kind:"horizon"` + `prop` + `icon`: do not generate them.
Add to the shot list a column "source": GENERATED (creature/background) | PHOTO (user supplies) | ENGINE (map, page, prop, table).
