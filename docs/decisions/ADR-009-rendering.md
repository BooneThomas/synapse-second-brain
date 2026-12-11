# ADR-009: Rendering Approach

**Status:** Accepted (Phase 3). Proposed by the builder; owner review pending.

## Context

The site renders up to 1,500 nodes, ~12,000 edges, 4,000 starfield particles, and ~7,000
brain shell particles — all in 3D with glow effects. The rendering must be smooth on
mid-range hardware and produce deterministic screenshots in a headless (SwiftShader) browser.

## Options Considered

### A. Individual meshes per node
- **Pro:** simple to reason about, easy to change per-node
- **Con:** 1,500 draw calls kill frame rate; not feasible

### B. InstancedMesh with standard material
- **Pro:** one draw call per category, built-in lighting
- **Con:** standard materials don't support the custom halo effect or firing animation

### C. Single Points/LineSegments with ShaderMaterial (chosen)
- **Pro:** one draw call for all nodes, one for all edges; full control over the visual;
  attributes per vertex enable highlight/fire without rebuilding geometry
- **Con:** requires hand-written GLSL; point sprites have a maximum size

### D. GPU particle system (GPUComputationRenderer)
- **Pro:** millions of particles possible
- **Con:** overkill for 1,500 nodes; debugging is harder; SwiftShader support unclear

## Decision

Option C. Neurons are a single `THREE.Points` with a `ShaderMaterial` that renders a soft
circle with a Gaussian halo. Synapses are a single `THREE.LineSegments` with a shader that
adds travelling pulses (hash of seed and 6-second time window selects ~4% of edges per
window). Additive blending on both; `depthWrite: false`.

Post-processing: `UnrealBloomPass` (strength 1.1, radius 0.55, threshold 0.08) creates the
glow. ACES filmic tone mapping + sRGB output keep the colours from blowing out.

Labels use `CSS2DRenderer` (HTML divs positioned in 3D) rather than texture-based labels,
so they remain crisp at any zoom and are styled with CSS.

## Consequences

- **Positive:** one draw call per object type; attributes make hover/select/fire instant
  (no geometry rebuild); deterministic via seeded PRNG; bloom works with SwiftShader.
- **Negative:** point sprites have a browser-dependent max size (usually 128–256px); at
  extreme zoom, nodes cap out. The plan accepts this.
- **Risk:** ShaderMaterial changes require GLSL debugging. Mitigated by keeping shaders
  short and well-commented.

## When I Would Choose Differently

If the node count exceeded ~50,000 I would consider GPU instancing or a compute shader.
If the project needed 3D text labels (e.g. always-readable in VR), SDF text rendering
would replace CSS2DRenderer.
