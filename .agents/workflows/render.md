---
description: Get a film rendered: phone renderer page (HTTPS), local Remotion render, or frame-by-frame render
---
ASK FIRST for a NEW film: "Publish <film> to your renderer page?" Pick the route with the user.

**Route 1: the phone renderer page (the user's usual route; verifies the real phone GPU).** The page is a static site (`web/dist`) that renders with `@remotion/web-renderer` in the phone's browser. It MUST be served over HTTPS (WebCodecs needs a secure context; plain http://LAN-IP will not work). Host it somewhere the user owns (GitHub Pages, Netlify, Cloudflare Pages, Firebase Hosting; ask which).
1. `npm run -s web:build`; copy every film's mix: `cp public/audio/*-mix.mp3 web/dist/audio/`; also copy any model/asset folders the build needs (check `ls web/dist`; assets live under `web/dist/assets*` for films that use imported models).
2. Deploy the CONTENTS of `web/dist` to the host (index.html, app.js, fonts/, audio/, assets/). Keep the same URL so the user keeps one bookmark.
3. Tell the user the film's label and exactly what was and was not verified. The page has "Render in parts" and a lighter 810x1440 setting for phones that crash on full renders. The file saves under the YouTube title.

**Route 2: Remotion CLI on this machine (try on a machine with a GPU).** `npx remotion render src/index.ts <CompId> "out/render/<YouTube title>.mp4" --gl=angle --concurrency=4`. If WebGL is not available, use Route 3. This route is not proven end to end for the toon pipeline: render 30 frames first and compare to a still.

**Route 3: frame by frame through the page's own code path.** `tools/render_here.sh <CompId> [workers=4] [from] [to]` (software WebGL is slow, ~20 s/frame/worker; with a real GPU it is much faster). Test it on 8 frames before a full run, then it encodes with the film's mix.

Different GPUs render shadows, depth and glows differently: only the phone render verifies the phone.
