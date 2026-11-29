# Recurring defects and what catches them

Found again and again in rendered films. The every-frame checker covers most camera and prop faults; stills and the full render review cover the rest.

## Camera
- **Swings and snaps:** a move between two far-apart targets (for example from one speaker to another) sweeps the lens 150-180 degrees in a fraction of a second.
  The camera blends look POINTS, so a big swing passes the look point through the lens or into the floor. Route big turns through a wide shot or a side key.
- **Blocked lens:** a head, cap or wall fills the frame when a character walks near the camera path. Keep the lens >= 0.55 m from heads and >= 1.4 m off walls.
- **Faces:** cropped, off the side of the frame, or turned away from the lens while speaking. Portrait frames are narrow (about 29 degrees wide at fov 50).
- **Cut-off text:** signs and banners clipped at the frame edge. Measure the sign corners in screen space on every frame of the shot.

## Set geometry
- **Walls and surfaces that fight:** coplanar or overlapping slabs cause dark jagged streaks and one-frame flicker. Keep >= 2 cm between parallel faces.
- **A solid wall across a doorway** shows the camera a blank wall. Door frames are separate pieces around a real opening.
- **Phone GPU differences:** the same geometry can flicker on a phone and look fine on the desktop. Disclose that it was not verified.

## Characters and props
- **Hands:** an arm solved onto a target it cannot reach; the IK solver can also flip elbow solutions (one-frame limb pops). Blend between two solved poses instead of moving one target, and measure the reach error every frame.
- **Props:** floating, jumping between frames, inside a body or table. Authored path is the truth; the hand is solved onto it; the checker verifies the grip.
- **Walking through furniture:** columns, gates, benches, desk corners. Put every solid in the checker's box list.
- **Head and arm pops:** a look target that switches suddenly snaps the head. Blend look targets and clamp them to the front arc.
- **Parts that appear:** a new object must build in (drop, squash, dust), never pop in.

## Pipeline and process
- **Phone crashes** on full-size renders: use "Render in parts" and the lighter size.
- **Fixing the wrong thing:** re-aiming a camera does not fix a geometry or timing fault. Grab the user's exact frame, find the root cause, then fix.
- **Checks that pass, shots that do not:** a checker only catches what it tests. Always look at stills across the whole timeline.
- **Say what you could not confirm.** Never claim a fix worked without a render.
