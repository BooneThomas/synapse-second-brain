# ADR-004: Text representation

**Status:** Accepted (Phase 2). Proposed by the builder; owner review pending.

## Context

Every note needs a numerical representation (vector) for the layout, clustering and search. The vector determines which concepts are "near" each other in the 3D map. The choice is between classical methods (bag of words, TF-IDF, LSA) and neural embeddings (sentence-transformers, OpenAI).

## Options Considered

### A. TF-IDF + TruncatedSVD = LSA, 48 dimensions (chosen)
- **Pros:** fully local, deterministic, fast, no API calls, explainable, works in the browser for search
- **Cons:** no semantic understanding beyond co-occurrence; "network" and "networks" are different words (no stemming)

### B. Neural embeddings (sentence-transformers)
- **Pros:** better semantic similarity; handles paraphrases and synonyms
- **Cons:** large model download (~90 MB+); slower; not portable to the browser; makes the project depend on PyTorch or similar

### C. TF-IDF without SVD
- **Pros:** simpler; direct word overlap scores
- **Cons:** very high-dimensional (~6,000); no latent structure; worse for the layout and search

### D. LSA with stemming
- **Pros:** "network" and "networks" become the same token
- **Cons:** harder to mirror exactly in JavaScript; reduces explainability; mixed results in evaluations

## Decision

Option A. The title is counted twice in the document text to boost title-word matches. 48 components capture the main topics with reasonable explained variance.

No stemming (Option D) because the tokenizer must be identical in Python and JavaScript, and stemming adds complexity and edge cases. The evaluation measures whether LSA beats plain TF-IDF despite this limitation.

Neural embeddings (Option B) are a planned optional extension (Phase X5) for personal builds, where download size is not a concern.

## Consequences

- **Positive:** the same math works in Python and in the browser; the index is a compact binary; reproducible builds.
- **Negative:** LSA misses pure-synonym matches where no co-occurrence exists in the corpus; no stemming means inflected forms are separate.
- **Measured:** LSA vs TF-IDF search quality is in `results/search_eval.json` and `docs/EVALUATION.md`.

## When I Would Choose Differently

For a larger corpus or when semantic quality matters more than browser portability, I would use sentence-transformers for the layout and clusters, keeping LSA only for the browser search.
