/**
 * Data loader: fetches graph.json, search.bin and shell.bin.
 */

export async function loadData(basePath) {
    const base = basePath.endsWith('/') ? basePath : basePath + '/';

    const [graphRes, searchRes, shellRes] = await Promise.all([
        fetch(base + 'graph.json'),
        fetch(base + 'search.bin'),
        fetch(base + 'shell.bin'),
    ]);

    if (!graphRes.ok) throw new Error(`Failed to load graph.json: ${graphRes.status}`);

    const graph = await graphRes.json();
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

function parseSearchBin(buf) {
    const view = new DataView(buf);
    const magic = String.fromCharCode(
        view.getUint8(0), view.getUint8(1), view.getUint8(2), view.getUint8(3)
    );
    if (magic !== 'SYN1') throw new Error('Invalid search.bin magic: ' + magic);

    const nNodes = view.getUint32(4, true);
    const nTerms = view.getUint32(8, true);
    const dims = view.getUint32(12, true);

    let offset = 16;

    // Node vectors: nNodes × dims float32
    const nodeVectors = new Float32Array(buf, offset, nNodes * dims);
    offset += nNodes * dims * 4;

    // SVD components: dims × nTerms float32
    const components = new Float32Array(buf, offset, dims * nTerms);
    offset += dims * nTerms * 4;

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
