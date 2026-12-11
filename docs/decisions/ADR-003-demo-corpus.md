# ADR-003: Demo corpus selection

**Status:** Accepted (Phase 1). Proposed by the builder; owner review pending.

## Context

The public demo needs a corpus that is interesting, well-linked, and large enough to show clusters and search, but small enough to load quickly in a browser. The target is ~1,500 articles.

## Options Considered

### A. 1-hop expansion from seed articles (chosen)
- Start with 46 seed articles about AI, computer science, mathematics and related fields.
- Collect the outgoing links of all seeds; score each candidate by the number of seeds that link to it.
- Exclude disambiguation pages, "List of" / "Index of" / "Outline of" / "Timeline of" / "Glossary of" pages, and purely numeric titles.
- Keep all seeds plus the best-scoring candidates up to N = 1,500.
- **Pros:** stays close to the topic; well-connected; reproducible.
- **Cons:** favours well-linked, general articles; misses niche topics that only one seed links to.

### B. Category-based selection
- Pick articles from Wikipedia categories.
- **Pros:** broader coverage; can target specific sub-fields.
- **Cons:** categories are noisy; many articles have thin extracts; harder to control the size.

### C. Manual curation
- Hand-pick 1,500 articles.
- **Pros:** highest quality; no junk.
- **Cons:** enormous effort; not reproducible; subjective.

## Decision

Option A. The 1-hop expansion is reproducible, polite to the Wikipedia API, and gives a connected graph. The bias towards general articles is documented in the README and STUDY_GUIDE as a known limitation.

## Consequences

- **Positive:** the corpus is well-connected (most articles have many links within the set); clusters correspond to recognisable fields.
- **Negative:** niche topics (e.g. a specific algorithm only mentioned by one seed) may be missing; the corpus skews towards popular, well-linked articles.
- **Measured:** the exact counts, resolved seeds, exclusion breakdown and extract coverage are in `results/snapshot.json` and `docs/DATA.md`.

## When I Would Choose Differently

For a corpus that covers a broader or more balanced set of topics, category-based selection with a minimum link threshold would work better. For a showcase of a specific sub-field, manual curation would be worth the effort.
