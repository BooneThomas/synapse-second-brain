# ADR-010: In-Browser Search and Binary Format

**Status:** Accepted (Phase 6). Proposed by the builder; owner review pending.

## Context

The site needs semantic search without a server. The search index (vocabulary, IDF weights,
SVD components, node vectors) must be shipped to the browser in a compact format. The browser
search must produce identical results to the Python reference implementation.

## Options Considered

### A. JSON search index
- **Pro:** simple to load; human-readable
- **Con:** 48-d float32 vectors for 1,500 nodes + a ~5,000-term vocabulary as JSON is
  large (~6 MB) and slow to parse

### B. Custom binary format with magic and header (chosen)
- **Pro:** compact (~1.2 MB for the demo corpus); fast to load with `ArrayBuffer`;
  `Float32Array` views directly on the buffer avoid copying; magic bytes catch format errors
- **Con:** requires a parser on both sides; not human-readable

### C. Protobuf / FlatBuffers
- **Pro:** schema-defined; zero-copy reads
- **Con:** adds a dependency (or a vendored decoder); overkill for a simple flat layout

## Decision

Option B. `search.bin` has the format:

```
[SYN1]  4 bytes magic
[uint32 nNodes] [uint32 nTerms] [uint32 dims]   header (12 bytes)
[float32 × nNodes × dims]      node vectors
[float32 × dims × nTerms]      SVD components
[float32 × nTerms]             IDF weights
[null-terminated UTF-8 strings × nTerms]  vocabulary
```

The browser loads the buffer, creates `Float32Array` views on it, builds a vocab-to-index
map, and performs the same TF-IDF → project → cosine scoring as the Python reference.

The search formula:
1. Tokenize query (identical tokenizer in `text.js`).
2. Build query TF-IDF vector: `(1 + log(count)) × idf[term]`, L2-normalise.
3. Project to LSA space: `z = components @ query_weights`, L2-normalise.
4. Score each node: `dot(nodeVector, z)` + 0.05 × title-overlap boost.
5. Return top-k by score.

## Consequences

- **Positive:** zero server cost; instant results; parity test proves equivalence.
- **Negative:** full index loaded in memory (~1.2 MB); search is O(n×d) per query.
  Fine for 1,500 nodes; would not scale to 100k without an approximate index.
- **Risk:** tokenizer divergence (Python vs JS). Mitigated by the tokenizer parity test
  (`tests/fixture/tokenizer_cases.json` run in both languages).

## When I Would Choose Differently

For > 50k nodes, I would add an HNSW index (shipped as a binary file) or switch to a
server-side search endpoint. For multilingual corpora, the tokenizer would need Unicode-aware
word boundaries (e.g. ICU segmentation).
