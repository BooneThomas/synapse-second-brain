# ADR-005: 3D layout method

**Status:** Accepted (Phase 2). Proposed by the builder; owner review pending.

## Context

The 48-dimensional LSA vectors need to be projected to 3D for the Galaxy view. The layout should place similar concepts near each other.

## Options Considered

### A. UMAP (chosen)
- **Pros:** preserves local neighbourhoods well; reasonable global structure; fast; well-tested
- **Cons:** distorts global distances; non-deterministic without a seed; requires a compiled dependency (pynndescent)

### B. t-SNE
- **Pros:** excellent local structure
- **Cons:** collapses global structure; slower; perplexity sensitive; clusters look uniform in size regardless of content

### C. Force-directed layout (e.g. ForceAtlas2)
- **Pros:** spreads nodes based on links, not meaning
- **Cons:** layout reflects graph structure, not semantic similarity; the positions depend on edges, not vectors

### D. PCA
- **Pros:** fast, deterministic, linear
- **Cons:** only captures linear variance; 3D PCA from 48D loses most of the structure

## Decision

Option A with parameters: `n_components=3, n_neighbors=15, min_dist=0.15, metric="cosine", random_state=42`. Fallback to t-SNE if umap-learn cannot be installed.

## Consequences

- **Positive:** related concepts cluster spatially; the layout is reproducible with `random_state=42`.
- **Negative:** global distances are unreliable; "far" in the map does not mean "unrelated" at large scales.
- **Measured:** trustworthiness@10 (cosine) next to random positions in `results/layout_quality.json`.

## When I Would Choose Differently

For a 2D map (not 3D), t-SNE might look better because UMAP's global structure advantage is less visible in 2D. For a link-focused visualisation, force-directed layout would be appropriate.
