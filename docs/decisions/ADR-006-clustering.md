# ADR-006: Clustering and labels

**Status:** Accepted (Phase 2). Proposed by the builder; owner review pending.

## Context

Clusters group related concepts, give them a colour and a name, and define the brain regions. The choice of k (number of clusters) and the labelling method matter for the user experience.

## Options Considered

### A. k-means with silhouette-based k selection (chosen)
- **Pros:** simple, fast, well-understood; silhouette gives a principled k; reproducible
- **Cons:** assumes spherical clusters; sensitive to outliers; silhouette may not always pick the "intuitive" k

### B. HDBSCAN
- **Pros:** finds clusters of varying density; no k needed
- **Cons:** may leave many points as noise; harder to map to exactly k brain regions

### C. Spectral clustering
- **Pros:** handles non-convex clusters
- **Cons:** slower; needs a similarity matrix; harder to explain

## Decision

Option A. k-means (`n_init=10`, `random_state=42`) for every k from 8 to 16; cosine silhouette per k; highest silhouette wins (ties → smaller k).

Labels: class-based TF-IDF (mean TF-IDF of the cluster minus the mean of all notes) → top 3 terms joined with " · ". The anchor is the note closest to the cluster centroid. The config can override labels by anchor title.

Colours: hue from the azimuth of the cluster centroid in the galaxy (`atan2(z, x)`), saturation 0.85, lightness 0.62. This ensures neighbouring clusters get neighbouring hues.

## Consequences

- **Positive:** clusters are reproducible and fast to compute; the grid search is small (9 values of k).
- **Negative:** automatic labels are sometimes awkward (e.g. "data · learning · algorithm" is vague); the config override mitigates this.
- **Measured:** silhouette grid in `results/clusters_grid.csv`; cluster/link agreement (H4) in `results/cluster_link_agreement.json`.

## When I Would Choose Differently

For a larger corpus with more varied densities, HDBSCAN would avoid forcing every note into a cluster. For a fixed number of known categories, supervised assignment would be better.
