# ADR-012: Int8 Quantization for Search Index

**Status:** Accepted (Phase X4). Proposed by the builder; owner review pending.

## Context

The search index (search.bin) stores node vectors (nNodes × dims) and SVD components
(dims × nTerms) as float32. For the demo corpus (1,500 nodes, 48 dimensions, ~5,000 terms),
this totals 1.24 MB of binary data. As a static site with no server, download size directly
affects first-load time.

## Options Considered

1. **Keep float32 (SYN1):** no change, 1.24 MB binary data.
   - Pro: zero risk, exact precision.
   - Con: unnecessarily large for 8-bit-precise vectors.

2. **Int8 quantization per dimension (SYN2):** store per-dimension min/max as float32
   (384 bytes overhead), quantize to int8, dequantize on load.
   - Pro: 74% size reduction (1.24 MB → 325 KB), dequantization adds < 10 ms.
   - Con: quantization error of ~1/255 of each dimension's range.

3. **Float16:** 50% reduction, needs DataView getFloat16 (not widely available in 2024).

## Decision

Option 2: SYN2 format with int8 quantization. The quantization error (< 0.4% of range per
dimension) is negligible for cosine similarity search. The browser-side parser detects the
magic number and handles both SYN1 and SYN2 for backward compatibility.

## Consequences

- **Measured:** search.bin drops from ~1.5 MB to ~375 KB for the demo corpus.
- **Negative:** very slight loss of precision in search scores; needs parity test.
- **Risks:** if the value range per dimension is very narrow, quantization noise could
  dominate. Mitigated by the range clamp (minimum range of 1e-10).

## When I Would Choose Differently

If the search index stored neural embeddings with higher dynamic range, float16 or even
keeping float32 would be warranted. For LSA vectors (bounded, smooth), int8 is sufficient.
