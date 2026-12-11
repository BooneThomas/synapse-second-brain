"""Record a showcase video of Synapse: intro → morph → search pulse."""

from __future__ import annotations

import functools
import http.server
import shutil
import threading
import time
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
SITE_DIR = REPO_ROOT / "site"
SCREENSHOTS_DIR = REPO_ROOT / "docs" / "screenshots"

CHROMIUM_ARGS = [
    "--use-angle=swiftshader",
    "--enable-unsafe-swiftshader",
    "--ignore-gpu-blocklist",
    "--no-sandbox",
    "--disable-dev-shm-usage",
]


def _start_server(port: int = 0) -> tuple[http.server.HTTPServer, int]:
    handler = functools.partial(
        http.server.SimpleHTTPRequestHandler,
        directory=str(REPO_ROOT),
    )
    server = http.server.HTTPServer(("127.0.0.1", port), handler)
    actual_port = server.server_address[1]
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    return server, actual_port


def record() -> Path:
    from playwright.sync_api import sync_playwright

    server, port = _start_server()
    base_url = f"http://127.0.0.1:{port}/site/"

    output_dir = SCREENSHOTS_DIR
    output_dir.mkdir(parents=True, exist_ok=True)
    video_tmp = REPO_ROOT / "local" / "video-tmp"
    video_tmp.mkdir(parents=True, exist_ok=True)

    try:
        with sync_playwright() as p:
            browser = p.chromium.launch(args=CHROMIUM_ARGS)
            context = browser.new_context(
                viewport={"width": 1280, "height": 720},
                record_video_dir=str(video_tmp),
                record_video_size={"width": 1280, "height": 720},
            )
            page = context.new_page()

            page.goto(base_url, wait_until="networkidle", timeout=30000)

            # Wait for ready
            page.wait_for_function(
                "window.synapse && window.synapse.ready", timeout=15000
            )

            # Let the intro play (3s)
            time.sleep(3.5)

            # Switch to galaxy view
            page.evaluate("window.synapse.setView('galaxy', {instant: false})")
            time.sleep(2.5)

            # Switch back to brain
            page.evaluate("window.synapse.setView('brain', {instant: false})")
            time.sleep(2.0)

            # Fire a search pulse
            page.evaluate(
                "window.synapse.pulse('how computers understand images')"
            )
            time.sleep(3.0)

            # Hover a node for a moment
            page.evaluate("window.synapse.hoverIdx(50)")
            time.sleep(1.5)

            # Select it
            page.evaluate("window.synapse.selectIdx(50)")
            time.sleep(2.0)

            # Close
            page.close()
            context.close()
            browser.close()

        # Find the recorded video
        videos = list(video_tmp.glob("*.webm"))
        if not videos:
            raise RuntimeError("No video recorded")

        dest = output_dir / "showcase.webm"
        shutil.move(str(videos[0]), str(dest))
        print(f"Video saved: {dest} ({dest.stat().st_size / 1024:.0f} KB)")
        return dest

    finally:
        server.shutdown()
        # Clean up temp dir
        if video_tmp.exists():
            shutil.rmtree(video_tmp, ignore_errors=True)


if __name__ == "__main__":
    record()
