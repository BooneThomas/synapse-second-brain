import * as THREE from 'three';
import { CSS2DObject, CSS2DRenderer } from 'three/addons/renderers/CSS2DRenderer.js';

let labelRenderer = null;
const clusterLabels = [];
const nodeLabels = new Map();

export function initLabels(container) {
    labelRenderer = new CSS2DRenderer();
    labelRenderer.setSize(window.innerWidth, window.innerHeight);
    labelRenderer.domElement.style.position = 'absolute';
    labelRenderer.domElement.style.top = '0';
    labelRenderer.domElement.style.left = '0';
    labelRenderer.domElement.style.pointerEvents = 'none';
    container.appendChild(labelRenderer.domElement);
    return labelRenderer;
}

let cachedGraph = null;

export function createClusterLabels(graph, scene, view = 'brain') {
    cachedGraph = graph;

    for (const label of clusterLabels) {
        scene.remove(label);
    }
    clusterLabels.length = 0;

    const centroids = computeClusterCentroids(graph, view);

    for (const cluster of graph.clusters) {
        const c = centroids[cluster.id];
        if (!c) continue;

        const el = document.createElement('div');
        el.className = 'cluster-label';
        el.textContent = cluster.label;
        el.style.color = cluster.color;

        const label = new CSS2DObject(el);
        label.position.set(c[0], c[1] + 5, c[2]);
        label.userData.clusterId = cluster.id;
        scene.add(label);
        clusterLabels.push(label);
    }
}

export function updateClusterLabelPositions(view) {
    if (!cachedGraph || clusterLabels.length === 0) return;
    const centroids = computeClusterCentroids(cachedGraph, view);
    for (const label of clusterLabels) {
        const c = centroids[label.userData.clusterId];
        if (c) label.position.set(c[0], c[1] + 5, c[2]);
    }
}

function computeClusterCentroids(graph, view) {
    const positions = {};
    const counts = {};

    for (const node of graph.nodes) {
        const cid = node.cluster;
        const pos = view === 'brain' ? (node.brain_pos || node.pos) : node.pos;
        if (!positions[cid]) {
            positions[cid] = [0, 0, 0];
            counts[cid] = 0;
        }
        positions[cid][0] += pos[0];
        positions[cid][1] += pos[1];
        positions[cid][2] += pos[2];
        counts[cid]++;
    }

    const centroids = {};
    for (const cid in positions) {
        const count = counts[cid] || 1;
        centroids[cid] = [
            positions[cid][0] / count,
            positions[cid][1] / count,
            positions[cid][2] / count,
        ];
    }
    return centroids;
}

export function showNodeLabel(node, scene, view = 'brain') {
    hideNodeLabels(scene);

    const el = document.createElement('div');
    el.className = 'node-label';
    el.textContent = node.title;

    const label = new CSS2DObject(el);
    const pos = view === 'brain' ? (node.brain_pos || node.pos) : node.pos;
    label.position.set(pos[0], pos[1] + 4, pos[2]);
    scene.add(label);
    nodeLabels.set('hover', label);
}

export function hideNodeLabels(scene) {
    for (const [, label] of nodeLabels) {
        scene.remove(label);
    }
    nodeLabels.clear();
}

export function updateLabels(camera, scene) {
    if (!labelRenderer) return;
    const dist = camera.position.length();
    for (const label of clusterLabels) {
        const el = label.element;
        const opacity = Math.max(0, Math.min(1, (dist - 60) / 200));
        el.style.opacity = String(opacity);
    }
    labelRenderer.render(scene, camera);
}

export function resizeLabels() {
    if (labelRenderer) {
        labelRenderer.setSize(window.innerWidth, window.innerHeight);
    }
}
