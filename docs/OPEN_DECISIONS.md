# Open Decisions

Decisions not settled by the plan, made during the build. Each links to its ADR.

| # | Decision | Chosen | Main alternative | ADR | Effort to reverse |
|---|---|---|---|---|---|
| 1 | Technology stack | Raw three.js vendored, vanilla JS, Python pipeline | React Three Fiber + bundler | [ADR-001](decisions/ADR-001-stack.md) | Medium (rewrite JS, add build step) |
| 2 | Test strategy | pytest + Playwright + Node.js runner | Jest + no browser | [ADR-002](decisions/ADR-002-test-visual-check.md) | Low (swap test runner) |
