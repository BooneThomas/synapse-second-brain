/**
 * Thought pulse: a bright sprite with a trail that travels along
 * BFS shortest paths between search results.
 */

import * as THREE from 'three';
import { bfsPath } from './graph.js';
import { easeInOutCubic } from './tween.js';

const PULSE_SPEED = 90;
let pulseState = null;

export function startPulse(results, graphData, adjacency, nodesMesh, camera, controls, view = 'brain') {
    if (!results || results.length < 2) return;

    const nodeIndex = {};
    for (let i = 0; i < graphData.nodes.length; i++) {
        nodeIndex[graphData.nodes[i].id] = i;
    }

    // Find paths from result[0] to result[1] and result[2] (if exists)
    const paths = [];
    const startId = graphData.nodes[results[0].index].id;

    for (let r = 1; r < Math.min(results.length, 3); r++) {
        const endId = graphData.nodes[results[r].index].id;
        const path = bfsPath(adjacency, startId, endId, 6);
        if (path) paths.push(path);
    }

    if (paths.length === 0) return;

    // Collect all node positions along paths
    const allPathPositions = paths.map(path =>
        path.map(nodeId => {
            const idx = nodeIndex[nodeId];
            const node = graphData.nodes[idx];
            const pos = view === 'brain' ? (node.brain_pos || node.pos) : node.pos;
            return new THREE.Vector3(pos[0], pos[1], pos[2]);
        })
    );

    // Compute total path length for timing
    const pathLengths = allPathPositions.map(positions => {
        let len = 0;
        for (let i = 1; i < positions.length; i++) {
            len += positions[i].distanceTo(positions[i - 1]);
        }
        return len;
    });

    // Frame camera to show all results
    const resultPositions = results.slice(0, 3).map(r => {
        const node = graphData.nodes[r.index];
        const pos = view === 'brain' ? (node.brain_pos || node.pos) : node.pos;
        return new THREE.Vector3(pos[0], pos[1], pos[2]);
    });

    const center = new THREE.Vector3();
    for (const p of resultPositions) center.add(p);
    center.divideScalar(resultPositions.length);

    let maxDist = 0;
    for (const p of resultPositions) {
        maxDist = Math.max(maxDist, center.distanceTo(p));
    }

    const camDist = Math.max(80, maxDist * 2.5);
    const camTarget = center.clone();
    const camPos = center.clone().add(new THREE.Vector3(0, camDist * 0.3, camDist));

    // Animate camera
    const startCamPos = camera.position.clone();
    const startCamTarget = controls.target.clone();

    pulseState = {
        paths: paths,
        positions: allPathPositions,
        lengths: pathLengths,
        nodeIndex,
        graphData,
        nodesMesh,
        startTime: null,
        camPos,
        camTarget,
        startCamPos,
        startCamTarget,
        camera,
        controls,
    };

    // Flash the result nodes
    const fires = nodesMesh.geometry.getAttribute('aFire');
    for (const r of results.slice(0, 3)) {
        fires.array[r.index] = 1.0;
    }
    fires.needsUpdate = true;
}

export function updatePulse(time) {
    if (!pulseState) return false;

    if (pulseState.startTime === null) {
        pulseState.startTime = time;
    }

    const elapsed = time - pulseState.startTime;
    const { positions, lengths, nodeIndex, graphData, nodesMesh,
            camera, controls, camPos, camTarget, startCamPos, startCamTarget } = pulseState;

    // Camera animation (first 1.2s)
    const camT = Math.min(elapsed / 1.2, 1);
    const camEase = easeInOutCubic(camT);
    camera.position.lerpVectors(startCamPos, camPos, camEase);
    controls.target.lerpVectors(startCamTarget, camTarget, camEase);
    controls.update();

    // Pulse along each path
    const fires = nodesMesh.geometry.getAttribute('aFire');
    let anyActive = false;

    for (let p = 0; p < positions.length; p++) {
        const pathPositions = positions[p];
        const pathLength = lengths[p];
        const duration = pathLength / PULSE_SPEED;
        const t = elapsed / duration;

        if (t > 1.5) continue;
        anyActive = true;

        // Find which segment the pulse is on
        const progress = Math.min(t, 1);
        let accum = 0;

        for (let i = 1; i < pathPositions.length; i++) {
            const segLen = pathPositions[i].distanceTo(pathPositions[i - 1]);
            const segStart = accum / pathLength;
            const segEnd = (accum + segLen) / pathLength;

            if (progress >= segStart && progress <= segEnd) {
                // Flash node when pulse arrives
                const path = pulseState.paths[p];
                const nodeIdx = nodeIndex[path[i]];
                if (nodeIdx !== undefined) {
                    const timeSinceArrival = progress - segEnd;
                    fires.array[nodeIdx] = Math.max(0, 1.0 - Math.abs(timeSinceArrival) * 5);
                }
            }

            accum += segLen;
        }
    }

    // Decay fire values
    for (let i = 0; i < fires.array.length; i++) {
        fires.array[i] *= 0.95;
    }
    fires.needsUpdate = true;

    if (!anyActive) {
        pulseState = null;
        return false;
    }
    return true;
}

export function isPulsing() {
    return pulseState !== null;
}
