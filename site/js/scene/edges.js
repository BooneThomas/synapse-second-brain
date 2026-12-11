import * as THREE from 'three';

// Synapse shader with travelling pulse
const vertexShader = `
attribute float aT;
attribute float aSeed;
attribute float aHighlight;
varying float vT;
varying float vSeed;
varying float vHighlight;
varying vec3 vColor;
void main() {
    vT = aT;
    vSeed = aSeed;
    vHighlight = aHighlight;
    vColor = color;
    gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0);
}
`;

const fragmentShader = `
uniform float uTime;
uniform float uOpacity;
uniform float uFiring;
varying float vT;
varying float vSeed;
varying float vHighlight;
varying vec3 vColor;

// simple hash
float hash(float a, float b) {
    return fract(sin(a * 12.9898 + b * 78.233) * 43758.5453);
}

void main() {
    float brightness = mix(0.08, 1.0, vHighlight);

    // travelling pulse: ~4% of edges fire in each 6s window
    float window = floor(uTime / 6.0);
    float shouldFire = step(0.96, hash(vSeed, window));
    float speed = 0.15 + hash(vSeed, 3.0) * 0.1;
    float pulsePos = fract(uTime * speed + vSeed);
    float pulse = shouldFire * uFiring *
        exp(-50.0 * (vT - pulsePos) * (vT - pulsePos));

    float alpha = uOpacity * brightness + pulse * 0.6;
    vec3 col = vColor * brightness + vec3(1.0) * pulse * 0.4;
    gl_FragColor = vec4(col, alpha);
}
`;

export function createEdges(graph) {
    const nodes = graph.nodes;
    const edges = graph.edges;
    const n = edges.length;

    const nodeIndex = {};
    for (let i = 0; i < nodes.length; i++) {
        nodeIndex[nodes[i].id] = i;
    }

    const clusterMap = {};
    for (const c of graph.clusters) {
        clusterMap[c.id] = c;
    }

    // 2 vertices per edge (line segment)
    const positions = new Float32Array(n * 6);
    const colors = new Float32Array(n * 6);
    const tValues = new Float32Array(n * 2);
    const seeds = new Float32Array(n * 2);
    const highlights = new Float32Array(n * 2);

    for (let i = 0; i < n; i++) {
        const edge = edges[i];
        const si = nodeIndex[edge.source];
        const ti = nodeIndex[edge.target];
        if (si === undefined || ti === undefined) continue;

        const sNode = nodes[si];
        const tNode = nodes[ti];
        const sPos = sNode.brain_pos || sNode.pos;
        const tPos = tNode.brain_pos || tNode.pos;

        positions[i * 6] = sPos[0];
        positions[i * 6 + 1] = sPos[1];
        positions[i * 6 + 2] = sPos[2];
        positions[i * 6 + 3] = tPos[0];
        positions[i * 6 + 4] = tPos[1];
        positions[i * 6 + 5] = tPos[2];

        // blend cluster colours
        const sc = clusterMap[sNode.cluster];
        const tc = clusterMap[tNode.cluster];
        const sRgb = sc ? hexToRgb(sc.color) : [0, 0.83, 1];
        const tRgb = tc ? hexToRgb(tc.color) : [0, 0.83, 1];
        colors[i * 6] = (sRgb[0] + tRgb[0]) * 0.5;
        colors[i * 6 + 1] = (sRgb[1] + tRgb[1]) * 0.5;
        colors[i * 6 + 2] = (sRgb[2] + tRgb[2]) * 0.5;
        colors[i * 6 + 3] = (sRgb[0] + tRgb[0]) * 0.5;
        colors[i * 6 + 4] = (sRgb[1] + tRgb[1]) * 0.5;
        colors[i * 6 + 5] = (sRgb[2] + tRgb[2]) * 0.5;

        tValues[i * 2] = 0.0;
        tValues[i * 2 + 1] = 1.0;

        const seed = Math.abs(Math.sin(i * 127.1 + 311.7)) % 1.0;
        seeds[i * 2] = seed;
        seeds[i * 2 + 1] = seed;

        highlights[i * 2] = 1.0;
        highlights[i * 2 + 1] = 1.0;
    }

    const geo = new THREE.BufferGeometry();
    geo.setAttribute('position', new THREE.BufferAttribute(positions, 3));
    geo.setAttribute('color', new THREE.BufferAttribute(colors, 3));
    geo.setAttribute('aT', new THREE.BufferAttribute(tValues, 1));
    geo.setAttribute('aSeed', new THREE.BufferAttribute(seeds, 1));
    geo.setAttribute('aHighlight', new THREE.BufferAttribute(highlights, 1));

    const mat = new THREE.ShaderMaterial({
        vertexShader,
        fragmentShader,
        vertexColors: true,
        transparent: true,
        blending: THREE.AdditiveBlending,
        depthWrite: false,
        uniforms: {
            uTime: { value: 0 },
            uOpacity: { value: 0.10 },
            uFiring: { value: 1.0 },
        },
    });

    const lines = new THREE.LineSegments(geo, mat);
    lines.userData.edgeCount = n;
    return lines;
}

function hexToRgb(hex) {
    const c = parseInt(hex.replace('#', ''), 16);
    return [(c >> 16) / 255, ((c >> 8) & 0xff) / 255, (c & 0xff) / 255];
}
