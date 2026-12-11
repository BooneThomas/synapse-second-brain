import * as THREE from 'three';

// Soft circle with gaussian halo
const vertexShader = `
attribute float aSize;
attribute float aHighlight;
attribute float aFire;
attribute float aRecency;
varying vec3 vColor;
varying float vHighlight;
varying float vFire;
varying float vRecency;
void main() {
    vColor = color;
    vHighlight = aHighlight;
    vFire = aFire;
    vRecency = aRecency;
    vec4 mvPos = modelViewMatrix * vec4(position, 1.0);
    gl_PointSize = aSize * (300.0 / -mvPos.z);
    gl_PointSize = clamp(gl_PointSize, 1.0, 64.0);
    gl_Position = projectionMatrix * mvPos;
}
`;

const fragmentShader = `
varying vec3 vColor;
varying float vHighlight;
varying float vFire;
varying float vRecency;
void main() {
    float d = length(gl_PointCoord - vec2(0.5));
    if (d > 0.5) discard;
    float core = smoothstep(0.5, 0.05, d);
    float halo = exp(-4.5 * d * d);
    float alpha = mix(core, halo, 0.6);
    float brightness = mix(0.15, 1.0, vHighlight);
    brightness += vFire * 2.0;
    brightness *= (0.6 + 0.4 * vRecency);
    vec3 col = vColor * brightness;
    gl_FragColor = vec4(col, alpha * brightness);
}
`;

export function createNodes(graph) {
    const nodes = graph.nodes;
    const n = nodes.length;

    const positions = new Float32Array(n * 3);
    const colors = new Float32Array(n * 3);
    const sizes = new Float32Array(n);
    const highlights = new Float32Array(n);
    const fires = new Float32Array(n);
    const recency = new Float32Array(n);

    const clusterMap = {};
    for (const c of graph.clusters) {
        clusterMap[c.id] = c;
    }

    // Compute recency: 0 = oldest, 1 = most recent
    const mtimes = nodes.map(nd => nd.mtime).filter(m => m != null);
    const hasMtime = mtimes.length > 0;
    let minTime = 0, timeRange = 1;
    if (hasMtime) {
        minTime = Math.min(...mtimes);
        const maxTime = Math.max(...mtimes);
        timeRange = maxTime - minTime || 1;
    }

    for (let i = 0; i < n; i++) {
        const node = nodes[i];
        const pos = node.brain_pos || node.pos;
        positions[i * 3] = pos[0];
        positions[i * 3 + 1] = pos[1];
        positions[i * 3 + 2] = pos[2];

        const cluster = clusterMap[node.cluster];
        const rgb = cluster ? hexToRgb(cluster.color) : [0, 0.83, 1];
        colors[i * 3] = rgb[0];
        colors[i * 3 + 1] = rgb[1];
        colors[i * 3 + 2] = rgb[2];

        const degree = (node.edges || []).length;
        sizes[i] = 3.0 + 2.0 * Math.log(1 + degree);
        highlights[i] = 1.0;
        fires[i] = 0.0;
        recency[i] = hasMtime && node.mtime != null
            ? (node.mtime - minTime) / timeRange
            : 1.0;
    }

    const geo = new THREE.BufferGeometry();
    geo.setAttribute('position', new THREE.BufferAttribute(positions, 3));
    geo.setAttribute('color', new THREE.BufferAttribute(colors, 3));
    geo.setAttribute('aSize', new THREE.BufferAttribute(sizes, 1));
    geo.setAttribute('aHighlight', new THREE.BufferAttribute(highlights, 1));
    geo.setAttribute('aFire', new THREE.BufferAttribute(fires, 1));
    geo.setAttribute('aRecency', new THREE.BufferAttribute(recency, 1));

    const mat = new THREE.ShaderMaterial({
        vertexShader,
        fragmentShader,
        vertexColors: true,
        transparent: true,
        blending: THREE.AdditiveBlending,
        depthWrite: false,
    });

    const points = new THREE.Points(geo, mat);
    points.userData.nodeCount = n;
    return points;
}

function hexToRgb(hex) {
    const c = parseInt(hex.replace('#', ''), 16);
    return [(c >> 16) / 255, ((c >> 8) & 0xff) / 255, (c & 0xff) / 255];
}
