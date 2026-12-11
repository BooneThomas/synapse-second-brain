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

export function createClusterLabels(graph, scene) {
    for (const label of clusterLabels) {
        scene.remove(label);
    }
    clusterLabels.length = 0;

    const clusterPositions = {};
    const clusterCounts = {};

    for (const node of graph.nodes) {
        const cid = node.cluster;
        const pos = node.brain_pos || node.pos;
        if (!clusterPositions[cid]) {
            clusterPositions[cid] = [0, 0, 0];
            clusterCounts[cid] = 0;
        }
        clusterPositions[cid][0] += pos[0];
        clusterPositions[cid][1] += pos[1];
        clusterPositions[cid][2] += pos[2];
        clusterCounts[cid]++;
    }

    for (const cluster of graph.clusters) {
        const count = clusterCounts[cluster.id] || 1;
        const cx = clusterPositions[cluster.id][0] / count;
        const cy = clusterPositions[cluster.id][1] / count;
        const cz = clusterPositions[cluster.id][2] / count;

        const el = document.createElement('div');
        el.className = 'cluster-label';
        el.textContent = cluster.label;
        el.style.color = cluster.color;

        const label = new CSS2DObject(el);
        label.position.set(cx, cy + 5, cz);
        label.userData.clusterId = cluster.id;
        scene.add(label);
        clusterLabels.push(label);
    }
}

export function showNodeLabel(node, scene) {
    hideNodeLabels(scene);

    const el = document.createElement('div');
    el.className = 'node-label';
    el.textContent = node.title;

    const label = new CSS2DObject(el);
    const pos = node.brain_pos || node.pos;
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
