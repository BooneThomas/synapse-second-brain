# ADR-002: Test and visual-check strategy

**Status:** Accepted (Phase 0). Proposed by the builder; owner review pending.

## Context

The project has a Python pipeline and a JavaScript WebGL site. Tests must cover both, plus the visual output that only a browser can render. The machine has no GPU; Chromium uses SwiftShader (software rendering).

## Options Considered

### A. pytest + ruff + mypy + Playwright + Node.js test runner (chosen)
- **Pros:** comprehensive: unit tests for Python and JS, lint and types for Python, headless browser for screenshots and DOM checks; familiar tools
- **Cons:** Playwright + Chromium is a heavy install; SwiftShader screenshots are not pixel-perfect

### B. Jest for JavaScript, pytest for Python, no browser
- **Pros:** simpler setup
- **Cons:** cannot test the WebGL scene; cannot verify browser/Python search parity

### C. Cypress instead of Playwright
- **Pros:** good UI testing
- **Cons:** heavier; Playwright integrates better with Python

## Decision

Option A.

- **Python:** pytest with markers (`data`, `slow`, `browser`); ruff for lint and formatting; mypy strict on `src/synapse/`.
- **JavaScript:** pure modules tested with Node.js `--test`; browser-dependent tests run in the headless browser through Playwright.
- **Visual check:** `python -m synapse check-visual` launches Chromium with `--use-angle=swiftshader`, opens the site with `?test=1` (no animation, fixed clock), captures JPEG screenshots, checks the console for errors, and detects a blank canvas using greyscale standard deviation and non-background pixel share.
- **Coverage:** 80% on `src/synapse/`.
- **CI:** lint + types + fast tests (no network, no browser) in GitHub Actions; the visual check is a local/manual step because it needs Chromium.

## Consequences

- **Positive:** every phase ends with green tests and a visual screenshot; bugs in the browser–Python parity are caught automatically.
- **Negative:** frame rate and true visual quality can only be judged on a real GPU — those are owner tasks.
- **Risks:** SwiftShader may render differently from hardware WebGL in edge cases.

## When I Would Choose Differently

If the project had GPU CI runners, the visual check would run in CI with real GPU screenshots.
