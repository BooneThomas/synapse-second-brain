/**
 * Graph utilities: adjacency, BFS shortest paths.
 */

export function buildAdjacency(graphData) {
    const adj = {};
    for (const node of graphData.nodes) {
        adj[node.id] = new Set();
    }
    for (const edge of graphData.edges) {
        if (adj[edge.source]) adj[edge.source].add(edge.target);
        if (adj[edge.target]) adj[edge.target].add(edge.source);
    }
    return adj;
}

export function bfsPath(adj, startId, endId, maxHops = 6) {
    if (startId === endId) return [startId];
    const visited = new Set([startId]);
    const parent = { [startId]: null };
    const queue = [startId];

    while (queue.length > 0) {
        const current = queue.shift();
        const neighbours = adj[current];
        if (!neighbours) continue;

        for (const nId of neighbours) {
            if (visited.has(nId)) continue;
            visited.add(nId);
            parent[nId] = current;

            if (nId === endId) {
                const path = [];
                let node = endId;
                while (node !== null) {
                    path.unshift(node);
                    node = parent[node];
                }
                if (path.length - 1 > maxHops) return null;
                return path;
            }

            const depth = getDepth(parent, nId);
            if (depth < maxHops) {
                queue.push(nId);
            }
        }
    }
    return null;
}

function getDepth(parent, nodeId) {
    let depth = 0;
    let current = nodeId;
    while (parent[current] !== null && parent[current] !== undefined) {
        current = parent[current];
        depth++;
    }
    return depth;
}

export function getNeighbours(graphData, nodeId) {
    const node = graphData.nodes.find(n => n.id === nodeId);
    if (!node) return [];
    return (node.edges || []).map(id => graphData.nodes.find(n => n.id === id)).filter(Boolean);
}
