#!/usr/bin/env bash
# Reproduce all data files, results and visual checks from the cached corpus.
# Usage: bash scripts/reproduce.sh
#
# Prerequisites:
#   - Python 3.12 with uv
#   - .venv with dependencies installed
#   - data/cache/ populated (from a prior ingest or manual copy)
#   - Chromium system libraries (see docs/ENVIRONMENT.md)

set -euo pipefail

LOCK="/tmp/heavy-jobs.lock"
CONFIG="configs/demo-wikipedia.yaml"

echo "=== Step 1: Ingest from cache ==="
python -m synapse ingest --config "$CONFIG"

echo "=== Step 2: Build data package ==="
flock "$LOCK" python -m synapse build --config "$CONFIG"

echo "=== Step 3: Evaluate ==="
flock "$LOCK" python -m synapse eval --config "$CONFIG"

echo "=== Step 4: Run tests ==="
ruff check src/ tests/
ruff format --check src/ tests/
mypy src/
pytest tests/ -x -q
node --test tests/js/*.mjs

echo "=== Step 5: Visual check ==="
flock "$LOCK" python -m synapse check-visual

echo "=== Done ==="
echo "Data package: site/data/"
echo "Results: results/"
echo "Screenshots: docs/screenshots/"
