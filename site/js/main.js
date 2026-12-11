import * as THREE from 'three';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';
import { EffectComposer } from 'three/addons/postprocessing/EffectComposer.js';
import { RenderPass } from 'three/addons/postprocessing/RenderPass.js';
import { UnrealBloomPass } from 'three/addons/postprocessing/UnrealBloomPass.js';
import { OutputPass } from 'three/addons/postprocessing/OutputPass.js';
import { createRng } from './random.js';
import { loadData } from './data.js';
import { createNodes } from './scene/nodes.js';
import { createEdges } from './scene/edges.js';
import { createStarfield } from './scene/starfield.js';
import { createShell } from './scene/shell.js';
import { initLabels, createClusterLabels, updateClusterLabelPositions,
         updateLabels, resizeLabels,
         showNodeLabel, hideNodeLabels } from './scene/labels.js';
import { setView, updateMorph, isMorphing } from './scene/view.js';
import { search as doSearch, loadStopwords } from './search.js';
import { buildAdjacency, bfsPath } from './graph.js';
import { startPulse, updatePulse, isPulsing } from './pulse.js';
import { easeInOutCubic } from './tween.js';

const params = new URLSearchParams(window.location.search);
const isTest = params.get('test') === '1';
const isDebug = params.get('debug') === '1';
const dataPath = params.get('data') || 'data/';
const reducedMotion = window.matchMedia('(prefers-reduced-motion: reduce)').matches;

// State
let graphData = null;
let searchIndex = null;
let shellData = null;
let currentView = 'brain';
let firingEnabled = !reducedMotion;
let selectedNode = null;
let hoveredNode = null;
let introPlaying = false;
let adjacency = null;

// Scene objects
let scene, camera, renderer, composer, controls, clock;
let nodesMesh, edgesMesh, starfield, shellMesh, labelRenderer;
let rng = createRng(42);
let bloomPass;

// Fixed clock for test mode
let fixedClockTime = null;
let fpsFrames = 0;
let fpsLast = 0;
let fpsCurrent = 0;

async function init() {
    const container = document.getElementById('canvas-container');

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

    renderer.domElement.addEventListener('webglcontextlost', (e) => {
        e.preventDefault();
        const overlay = document.getElementById('loading-overlay');
        if (overlay) {
            overlay.style.display = 'flex';
            overlay.classList.remove('hidden');
            const text = document.getElementById('loading-text');
            if (text) text.textContent = 'WebGL context lost — please reload the page.';
        }
    });

    scene = new THREE.Scene();

    camera = new THREE.PerspectiveCamera(55, window.innerWidth / window.innerHeight, 0.1, 2000);
    camera.position.set(0, 40, 260);

    controls = new OrbitControls(camera, renderer.domElement);
    controls.enableDamping = true;
    controls.dampingFactor = 0.05;
    controls.autoRotate = !isTest && !reducedMotion;
    controls.autoRotateSpeed = 0.3;
    controls.minDistance = 30;
    controls.maxDistance = 800;

    clock = new THREE.Clock();

    composer = new EffectComposer(renderer);
    composer.addPass(new RenderPass(scene, camera));

    bloomPass = new UnrealBloomPass(
        new THREE.Vector2(window.innerWidth, window.innerHeight),
        1.5, 0.7, 0.04
    );
    composer.addPass(bloomPass);
    composer.addPass(new OutputPass());

    labelRenderer = initLabels(container);

    window.addEventListener('resize', () => {
        const w = window.innerWidth;
        const h = window.innerHeight;
        camera.aspect = w / h;
        camera.updateProjectionMatrix();
        renderer.setSize(w, h);
        composer.setSize(w, h);
        resizeLabels();
    });

    // Starfield (always present)
    starfield = createStarfield(rng);
    scene.add(starfield);

    // Try to load data
    try {
        updateLoadingText('Loading data…');
        updateLoadingProgress(10);
        const data = await loadData(dataPath);
        updateLoadingProgress(50);
        graphData = data.graph;
        searchIndex = data.searchIndex;
        shellData = data.shellPoints;
        updateLoadingText('Building graph…');
        updateLoadingProgress(70);
        adjacency = buildAdjacency(graphData);
        await loadStopwords(dataPath);
        updateLoadingText('Rendering…');
        updateLoadingProgress(90);
        buildScene();
        updateLoadingProgress(100);
    } catch (e) {
        console.warn('No data package found, showing placeholder:', e.message);
        createPlaceholderScene();
    }

    hideLoading();
    setupUI();
    setupTestHooks();

    if (isDebug) {
        const dbg = document.getElementById('debug-overlay');
        if (dbg) dbg.style.display = 'block';
    }

    if (!isTest && !reducedMotion && graphData) {
        startIntro();
    }

    if (isTest && fixedClockTime !== null) {
        renderFrame();
    } else {
        animate();
    }
}

function buildScene() {
    nodesMesh = createNodes(graphData);
    scene.add(nodesMesh);

    edgesMesh = createEdges(graphData);
    scene.add(edgesMesh);

    if (shellData) {
        shellMesh = createShell(shellData);
        if (shellMesh) scene.add(shellMesh);
    }

    createClusterLabels(graphData, scene);

    // Set initial view to brain (instant, no morph)
    setView(currentView, graphData, nodesMesh, edgesMesh, { instant: true });

    // Update stats line
    const statsEl = document.getElementById('stats-line');
    if (statsEl) {
        statsEl.textContent =
            `${graphData.nodes.length} thoughts · ${graphData.clusters.length} clusters · ${graphData.edges.length} synapses`;
    }

    // Show legend
    buildLegend();

    // Show data banner if demo/fixture
    const meta = graphData.meta || {};
    if (meta.source_type === 'demo' || meta.source_type === 'fixture') {
        const banner = document.getElementById('data-banner');
        if (banner) {
            banner.textContent = meta.source_type === 'demo'
                ? 'Demo: Wikipedia AI & CS articles'
                : 'Fixture data: Solar System notes';
            banner.classList.remove('hidden');
        }
    }
}

function buildLegend() {
    const legend = document.getElementById('legend');
    if (!legend || !graphData) return;
    legend.innerHTML = '';

    let soloCluster = null;

    for (const cluster of graphData.clusters) {
        const item = document.createElement('div');
        item.className = 'legend-item';
        item.setAttribute('role', 'listitem');
        item.setAttribute('tabindex', '0');

        const dot = document.createElement('span');
        dot.className = 'legend-dot';
        dot.style.backgroundColor = cluster.color;

        const label = document.createElement('span');
        label.className = 'legend-label';
        label.textContent = `${cluster.label} (${cluster.count})`;

        item.appendChild(dot);
        item.appendChild(label);

        const toggle = () => {
            if (soloCluster === cluster.id) {
                soloCluster = null;
                resetHighlights();
                legend.querySelectorAll('.legend-item').forEach(el => {
                    el.classList.remove('dimmed');
                });
            } else {
                soloCluster = cluster.id;
                highlightCluster(cluster.id);
                legend.querySelectorAll('.legend-item').forEach(el => {
                    el.classList.add('dimmed');
                });
                item.classList.remove('dimmed');
            }
        };
        item.addEventListener('click', toggle);
        item.addEventListener('keydown', (e) => {
            if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); toggle(); }
        });

        legend.appendChild(item);
    }
}

function highlightCluster(clusterId) {
    if (!nodesMesh || !graphData) return;
    const highlights = nodesMesh.geometry.getAttribute('aHighlight');
    for (let i = 0; i < graphData.nodes.length; i++) {
        highlights.array[i] = graphData.nodes[i].cluster === clusterId ? 1.0 : 0.1;
    }
    highlights.needsUpdate = true;

    if (edgesMesh) {
        const edgeHL = edgesMesh.geometry.getAttribute('aHighlight');
        const nodeIndex = {};
        for (let i = 0; i < graphData.nodes.length; i++) {
            nodeIndex[graphData.nodes[i].id] = i;
        }
        for (let i = 0; i < graphData.edges.length; i++) {
            const si = nodeIndex[graphData.edges[i].source];
            const ti = nodeIndex[graphData.edges[i].target];
            const inCluster = (graphData.nodes[si]?.cluster === clusterId) ||
                              (graphData.nodes[ti]?.cluster === clusterId);
            edgeHL.array[i * 2] = inCluster ? 1.0 : 0.05;
            edgeHL.array[i * 2 + 1] = inCluster ? 1.0 : 0.05;
        }
        edgeHL.needsUpdate = true;
    }
}

function resetHighlights() {
    if (!nodesMesh || !graphData) return;
    const highlights = nodesMesh.geometry.getAttribute('aHighlight');
    for (let i = 0; i < graphData.nodes.length; i++) {
        highlights.array[i] = 1.0;
    }
    highlights.needsUpdate = true;

    if (edgesMesh) {
        const edgeHL = edgesMesh.geometry.getAttribute('aHighlight');
        for (let i = 0; i < edgeHL.array.length; i++) {
            edgeHL.array[i] = 1.0;
        }
        edgeHL.needsUpdate = true;
    }
}

function createPlaceholderScene() {
    const geo = new THREE.IcosahedronGeometry(20, 2);
    const mat = new THREE.MeshBasicMaterial({
        color: 0x00d4ff,
        wireframe: true,
        transparent: true,
        opacity: 0.6,
    });
    const mesh = new THREE.Mesh(geo, mat);
    mesh.userData.placeholder = true;
    scene.add(mesh);

    const innerGeo = new THREE.SphereGeometry(16, 32, 32);
    const innerMat = new THREE.MeshBasicMaterial({
        color: 0x8b5cf6,
        transparent: true,
        opacity: 0.15,
    });
    const innerMesh = new THREE.Mesh(innerGeo, innerMat);
    innerMesh.userData.placeholder = true;
    scene.add(innerMesh);

    const pointGeo = new THREE.BufferGeometry();
    const pointCount = 200;
    const positions = new Float32Array(pointCount * 3);
    const colors = new Float32Array(pointCount * 3);
    const palette = [
        [0, 0.83, 1], [0.545, 0.361, 0.965],
        [0.851, 0.275, 0.937], [1, 0.75, 0], [0.5, 1, 0.3],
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
    nodesMesh = new THREE.Points(pointGeo, new THREE.PointsMaterial({
        size: 3.5, vertexColors: true, transparent: true, opacity: 0.7,
        blending: THREE.AdditiveBlending, depthWrite: false, sizeAttenuation: true,
    }));
    scene.add(nodesMesh);
}

function setupUI() {
    // View toggle
    const btnBrain = document.getElementById('btn-brain');
    const btnGalaxy = document.getElementById('btn-galaxy');

    function switchView(name) {
        currentView = name;
        if (graphData && nodesMesh && edgesMesh) {
            setView(name, graphData, nodesMesh, edgesMesh);
        }
        if (shellMesh) {
            shellMesh.material.uniforms.uOpacity.value = name === 'brain' ? 0.3 : 0.0;
        }
        updateClusterLabelPositions(name);
        btnBrain.classList.toggle('active', name === 'brain');
        btnGalaxy.classList.toggle('active', name === 'galaxy');
    }

    if (btnBrain) btnBrain.addEventListener('click', () => switchView('brain'));
    if (btnGalaxy) btnGalaxy.addEventListener('click', () => switchView('galaxy'));

    // Firing toggle
    const btnFiring = document.getElementById('btn-firing');
    if (btnFiring) {
        btnFiring.addEventListener('click', () => {
            firingEnabled = !firingEnabled;
            if (edgesMesh) {
                edgesMesh.material.uniforms.uFiring.value = firingEnabled ? 1.0 : 0.0;
            }
            btnFiring.classList.toggle('active', firingEnabled);
        });
        btnFiring.classList.toggle('active', firingEnabled);
    }

    // Reset
    const btnReset = document.getElementById('btn-reset');
    if (btnReset) {
        btnReset.addEventListener('click', () => {
            camera.position.set(0, 40, 260);
            controls.target.set(0, 0, 0);
            controls.update();
            resetHighlights();
            closeSidePanel();
        });
    }

    // About
    const btnAbout = document.getElementById('btn-about');
    const aboutModal = document.getElementById('about-modal');
    const aboutClose = document.getElementById('about-close');
    const closeAbout = () => {
        if (aboutModal) aboutModal.classList.add('hidden');
        btnAbout?.focus();
    };
    if (btnAbout && aboutModal) {
        btnAbout.addEventListener('click', () => {
            aboutModal.classList.remove('hidden');
            populateAbout();
            aboutClose?.focus();
        });
    }
    if (aboutClose && aboutModal) {
        aboutClose.addEventListener('click', closeAbout);
        aboutModal.addEventListener('click', (e) => {
            if (e.target === aboutModal) closeAbout();
        });
        aboutModal.addEventListener('keydown', (e) => {
            if (e.key === 'Tab') {
                const focusable = aboutModal.querySelectorAll('button, a[href], [tabindex]:not([tabindex="-1"])');
                if (focusable.length === 0) return;
                const first = focusable[0];
                const last = focusable[focusable.length - 1];
                if (e.shiftKey && document.activeElement === first) { e.preventDefault(); last.focus(); }
                else if (!e.shiftKey && document.activeElement === last) { e.preventDefault(); first.focus(); }
            }
        });
    }

    // Panel close
    const panelClose = document.getElementById('panel-close');
    if (panelClose) panelClose.addEventListener('click', closeSidePanel);

    // Keyboard
    document.addEventListener('keydown', (e) => {
        if (e.target.tagName === 'INPUT') return;
        switch (e.key) {
            case '/': e.preventDefault(); document.getElementById('search-input')?.focus(); break;
            case 'Escape':
                if (aboutModal && !aboutModal.classList.contains('hidden')) {
                    closeAbout();
                } else {
                    closeSidePanel(); resetHighlights();
                }
                break;
            case 'b': case 'B': switchView(currentView === 'brain' ? 'galaxy' : 'brain'); break;
            case 'f': case 'F': btnFiring?.click(); break;
            case 'r': case 'R': btnReset?.click(); break;
        }
    });

    // Search UI
    setupSearchUI();

    // Raycasting for hover and click
    setupRaycasting();
}

function setupSearchUI() {
    const input = document.getElementById('search-input');
    const resultsEl = document.getElementById('search-results');
    if (!input || !resultsEl) return;

    let debounceTimer = null;

    input.addEventListener('input', () => {
        clearTimeout(debounceTimer);
        activeIdx = -1;
        debounceTimer = setTimeout(() => {
            const query = input.value.trim();
            if (query.length < 2) {
                resultsEl.classList.add('hidden');
                input.setAttribute('aria-expanded', 'false');
                resultsEl.innerHTML = '';
                return;
            }
            const results = doSearch(query, graphData, searchIndex);
            showSearchResults(results, resultsEl, query);
        }, 120);
    });

    let activeIdx = -1;

    input.addEventListener('keydown', (e) => {
        const items = resultsEl.querySelectorAll('.search-result-item');
        if (e.key === 'ArrowDown' && items.length > 0) {
            e.preventDefault();
            activeIdx = Math.min(activeIdx + 1, items.length - 1);
            items.forEach((el, i) => el.classList.toggle('active', i === activeIdx));
            input.setAttribute('aria-activedescendant', `search-result-${activeIdx}`);
        } else if (e.key === 'ArrowUp' && items.length > 0) {
            e.preventDefault();
            activeIdx = Math.max(activeIdx - 1, 0);
            items.forEach((el, i) => el.classList.toggle('active', i === activeIdx));
            input.setAttribute('aria-activedescendant', `search-result-${activeIdx}`);
        } else if (e.key === 'Enter') {
            const target = activeIdx >= 0 ? items[activeIdx] : items[0];
            if (target) target.click();
            activeIdx = -1;
            input.removeAttribute('aria-activedescendant');
        } else if (e.key === 'Escape') {
            input.blur();
            resultsEl.classList.add('hidden');
            input.setAttribute('aria-expanded', 'false');
            input.removeAttribute('aria-activedescendant');
            activeIdx = -1;
        }
    });

    input.addEventListener('focus', () => {
        if (resultsEl.children.length > 0) {
            resultsEl.classList.remove('hidden');
            input.setAttribute('aria-expanded', 'true');
        }
    });

    document.addEventListener('click', (e) => {
        if (!e.target.closest('#ui-top-center')) {
            resultsEl.classList.add('hidden');
            input.setAttribute('aria-expanded', 'false');
        }
    });
}

function showSearchResults(results, container, query) {
    container.innerHTML = '';
    const input = document.getElementById('search-input');
    if (!results || results.length === 0) {
        if (query && query.trim().length > 0) {
            const msg = document.createElement('div');
            msg.className = 'search-result-item';
            msg.style.color = 'var(--text-muted)';
            msg.textContent = 'No results found';
            container.appendChild(msg);
            container.classList.remove('hidden');
            if (input) input.setAttribute('aria-expanded', 'true');
        } else {
            container.classList.add('hidden');
            if (input) input.setAttribute('aria-expanded', 'false');
        }
        return;
    }
    container.classList.remove('hidden');
    if (input) input.setAttribute('aria-expanded', 'true');

    const clusterMap = {};
    if (graphData) {
        for (const c of graphData.clusters) clusterMap[c.id] = c;
    }

    for (let i = 0; i < results.length; i++) {
        const r = results[i];
        const item = document.createElement('div');
        item.className = 'search-result-item';
        item.setAttribute('role', 'option');
        item.id = `search-result-${i}`;

        const node = graphData?.nodes[r.index];
        const cluster = node ? clusterMap[node.cluster] : null;

        const dot = document.createElement('span');
        dot.className = 'search-result-dot';
        if (cluster) dot.style.backgroundColor = cluster.color;

        const label = document.createElement('span');
        label.textContent = r.title;

        const score = document.createElement('span');
        score.className = 'search-result-score';
        score.textContent = r.score.toFixed(2);

        item.appendChild(dot);
        item.appendChild(label);
        item.appendChild(score);

        item.addEventListener('click', () => {
            if (node) selectNode(node);
            container.classList.add('hidden');
        });

        container.appendChild(item);
    }
    container.classList.remove('hidden');

    // Auto-trigger thought pulse between top 2 results
    if (results.length >= 2 && adjacency && nodesMesh && !reducedMotion) {
        startPulse(results, graphData, adjacency, nodesMesh, camera, controls, currentView);
    }
}

function setupRaycasting() {
    const raycaster = new THREE.Raycaster();
    raycaster.params.Points = { threshold: 3 };
    const mouse = new THREE.Vector2();

    const container = document.getElementById('canvas-container');

    container.addEventListener('mousemove', (e) => {
        mouse.x = (e.clientX / window.innerWidth) * 2 - 1;
        mouse.y = -(e.clientY / window.innerHeight) * 2 + 1;

        if (!nodesMesh || !graphData) return;

        raycaster.setFromCamera(mouse, camera);
        const dist = camera.position.length();
        raycaster.params.Points.threshold = Math.max(1, dist * 0.015);

        const intersects = raycaster.intersectObject(nodesMesh);
        if (intersects.length > 0) {
            const idx = intersects[0].index;
            const node = graphData.nodes[idx];
            if (hoveredNode !== node) {
                hoveredNode = node;
                showNodeLabel(node, scene, currentView);
                highlightNodeNeighbours(idx);
                container.style.cursor = 'pointer';
            }
        } else if (hoveredNode) {
            hoveredNode = null;
            hideNodeLabels(scene);
            if (!selectedNode) resetHighlights();
            container.style.cursor = 'default';
        }
    });

    container.addEventListener('click', (e) => {
        if (!nodesMesh || !graphData) return;

        mouse.x = (e.clientX / window.innerWidth) * 2 - 1;
        mouse.y = -(e.clientY / window.innerHeight) * 2 + 1;

        raycaster.setFromCamera(mouse, camera);
        const dist = camera.position.length();
        raycaster.params.Points.threshold = Math.max(1, dist * 0.015);

        const intersects = raycaster.intersectObject(nodesMesh);
        if (intersects.length > 0) {
            const idx = intersects[0].index;
            selectNode(graphData.nodes[idx]);
        }
    });
}

function highlightNodeNeighbours(nodeIdx) {
    if (!nodesMesh || !graphData) return;
    const node = graphData.nodes[nodeIdx];
    const edgeIds = new Set(node.edges || []);

    const highlights = nodesMesh.geometry.getAttribute('aHighlight');
    for (let i = 0; i < graphData.nodes.length; i++) {
        const isNeighbour = edgeIds.has(graphData.nodes[i].id);
        highlights.array[i] = (i === nodeIdx || isNeighbour) ? 1.0 : 0.15;
    }
    highlights.needsUpdate = true;
}

function selectNode(node) {
    selectedNode = node;
    const panel = document.getElementById('side-panel');
    if (!panel) return;

    document.getElementById('panel-title').textContent = node.title;
    document.getElementById('panel-description').textContent = node.description || '';
    document.getElementById('panel-summary').textContent = node.summary || '';

    const clusterChip = document.getElementById('panel-cluster');
    const cluster = graphData.clusters.find(c => c.id === node.cluster);
    if (cluster) {
        clusterChip.textContent = cluster.label;
        clusterChip.style.borderColor = cluster.color;
        clusterChip.style.color = cluster.color;
    }

    // Neighbours
    const list = document.getElementById('neighbor-list');
    list.innerHTML = '';
    const neighbours = (node.edges || []).slice(0, 10);
    for (const nId of neighbours) {
        const neighbour = graphData.nodes.find(n => n.id === nId);
        if (!neighbour) continue;
        const li = document.createElement('li');
        const a = document.createElement('a');
        a.href = '#';
        a.textContent = neighbour.title;
        a.addEventListener('click', (e) => { e.preventDefault(); selectNode(neighbour); });
        li.appendChild(a);
        list.appendChild(li);
    }

    // Link
    const link = document.getElementById('panel-link');
    if (node.url) {
        link.href = node.url;
        link.textContent = node.source === 'wikipedia' ? 'Open on Wikipedia' : 'Open source';
        link.classList.remove('hidden');
    } else {
        link.classList.add('hidden');
    }

    panel.classList.remove('hidden');

    // Fly camera to node
    flyToNode(node);
}

function flyToNode(node) {
    const pos = currentView === 'brain'
        ? (node.brain_pos || node.pos) : node.pos;
    const target = new THREE.Vector3(pos[0], pos[1], pos[2]);
    const offset = new THREE.Vector3(0, 10, 50);
    const dest = target.clone().add(offset);

    // Simple animation
    const startPos = camera.position.clone();
    const startTarget = controls.target.clone();
    const duration = reducedMotion ? 0 : 1200;
    const startTime = performance.now();

    function flyStep() {
        const elapsed = performance.now() - startTime;
        const t = Math.min(elapsed / Math.max(duration, 1), 1);
        const ease = t < 0.5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2;

        camera.position.lerpVectors(startPos, dest, ease);
        controls.target.lerpVectors(startTarget, target, ease);
        controls.update();

        if (t < 1) requestAnimationFrame(flyStep);
    }
    if (duration > 0) requestAnimationFrame(flyStep);
    else {
        camera.position.copy(dest);
        controls.target.copy(target);
        controls.update();
    }
}

function closeSidePanel() {
    selectedNode = null;
    const panel = document.getElementById('side-panel');
    if (panel) panel.classList.add('hidden');
}

function populateAbout() {
    const body = document.getElementById('about-body');
    if (!body) return;
    body.innerHTML = `
        <p><strong>Synapse</strong> turns a collection of texts into a glowing 3D network
        of concepts, positioned by meaning.</p>
        <h3>How it works</h3>
        <ol>
            <li><strong>Ingest</strong> — articles are collected and cached</li>
            <li><strong>Tokenize</strong> — text is split into clean tokens</li>
            <li><strong>Embed</strong> — LSA produces 48-dimensional vectors</li>
            <li><strong>Layout</strong> — UMAP places vectors in 3D space</li>
            <li><strong>Cluster</strong> — k-means groups similar concepts</li>
            <li><strong>Render</strong> — three.js with bloom for the glow</li>
        </ol>
        <h3>Brain view</h3>
        <p>The Brain view is an <em>artistic</em> arrangement: it maps clusters to
        brain-like regions but does <strong>not</strong> claim neuroscientific accuracy.
        The Galaxy view shows the true semantic positions.</p>
        <h3>Keyboard shortcuts</h3>
        <p><kbd>/</kbd> Search · <kbd>B</kbd> Toggle view · <kbd>F</kbd> Toggle firing ·
        <kbd>R</kbd> Reset · <kbd>Esc</kbd> Close panel</p>
        <h3>This dataset</h3>
        <p>${graphData ? `${graphData.nodes.length} concepts · ${graphData.clusters.length} clusters · ${graphData.edges.length} synapses` : 'No data loaded'}</p>
        <h3>Credits</h3>
        <p>Data: Wikipedia (CC BY-SA 4.0) · Rendering: three.js (MIT) ·
        Layout: UMAP + scikit-learn</p>
    `;
}

function hideLoading() {
    const overlay = document.getElementById('loading-overlay');
    if (overlay) {
        overlay.classList.add('hidden');
        setTimeout(() => { overlay.style.display = 'none'; }, 600);
    }
}

function updateLoadingText(text) {
    const el = document.getElementById('loading-text');
    if (el) el.textContent = text;
}

function updateLoadingProgress(pct) {
    const el = document.getElementById('loading-progress');
    if (el) el.style.width = pct + '%';
}

function setupTestHooks() {
    window.synapse = {
        ready: true,
        view: currentView,
        setView: (name, opts) => {
            currentView = name;
            if (graphData && nodesMesh && edgesMesh) {
                setView(name, graphData, nodesMesh, edgesMesh, opts);
            }
            if (shellMesh) {
                shellMesh.material.uniforms.uOpacity.value = name === 'brain' ? 0.3 : 0.0;
            }
            updateClusterLabelPositions(name);
        },
        select: (title) => {
            if (!graphData) return;
            const node = graphData.nodes.find(n => n.title === title);
            if (node) selectNode(node);
        },
        hover: (title) => {
            if (!graphData) return;
            const node = graphData.nodes.find(n => n.title === title);
            if (node) {
                hoveredNode = node;
                showNodeLabel(node, scene, currentView);
            }
        },
        hoverIdx: (idx) => {
            if (!graphData || idx >= graphData.nodes.length) return;
            const node = graphData.nodes[idx];
            hoveredNode = node;
            showNodeLabel(node, scene, currentView);
        },
        selectIdx: (idx) => {
            if (!graphData || idx >= graphData.nodes.length) return;
            selectNode(graphData.nodes[idx]);
        },
        soloCluster: (clusterIdx) => {
            if (!graphData || !nodesMesh) return;
            const highlights = nodesMesh.geometry.getAttribute('aHighlight');
            for (let i = 0; i < graphData.nodes.length; i++) {
                highlights.array[i] = graphData.nodes[i].cluster === clusterIdx ? 1.0 : 0.1;
            }
            highlights.needsUpdate = true;
        },
        search: (query) => doSearch(query, graphData, searchIndex),
        pulse: (query) => {
            const results = doSearch(query, graphData, searchIndex);
            if (results.length >= 2 && adjacency && nodesMesh) {
                startPulse(results, graphData, adjacency, nodesMesh, camera, controls, currentView);
            }
            return results;
        },
        setClock: (seconds) => {
            fixedClockTime = seconds;
            clock.elapsedTime = seconds;
            renderFrame();
        },
        stats: () => ({
            nodes: graphData?.nodes?.length || 0,
            edges: graphData?.edges?.length || 0,
            fps: fpsCurrent,
        }),
    };
}

function startIntro() {
    introPlaying = true;

    // Start camera far away
    camera.position.set(0, 80, 520);
    controls.target.set(0, 0, 0);

    // Initially hide all nodes and edges
    if (nodesMesh) {
        const highlights = nodesMesh.geometry.getAttribute('aHighlight');
        for (let i = 0; i < highlights.array.length; i++) highlights.array[i] = 0;
        highlights.needsUpdate = true;
    }
    if (edgesMesh) {
        edgesMesh.material.uniforms.uOpacity.value = 0;
    }

    // Shell starts dim and fades in
    if (shellMesh) {
        shellMesh.material.uniforms.uOpacity.value = 0.05;
    }

    const startTime = performance.now();
    const introDuration = 3000;
    const clusterCount = graphData?.clusters?.length || 1;
    const clusterDelay = 120;

    function introStep() {
        const elapsed = performance.now() - startTime;
        const t = Math.min(elapsed / introDuration, 1);
        const ease = easeInOutCubic(t);

        // Camera approach with gentle arc
        const angle = ease * 0.15;
        const dist = 260 + 260 * (1 - ease);
        camera.position.set(
            Math.sin(angle) * dist,
            40 + 40 * (1 - ease),
            Math.cos(angle) * dist
        );
        controls.update();

        // Ignite clusters one by one
        if (nodesMesh && graphData) {
            const highlights = nodesMesh.geometry.getAttribute('aHighlight');
            for (let i = 0; i < graphData.nodes.length; i++) {
                const clusterIdx = graphData.clusters.findIndex(
                    c => c.id === graphData.nodes[i].cluster
                );
                const igniteTime = clusterIdx * clusterDelay;
                const nodeT = Math.max(0, (elapsed - igniteTime) / 400);
                highlights.array[i] = Math.min(nodeT, 1.0);
            }
            highlights.needsUpdate = true;
        }

        // Fade in edges and shell
        if (edgesMesh) {
            edgesMesh.material.uniforms.uOpacity.value = Math.min(t * 1.5, 0.10);
        }
        if (shellMesh) {
            shellMesh.material.uniforms.uOpacity.value = 0.05 + ease * 0.25;
        }

        if (t < 1) {
            requestAnimationFrame(introStep);
        } else {
            introPlaying = false;
            resetHighlights();
            if (edgesMesh) edgesMesh.material.uniforms.uOpacity.value = 0.10;
            if (shellMesh) shellMesh.material.uniforms.uOpacity.value = 0.3;
        }
    }

    // Click to skip
    const skipHandler = () => {
        introPlaying = false;
        camera.position.set(0, 40, 260);
        controls.update();
        resetHighlights();
        if (edgesMesh) edgesMesh.material.uniforms.uOpacity.value = 0.10;
        document.removeEventListener('click', skipHandler);
    };
    document.addEventListener('click', skipHandler, { once: true });

    requestAnimationFrame(introStep);
}

function renderFrame() {
    const time = fixedClockTime !== null ? fixedClockTime : clock.getElapsedTime();

    // Rotate placeholder objects
    scene.traverse((obj) => {
        if (obj.userData.placeholder) {
            obj.rotation.y = time * 0.2;
            obj.rotation.x = time * 0.1;
        }
    });

    if (starfield) starfield.rotation.y = time * 0.01;

    // Update edge time uniform
    if (edgesMesh && edgesMesh.material.uniforms) {
        edgesMesh.material.uniforms.uTime.value = time;
    }

    // Update shell time
    if (shellMesh && shellMesh.material.uniforms) {
        shellMesh.material.uniforms.uTime.value = time;
    }

    // Update morph
    updateMorph(time);

    // Update pulse
    updatePulse(time);

    // Update labels
    updateLabels(camera, scene);

    controls.update();
    composer.render();

    if (isDebug) {
        fpsFrames++;
        const now = performance.now();
        if (now - fpsLast >= 1000) {
            fpsCurrent = fpsFrames;
            fpsFrames = 0;
            fpsLast = now;
            const el = document.getElementById('debug-overlay');
            if (el) {
                el.textContent = `${fpsCurrent} fps · ${graphData?.nodes?.length || 0} nodes`;
            }
        }
    }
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
