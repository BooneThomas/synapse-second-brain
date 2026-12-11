# Session Notes

## Current State
- **Phase:** 2 (The semantic map) — waiting for shared lock to build demo package
- **Last updated:** 2026-12-11 05:58 CET
- **Next step:** Build demo data package under shared lock, then visual check

## Completed
- Phase 0: Project skeleton, vendored three.js v0.187.0, all pipeline modules, CLI, Playwright+Chromium,
  tests (23 passed), ruff clean, mypy clean, CI/Pages workflows, fixture vault, configs
- Phase 1: Wikipedia ingest complete (1500 articles, 1392 with extract, 46/46 seeds resolved),
  DATA.md, snapshot.json, ADR-003
- Phase 3 code (ahead): Scene modules (nodes, edges, starfield, shell, labels, view),
  data loader, browser tokenizer, search, graph utilities, tween
- eval/search_queries.yaml committed before first eval run (25 queries)
- ADRs 003-007 written and committed
- 79 tests passing, ruff clean, mypy clean

## Commits
- d08df2f Phase 0 complete
- 5d4b4eb Tests, ADRs 003-007, layout fix
- cd7b903 Eval queries committed
- 16704a7 Data card, scene modules, browser search

## Background Jobs
- bjzi7lvgd: fixture build under shared lock (waiting for lock)
- b1lascb94: visual check (waiting for lock, started ~05:30)

## Open Problems
- Shared lock held by other builds — blocking demo build and visual checks
- Visual check screenshots still not captured

## Push Status
- Last push: 16704a7 (Phase 1 + scene code)
