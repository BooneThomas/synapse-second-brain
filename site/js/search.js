/**
 * In-browser semantic search using the binary search index.
 * Identical formula to src/synapse/searcheval.py:reference_search.
 */

import { tokenize } from './text.js';

let _stopwords = null;

export async function loadStopwords(basePath) {
    const base = basePath.endsWith('/') ? basePath : basePath + '/';
    try {
        // Try meta.json first (stopwords are embedded)
        const metaRes = await fetch(base + 'meta.json');
        if (metaRes.ok) {
            const meta = await metaRes.json();
            if (meta.stopwords && meta.stopwords.length > 0) {
                _stopwords = new Set(meta.stopwords);
                return _stopwords;
            }
        }
    } catch { /* fall through */ }

    try {
        // Fallback: load from configs/stopwords.txt
        const res = await fetch(base + '../configs/stopwords.txt');
        if (res.ok) {
            const text = await res.text();
            _stopwords = new Set(
                text.split('\n')
                    .map(l => l.trim().toLowerCase())
                    .filter(l => l && !l.startsWith('#'))
            );
            return _stopwords;
        }
    } catch { /* ignore */ }

    _stopwords = new Set();
    return _stopwords;
}

export function search(query, graphData, searchIndex, topK = 8) {
    if (!searchIndex || !graphData) return [];

    const stops = _stopwords || new Set();
    const tokens = tokenize(query, stops);
    if (tokens.length === 0) return [];

    const { nNodes, nTerms, dims, nodeVectors, components, idf, vocab } = searchIndex;

    // Build vocab map
    const vocabMap = {};
    for (let i = 0; i < vocab.length; i++) {
        vocabMap[vocab[i]] = i;
    }

    // Count query tokens
    const counts = {};
    for (const t of tokens) {
        counts[t] = (counts[t] || 0) + 1;
    }

    // Build query vector in term space
    const queryWeights = new Float32Array(nTerms);
    for (const [t, count] of Object.entries(counts)) {
        const idx = vocabMap[t];
        if (idx !== undefined) {
            queryWeights[idx] = (1.0 + Math.log(count)) * idf[idx];
        }
    }

    // L2-normalize
    let norm = 0;
    for (let i = 0; i < nTerms; i++) norm += queryWeights[i] * queryWeights[i];
    norm = Math.sqrt(norm);
    if (norm < 1e-10) return [];
    for (let i = 0; i < nTerms; i++) queryWeights[i] /= norm;

    // Project to LSA space: z = components @ queryWeights
    const z = new Float32Array(dims);
    for (let d = 0; d < dims; d++) {
        let sum = 0;
        for (let t = 0; t < nTerms; t++) {
            sum += components[d * nTerms + t] * queryWeights[t];
        }
        z[d] = sum;
    }

    // L2-normalize z
    let zNorm = 0;
    for (let d = 0; d < dims; d++) zNorm += z[d] * z[d];
    zNorm = Math.sqrt(zNorm);
    if (zNorm < 1e-10) return [];
    for (let d = 0; d < dims; d++) z[d] /= zNorm;

    // Scores: nodeVectors @ z
    const scores = new Float32Array(nNodes);
    for (let i = 0; i < nNodes; i++) {
        let dot = 0;
        for (let d = 0; d < dims; d++) {
            dot += nodeVectors[i * dims + d] * z[d];
        }
        scores[i] = dot;
    }

    // Title boost
    const queryTokenSet = new Set(tokens);
    for (let i = 0; i < nNodes; i++) {
        const titleTokens = new Set(tokenize(graphData.nodes[i].title, stops));
        if (titleTokens.size > 0 && queryTokenSet.size > 0) {
            let overlap = 0;
            for (const t of queryTokenSet) {
                if (titleTokens.has(t)) overlap++;
            }
            scores[i] += 0.05 * overlap / queryTokenSet.size;
        }
    }

    // Rank
    const indices = Array.from({ length: nNodes }, (_, i) => i);
    indices.sort((a, b) => scores[b] - scores[a] || a - b);

    return indices.slice(0, topK).map(i => ({
        index: i,
        title: graphData.nodes[i].title,
        score: scores[i],
    }));
}
