"""Headless browser visual checks: screenshots, console errors, blank-canvas detection."""

from __future__ import annotations

import functools
import http.server
import logging
import threading
import time
from pathlib import Path

import numpy as np
from PIL import Image

logger = logging.getLogger("synapse.visual")

REPO_ROOT = Path(__file__).resolve().parent.parent.parent
SCREENSHOTS_DIR = REPO_ROOT / "docs" / "screenshots"

CHROMIUM_ARGS = [
    "--use-angle=swiftshader",
    "--enable-unsafe-swiftshader",
    "--ignore-gpu-blocklist",
    "--no-sandbox",
    "--disable-dev-shm-usage",
]


def is_blank_canvas(
    img: Image.Image, bg_threshold: float = 5.0, non_bg_share: float = 0.005
) -> bool:
    """Check if a screenshot shows a blank (nearly uniform) canvas.

    Returns True if the image is considered blank:
    - greyscale standard deviation below bg_threshold, OR
    - share of non-background pixels below non_bg_share
    """
    arr = np.array(img.convert("L"), dtype=np.float32)
    std = float(np.std(arr))
    if std < bg_threshold:
        return True
    median = float(np.median(arr))
    non_bg = float(np.mean(np.abs(arr - median) > 15))
    return non_bg < non_bg_share


def _start_server(port: int = 0) -> tuple[http.server.HTTPServer, int]:
    """Start a local HTTP server for the site."""
    handler = functools.partial(
        http.server.SimpleHTTPRequestHandler,
        directory=str(REPO_ROOT),
    )
    server = http.server.HTTPServer(("127.0.0.1", port), handler)
    actual_port = server.server_address[1]
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    return server, actual_port


def run_visual_check(
    data_path: str | None = None,
    screenshots: list[tuple[str, str, int, int]] | None = None,
) -> dict[str, object]:
    """Run the visual check: serve the site, take screenshots, check for errors.

    Returns a dict with pass/fail, screenshot count, error count.
    """
    from playwright.sync_api import sync_playwright

    SCREENSHOTS_DIR.mkdir(parents=True, exist_ok=True)

    server, port = _start_server()
    base_url = f"http://127.0.0.1:{port}/site/"
    if data_path:
        base_url += f"?data={data_path}&test=1"
    else:
        base_url += "?test=1"

    console_errors: list[str] = []
    page_errors: list[str] = []
    screenshot_files: list[str] = []
    is_pass = True

    has_data = data_path is not None or (REPO_ROOT / "site" / "data" / "graph.json").exists()

    if screenshots is None:
        screenshots = [
            ("00-toolchain", base_url, 1280, 800),
        ]

    # Actions to run before each screenshot (view switches, search, etc.)
    screenshot_actions: dict[str, list[str]] = {}
    if has_data:
        # Build full screenshot set when we have real data
        screenshots = [
            ("00-toolchain", base_url, 1280, 800),
            ("01-brain", base_url, 1280, 800),
            ("02-galaxy", base_url, 1280, 800),
            ("03-hover", base_url, 1280, 800),
            ("04-selected", base_url, 1280, 800),
            ("05-search-pulse", base_url, 1280, 800),
            ("06-mobile", base_url, 390, 844),
            ("07-legend-solo", base_url, 1280, 800),
        ]
        screenshot_actions = {
            "01-brain": [
                "window.synapse.setView('brain', {instant: true})",
            ],
            "02-galaxy": [
                "window.synapse.setView('galaxy', {instant: true})",
            ],
            "03-hover": [
                "window.synapse.setView('brain', {instant: true})",
                "window.synapse.hoverIdx(50)",
            ],
            "04-selected": [
                "window.synapse.setView('brain', {instant: true})",
                "window.synapse.selectIdx(50)",
            ],
            "05-search-pulse": [
                "window.synapse.setView('brain', {instant: true})",
                "window.synapse.pulse('how computers understand images')",
            ],
            "06-mobile": [
                "window.synapse.setView('brain', {instant: true})",
            ],
            "07-legend-solo": [
                "window.synapse.setView('galaxy', {instant: true})",
                "window.synapse.soloCluster(0)",
            ],
        }

    try:
        with sync_playwright() as p:
            browser = p.chromium.launch(args=CHROMIUM_ARGS)

            for name, url, width, height in screenshots:
                page = browser.new_page(viewport={"width": width, "height": height})

                errors: list[str] = []

                def _on_console(msg: object, _err: list[str] = errors) -> None:
                    if getattr(msg, "type", None) == "error":
                        _err.append(f"console.error: {getattr(msg, 'text', '')}")

                def _on_pageerror(err: object, _err: list[str] = errors) -> None:
                    _err.append(f"pageerror: {err}")

                page.on("console", _on_console)
                page.on("pageerror", _on_pageerror)

                logger.info("navigating to %s (%dx%d)", url, width, height)
                page.goto(url, wait_until="networkidle", timeout=30000)

                # Wait for synapse.ready
                try:
                    page.wait_for_function("window.synapse && window.synapse.ready", timeout=15000)
                except Exception:
                    logger.warning("synapse.ready not set after 15s for %s", name)

                # Run any pre-screenshot actions
                actions = screenshot_actions.get(name, [])
                for action in actions:
                    page.evaluate(action)
                    time.sleep(0.5)
                if "pulse" in name:
                    time.sleep(1.5)

                # Set clock for reproducible screenshot
                page.evaluate("window.synapse && window.synapse.setClock(2.0)")
                time.sleep(0.5)

                # Take screenshot
                out_path = SCREENSHOTS_DIR / f"{name}.jpg"
                page.screenshot(path=str(out_path), type="jpeg", quality=85)
                screenshot_files.append(str(out_path))
                logger.info("screenshot saved: %s", out_path)

                # Check for blank canvas
                img = Image.open(out_path)
                if is_blank_canvas(img):
                    logger.error("BLANK canvas detected in %s", name)
                    is_pass = False

                console_errors.extend(errors)
                page.close()

            browser.close()
    finally:
        server.shutdown()

    if console_errors:
        for err in console_errors:
            logger.error("browser error: %s", err)
        is_pass = False

    return {
        "pass": is_pass,
        "screenshots": len(screenshot_files),
        "screenshot_files": screenshot_files,
        "errors": len(console_errors),
        "console_errors": console_errors,
        "page_errors": page_errors,
    }
