import * as THREE from 'three';

const vertexShader = `
uniform float uTime;
uniform float uOpacity;
varying float vAlpha;
void main() {
    vec4 mvPos = modelViewMatrix * vec4(position, 1.0);
    // slight shimmer based on position and time
    float shimmer = 0.7 + 0.3 * sin(position.x * 0.1 + position.y * 0.15 + uTime * 0.5);
    vAlpha = uOpacity * shimmer;
    gl_PointSize = 1.5 * (200.0 / -mvPos.z);
    gl_PointSize = clamp(gl_PointSize, 0.5, 4.0);
    gl_Position = projectionMatrix * mvPos;
}
`;

const fragmentShader = `
varying float vAlpha;
void main() {
    float d = length(gl_PointCoord - vec2(0.5));
    if (d > 0.5) discard;
    float alpha = smoothstep(0.5, 0.0, d) * vAlpha;
    // faint violet
    gl_FragColor = vec4(0.55, 0.36, 0.96, alpha);
}
`;

export function createShell(shellPoints) {
    if (!shellPoints) return null;

    const geo = new THREE.BufferGeometry();
    const positions = new Float32Array(shellPoints.count * 3);
    for (let i = 0; i < shellPoints.count * 3; i++) {
        positions[i] = shellPoints.positions[i];
    }
    geo.setAttribute('position', new THREE.BufferAttribute(positions, 3));

    const mat = new THREE.ShaderMaterial({
        vertexShader,
        fragmentShader,
        transparent: true,
        blending: THREE.AdditiveBlending,
        depthWrite: false,
        uniforms: {
            uTime: { value: 0 },
            uOpacity: { value: 0.3 },
        },
    });

    return new THREE.Points(geo, mat);
}
