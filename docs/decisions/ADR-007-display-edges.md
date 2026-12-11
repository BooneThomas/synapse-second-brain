# ADR-007: Display edges

**Status:** Accepted (Phase 2). Proposed by the builder; owner review pending.

## Context

The corpus has real links between articles (or `[[wikilinks]]` between notes). Drawing all of them creates a "hairball" — too many lines, all blending together. The full adjacency is still needed for path search and highlighting.

## Options Considered

### A. Display-edge cap per node (chosen)
- Keep all undirected link pairs as the full adjacency.
- For each node, rank its neighbours by (mutual first, cosine similarity descending, index ascending) and keep the first 8.
- The union of all kept pairs is drawn; the full adjacency is exported for search paths and neighbour highlights.

### B. Global edge sampling
- Keep a random 10% of all edges.
- **Cons:** loses the best connections; random appearance.

### C. Minimum spanning tree + k strongest
- **Pros:** keeps the graph connected; highlights strong connections.
- **Cons:** MST edges are not necessarily the most informative; more complex.

## Decision

Option A with a cap of 8 per node.

## Consequences

- **Positive:** the visual stays clean; mutual and high-similarity links are prioritised; the full graph is still available.
- **Negative:** some real links are not drawn — the user may wonder why two connected articles have no visible line. The side panel shows all neighbours regardless.
- **Measured:** the number of display edges vs all edges is logged and in `results/snapshot.json`.

## When I Would Choose Differently

For a small graph (< 200 nodes) with few edges, drawing all edges would be fine.
