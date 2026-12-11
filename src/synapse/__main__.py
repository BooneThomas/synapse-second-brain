"""CLI entry point for Synapse."""

from __future__ import annotations

import argparse
import contextlib
import logging
import sys
import time

from synapse import __version__

logger = logging.getLogger("synapse")


def _setup_logging() -> None:
    logging.basicConfig(
        format="%(asctime)s %(levelname)s %(message)s",
        datefmt="%H:%M:%S",
        level=logging.INFO,
    )


def cmd_ingest(args: argparse.Namespace) -> int:
    """Ingest sources into a corpus."""
    from synapse.config import load_config
    from synapse.sources import ingest_all

    t0 = time.monotonic()
    cfg = load_config(args.config)
    stats = ingest_all(cfg)
    elapsed = time.monotonic() - t0
    logger.info("ingest done notes=%d elapsed=%.1fs", stats["total"], elapsed)
    return 0


def cmd_build(args: argparse.Namespace) -> int:
    """Build the data package from a corpus."""
    from synapse.config import load_config
    from synapse.pipeline import run_build

    t0 = time.monotonic()
    cfg = load_config(args.config)
    run_build(cfg)
    elapsed = time.monotonic() - t0
    logger.info("build done elapsed=%.1fs", elapsed)
    return 0


def cmd_eval(args: argparse.Namespace) -> int:
    """Run evaluation (layout, clusters, search)."""
    from synapse.config import load_config
    from synapse.searcheval import run_eval

    t0 = time.monotonic()
    cfg = load_config(args.config)
    run_eval(cfg)
    elapsed = time.monotonic() - t0
    logger.info("eval done elapsed=%.1fs", elapsed)
    return 0


def cmd_serve(args: argparse.Namespace) -> int:
    """Serve the site locally."""
    import functools
    import http.server
    from pathlib import Path

    root = Path(__file__).resolve().parent.parent.parent
    port = args.port

    handler = functools.partial(http.server.SimpleHTTPRequestHandler, directory=str(root))
    with http.server.HTTPServer(("", port), handler) as httpd:
        data_param = f"?data={args.data}" if args.data else ""
        url = f"http://localhost:{port}/site/{data_param}"
        logger.info("serving at %s", url)
        print(url)
        with contextlib.suppress(KeyboardInterrupt):
            httpd.serve_forever()
    return 0


def cmd_check_visual(args: argparse.Namespace) -> int:
    """Run headless visual checks."""
    from synapse.visual import run_visual_check

    t0 = time.monotonic()
    result = run_visual_check(data_path=args.data)
    elapsed = time.monotonic() - t0
    logger.info(
        "visual check done pass=%s screenshots=%d errors=%d elapsed=%.1fs",
        result["pass"],
        result["screenshots"],
        result["errors"],
        elapsed,
    )
    return 0 if result["pass"] else 1


def main() -> int:
    _setup_logging()

    parser = argparse.ArgumentParser(
        prog="synapse", description="Synapse: a living 3D map of knowledge"
    )
    parser.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    sub = parser.add_subparsers(dest="command")

    p_ingest = sub.add_parser("ingest", help="Ingest sources into a corpus")
    p_ingest.add_argument("--config", required=True, help="Path to the build config YAML")

    p_build = sub.add_parser("build", help="Build the data package from a corpus")
    p_build.add_argument("--config", required=True, help="Path to the build config YAML")

    p_eval = sub.add_parser("eval", help="Run evaluation")
    p_eval.add_argument("--config", required=True, help="Path to the build config YAML")

    p_serve = sub.add_parser("serve", help="Serve the site locally")
    p_serve.add_argument("--data", default=None, help="Path to a data package")
    p_serve.add_argument("--port", type=int, default=8000, help="Port number")

    p_visual = sub.add_parser("check-visual", help="Run headless visual checks")
    p_visual.add_argument("--data", default=None, help="Path to a data package")

    args = parser.parse_args()
    if args.command is None:
        parser.print_help()
        return 0

    commands = {
        "ingest": cmd_ingest,
        "build": cmd_build,
        "eval": cmd_eval,
        "serve": cmd_serve,
        "check-visual": cmd_check_visual,
    }
    try:
        return commands[args.command](args)
    except Exception:
        logger.exception("internal error")
        return 2


if __name__ == "__main__":
    sys.exit(main())
