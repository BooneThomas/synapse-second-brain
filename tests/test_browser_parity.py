"""Browser-Python search parity test.

Compares browser search results against the Python reference results
stored in results/search_eval.json. Requires Playwright and demo data.
"""

from __future__ import annotations

import functools
import http.server
import json
import threading
from pathlib import Path

import pytest

REPO_ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = REPO_ROOT / "site" / "data"
EVAL_FILE = REPO_ROOT / "results" / "search_eval.json"

CHROMIUM_ARGS = [
    "--use-angle=swiftshader",
    "--enable-unsafe-swiftshader",
    "--ignore-gpu-blocklist",
    "--no-sandbox",
    "--disable-dev-shm-usage",
]

pytestmark = [
    pytest.mark.skipif(
        not (DATA_DIR / "graph.json").exists(),
        reason="Demo data not built",
    ),
    pytest.mark.skipif(
        not EVAL_FILE.exists(),
        reason="search_eval.json not found",
    ),
]

SAMPLE_QUERIES = [
    "machine learning",
    "gradient descent",
    "reinforcement learning",
    "natural language processing",
    "convolutional neural network",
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


@pytest.fixture(scope="module")
def python_top5() -> dict[str, list[str]]:
    """Load Python reference top-5 from committed eval results."""
    data = json.loads(EVAL_FILE.read_text())
    out = {}
    for entry in data.get("queries", []):
        q = entry["query"]
        if q in SAMPLE_QUERIES:
            out[q] = entry.get("lsa_top5", [])[:5]
    return out


@pytest.fixture(scope="module")
def browser_top5() -> dict[str, list[str]]:
    """Run queries in the browser and collect top-5."""
    from playwright.sync_api import sync_playwright

    server, port = _start_server()
    base_url = f"http://127.0.0.1:{port}/site/?test=1"

    try:
        with sync_playwright() as p:
            browser = p.chromium.launch(args=CHROMIUM_ARGS)
            page = browser.new_page(viewport={"width": 800, "height": 600})
            page.goto(base_url, wait_until="networkidle", timeout=30000)
            page.wait_for_function(
                "window.synapse && window.synapse.ready", timeout=15000
            )

            results = {}
            for q in SAMPLE_QUERIES:
                hits = page.evaluate(
                    f"""(() => {{
                        const r = window.synapse.search({json.dumps(q)});
                        return r.slice(0, 5).map(h => h.title);
                    }})()"""
                )
                results[q] = hits

            browser.close()
    finally:
        server.shutdown()

    return results


def test_parity_overlap(
    python_top5: dict[str, list[str]],
    browser_top5: dict[str, list[str]],
) -> None:
    """Browser and Python top-5 should overlap by at least 60%.

    Int8 quantization introduces rounding that can swap adjacent-score results,
    so exact match is not expected with SYN2 format.
    """
    total_overlap = 0
    total_possible = 0
    details = []

    for q in SAMPLE_QUERIES:
        py = set(python_top5.get(q, []))
        br = set(browser_top5.get(q, []))
        if not py:
            continue
        overlap = len(py & br)
        total_overlap += overlap
        total_possible += max(len(py), len(br))
        if py != br:
            details.append(f"  {q}: overlap={overlap}/5, only-py={py - br}, only-br={br - py}")

    if total_possible == 0:
        pytest.skip("No overlapping queries")

    pct = total_overlap / total_possible
    msg = f"Overall overlap: {pct:.0%}\n" + "\n".join(details) if details else ""
    assert pct >= 0.6, f"Parity too low ({pct:.0%}):\n{msg}"
