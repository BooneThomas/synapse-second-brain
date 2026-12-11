/**
 * View controller: switches between brain and galaxy positions,
 * animating the morph over 1.6s with ease-in-out cubic.
 */

const MORPH_DURATION = 1.6;

function easeInOutCubic(t) {
    return t < 0.5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2;
}

let morphState = null;

export function setView(name, graph, nodesMesh, edgesMesh, opts = {}) {
    const instant = opts.instant || false;
    const nodes = graph.nodes;
    const edges = graph.edges;
    const n = nodes.length;

    const posAttr = nodesMesh.geometry.getAttribute('position');
    const edgePosAttr = edgesMesh.geometry.getAttribute('position');

    // Build node index for edge lookup
    const nodeIndex = {};
    for (let i = 0; i < n; i++) {
        nodeIndex[nodes[i].id] = i;
    }

    // Target positions
    const targetPositions = new Float32Array(n * 3);
    for (let i = 0; i < n; i++) {
        const pos = name === 'brain'
            ? (nodes[i].brain_pos || nodes[i].pos)
            : nodes[i].pos;
        targetPositions[i * 3] = pos[0];
        targetPositions[i * 3 + 1] = pos[1];
        targetPositions[i * 3 + 2] = pos[2];
    }

    if (instant) {
        applyPositions(targetPositions, posAttr, edgePosAttr, edges, nodeIndex, n);
        morphState = null;
        return;
    }

    // Store start positions for interpolation
    const startPositions = new Float32Array(posAttr.array);

    morphState = {
        startPositions,
        targetPositions,
        edges,
        nodeIndex,
        posAttr,
        edgePosAttr,
        n,
        startTime: null,
        duration: MORPH_DURATION,
    };
}

export function updateMorph(time) {
    if (!morphState) return false;

    if (morphState.startTime === null) {
        morphState.startTime = time;
    }

    const elapsed = time - morphState.startTime;
    const t = Math.min(elapsed / morphState.duration, 1);
    const ease = easeInOutCubic(t);

    const { startPositions, targetPositions, posAttr, edgePosAttr,
            edges, nodeIndex, n } = morphState;

    // Interpolate node positions
    const current = new Float32Array(n * 3);
    for (let i = 0; i < n * 3; i++) {
        current[i] = startPositions[i] + (targetPositions[i] - startPositions[i]) * ease;
    }

    applyPositions(current, posAttr, edgePosAttr, edges, nodeIndex, n);

    if (t >= 1) {
        morphState = null;
        return false;
    }
    return true;
}

export function isMorphing() {
    return morphState !== null;
}

function applyPositions(positions, posAttr, edgePosAttr, edges, nodeIndex, n) {
    for (let i = 0; i < n * 3; i++) {
        posAttr.array[i] = positions[i];
    }
    posAttr.needsUpdate = true;

    // Update edge positions
    for (let i = 0; i < edges.length; i++) {
        const si = nodeIndex[edges[i].source];
        const ti = nodeIndex[edges[i].target];
        if (si === undefined || ti === undefined) continue;

        edgePosAttr.array[i * 6] = positions[si * 3];
        edgePosAttr.array[i * 6 + 1] = positions[si * 3 + 1];
        edgePosAttr.array[i * 6 + 2] = positions[si * 3 + 2];
        edgePosAttr.array[i * 6 + 3] = positions[ti * 3];
        edgePosAttr.array[i * 6 + 4] = positions[ti * 3 + 1];
        edgePosAttr.array[i * 6 + 5] = positions[ti * 3 + 2];
    }
    edgePosAttr.needsUpdate = true;
}
