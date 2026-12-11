# ADR-008: Brain View as an Artistic Layout

**Status:** Accepted (Phase 4). Proposed by the builder; owner review pending.

## Context

The Galaxy view places nodes by semantic similarity (UMAP). We want a second view that
looks like a brain — recognisable as a brain shape at first glance, with clusters mapped
to regions. This is an artistic choice, not a neuroscientific claim.

## Options Considered

### A. Predefined brain mesh from a 3D model
- **Pro:** anatomically accurate shape
- **Con:** large asset, complex mapping, misleading if clusters are "in the frontal lobe"

### B. Parametric ellipsoid brain shape (chosen)
- **Pro:** lightweight (a few lines of math), easy to subdivide into regions, no external
  assets, clearly not a medical image
- **Con:** crude shape; relies on the shell to sell the visual

### C. No brain view
- **Pro:** simplest
- **Con:** misses the "second brain" metaphor that makes the project memorable

## Decision

Option B. The brain shape is built from two overlapping ellipsoids (left/right hemispheres)
plus a smaller central ellipsoid (brainstem). Points are sampled uniformly inside this
volume. Each cluster is assigned to a region (angular sector) using the Hungarian algorithm
to minimise the distance between the cluster's galaxy centroid and the region's centre. Nodes
are placed at sampled points within their region, maintaining relative distances from the
galaxy layout as much as a greedy assignment allows.

The shell (`shell.bin`) contains ~7,000 points on the surface, rendered as faint violet
particles with a slight shimmer, giving the brain its visible outline.

## Consequences

- **Positive:** instantly recognisable shape; morph animation between views is smooth;
  the About text explicitly states this is artistic, not neuroscience.
- **Negative:** relative distances within a cluster are distorted compared to the Galaxy
  view. Cross-cluster distances are determined by region assignment, not by semantics.
- **Risk:** if clusters are poorly balanced, some regions look crowded and others empty.
  Mitigated by the scoring that prefers balanced cluster sizes.

## When I Would Choose Differently

If neuroscientific accuracy mattered (e.g. a neuro research tool), I would use a real brain
atlas (e.g. AAL or Desikan-Killiany parcellation) and map topics to brain areas by function.
