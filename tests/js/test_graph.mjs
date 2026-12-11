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
