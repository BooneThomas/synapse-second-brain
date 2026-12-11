# ADR-015: Neural Embeddings for Layout

**Status:** Accepted (Phase X5). Proposed by the builder; owner review pending.

## Context

LSA (TF-IDF + TruncatedSVD, 48 dimensions) produces bag-of-words vectors. For 3D layout via
UMAP, these work well for topic-level clustering but cannot capture word order, synonyms, or
paraphrases. For personal builds with smaller, more nuanced corpora, neural embeddings can
produce a more meaningful spatial arrangement.

## Options Considered

1. **LSA only (status quo):** 48-d vectors, in-browser search, no additional dependencies.
   - Pro: lightweight, no model download, runs anywhere.
   - Con: layout misses semantic nuance; paraphrase search is weak.

2. **Neural embeddings for layout, LSA for search:** use sentence-transformers (all-MiniLM-L6-v2,
   384-d) for UMAP layout, keep LSA for the search index (which must run in-browser without a
   model).
   - Pro: better 3D layout, LSA search still works without a server.
   - Con: ~90 MB model download on first build, ~2× build time.

3. **Neural embeddings for everything:** embed search in neural vectors, serve from a backend.
   - Pro: best search quality.
   - Con: requires a server, breaks the static-site-no-server design.

## Decision

Option 2: neural embeddings for layout only, enabled via `embed_model: all-MiniLM-L6-v2`
in the config. The default remains LSA-only (no additional dependencies). The demo corpus
keeps LSA to stay dependency-free.

## Consequences

- **Positive:** personal builds get a substantially better 3D layout. The model is downloaded
  once and cached by sentence-transformers.
- **Negative:** adds ~90 MB download; `sentence-transformers` and `torch` become optional
  dependencies. Build time increases by ~10s for encoding.
- **Not measured yet:** layout trustworthiness comparison on the demo corpus (blocked by lock).

## When I Would Choose Differently

If the project added server-side search (e.g. for very large corpora), option 3 would be the
natural next step. For the current static-site design, neural layout + LSA search is the best
compromise.
