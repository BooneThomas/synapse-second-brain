/**
 * Data loader: fetches graph.json, search.bin and shell.bin.
 */

export async function loadData(basePath) {
    const base = basePath.endsWith('/') ? basePath : basePath + '/';

    const [graphRes, searchRes, shellRes, metaRes] = await Promise.all([
        fetch(base + 'graph.json'),
        fetch(base + 'search.bin'),
        fetch(base + 'shell.bin'),
        fetch(base + 'meta.json'),
    ]);

    if (!graphRes.ok) throw new Error(`Failed to load graph.json: ${graphRes.status}`);

    const rawGraph = await graphRes.json();
    const meta = metaRes.ok ? await metaRes.json() : {};
    rawGraph.flags = meta.flags || {};
    rawGraph.meta = meta;
    const graph = expandGraph(rawGraph);
    const searchBuf = searchRes.ok ? await searchRes.arrayBuffer() : null;
    const shellBuf = shellRes.ok ? await shellRes.arrayBuffer() : null;

    let searchIndex = null;
    if (searchBuf) {
        searchIndex = parseSearchBin(searchBuf);
    }

    let shellPoints = null;
    if (shellBuf) {
        shellPoints = parseShellBin(shellBuf);
    }

    return { graph, searchIndex, shellPoints };
}

function dequantizeInt8(buf, offset, rows, cols, mins, maxs) {
    const q = new Int8Array(buf, offset, rows * cols);
    const out = new Float32Array(rows * cols);
    for (let r = 0; r < rows; r++) {
        const mn = mins[r], mx = maxs[r];
        const scale = (mx - mn) / 255;
        const base = r * cols;
        for (let c = 0; c < cols; c++) {
            out[base + c] = (q[base + c] + 128) * scale + mn;
        }
    }
    return out;
}

function parseSearchBin(buf) {
    const view = new DataView(buf);
    const magic = String.fromCharCode(
        view.getUint8(0), view.getUint8(1), view.getUint8(2), view.getUint8(3)
    );

    const nNodes = view.getUint32(4, true);
    const nTerms = view.getUint32(8, true);
    const dims = view.getUint32(12, true);

    let offset = 16;

    let nodeVectors, components;

    if (magic === 'SYN2') {
        // Quantized format: per-dimension min/max + int8 data
        const vecMins = new Float32Array(buf, offset, dims);
        offset += dims * 4;
        const vecMaxs = new Float32Array(buf, offset, dims);
        offset += dims * 4;
        // Dequantize nodeVectors (nNodes × dims, quantized per-column/dim)
        const vecQ = new Int8Array(buf, offset, nNodes * dims);
        nodeVectors = new Float32Array(nNodes * dims);
        for (let d = 0; d < dims; d++) {
            const mn = vecMins[d], mx = vecMaxs[d];
            const scale = (mx - mn) / 255;
            for (let i = 0; i < nNodes; i++) {
                nodeVectors[i * dims + d] = (vecQ[i * dims + d] + 128) * scale + mn;
            }
        }
        offset += nNodes * dims;

        // Dequantize components (dims × nTerms, quantized per-row)
        const compMins = new Float32Array(buf, offset, dims);
        offset += dims * 4;
        const compMaxs = new Float32Array(buf, offset, dims);
        offset += dims * 4;
        components = dequantizeInt8(buf, offset, dims, nTerms, compMins, compMaxs);
        offset += dims * nTerms;
    } else if (magic === 'SYN1') {
        // Legacy float32 format
        nodeVectors = new Float32Array(buf, offset, nNodes * dims);
        offset += nNodes * dims * 4;
        components = new Float32Array(buf, offset, dims * nTerms);
        offset += dims * nTerms * 4;
    } else {
        throw new Error('Invalid search.bin magic: ' + magic);
    }

    // IDF weights: nTerms float32
    const idf = new Float32Array(buf, offset, nTerms);
    offset += nTerms * 4;

    // Vocabulary: nTerms null-terminated UTF-8 strings
    const vocabBytes = new Uint8Array(buf, offset);
    const vocab = [];
    let start = 0;
    for (let i = 0; i < vocabBytes.length && vocab.length < nTerms; i++) {
        if (vocabBytes[i] === 0) {
            vocab.push(new TextDecoder().decode(vocabBytes.slice(start, i)));
            start = i + 1;
        }
    }

    return { nNodes, nTerms, dims, nodeVectors, components, idf, vocab };
}

function parseShellBin(buf) {
    const view = new DataView(buf);
    const magic = String.fromCharCode(
        view.getUint8(0), view.getUint8(1), view.getUint8(2), view.getUint8(3)
    );
    if (magic !== 'SHL1') throw new Error('Invalid shell.bin magic: ' + magic);

    const count = view.getUint32(4, true);
    const positions = new Float32Array(buf, 8, count * 3);
    return { count, positions };
}

function expandGraph(raw) {
    // Expand compact node format to full field names
    const nodes = (raw.nodes || []).map((n, i) => ({
        id: String(i),
        title: n.t || n.title || '',
        description: n.d || n.description || '',
        summary: n.s || n.summary || '',
        url: n.u || n.url || '',
        cluster: n.c !== undefined ? n.c : (n.cluster !== undefined ? n.cluster : 0),
        pos: n.p || n.pos || [0, 0, 0],
        brain_pos: n.b || n.brain_pos || n.p || n.pos || [0, 0, 0],
        mtime: n.m || null,
        edges: [],
        source: n.source || 'wikipedia',
    }));

    // Expand clusters
    const clusters = (raw.clusters || []).map((c, i) => ({
        id: c.id !== undefined ? c.id : i,
        label: c.label || `Cluster ${i}`,
        color: c.color || '#00d4ff',
        count: c.size || c.count || 0,
        anchor: c.anchor || '',
    }));

    // Expand edges from flat array [i, j, i, j, ...]
    const edges = [];
    const edgeFlat = raw.edges || [];
    if (Array.isArray(edgeFlat) && edgeFlat.length > 0) {
        if (typeof edgeFlat[0] === 'number') {
            // Flat format
            for (let i = 0; i < edgeFlat.length; i += 2) {
                edges.push({
                    source: String(edgeFlat[i]),
                    target: String(edgeFlat[i + 1]),
                });
            }
        } else {
            // Object format
            for (const e of edgeFlat) {
                edges.push({
                    source: String(e.source),
                    target: String(e.target),
                });
            }
        }
    }

    // Build adjacency for node.edges
    const adj = {};
    for (const node of nodes) adj[node.id] = new Set();

    // Use raw adjacency if available (more complete than display edges)
    if (raw.adjacency && Array.isArray(raw.adjacency)) {
        for (let i = 0; i < raw.adjacency.length; i++) {
            const id = String(i);
            if (!adj[id]) adj[id] = new Set();
            for (const nIdx of raw.adjacency[i]) {
                adj[id].add(String(nIdx));
            }
        }
    } else if (raw.adjacency) {
        for (const [nodeIdx, neighbors] of Object.entries(raw.adjacency)) {
            const id = String(nodeIdx);
            if (!adj[id]) adj[id] = new Set();
            for (const nIdx of neighbors) {
                adj[id].add(String(nIdx));
            }
        }
    } else {
        for (const e of edges) {
            if (adj[e.source]) adj[e.source].add(e.target);
            if (adj[e.target]) adj[e.target].add(e.source);
        }
    }

    for (const node of nodes) {
        node.edges = Array.from(adj[node.id] || []);
    }

    // Meta for data banner
    const meta = raw.meta || {};
    if (raw.flags) {
        if (raw.flags.demo_data) meta.source_type = 'demo';
        else if (raw.flags.fixture) meta.source_type = 'fixture';
    }

    return { nodes, clusters, edges, meta };
}
