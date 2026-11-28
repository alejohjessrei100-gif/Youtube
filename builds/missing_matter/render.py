"""Renders frames with headless Chromium.

Usage:
  python render.py                 # every frame -> frames/f_00001.png ... (skips ones on disk)
  python render.py --frames 1,90   # only these frames
  python render.py --out qa/stills # write somewhere else
Serves this folder on 127.0.0.1, opens N pages (CPU cores - 2, at least 1) at 1080x1920.
"""
import argparse, asyncio, functools, http.server, os, socketserver, sys, threading, time
from playwright.async_api import async_playwright

ROOT = os.path.dirname(os.path.abspath(__file__))


def serve():
    class Quiet(http.server.SimpleHTTPRequestHandler):
        def log_message(self, *a, **k):
            pass
    handler = functools.partial(Quiet, directory=ROOT)
    httpd = socketserver.ThreadingTCPServer(("127.0.0.1", 0), handler)
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    return httpd


async def worker(browser, url, frames, out, done):
    page = await browser.new_page(viewport={"width": 1080, "height": 1920}, device_scale_factor=1)
    errors = []
    page.on("pageerror", lambda e: errors.append(str(e)))
    await page.goto(url)
    await page.wait_for_function("window.ready === true", timeout=60000)
    for f in frames:
        path = os.path.join(out, f"f_{f:05d}.png")
        if os.path.exists(path):
            done.append(f)
            continue
        await page.evaluate(f"window.renderFrame({f})")
        await page.screenshot(path=path + ".tmp.png", clip={"x": 0, "y": 0, "width": 1080, "height": 1920})
        os.replace(path + ".tmp.png", path)
        done.append(f)
        if errors:
            raise RuntimeError(f"page error at frame {f}: {errors}")
    await page.close()


async def main(args):
    httpd = serve()
    url = f"http://127.0.0.1:{httpd.server_address[1]}/scene/index.html"
    out = os.path.join(ROOT, args.out)
    os.makedirs(out, exist_ok=True)
    async with async_playwright() as p:
        browser = await p.chromium.launch(executable_path=os.environ.get("CHROME", "/opt/pw-browsers/chromium"), args=["--headless", "--no-sandbox"])
        probe = await browser.new_page(viewport={"width": 1080, "height": 1920})
        await probe.goto(url)
        await probe.wait_for_function("window.ready === true", timeout=60000)
        total = await probe.evaluate("window.TOTAL_FRAMES")
        await probe.close()
        frames = [int(x) for x in args.frames.split(",")] if args.frames else list(range(1, total + 1))
        n = max(1, (os.cpu_count() or 2) - 2) if not args.pages else args.pages
        n = min(n, len(frames))
        chunks = [frames[i::n] for i in range(n)]
        done = []
        t0 = time.time()
        task = asyncio.gather(*[worker(browser, url, c, out, done) for c in chunks])
        while not task.done():
            await asyncio.sleep(5)
            if len(frames) > 20:
                el = time.time() - t0
                print(f"  {len(done)}/{len(frames)} frames, {el:.0f}s", flush=True)
        await task
        el = time.time() - t0
        await browser.close()
    print(f"rendered {len(frames)} frames with {n} pages in {el:.1f}s "
          f"({el / max(1, len(frames)) * n:.2f}s per frame per page, total frames {total})")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--frames")
    ap.add_argument("--out", default="frames")
    ap.add_argument("--pages", type=int)
    asyncio.run(main(ap.parse_args()))
