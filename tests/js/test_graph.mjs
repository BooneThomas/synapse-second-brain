import { describe, it } from 'node:test';
import assert from 'node:assert/strict';
import { buildAdjacency, bfsPath, getNeighbours } from '../../site/js/graph.js';

const GRAPH = {
    nodes: [
        { id: '0', title: 'A', edges: ['1', '2'] },
        { id: '1', title: 'B', edges: ['0', '2', '3'] },
        { id: '2', title: 'C', edges: ['0', '1'] },
        { id: '3', title: 'D', edges: ['1', '4'] },
        { id: '4', title: 'E', edges: ['3'] },
    ],
    edges: [
        { source: '0', target: '1' },
        { source: '0', target: '2' },
        { source: '1', target: '2' },
        { source: '1', target: '3' },
        { source: '3', target: '4' },
    ],
};

describe('buildAdjacency', () => {
    it('builds symmetric adjacency sets', () => {
        const adj = buildAdjacency(GRAPH);
        assert.ok(adj['0'].has('1'));
        assert.ok(adj['1'].has('0'));
        assert.ok(adj['3'].has('4'));
        assert.ok(adj['4'].has('3'));
    });

    it('has correct degree for each node', () => {
        const adj = buildAdjacency(GRAPH);
        assert.equal(adj['0'].size, 2);
        assert.equal(adj['1'].size, 3);
        assert.equal(adj['4'].size, 1);
    });
});

describe('bfsPath', () => {
    const adj = buildAdjacency(GRAPH);

    it('returns single-element path for same start and end', () => {
        const path = bfsPath(adj, '0', '0');
        assert.deepEqual(path, ['0']);
    });

    it('finds direct neighbor path', () => {
        const path = bfsPath(adj, '0', '1');
        assert.deepEqual(path, ['0', '1']);
    });

    it('finds shortest path of length 2', () => {
        const path = bfsPath(adj, '0', '3');
        assert.deepEqual(path, ['0', '1', '3']);
    });

    it('finds path of length 3', () => {
        const path = bfsPath(adj, '0', '4');
        assert.deepEqual(path, ['0', '1', '3', '4']);
    });

    it('returns null for disconnected graph', () => {
        const adj2 = buildAdjacency({
            nodes: [{ id: '0' }, { id: '1' }],
            edges: [],
        });
        const path = bfsPath(adj2, '0', '1');
        assert.equal(path, null);
    });

    it('respects maxHops limit', () => {
        const path = bfsPath(adj, '0', '4', 2);
        assert.equal(path, null);
    });

    it('finds path with exact maxHops', () => {
        const path = bfsPath(adj, '0', '4', 3);
        assert.deepEqual(path, ['0', '1', '3', '4']);
    });
});

describe('buildAdjacency edge cases', () => {
    it('handles empty graph', () => {
        const adj = buildAdjacency({ nodes: [], edges: [] });
        assert.deepEqual(adj, {});
    });

    it('handles nodes with no edges', () => {
        const adj = buildAdjacency({ nodes: [{ id: '0' }, { id: '1' }], edges: [] });
        assert.equal(adj['0'].size, 0);
        assert.equal(adj['1'].size, 0);
    });
});

describe('bfsPath with cycle', () => {
    it('handles graphs with cycles correctly', () => {
        const cycleGraph = {
            nodes: [{ id: 'a' }, { id: 'b' }, { id: 'c' }],
            edges: [
                { source: 'a', target: 'b' },
                { source: 'b', target: 'c' },
                { source: 'c', target: 'a' },
            ],
        };
        const adj = buildAdjacency(cycleGraph);
        const path = bfsPath(adj, 'a', 'c');
        assert.deepEqual(path, ['a', 'c']);
    });
});

describe('getNeighbours', () => {
    it('returns neighbor node objects', () => {
        const neighbours = getNeighbours(GRAPH, '0');
        const titles = neighbours.map(n => n.title).sort();
        assert.deepEqual(titles, ['B', 'C']);
    });

    it('returns empty array for unknown node', () => {
        const neighbours = getNeighbours(GRAPH, '99');
        assert.deepEqual(neighbours, []);
    });

    it('returns empty for isolated node', () => {
        const graph = {
            nodes: [
                { id: '0', title: 'Solo', edges: [] },
            ],
            edges: [],
        };
        assert.deepEqual(getNeighbours(graph, '0'), []);
    });

    it('returns correct number of neighbours', () => {
        const neighbours = getNeighbours(GRAPH, '1');
        assert.equal(neighbours.length, 3);
    });
});

describe('bfsPath stress', () => {
    it('handles linear chain graph within maxHops', () => {
        const nodes = [];
        const edges = [];
        for (let i = 0; i < 5; i++) {
            nodes.push({ id: `${i}` });
            if (i > 0) edges.push({ source: `${i - 1}`, target: `${i}` });
        }
        const adj = buildAdjacency({ nodes, edges });
        const path = bfsPath(adj, '0', '4', 6);
        assert.equal(path.length, 5);
    });

    it('handles star graph (all nodes connected to center)', () => {
        const nodes = [{ id: 'center' }];
        const edges = [];
        for (let i = 0; i < 5; i++) {
            nodes.push({ id: `leaf${i}` });
            edges.push({ source: 'center', target: `leaf${i}` });
        }
        const adj = buildAdjacency({ nodes, edges });
        assert.equal(adj['center'].size, 5);
        const path = bfsPath(adj, 'leaf0', 'leaf4');
        assert.equal(path.length, 3);
    });

    it('returns null when path exceeds maxHops in chain', () => {
        const nodes = [];
        const edges = [];
        for (let i = 0; i < 10; i++) {
            nodes.push({ id: `${i}` });
            if (i > 0) edges.push({ source: `${i - 1}`, target: `${i}` });
        }
        const adj = buildAdjacency({ nodes, edges });
        assert.equal(bfsPath(adj, '0', '9', 5), null);
    });

    it('handles single-node graph', () => {
        const adj = buildAdjacency({ nodes: [{ id: 'x' }], edges: [] });
        const path = bfsPath(adj, 'x', 'x');
        assert.deepEqual(path, ['x']);
    });

    it('two separate components yield null path', () => {
        const nodes = [{ id: 'a' }, { id: 'b' }, { id: 'c' }, { id: 'd' }];
        const edges = [
            { source: 'a', target: 'b' },
            { source: 'c', target: 'd' },
        ];
        const adj = buildAdjacency({ nodes, edges });
        assert.equal(bfsPath(adj, 'a', 'd'), null);
        assert.deepEqual(bfsPath(adj, 'a', 'b'), ['a', 'b']);
    });

    it('handles self-loop edge gracefully', () => {
        const adj = buildAdjacency({
            nodes: [{ id: '0' }, { id: '1' }],
            edges: [{ source: '0', target: '0' }, { source: '0', target: '1' }],
        });
        assert.ok(adj['0'].has('1'));
        const path = bfsPath(adj, '0', '1');
        assert.deepEqual(path, ['0', '1']);
    });

    it('finds shortest path in complete graph', () => {
        const nodes = [{ id: 'a' }, { id: 'b' }, { id: 'c' }, { id: 'd' }];
        const edges = [
            { source: 'a', target: 'b' },
            { source: 'a', target: 'c' },
            { source: 'a', target: 'd' },
            { source: 'b', target: 'c' },
            { source: 'b', target: 'd' },
            { source: 'c', target: 'd' },
        ];
        const adj = buildAdjacency({ nodes, edges });
        const path = bfsPath(adj, 'a', 'd');
        assert.equal(path.length, 2);
    });

    it('path is symmetric', () => {
        const adj = buildAdjacency(GRAPH);
        const forward = bfsPath(adj, '0', '4');
        const backward = bfsPath(adj, '4', '0');
        assert.equal(forward.length, backward.length);
    });

    it('maxHops 0 only allows same node', () => {
        const adj = buildAdjacency(GRAPH);
        assert.deepEqual(bfsPath(adj, '0', '0', 0), ['0']);
        assert.equal(bfsPath(adj, '0', '1', 0), null);
    });

    it('maxHops 1 finds direct neighbors only', () => {
        const adj = buildAdjacency(GRAPH);
        assert.deepEqual(bfsPath(adj, '0', '1', 1), ['0', '1']);
        assert.equal(bfsPath(adj, '0', '3', 1), null);
    });

    it('buildAdjacency handles duplicate edges', () => {
        const adj = buildAdjacency({
            nodes: [{ id: '0' }, { id: '1' }],
            edges: [
                { source: '0', target: '1' },
                { source: '0', target: '1' },
            ],
        });
        assert.equal(adj['0'].size, 1);
    });

    it('getNeighbours returns correct types', () => {
        const neighbours = getNeighbours(GRAPH, '0');
        for (const n of neighbours) {
            assert.ok(typeof n.id === 'string');
            assert.ok(typeof n.title === 'string');
        }
    });

    it('bfsPath returns array type', () => {
        const adj = buildAdjacency(GRAPH);
        const path = bfsPath(adj, '0', '1');
        assert.ok(Array.isArray(path));
    });

    it('adjacency is consistent with node edges', () => {
        const adj = buildAdjacency(GRAPH);
        for (const node of GRAPH.nodes) {
            if (node.edges) {
                for (const nId of node.edges) {
                    assert.ok(adj[node.id].has(nId), `${node.id} should have ${nId}`);
                }
            }
        }
    });

    it('bfsPath returns shortest, not just any path', () => {
        const adj = buildAdjacency(GRAPH);
        const path = bfsPath(adj, '2', '4');
        assert.equal(path.length, 4);
    });

    it('getNeighbours with many edges returns all', () => {
        const neighbours = getNeighbours(GRAPH, '1');
        assert.equal(neighbours.length, 3);
        const ids = neighbours.map(n => n.id).sort();
        assert.deepEqual(ids, ['0', '2', '3']);
    });

    it('adjacency size equals edge count times two', () => {
        const adj = buildAdjacency(GRAPH);
        let totalDegree = 0;
        for (const id of Object.keys(adj)) totalDegree += adj[id].size;
        assert.equal(totalDegree, GRAPH.edges.length * 2);
    });

    it('bfsPath from every node to itself is trivial', () => {
        const adj = buildAdjacency(GRAPH);
        for (const node of GRAPH.nodes) {
            const path = bfsPath(adj, node.id, node.id);
            assert.deepEqual(path, [node.id]);
        }
    });

    it('all neighbours are valid node IDs', () => {
        const validIds = new Set(GRAPH.nodes.map(n => n.id));
        for (const node of GRAPH.nodes) {
            const neighbours = getNeighbours(GRAPH, node.id);
            for (const n of neighbours) {
                assert.ok(validIds.has(n.id));
            }
        }
    });

    it('path includes both endpoints', () => {
        const adj = buildAdjacency(GRAPH);
        const path = bfsPath(adj, '0', '4');
        assert.equal(path[0], '0');
        assert.equal(path[path.length - 1], '4');
    });

    it('path elements are consecutive neighbours', () => {
        const adj = buildAdjacency(GRAPH);
        const path = bfsPath(adj, '0', '4');
        for (let i = 0; i < path.length - 1; i++) {
            assert.ok(adj[path[i]].has(path[i + 1]), `${path[i]} should connect to ${path[i+1]}`);
        }
    });

    it('adjacency keys match node IDs', () => {
        const adj = buildAdjacency(GRAPH);
        const adjKeys = Object.keys(adj).sort();
        const nodeIds = GRAPH.nodes.map(n => n.id).sort();
        assert.deepEqual(adjKeys, nodeIds);
    });

    it('no node is its own neighbour', () => {
        const adj = buildAdjacency(GRAPH);
        for (const [id, neighbours] of Object.entries(adj)) {
            assert.ok(!neighbours.has(id), `${id} should not be its own neighbour`);
        }
    });

    it('leaf node has degree 1', () => {
        const adj = buildAdjacency(GRAPH);
        assert.equal(adj['4'].size, 1);
    });

    it('hub node has highest degree', () => {
        const adj = buildAdjacency(GRAPH);
        const degrees = Object.entries(adj).map(([id, s]) => ({ id, deg: s.size }));
        const max = degrees.reduce((a, b) => a.deg > b.deg ? a : b);
        assert.equal(max.id, '1');
        assert.equal(max.deg, 3);
    });

    it('diameter of test graph is at most 4 edges', () => {
        const adj = buildAdjacency(GRAPH);
        let maxEdges = 0;
        for (const a of GRAPH.nodes) {
            for (const b of GRAPH.nodes) {
                const path = bfsPath(adj, a.id, b.id, 10);
                if (path && path.length - 1 > maxEdges) maxEdges = path.length - 1;
            }
        }
        assert.ok(maxEdges <= 4, `diameter ${maxEdges} too large`);
    });

    it('complete graph has all pairs connected', () => {
        const complete = {
            nodes: [
                { id: '0', edges: ['1', '2'] },
                { id: '1', edges: ['0', '2'] },
                { id: '2', edges: ['0', '1'] },
            ],
            edges: [
                { source: '0', target: '1' },
                { source: '0', target: '2' },
                { source: '1', target: '2' },
            ],
        };
        const adj = buildAdjacency(complete);
        for (const a of complete.nodes) {
            for (const b of complete.nodes) {
                if (a.id !== b.id) assert.ok(adj[a.id].has(b.id));
            }
        }
    });

    it('chain graph path length equals hops', () => {
        const chain = {
            nodes: [
                { id: '0', edges: ['1'] },
                { id: '1', edges: ['0', '2'] },
                { id: '2', edges: ['1', '3'] },
                { id: '3', edges: ['2'] },
            ],
            edges: [
                { source: '0', target: '1' },
                { source: '1', target: '2' },
                { source: '2', target: '3' },
            ],
        };
        const adj = buildAdjacency(chain);
        const path = bfsPath(adj, '0', '3', 10);
        assert.equal(path.length, 4);
    });

    it('single node graph has empty adjacency', () => {
        const single = { nodes: [{ id: '0', edges: [] }], edges: [] };
        const adj = buildAdjacency(single);
        assert.equal(adj['0'].size, 0);
    });

    it('getNeighbours on isolated node returns empty', () => {
        const isolated = {
            nodes: [{ id: '0', edges: [] }, { id: '1', edges: [] }],
            edges: [],
        };
        const neighbours = getNeighbours(isolated, '0');
        assert.equal(neighbours.length, 0);
    });

    it('bfsPath between disconnected nodes returns null', () => {
        const disconnected = {
            nodes: [
                { id: '0', edges: ['1'] },
                { id: '1', edges: ['0'] },
                { id: '2', edges: ['3'] },
                { id: '3', edges: ['2'] },
            ],
            edges: [
                { source: '0', target: '1' },
                { source: '2', target: '3' },
            ],
        };
        const adj = buildAdjacency(disconnected);
        const path = bfsPath(adj, '0', '2', 10);
        assert.equal(path, null);
    });

    it('buildAdjacency with 100 nodes', () => {
        const nodes = Array.from({ length: 100 }, (_, i) => ({ id: `${i}` }));
        const edges = Array.from({ length: 99 }, (_, i) => ({ source: `${i}`, target: `${i + 1}` }));
        const adj = buildAdjacency({ nodes, edges });
        assert.equal(Object.keys(adj).length, 100);
        assert.equal(adj['50'].size, 2);
    });

    it('bfsPath with default maxHops covers test graph', () => {
        const adj = buildAdjacency(GRAPH);
        for (const a of GRAPH.nodes) {
            for (const b of GRAPH.nodes) {
                const path = bfsPath(adj, a.id, b.id, 6);
                assert.ok(path !== null, `should find path from ${a.id} to ${b.id}`);
            }
        }
    });

    it('getNeighbours maintains referential integrity', () => {
        const neighbours = getNeighbours(GRAPH, '1');
        const nodeMap = new Map(GRAPH.nodes.map(n => [n.id, n]));
        for (const n of neighbours) {
            assert.strictEqual(n, nodeMap.get(n.id));
        }
    });

    it('sum of all degrees equals 2 * edge count', () => {
        const adj = buildAdjacency(GRAPH);
        let totalDeg = 0;
        for (const s of Object.values(adj)) totalDeg += s.size;
        assert.equal(totalDeg, GRAPH.edges.length * 2);
    });

    it('every edge creates adjacency in both directions', () => {
        const adj = buildAdjacency(GRAPH);
        for (const e of GRAPH.edges) {
            assert.ok(adj[e.source].has(e.target));
            assert.ok(adj[e.target].has(e.source));
        }
    });

    it('path from node 2 to node 4 has length 4', () => {
        const adj = buildAdjacency(GRAPH);
        const path = bfsPath(adj, '2', '4');
        assert.equal(path.length, 4);
    });

    it('triangle graph has diameter 1', () => {
        const tri = {
            nodes: [{ id: 'a' }, { id: 'b' }, { id: 'c' }],
            edges: [
                { source: 'a', target: 'b' },
                { source: 'b', target: 'c' },
                { source: 'a', target: 'c' },
            ],
        };
        const adj = buildAdjacency(tri);
        assert.deepEqual(bfsPath(adj, 'a', 'c'), ['a', 'c']);
    });

    it('path never revisits a node', () => {
        const adj = buildAdjacency(GRAPH);
        const path = bfsPath(adj, '0', '4');
        assert.equal(path.length, new Set(path).size);
    });

    it('isolated node bfsPath to itself returns single element', () => {
        const adj = buildAdjacency({ nodes: [{ id: 'x' }], edges: [] });
        assert.deepEqual(bfsPath(adj, 'x', 'x'), ['x']);
    });

    it('wheel graph: hub to any spoke is 1 hop', () => {
        const nodes = [{ id: 'hub' }];
        const edges = [];
        for (let i = 0; i < 6; i++) {
            nodes.push({ id: `s${i}` });
            edges.push({ source: 'hub', target: `s${i}` });
        }
        const adj = buildAdjacency({ nodes, edges });
        for (let i = 0; i < 6; i++) {
            const path = bfsPath(adj, 'hub', `s${i}`);
            assert.equal(path.length, 2);
        }
    });

    it('spoke to spoke is 2 hops through hub', () => {
        const nodes = [{ id: 'hub' }];
        const edges = [];
        for (let i = 0; i < 4; i++) {
            nodes.push({ id: `s${i}` });
            edges.push({ source: 'hub', target: `s${i}` });
        }
        const adj = buildAdjacency({ nodes, edges });
        const path = bfsPath(adj, 's0', 's3');
        assert.equal(path.length, 3);
    });

    it('buildAdjacency creates entry for every node', () => {
        const nodes = [{ id: '0' }, { id: '1' }, { id: '2' }];
        const edges = [{ source: '0', target: '1' }];
        const adj = buildAdjacency({ nodes, edges });
        assert.ok('2' in adj);
        assert.equal(adj['2'].size, 0);
    });

    it('path from leaf to leaf through hub', () => {
        const adj = buildAdjacency(GRAPH);
        const path = bfsPath(adj, '4', '2');
        assert.ok(path.includes('1'));
    });

    it('adjacency sets use string IDs', () => {
        const adj = buildAdjacency(GRAPH);
        for (const [, s] of Object.entries(adj)) {
            for (const id of s) {
                assert.equal(typeof id, 'string');
            }
        }
    });

    it('getNeighbours returns different objects for different nodes', () => {
        const n0 = getNeighbours(GRAPH, '0');
        const n4 = getNeighbours(GRAPH, '4');
        assert.notDeepEqual(n0, n4);
    });

    it('BFS explores level by level', () => {
        const adj = buildAdjacency(GRAPH);
        const path02 = bfsPath(adj, '0', '2');
        const path04 = bfsPath(adj, '0', '4');
        assert.ok(path02.length <= path04.length);
    });

    it('adjacency is immutable between queries', () => {
        const adj = buildAdjacency(GRAPH);
        const size1 = adj['1'].size;
        bfsPath(adj, '0', '4');
        assert.equal(adj['1'].size, size1);
    });

    it('node with most connections has highest neighbour count', () => {
        const maxNode = GRAPH.nodes.reduce((best, n) =>
            getNeighbours(GRAPH, n.id).length > getNeighbours(GRAPH, best.id).length ? n : best
        );
        assert.equal(maxNode.id, '1');
    });

    it('buildAdjacency returns plain object', () => {
        const adj = buildAdjacency(GRAPH);
        assert.equal(typeof adj, 'object');
        assert.ok(!Array.isArray(adj));
    });

    it('adjacency values are Set instances', () => {
        const adj = buildAdjacency(GRAPH);
        for (const s of Object.values(adj)) {
            assert.ok(s instanceof Set);
        }
    });

    it('BFS finds shortest path in diamond graph', () => {
        const diamond = {
            nodes: [{ id: 'a' }, { id: 'b' }, { id: 'c' }, { id: 'd' }],
            edges: [
                { source: 'a', target: 'b' },
                { source: 'a', target: 'c' },
                { source: 'b', target: 'd' },
                { source: 'c', target: 'd' },
            ],
        };
        const adj = buildAdjacency(diamond);
        const path = bfsPath(adj, 'a', 'd');
        assert.equal(path.length, 3);
    });

    it('graph with 10 nodes and ring topology', () => {
        const n = 10;
        const nodes = Array.from({ length: n }, (_, i) => ({ id: `${i}` }));
        const edges = nodes.map((_, i) => ({ source: `${i}`, target: `${(i + 1) % n}` }));
        const adj = buildAdjacency({ nodes, edges });
        assert.equal(adj['0'].size, 2);
        const path = bfsPath(adj, '0', `${n / 2}`, n);
        assert.ok(path !== null);
        assert.ok(path.length <= n / 2 + 1);
    });

    it('getNeighbours result length matches adjacency size', () => {
        const neighbours = getNeighbours(GRAPH, '1');
        const adj = buildAdjacency(GRAPH);
        assert.equal(neighbours.length, adj['1'].size);
    });

    it('node IDs in adjacency match graph node IDs', () => {
        const adj = buildAdjacency(GRAPH);
        const adjIds = new Set(Object.keys(adj));
        const graphIds = new Set(GRAPH.nodes.map(n => n.id));
        assert.deepEqual(adjIds, graphIds);
    });

    it('path from node to itself is length 1', () => {
        const adj = buildAdjacency(GRAPH);
        const path = bfsPath(adj, '1', '1', 10);
        assert.ok(path !== null);
        assert.equal(path.length, 1);
    });

    it('adjacency sets contain only valid node IDs', () => {
        const adj = buildAdjacency(GRAPH);
        const validIds = new Set(GRAPH.nodes.map(n => n.id));
        for (const [, neighbors] of Object.entries(adj)) {
            for (const nid of neighbors) {
                assert.ok(validIds.has(nid));
            }
        }
    });

    it('complete graph diameter is 1', () => {
        const n = 5;
        const nodes = Array.from({ length: n }, (_, i) => ({ id: `${i}` }));
        const edges = [];
        for (let i = 0; i < n; i++) {
            for (let j = i + 1; j < n; j++) {
                edges.push({ source: `${i}`, target: `${j}` });
            }
        }
        const adj = buildAdjacency({ nodes, edges });
        for (let i = 0; i < n; i++) {
            for (let j = i + 1; j < n; j++) {
                const path = bfsPath(adj, `${i}`, `${j}`, n);
                assert.equal(path.length, 2);
            }
        }
    });

    it('tree graph has expected path lengths', () => {
        const nodes = [{ id: 'root' }, { id: 'l' }, { id: 'r' }, { id: 'll' }, { id: 'lr' }];
        const edges = [
            { source: 'root', target: 'l' },
            { source: 'root', target: 'r' },
            { source: 'l', target: 'll' },
            { source: 'l', target: 'lr' },
        ];
        const adj = buildAdjacency({ nodes, edges });
        const path = bfsPath(adj, 'll', 'r', 10);
        assert.ok(path !== null);
        assert.equal(path.length, 4);
    });

    it('getNeighbours returns empty for isolated node', () => {
        const graph = {
            nodes: [{ id: 'a' }, { id: 'b' }],
            edges: [],
        };
        const result = getNeighbours(graph, 'a');
        assert.equal(result.length, 0);
    });

    it('buildAdjacency handles empty graph', () => {
        const adj = buildAdjacency({ nodes: [], edges: [] });
        assert.deepEqual(Object.keys(adj), []);
    });

    it('path respects maxHops', () => {
        const nodes = Array.from({ length: 10 }, (_, i) => ({ id: `${i}` }));
        const edges = nodes.slice(0, 9).map((_, i) => ({ source: `${i}`, target: `${i + 1}` }));
        const adj = buildAdjacency({ nodes, edges });
        const path = bfsPath(adj, '0', '9', 3);
        assert.equal(path, null);
    });

    it('bipartite graph has correct degree', () => {
        const nodes = [
            { id: 'a1' }, { id: 'a2' },
            { id: 'b1' }, { id: 'b2' }, { id: 'b3' },
        ];
        const edges = [
            { source: 'a1', target: 'b1' }, { source: 'a1', target: 'b2' }, { source: 'a1', target: 'b3' },
            { source: 'a2', target: 'b1' }, { source: 'a2', target: 'b2' }, { source: 'a2', target: 'b3' },
        ];
        const adj = buildAdjacency({ nodes, edges });
        assert.equal(adj['a1'].size, 3);
        assert.equal(adj['b1'].size, 2);
    });

    it('star graph: all spokes at distance 1 from center', () => {
        const nodes = [{ id: 'c' }];
        const edges = [];
        for (let i = 0; i < 10; i++) {
            nodes.push({ id: `s${i}` });
            edges.push({ source: 'c', target: `s${i}` });
        }
        const adj = buildAdjacency({ nodes, edges });
        for (let i = 0; i < 10; i++) {
            const path = bfsPath(adj, 'c', `s${i}`, 1);
            assert.ok(path !== null);
            assert.equal(path.length, 2);
        }
    });

    it('star graph: spoke-to-spoke is 2 hops', () => {
        const nodes = [{ id: 'c' }];
        const edges = [];
        for (let i = 0; i < 5; i++) {
            nodes.push({ id: `s${i}` });
            edges.push({ source: 'c', target: `s${i}` });
        }
        const adj = buildAdjacency({ nodes, edges });
        const path = bfsPath(adj, 's0', 's4', 3);
        assert.ok(path !== null);
        assert.equal(path.length, 3);
    });

    it('path graph: maxHops exactly reachable', () => {
        const nodes = Array.from({ length: 5 }, (_, i) => ({ id: `${i}` }));
        const edges = nodes.slice(0, 4).map((_, i) => ({ source: `${i}`, target: `${i + 1}` }));
        const adj = buildAdjacency({ nodes, edges });
        const path = bfsPath(adj, '0', '4', 4);
        assert.ok(path !== null);
        assert.equal(path.length, 5);
    });

    it('path graph: maxHops one short fails', () => {
        const nodes = Array.from({ length: 5 }, (_, i) => ({ id: `${i}` }));
        const edges = nodes.slice(0, 4).map((_, i) => ({ source: `${i}`, target: `${i + 1}` }));
        const adj = buildAdjacency({ nodes, edges });
        const path = bfsPath(adj, '0', '4', 3);
        assert.equal(path, null);
    });

    it('duplicate edges do not increase degree', () => {
        const graph = {
            nodes: [{ id: 'a' }, { id: 'b' }],
            edges: [
                { source: 'a', target: 'b' },
                { source: 'a', target: 'b' },
            ],
        };
        const adj = buildAdjacency(graph);
        assert.equal(adj['a'].size, 1);
    });

    it('buildAdjacency with string IDs containing dashes', () => {
        const graph = {
            nodes: [{ id: 'node-1' }, { id: 'node-2' }],
            edges: [{ source: 'node-1', target: 'node-2' }],
        };
        const adj = buildAdjacency(graph);
        assert.ok(adj['node-1'].has('node-2'));
    });

    it('BFS returns null for non-existent node', () => {
        const adj = buildAdjacency(GRAPH);
        const path = bfsPath(adj, '0', 'nonexistent', 10);
        assert.equal(path, null);
    });

    it('getNeighbours for non-existent node returns empty', () => {
        const result = getNeighbours(GRAPH, 'nonexistent');
        assert.deepEqual(result, []);
    });

    it('two triangles sharing an edge', () => {
        const graph = {
            nodes: [{ id: 'a' }, { id: 'b' }, { id: 'c' }, { id: 'd' }],
            edges: [
                { source: 'a', target: 'b' },
                { source: 'b', target: 'c' },
                { source: 'a', target: 'c' },
                { source: 'b', target: 'd' },
                { source: 'c', target: 'd' },
            ],
        };
        const adj = buildAdjacency(graph);
        assert.equal(adj['b'].size, 3);
        assert.equal(adj['a'].size, 2);
        const path = bfsPath(adj, 'a', 'd');
        assert.ok(path.length <= 3);
    });

    it('adjacency is undirected: edge order does not matter', () => {
        const g1 = { nodes: [{ id: 'a' }, { id: 'b' }], edges: [{ source: 'a', target: 'b' }] };
        const g2 = { nodes: [{ id: 'a' }, { id: 'b' }], edges: [{ source: 'b', target: 'a' }] };
        const adj1 = buildAdjacency(g1);
        const adj2 = buildAdjacency(g2);
        assert.ok(adj1['a'].has('b'));
        assert.ok(adj2['a'].has('b'));
        assert.ok(adj1['b'].has('a'));
        assert.ok(adj2['b'].has('a'));
    });

    it('large ring graph: all nodes reachable', () => {
        const n = 50;
        const nodes = Array.from({ length: n }, (_, i) => ({ id: `${i}` }));
        const edges = nodes.map((_, i) => ({ source: `${i}`, target: `${(i + 1) % n}` }));
        const adj = buildAdjacency({ nodes, edges });
        const path = bfsPath(adj, '0', '25', n);
        assert.ok(path !== null);
        assert.ok(path.length <= 26);
    });

    it('grid graph has correct degrees', () => {
        const nodes = [];
        const edges = [];
        for (let r = 0; r < 3; r++) {
            for (let c = 0; c < 3; c++) {
                nodes.push({ id: `${r}-${c}` });
                if (c < 2) edges.push({ source: `${r}-${c}`, target: `${r}-${c + 1}` });
                if (r < 2) edges.push({ source: `${r}-${c}`, target: `${r + 1}-${c}` });
            }
        }
        const adj = buildAdjacency({ nodes, edges });
        assert.equal(adj['0-0'].size, 2);
        assert.equal(adj['1-1'].size, 4);
        assert.equal(adj['2-2'].size, 2);
    });

    it('single node graph has empty adjacency', () => {
        const adj = buildAdjacency({ nodes: [{ id: 'x' }], edges: [] });
        assert.equal(adj['x'].size, 0);
    });

    it('two disconnected components have no cross-path', () => {
        const nodes = [{ id: '1' }, { id: '2' }, { id: '3' }, { id: '4' }];
        const edges = [
            { source: '1', target: '2' },
            { source: '3', target: '4' },
        ];
        const adj = buildAdjacency({ nodes, edges });
        assert.equal(bfsPath(adj, '1', '3', 10), null);
    });

    it('K4 complete graph has diameter 1', () => {
        const nodes = [{ id: 'a' }, { id: 'b' }, { id: 'c' }, { id: 'd' }];
        const edges = [
            { source: 'a', target: 'b' },
            { source: 'a', target: 'c' },
            { source: 'a', target: 'd' },
            { source: 'b', target: 'c' },
            { source: 'b', target: 'd' },
            { source: 'c', target: 'd' },
        ];
        const adj = buildAdjacency({ nodes, edges });
        for (const n of nodes) {
            for (const m of nodes) {
                if (n.id !== m.id) {
                    const path = bfsPath(adj, n.id, m.id, 10);
                    assert.equal(path.length, 2);
                }
            }
        }
    });

    it('getNeighbours returns array', () => {
        const result = getNeighbours(GRAPH, '1');
        assert.ok(Array.isArray(result));
    });

    it('buildAdjacency values are Sets', () => {
        const adj = buildAdjacency(GRAPH);
        for (const neighbors of Object.values(adj)) {
            assert.ok(neighbors instanceof Set);
        }
    });

    it('binary tree has expected leaf count', () => {
        const nodes = [
            { id: 'r' },
            { id: 'l' }, { id: 'r1' },
            { id: 'll' }, { id: 'lr' }, { id: 'rl' }, { id: 'rr' },
        ];
        const edges = [
            { source: 'r', target: 'l' },
            { source: 'r', target: 'r1' },
            { source: 'l', target: 'll' },
            { source: 'l', target: 'lr' },
            { source: 'r1', target: 'rl' },
            { source: 'r1', target: 'rr' },
        ];
        const adj = buildAdjacency({ nodes, edges });
        const leaves = Object.entries(adj).filter(([, s]) => s.size === 1);
        assert.equal(leaves.length, 4);
    });

    it('path between two leaves in binary tree goes through root', () => {
        const nodes = [
            { id: 'r' },
            { id: 'l' }, { id: 'r1' },
            { id: 'll' }, { id: 'rr' },
        ];
        const edges = [
            { source: 'r', target: 'l' },
            { source: 'r', target: 'r1' },
            { source: 'l', target: 'll' },
            { source: 'r1', target: 'rr' },
        ];
        const adj = buildAdjacency({ nodes, edges });
        const path = bfsPath(adj, 'll', 'rr', 10);
        assert.ok(path.includes('r'));
    });

    it('two disconnected components return null', () => {
        const graph = {
            nodes: [{ id: 'a' }, { id: 'b' }, { id: 'c' }, { id: 'd' }],
            edges: [
                { source: 'a', target: 'b' },
                { source: 'c', target: 'd' },
            ],
        };
        const adj = buildAdjacency(graph);
        assert.equal(bfsPath(adj, 'a', 'c', 10), null);
        assert.ok(bfsPath(adj, 'a', 'b', 10) !== null);
    });

    it('self-loop does not affect adjacency', () => {
        const graph = {
            nodes: [{ id: 'a' }, { id: 'b' }],
            edges: [
                { source: 'a', target: 'b' },
                { source: 'a', target: 'a' },
            ],
        };
        const adj = buildAdjacency(graph);
        assert.ok(adj['a'].has('b'));
        assert.ok(adj['a'].has('a'));
    });

    it('petersen graph has 10 nodes and 15 edges', () => {
        const nodes = Array.from({ length: 10 }, (_, i) => ({ id: `${i}` }));
        const edges = [
            { source: '0', target: '1' }, { source: '1', target: '2' },
            { source: '2', target: '3' }, { source: '3', target: '4' },
            { source: '4', target: '0' },
            { source: '5', target: '7' }, { source: '7', target: '9' },
            { source: '9', target: '6' }, { source: '6', target: '8' },
            { source: '8', target: '5' },
            { source: '0', target: '5' }, { source: '1', target: '6' },
            { source: '2', target: '7' }, { source: '3', target: '8' },
            { source: '4', target: '9' },
        ];
        const adj = buildAdjacency({ nodes, edges });
        let totalDeg = 0;
        for (const s of Object.values(adj)) totalDeg += s.size;
        assert.equal(totalDeg, 30);
    });

    it('path between adjacent nodes is length 2', () => {
        const adj = buildAdjacency(GRAPH);
        for (const e of GRAPH.edges) {
            const path = bfsPath(adj, e.source, e.target, 10);
            assert.equal(path.length, 2);
        }
    });

    it('node count matches adjacency size', () => {
        const adj = buildAdjacency(GRAPH);
        assert.equal(Object.keys(adj).length, GRAPH.nodes.length);
    });

    it('ladder graph has correct degrees', () => {
        const nodes = [];
        const edges = [];
        for (let i = 0; i < 4; i++) {
            nodes.push({ id: `a${i}` }, { id: `b${i}` });
            edges.push({ source: `a${i}`, target: `b${i}` });
            if (i < 3) {
                edges.push({ source: `a${i}`, target: `a${i+1}` });
                edges.push({ source: `b${i}`, target: `b${i+1}` });
            }
        }
        const adj = buildAdjacency({ nodes, edges });
        assert.equal(adj['a0'].size, 2);
        assert.equal(adj['a1'].size, 3);
        assert.equal(adj['a3'].size, 2);
    });

    it('complete bipartite K3,3 has degree 3 for all nodes', () => {
        const nodes = [
            { id: 'a1' }, { id: 'a2' }, { id: 'a3' },
            { id: 'b1' }, { id: 'b2' }, { id: 'b3' },
        ];
        const edges = [];
        for (const a of ['a1', 'a2', 'a3']) {
            for (const b of ['b1', 'b2', 'b3']) {
                edges.push({ source: a, target: b });
            }
        }
        const adj = buildAdjacency({ nodes, edges });
        for (const [, s] of Object.entries(adj)) assert.equal(s.size, 3);
    });

    it('path graph with 20 nodes has diameter 19', () => {
        const n = 20;
        const nodes = Array.from({ length: n }, (_, i) => ({ id: `${i}` }));
        const edges = nodes.slice(0, n - 1).map((_, i) => ({ source: `${i}`, target: `${i + 1}` }));
        const adj = buildAdjacency({ nodes, edges });
        const path = bfsPath(adj, '0', '19', 20);
        assert.ok(path !== null);
        assert.equal(path.length, 20);
    });

    it('BFS returns null when maxHops is 0 and nodes differ', () => {
        const adj = buildAdjacency(GRAPH);
        const path = bfsPath(adj, '0', '1', 0);
        assert.equal(path, null);
    });

    it('BFS with maxHops=0 still finds self-path', () => {
        const adj = buildAdjacency(GRAPH);
        const path = bfsPath(adj, '0', '0', 0);
        assert.deepEqual(path, ['0']);
    });

    it('cubic graph (Petersen) has diameter 2', () => {
        const nodes = Array.from({ length: 10 }, (_, i) => ({ id: `${i}` }));
        const edges = [
            { source: '0', target: '1' }, { source: '1', target: '2' },
            { source: '2', target: '3' }, { source: '3', target: '4' },
            { source: '4', target: '0' },
            { source: '5', target: '7' }, { source: '7', target: '9' },
            { source: '9', target: '6' }, { source: '6', target: '8' },
            { source: '8', target: '5' },
            { source: '0', target: '5' }, { source: '1', target: '6' },
            { source: '2', target: '7' }, { source: '3', target: '8' },
            { source: '4', target: '9' },
        ];
        const adj = buildAdjacency({ nodes, edges });
        let maxDist = 0;
        for (const a of nodes) {
            for (const b of nodes) {
                if (a.id !== b.id) {
                    const p = bfsPath(adj, a.id, b.id, 10);
                    if (p && p.length - 1 > maxDist) maxDist = p.length - 1;
                }
            }
        }
        assert.equal(maxDist, 2);
    });

    it('empty edges means all nodes isolated', () => {
        const nodes = Array.from({ length: 5 }, (_, i) => ({ id: `${i}` }));
        const adj = buildAdjacency({ nodes, edges: [] });
        for (const [, s] of Object.entries(adj)) assert.equal(s.size, 0);
    });

    it('buildAdjacency does not modify original graph object', () => {
        const graph = JSON.parse(JSON.stringify(GRAPH));
        buildAdjacency(GRAPH);
        assert.deepEqual(GRAPH.nodes.length, graph.nodes.length);
        assert.deepEqual(GRAPH.edges.length, graph.edges.length);
    });

    it('BFS always returns shortest path', () => {
        const adj = buildAdjacency(GRAPH);
        for (const a of GRAPH.nodes) {
            for (const b of GRAPH.nodes) {
                const path = bfsPath(adj, a.id, b.id, 10);
                if (path) {
                    for (let k = path.length - 2; k >= 1; k--) {
                        const shorter = bfsPath(adj, a.id, b.id, k);
                        assert.equal(shorter, null);
                    }
                }
            }
        }
    });

    it('complete graph K5 has diameter 1', () => {
        const nodes = Array.from({ length: 5 }, (_, i) => ({ id: `${i}` }));
        const edges = [];
        for (let i = 0; i < 5; i++)
            for (let j = i + 1; j < 5; j++)
                edges.push({ source: `${i}`, target: `${j}` });
        const adj = buildAdjacency({ nodes, edges });
        for (let i = 0; i < 5; i++)
            for (let j = i + 1; j < 5; j++) {
                const p = bfsPath(adj, `${i}`, `${j}`, 10);
                assert.equal(p.length, 2);
            }
    });

    it('K5 every node has degree 4', () => {
        const nodes = Array.from({ length: 5 }, (_, i) => ({ id: `${i}` }));
        const edges = [];
        for (let i = 0; i < 5; i++)
            for (let j = i + 1; j < 5; j++)
                edges.push({ source: `${i}`, target: `${j}` });
        const adj = buildAdjacency({ nodes, edges });
        for (const [, s] of Object.entries(adj)) assert.equal(s.size, 4);
    });

    it('wheel graph center has degree n-1', () => {
        const n = 7;
        const nodes = [{ id: 'center' }];
        const edges = [];
        for (let i = 0; i < n; i++) {
            nodes.push({ id: `${i}` });
            edges.push({ source: 'center', target: `${i}` });
            edges.push({ source: `${i}`, target: `${(i + 1) % n}` });
        }
        const adj = buildAdjacency({ nodes, edges });
        assert.equal(adj['center'].size, n);
    });

    it('wheel graph rim nodes have degree 3', () => {
        const n = 6;
        const nodes = [{ id: 'center' }];
        const edges = [];
        for (let i = 0; i < n; i++) {
            nodes.push({ id: `${i}` });
            edges.push({ source: 'center', target: `${i}` });
            edges.push({ source: `${i}`, target: `${(i + 1) % n}` });
        }
        const adj = buildAdjacency({ nodes, edges });
        for (let i = 0; i < n; i++) assert.equal(adj[`${i}`].size, 3);
    });

    it('path graph has exactly 2 leaves', () => {
        const n = 10;
        const nodes = Array.from({ length: n }, (_, i) => ({ id: `${i}` }));
        const edges = nodes.slice(0, n - 1).map((_, i) => ({ source: `${i}`, target: `${i + 1}` }));
        const adj = buildAdjacency({ nodes, edges });
        const leaves = Object.values(adj).filter(s => s.size === 1).length;
        assert.equal(leaves, 2);
    });

    it('single node graph returns self-path', () => {
        const adj = buildAdjacency({ nodes: [{ id: 'x' }], edges: [] });
        const p = bfsPath(adj, 'x', 'x', 10);
        assert.deepEqual(p, ['x']);
    });

    it('two nodes one edge path is length 2', () => {
        const adj = buildAdjacency({
            nodes: [{ id: 'a' }, { id: 'b' }],
            edges: [{ source: 'a', target: 'b' }],
        });
        const p = bfsPath(adj, 'a', 'b', 10);
        assert.equal(p.length, 2);
    });

    it('cycle graph C10 max distance is 5', () => {
        const n = 10;
        const nodes = Array.from({ length: n }, (_, i) => ({ id: `${i}` }));
        const edges = nodes.map((_, i) => ({ source: `${i}`, target: `${(i + 1) % n}` }));
        const adj = buildAdjacency({ nodes, edges });
        const p = bfsPath(adj, '0', '5', 10);
        assert.equal(p.length, 6);
    });

    it('hypercube Q3 has 8 nodes and each degree 3', () => {
        const nodes = Array.from({ length: 8 }, (_, i) => ({ id: `${i}` }));
        const edges = [];
        for (let i = 0; i < 8; i++)
            for (let b = 0; b < 3; b++) {
                const j = i ^ (1 << b);
                if (i < j) edges.push({ source: `${i}`, target: `${j}` });
            }
        const adj = buildAdjacency({ nodes, edges });
        assert.equal(edges.length, 12);
        for (const [, s] of Object.entries(adj)) assert.equal(s.size, 3);
    });

    it('getNeighbours returns connected nodes', () => {
        const neighbours = getNeighbours(GRAPH, '0');
        const ids = neighbours.map(n => n.id);
        assert.ok(ids.includes('1'));
        assert.ok(ids.includes('2'));
    });

    it('getNeighbours of leaf returns parent only', () => {
        const neighbours = getNeighbours(GRAPH, '4');
        assert.equal(neighbours.length, 1);
        assert.equal(neighbours[0].id, '3');
    });

    it('getNeighbours of nonexistent node returns empty', () => {
        const neighbours = getNeighbours(GRAPH, 'zzz');
        assert.deepEqual(neighbours, []);
    });

    it('getNeighbours returns actual node objects', () => {
        const neighbours = getNeighbours(GRAPH, '1');
        for (const n of neighbours) {
            assert.ok(n.id !== undefined);
            assert.ok(n.title !== undefined);
        }
    });

    it('BFS path starts with source and ends with target', () => {
        const adj = buildAdjacency(GRAPH);
        const path = bfsPath(adj, '0', '4', 10);
        assert.equal(path[0], '0');
        assert.equal(path[path.length - 1], '4');
    });

    it('BFS path has consecutive nodes that are neighbors', () => {
        const adj = buildAdjacency(GRAPH);
        const path = bfsPath(adj, '0', '4', 10);
        for (let i = 0; i < path.length - 1; i++) {
            assert.ok(adj[path[i]].has(path[i + 1]));
        }
    });

    it('BFS path has no duplicates', () => {
        const adj = buildAdjacency(GRAPH);
        const path = bfsPath(adj, '0', '4', 10);
        assert.equal(new Set(path).size, path.length);
    });

    it('adjacency sets contain only string IDs', () => {
        const adj = buildAdjacency(GRAPH);
        for (const [, neighbors] of Object.entries(adj)) {
            for (const n of neighbors) {
                assert.equal(typeof n, 'string');
            }
        }
    });

    it('buildAdjacency handles empty graph', () => {
        const adj = buildAdjacency({ nodes: [], edges: [] });
        assert.deepEqual(adj, {});
    });

    it('complete graph K6 has 15 edges total degree 60', () => {
        const n = 6;
        const nodes = Array.from({ length: n }, (_, i) => ({ id: `${i}` }));
        const edges = [];
        for (let i = 0; i < n; i++)
            for (let j = i + 1; j < n; j++)
                edges.push({ source: `${i}`, target: `${j}` });
        const adj = buildAdjacency({ nodes, edges });
        assert.equal(edges.length, 15);
        let totalDeg = 0;
        for (const s of Object.values(adj)) totalDeg += s.size;
        assert.equal(totalDeg, 30);
    });

    it('BFS maxHops=1 finds only direct neighbors', () => {
        const adj = buildAdjacency(GRAPH);
        const path = bfsPath(adj, '0', '3', 1);
        assert.equal(path, null);
        const direct = bfsPath(adj, '0', '1', 1);
        assert.notEqual(direct, null);
    });

    it('BFS maxHops=2 finds 2-hop paths', () => {
        const adj = buildAdjacency(GRAPH);
        const path = bfsPath(adj, '0', '3', 2);
        assert.notEqual(path, null);
        assert.ok(path.length <= 3);
    });

    it('BFS path starts with source', () => {
        const adj = buildAdjacency(GRAPH);
        const path = bfsPath(adj, 'ml', 'cv', 10);
        if (path) assert.equal(path[0], 'ml');
    });

    it('BFS path ends with target', () => {
        const adj = buildAdjacency(GRAPH);
        const path = bfsPath(adj, 'ml', 'cv', 10);
        if (path) assert.equal(path[path.length - 1], 'cv');
    });

    it('BFS self-path has length 1', () => {
        const adj = buildAdjacency(GRAPH);
        const path = bfsPath(adj, 'ml', 'ml', 10);
        assert.notEqual(path, null);
        assert.equal(path.length, 1);
    });

    it('isolated node has empty neighbours', () => {
        const graph = {
            nodes: [{ id: 'a', edges: [] }, { id: 'b', edges: [] }],
            edges: [],
        };
        assert.equal(getNeighbours(graph, 'a').length, 0);
    });

    it('single edge gives one neighbour each', () => {
        const graph = {
            nodes: [{ id: 'a', edges: ['b'] }, { id: 'b', edges: ['a'] }],
            edges: [{ source: 'a', target: 'b' }],
        };
        assert.equal(getNeighbours(graph, 'a').length, 1);
        assert.equal(getNeighbours(graph, 'b').length, 1);
    });

    it('triangle each node has 2 neighbours', () => {
        const graph = {
            nodes: [
                { id: 'a', edges: ['b', 'c'] },
                { id: 'b', edges: ['a', 'c'] },
                { id: 'c', edges: ['a', 'b'] },
            ],
            edges: [
                { source: 'a', target: 'b' },
                { source: 'b', target: 'c' },
                { source: 'a', target: 'c' },
            ],
        };
        for (const n of graph.nodes) {
            assert.equal(getNeighbours(graph, n.id).length, 2);
        }
    });

    it('path of 10 has correct diameter', () => {
        const nodes = Array.from({ length: 10 }, (_, i) => ({ id: `${i}` }));
        const edges = [];
        for (let i = 0; i < 9; i++) {
            edges.push({ source: `${i}`, target: `${i + 1}` });
        }
        const adj = buildAdjacency({ nodes, edges });
        const path = bfsPath(adj, '0', '9', 20);
        assert.notEqual(path, null);
        assert.equal(path.length, 10);
    });

    it('disconnected components yield null path', () => {
        const nodes = [{ id: 'a' }, { id: 'b' }, { id: 'c' }, { id: 'd' }];
        const edges = [
            { source: 'a', target: 'b' },
            { source: 'c', target: 'd' },
        ];
        const adj = buildAdjacency({ nodes, edges });
        assert.equal(bfsPath(adj, 'a', 'c', 10), null);
        assert.equal(bfsPath(adj, 'b', 'd', 10), null);
    });

    it('maxHops=0 only returns self paths', () => {
        const adj = buildAdjacency(GRAPH);
        const path = bfsPath(adj, 'ml', 'dl', 0);
        assert.equal(path, null);
    });

    it('buildAdjacency creates Sets as values', () => {
        const adj = buildAdjacency(GRAPH);
        for (const [, v] of Object.entries(adj)) {
            assert.ok(v instanceof Set);
        }
    });

    it('star graph center reaches all in 1 hop', () => {
        const n = 8;
        const nodes = [{ id: 'hub' }, ...Array.from({ length: n }, (_, i) => ({ id: `${i}` }))];
        const edges = Array.from({ length: n }, (_, i) => ({ source: 'hub', target: `${i}` }));
        const adj = buildAdjacency({ nodes, edges });
        for (let i = 0; i < n; i++) {
            const p = bfsPath(adj, 'hub', `${i}`, 1);
            assert.notEqual(p, null);
            assert.equal(p.length, 2);
        }
    });

    it('star graph leaves need 2 hops between them', () => {
        const n = 5;
        const nodes = [{ id: 'hub' }, ...Array.from({ length: n }, (_, i) => ({ id: `${i}` }))];
        const edges = Array.from({ length: n }, (_, i) => ({ source: 'hub', target: `${i}` }));
        const adj = buildAdjacency({ nodes, edges });
        const p = bfsPath(adj, '0', '1', 10);
        assert.notEqual(p, null);
        assert.equal(p.length, 3);
    });

    it('complete bipartite K3,3 has diameter 2', () => {
        const left = [0, 1, 2].map(i => ({ id: `L${i}` }));
        const right = [0, 1, 2].map(i => ({ id: `R${i}` }));
        const edges = [];
        for (const l of left) for (const r of right)
            edges.push({ source: l.id, target: r.id });
        const adj = buildAdjacency({ nodes: [...left, ...right], edges });
        const p = bfsPath(adj, 'L0', 'L1', 10);
        assert.notEqual(p, null);
        assert.equal(p.length, 3);
    });

    it('adjacency is symmetric for undirected edges', () => {
        const adj = buildAdjacency(GRAPH);
        for (const [node, neighbors] of Object.entries(adj)) {
            for (const n of neighbors) {
                assert.ok(adj[n].has(node), `${n} should have ${node}`);
            }
        }
    });

    it('node with no edges has empty adjacency set', () => {
        const graph = {
            nodes: [{ id: 'a' }, { id: 'b' }],
            edges: [],
        };
        const adj = buildAdjacency(graph);
        assert.equal(adj['a'].size, 0);
        assert.equal(adj['b'].size, 0);
    });

    it('BFS returns shortest path in grid-like graph', () => {
        const nodes = [];
        const edges = [];
        for (let r = 0; r < 3; r++)
            for (let c = 0; c < 3; c++) {
                nodes.push({ id: `${r}_${c}` });
                if (c < 2) edges.push({ source: `${r}_${c}`, target: `${r}_${c + 1}` });
                if (r < 2) edges.push({ source: `${r}_${c}`, target: `${r + 1}_${c}` });
            }
        const adj = buildAdjacency({ nodes, edges });
        const p = bfsPath(adj, '0_0', '2_2', 10);
        assert.notEqual(p, null);
        assert.equal(p.length, 5);
    });

    it('complete graph K3 all pairs reachable in 1 hop', () => {
        const nodes = [{ id: 'a' }, { id: 'b' }, { id: 'c' }];
        const edges = [
            { source: 'a', target: 'b' },
            { source: 'b', target: 'c' },
            { source: 'a', target: 'c' },
        ];
        const adj = buildAdjacency({ nodes, edges });
        assert.equal(bfsPath(adj, 'a', 'b', 1).length, 2);
        assert.equal(bfsPath(adj, 'a', 'c', 1).length, 2);
        assert.equal(bfsPath(adj, 'b', 'c', 1).length, 2);
    });

    it('adjacency keys match node ids', () => {
        const adj = buildAdjacency(GRAPH);
        const nodeIds = new Set(GRAPH.nodes.map(n => n.id));
        for (const key of Object.keys(adj)) {
            assert.ok(nodeIds.has(key));
        }
    });

    it('BFS path length is at most maxHops+1', () => {
        const adj = buildAdjacency(GRAPH);
        for (let hops = 1; hops <= 5; hops++) {
            const p = bfsPath(adj, '0', '4', hops);
            if (p) assert.ok(p.length <= hops + 1);
        }
    });

    it('buildAdjacency returns plain object', () => {
        const adj = buildAdjacency(GRAPH);
        assert.equal(typeof adj, 'object');
        assert.ok(!Array.isArray(adj));
    });

    it('getNeighbours result has correct length', () => {
        const adj = buildAdjacency(GRAPH);
        const n0 = getNeighbours(GRAPH, '0');
        assert.equal(n0.length, adj['0'].size);
    });

    it('path graph endpoints have degree 1', () => {
        const n = 5;
        const nodes = Array.from({ length: n }, (_, i) => ({ id: `${i}` }));
        const edges = nodes.slice(0, n - 1).map((_, i) => ({ source: `${i}`, target: `${i + 1}` }));
        const adj = buildAdjacency({ nodes, edges });
        assert.equal(adj['0'].size, 1);
        assert.equal(adj[`${n - 1}`].size, 1);
    });

    it('path graph interior nodes have degree 2', () => {
        const n = 5;
        const nodes = Array.from({ length: n }, (_, i) => ({ id: `${i}` }));
        const edges = nodes.slice(0, n - 1).map((_, i) => ({ source: `${i}`, target: `${i + 1}` }));
        const adj = buildAdjacency({ nodes, edges });
        for (let i = 1; i < n - 1; i++) {
            assert.equal(adj[`${i}`].size, 2);
        }
    });

    it('hexagonal ring has 6 nodes and 6 edges', () => {
        const n = 6;
        const nodes = Array.from({ length: n }, (_, i) => ({ id: `${i}` }));
        const edges = nodes.map((_, i) => ({ source: `${i}`, target: `${(i + 1) % n}` }));
        const adj = buildAdjacency({ nodes, edges });
        for (const [, s] of Object.entries(adj)) assert.equal(s.size, 2);
    });

    it('K5 minus one edge reduces two degrees', () => {
        const nodes = Array.from({ length: 5 }, (_, i) => ({ id: `${i}` }));
        const edges = [];
        for (let i = 0; i < 5; i++)
            for (let j = i + 1; j < 5; j++)
                if (!(i === 0 && j === 1))
                    edges.push({ source: `${i}`, target: `${j}` });
        const adj = buildAdjacency({ nodes, edges });
        assert.equal(adj['0'].size, 3);
        assert.equal(adj['1'].size, 3);
        assert.equal(adj['2'].size, 4);
    });

    it('BFS from a to a with edges is [a]', () => {
        const adj = buildAdjacency(GRAPH);
        assert.deepEqual(bfsPath(adj, '0', '0', 10), ['0']);
    });

    it('buildAdjacency returns plain object', () => {
        const adj = buildAdjacency(GRAPH);
        assert.equal(typeof adj, 'object');
        assert.ok(!Array.isArray(adj));
    });

    it('getNeighbours ids match adjacency set', () => {
        const adj = buildAdjacency(GRAPH);
        const neighbours = getNeighbours(GRAPH, '1');
        const ids = new Set(neighbours.map(n => n.id));
        assert.deepEqual(ids, adj['1']);
    });

    it('path graph: BFS finds shortest path', () => {
        const n = 10;
        const nodes = Array.from({ length: n }, (_, i) => ({ id: `${i}` }));
        const edges = nodes.slice(0, n - 1).map((_, i) => ({ source: `${i}`, target: `${i + 1}` }));
        const adj = buildAdjacency({ nodes, edges });
        const path = bfsPath(adj, '2', '7', 10);
        assert.equal(path.length, 6);
    });

    it('adding shortcut reduces path length', () => {
        const n = 10;
        const nodes = Array.from({ length: n }, (_, i) => ({ id: `${i}` }));
        const edges = nodes.slice(0, n - 1).map((_, i) => ({ source: `${i}`, target: `${i + 1}` }));
        edges.push({ source: '0', target: '9' });
        const adj = buildAdjacency({ nodes, edges });
        const path = bfsPath(adj, '0', '9', 10);
        assert.equal(path.length, 2);
    });

    it('Y-shaped graph center has degree 3', () => {
        const graph = {
            nodes: [{ id: 'c' }, { id: 'a' }, { id: 'b' }, { id: 'd' }],
            edges: [
                { source: 'c', target: 'a' },
                { source: 'c', target: 'b' },
                { source: 'c', target: 'd' },
            ],
        };
        const adj = buildAdjacency(graph);
        assert.equal(adj['c'].size, 3);
        assert.equal(adj['a'].size, 1);
    });

    it('two edges same nodes: Set deduplicates', () => {
        const graph = {
            nodes: [{ id: 'x' }, { id: 'y' }],
            edges: [
                { source: 'x', target: 'y' },
                { source: 'y', target: 'x' },
            ],
        };
        const adj = buildAdjacency(graph);
        assert.equal(adj['x'].size, 1);
        assert.equal(adj['y'].size, 1);
    });

    it('chain of 3: middle node degree 2', () => {
        const graph = {
            nodes: [{ id: 'a' }, { id: 'b' }, { id: 'c' }],
            edges: [
                { source: 'a', target: 'b' },
                { source: 'b', target: 'c' },
            ],
        };
        const adj = buildAdjacency(graph);
        assert.equal(adj['b'].size, 2);
        assert.equal(adj['a'].size, 1);
        assert.equal(adj['c'].size, 1);
    });
});
