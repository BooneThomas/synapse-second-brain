import * as THREE from 'three';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';
import { EffectComposer } from 'three/addons/postprocessing/EffectComposer.js';
import { RenderPass } from 'three/addons/postprocessing/RenderPass.js';
import { UnrealBloomPass } from 'three/addons/postprocessing/UnrealBloomPass.js';
import { OutputPass } from 'three/addons/postprocessing/OutputPass.js';
import { createRng } from './random.js';

const params = new URLSearchParams(window.location.search);
const isTest = params.get('test') === '1';
const isDebug = params.get('debug') === '1';
const dataPath = params.get('data') || 'data/';
const reducedMotion = window.matchMedia('(prefers-reduced-motion: reduce)').matches;

// State
let graphData = null;
let searchBin = null;
let shellBin = null;
let currentView = 'brain';
let firingEnabled = !reducedMotion;
let selectedNode = null;
let hoveredNode = null;
let morphing = false;
let introPlaying = false;

// Scene objects (populated by scene modules)
let scene, camera, renderer, composer, controls, clock;
let nodesMesh, edgesMesh, starfield, shellMesh;
let rng = createRng(42);

// Fixed clock for test mode
let fixedClockTime = null;

function init() {
    const container = document.getElementById('canvas-container');

    // Renderer
    renderer = new THREE.WebGLRenderer({
        antialias: true,
        powerPreference: 'high-performance',
    });
    renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
    renderer.setSize(window.innerWidth, window.innerHeight);
    renderer.toneMapping = THREE.ACESFilmicToneMapping;
    renderer.toneMappingExposure = 1.0;
    renderer.outputColorSpace = THREE.SRGBColorSpace;
    container.appendChild(renderer.domElement);

    // Scene
    scene = new THREE.Scene();

    // Camera
    camera = new THREE.PerspectiveCamera(55, window.innerWidth / window.innerHeight, 0.1, 2000);
    camera.position.set(0, 40, 260);

    // Controls
    controls = new OrbitControls(camera, renderer.domElement);
    controls.enableDamping = true;
    controls.dampingFactor = 0.05;
    controls.autoRotate = !isTest && !reducedMotion;
    controls.autoRotateSpeed = 0.3;
    controls.minDistance = 30;
    controls.maxDistance = 800;

    // Clock
    clock = new THREE.Clock();

    // Post-processing
    composer = new EffectComposer(renderer);
    composer.addPass(new RenderPass(scene, camera));

    const bloomPass = new UnrealBloomPass(
        new THREE.Vector2(window.innerWidth, window.innerHeight),
        1.1,   // strength
        0.55,  // radius
        0.08   // threshold
    );
    composer.addPass(bloomPass);
    composer.addPass(new OutputPass());

    // Resize
    window.addEventListener('resize', () => {
        const w = window.innerWidth;
        const h = window.innerHeight;
        camera.aspect = w / h;
        camera.updateProjectionMatrix();
        renderer.setSize(w, h);
        composer.setSize(w, h);
    });

    // Create placeholder scene for toolchain proof
    createPlaceholderScene();

    // Hide loading
    const loadingOverlay = document.getElementById('loading-overlay');
    if (loadingOverlay) {
        loadingOverlay.classList.add('hidden');
        setTimeout(() => { loadingOverlay.style.display = 'none'; }, 600);
    }

    // Test hooks
    window.synapse = {
        ready: true,
        view: currentView,
        setView: (name, opts) => { currentView = name; },
        select: (title) => {},
        hover: (title) => {},
        search: (query) => [],
        pulse: (query) => {},
        setClock: (seconds) => {
            fixedClockTime = seconds;
            clock.elapsedTime = seconds;
            renderFrame();
        },
        stats: () => ({
            nodes: graphData?.nodes?.length || 0,
            edges: graphData?.edges?.length || 0,
            fps: 0,
        }),
    };

    // Start loop
    if (isTest && fixedClockTime !== null) {
        renderFrame();
    } else {
        animate();
    }
}

function createPlaceholderScene() {
    // Starfield
    const starGeo = new THREE.BufferGeometry();
    const starCount = 4000;
    const starPos = new Float32Array(starCount * 3);
    for (let i = 0; i < starCount; i++) {
        const theta = rng() * Math.PI * 2;
        const phi = Math.acos(2 * rng() - 1);
        const r = 600 + rng() * 200;
        starPos[i * 3] = r * Math.sin(phi) * Math.cos(theta);
        starPos[i * 3 + 1] = r * Math.sin(phi) * Math.sin(theta);
        starPos[i * 3 + 2] = r * Math.cos(phi);
    }
    starGeo.setAttribute('position', new THREE.BufferAttribute(starPos, 3));
    const starMat = new THREE.PointsMaterial({
        color: 0x6666aa,
        size: 1.2,
        transparent: true,
        opacity: 0.4,
        sizeAttenuation: false,
    });
    starfield = new THREE.Points(starGeo, starMat);
    scene.add(starfield);

    // Glowing icosahedron as placeholder
    const geo = new THREE.IcosahedronGeometry(20, 2);
    const mat = new THREE.MeshBasicMaterial({
        color: 0x00d4ff,
        wireframe: true,
        transparent: true,
        opacity: 0.6,
    });
    const mesh = new THREE.Mesh(geo, mat);
    scene.add(mesh);

    // Inner glow sphere
    const innerGeo = new THREE.SphereGeometry(16, 32, 32);
    const innerMat = new THREE.MeshBasicMaterial({
        color: 0x8b5cf6,
        transparent: true,
        opacity: 0.15,
    });
    const innerMesh = new THREE.Mesh(innerGeo, innerMat);
    scene.add(innerMesh);

    // A few scattered glowing points
    const pointGeo = new THREE.BufferGeometry();
    const pointCount = 200;
    const positions = new Float32Array(pointCount * 3);
    const colors = new Float32Array(pointCount * 3);
    const palette = [
        [0, 0.83, 1],      // cyan
        [0.545, 0.361, 0.965], // violet
        [0.851, 0.275, 0.937], // magenta
        [1, 0.75, 0],       // amber
        [0.5, 1, 0.3],      // lime
    ];
    for (let i = 0; i < pointCount; i++) {
        const theta = rng() * Math.PI * 2;
        const phi = Math.acos(2 * rng() - 1);
        const r = 30 + rng() * 70;
        positions[i * 3] = r * Math.sin(phi) * Math.cos(theta);
        positions[i * 3 + 1] = r * Math.sin(phi) * Math.sin(theta);
        positions[i * 3 + 2] = r * Math.cos(phi);
        const c = palette[Math.floor(rng() * palette.length)];
        colors[i * 3] = c[0];
        colors[i * 3 + 1] = c[1];
        colors[i * 3 + 2] = c[2];
    }
    pointGeo.setAttribute('position', new THREE.BufferAttribute(positions, 3));
    pointGeo.setAttribute('color', new THREE.BufferAttribute(colors, 3));
    const pointMat = new THREE.PointsMaterial({
        size: 3.5,
        vertexColors: true,
        transparent: true,
        opacity: 0.7,
        blending: THREE.AdditiveBlending,
        depthWrite: false,
        sizeAttenuation: true,
    });
    nodesMesh = new THREE.Points(pointGeo, pointMat);
    scene.add(nodesMesh);

    // Placeholder rotation
    mesh.userData.placeholder = true;
    innerMesh.userData.placeholder = true;
}

function renderFrame() {
    const time = fixedClockTime !== null ? fixedClockTime : clock.getElapsedTime();

    // Rotate placeholder
    scene.traverse((obj) => {
        if (obj.userData.placeholder) {
            obj.rotation.y = time * 0.2;
            obj.rotation.x = time * 0.1;
        }
    });

    if (starfield) {
        starfield.rotation.y = time * 0.01;
    }

    controls.update();
    composer.render();
}

function animate() {
    requestAnimationFrame(animate);
    if (fixedClockTime === null) {
        renderFrame();
    }
}

// WebGL check
if (!window.WebGLRenderingContext) {
    document.getElementById('loading-text').textContent =
        'Your browser does not support WebGL. Please use a modern browser.';
} else {
    init();
}
