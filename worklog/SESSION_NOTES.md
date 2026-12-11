# Session Notes

## Current State
- **Phase:** All code complete (0-8), waiting for shared lock to run demo build and visual checks
- **Last updated:** 2026-12-11 06:25 CET
- **Next step:** Lock frees → demo build runs → visual checks → eval run → fill in real numbers
- **Lock holder:** fifteen-minute-city download (Overpass API down, attempt 40+, retries every 120s)
- **Demo build:** queued with flock --timeout 3600 (background job b9ylhurhv)

## Completed Code
- Phase 0: Full skeleton, vendored three.js, CLI, Playwright, CI/Pages workflows
- Phase 1: Wikipedia ingest (1500 articles), Markdown source, DATA.md, snapshot.json
- Phase 2: text.py, embed.py, layout.py, clusters.py, edges.py, export.py, searcheval.py, pipeline.py
- Phase 3: index.html, style.css, main.js, all scene modules (nodes, edges, starfield, shell, labels, view)
- Phase 4: brain.py, shell.js, view.js (morph), view toggle
- Phase 5: Raycasting, hover, select, side panel, legend, keyboard shortcuts, fly-to
- Phase 6: text.js, search.js, pulse.js, search UI, graph.js
- Phase 7: Intro boot sequence, About modal, reduced motion, WebGL fallback, favicon, OG tags
- Phase 8: my-brain.example.yaml, reproduce.sh, README, STUDY_GUIDE.md (Dutch), GLOSSARY

## Completed Docs
- BUILD_LOG.md: Phases 0-7 documented
- EVALUATION.md: template with pending numbers
- PROGRESS.md: checkboxes updated
- All 11 ADRs
- GLOSSARY: 24 terms
- DATA.md, ENVIRONMENT.md, OPEN_DECISIONS.md

## Tests
- 79 Python tests passing (pytest)
- 36 JavaScript tests passing (node --test)
- ruff clean, mypy clean

## Commits
- d08df2f Phase 0 complete
- 5d4b4eb Tests, ADRs 003-007, layout fix
- cd7b903 Eval queries committed
- 16704a7 Data card, scene modules, browser search
- 463fef6 Phase 1 build log, ADRs 008-011, glossary
- f38a908 Fix search.bin, pulse animation, intro sequence
- 4ec7cbc README, Dutch study guide, export/data loader fixes
- 677ea73 Add favicon and Open Graph meta tags
- 6c33056 Add JS unit tests, evaluation template, build log through Phase 7
- 9d25a33 Expand visual check to capture multiple screenshots
- 7cc1364 Document Phase 8 build log, update session notes
- 873ecaf Add search formula tests, detect site data in visual check
- 2d8e705 Fix view-aware labels and pulse positions

## Background Jobs
- b9ylhurhv: demo build (flock --timeout 3600, waiting for lock)
Lock held by PID 179745 (fifteen-minute-city download, Overpass API down)

## Remaining Work (once lock frees)
1. Demo build completes → site/data/ populated
2. Run visual check → capture screenshots
3. Visual iterations (at least 2) on the look
4. Run eval → results/search_eval.json → fill EVALUATION.md numbers
5. Fill real numbers in README, STUDY_GUIDE.md
6. brain_neighbourhood.json from demo build
7. Phase 8 BUILD_LOG section
8. Clean-clone check in /tmp
9. og.jpg from screenshot
10. MORNING_REPORT.md (Dutch) during wrap-up

## Push Status
- Last push: 6c33056 (all current work pushed)
