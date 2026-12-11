"""Tests for the edge computation module."""

import numpy as np

from synapse.edges import compute_edges
from synapse.notes import Note


def _make_linked_notes() -> list[Note]:
    """Create notes with known links for testing."""
    return [
        Note(id="a", title="A", description="", text="a", url="a", links=["b", "c"], source="test"),
        Note(id="b", title="B", description="", text="b", url="b", links=["a", "c"], source="test"),
        Note(id="c", title="C", description="", text="c", url="c", links=["a"], source="test"),
        Note(id="d", title="D", description="", text="d", url="d", links=[], source="test"),
    ]


class TestEdges:
    def test_pair_count(self) -> None:
        notes = _make_linked_notes()
        result = compute_edges(notes)
        # a→b, a→c, b→a, b→c, c→a → unique pairs: (a,b), (a,c), (b,c)
        assert len(result["all_pairs"]) == 3

    def test_mutual(self) -> None:
        notes = _make_linked_notes()
        result = compute_edges(notes)
        # a↔b (both link to each other), a↔c (a→c and c→a)
        assert len(result["mutual_pairs"]) == 2

    def test_isolated_node(self) -> None:
        notes = _make_linked_notes()
        result = compute_edges(notes)
        # d has no links
        assert result["degrees"][3] == 0

    def test_adjacency(self) -> None:
        notes = _make_linked_notes()
        result = compute_edges(notes)
        # a connects to b and c
        assert set(result["adjacency"][0]) == {1, 2}

    def test_display_edge_cap(self) -> None:
        """With the default cap of 8, all edges here should be display edges."""
        notes = _make_linked_notes()
        result = compute_edges(notes)
        assert len(result["display_pairs"]) == len(result["all_pairs"])

    def test_self_link_ignored(self) -> None:
        """A note linking to itself should not create an edge."""
        notes = [
            Note(
                id="a",
                title="A",
                description="",
                text="a",
                url="a",
                links=["a"],
                source="test",
            ),
        ]
        result = compute_edges(notes)
        assert len(result["all_pairs"]) == 0
        assert result["degrees"][0] == 0

    def test_unknown_link_ignored(self) -> None:
        """Links to IDs not in the corpus should be silently ignored."""
        notes = [
            Note(
                id="a",
                title="A",
                description="",
                text="a",
                url="a",
                links=["missing"],
                source="test",
            ),
        ]
        result = compute_edges(notes)
        assert len(result["all_pairs"]) == 0

    def test_with_node_vectors(self) -> None:
        """When node_vectors are provided, display edge ranking uses cosine sim."""
        notes = _make_linked_notes()
        rng = np.random.default_rng(42)
        vectors = rng.random((len(notes), 10)).astype(np.float32)
        result = compute_edges(notes, node_vectors=vectors)
        assert len(result["display_pairs"]) > 0
        assert len(result["display_pairs"]) <= len(result["all_pairs"])

    def test_adjacency_symmetric(self) -> None:
        notes = _make_linked_notes()
        result = compute_edges(notes)
        adj = result["adjacency"]
        for i, neighbors in enumerate(adj):
            for j in neighbors:
                assert i in adj[j], f"node {j} links to {i} but not vice versa"

    def test_degree_matches_adjacency(self) -> None:
        notes = _make_linked_notes()
        result = compute_edges(notes)
        for i, degree in enumerate(result["degrees"]):
            assert degree == len(result["adjacency"][i])

    def test_empty_corpus(self) -> None:
        result = compute_edges([])
        assert result["all_pairs"] == []
        assert result["degrees"] == []

    def test_no_links(self) -> None:
        notes = [
            Note(id="a", title="A", description="", text="a", url="a", source="test"),
            Note(id="b", title="B", description="", text="b", url="b", source="test"),
        ]
        result = compute_edges(notes)
        assert len(result["all_pairs"]) == 0
        assert all(d == 0 for d in result["degrees"])

    def test_one_way_link(self) -> None:
        notes = [
            Note(id="x", title="X", description="", text="x", url="x", links=["y"], source="test"),
            Note(id="y", title="Y", description="", text="y", url="y", links=[], source="test"),
        ]
        result = compute_edges(notes)
        assert len(result["all_pairs"]) == 1
        assert len(result["mutual_pairs"]) == 0

    def test_bidirectional_link(self) -> None:
        notes = [
            Note(id="x", title="X", description="", text="x", url="x", links=["y"], source="test"),
            Note(id="y", title="Y", description="", text="y", url="y", links=["x"], source="test"),
        ]
        result = compute_edges(notes)
        assert len(result["all_pairs"]) == 1
        assert len(result["mutual_pairs"]) == 1

    def test_triangle_all_mutual(self) -> None:
        notes = [
            Note(
                id="a",
                title="A",
                description="",
                text="a",
                url="a",
                links=["b", "c"],
                source="test",
            ),
            Note(
                id="b",
                title="B",
                description="",
                text="b",
                url="b",
                links=["a", "c"],
                source="test",
            ),
            Note(
                id="c",
                title="C",
                description="",
                text="c",
                url="c",
                links=["a", "b"],
                source="test",
            ),
        ]
        result = compute_edges(notes)
        assert len(result["all_pairs"]) == 3
        assert len(result["mutual_pairs"]) == 3

    def test_star_topology_degrees(self) -> None:
        center = Note(
            id="hub",
            title="Hub",
            description="",
            text="t",
            url="u",
            links=["s1", "s2", "s3"],
            source="test",
        )
        spokes = [
            Note(
                id=f"s{i}",
                title=f"S{i}",
                description="",
                text="t",
                url="u",
                links=["hub"],
                source="test",
            )
            for i in range(1, 4)
        ]
        result = compute_edges([center] + spokes)
        assert result["degrees"][0] == 3

    def test_many_nodes_performance(self) -> None:
        notes = [
            Note(
                id=f"n{i}",
                title=f"N{i}",
                description="",
                text="t",
                url="u",
                links=[f"n{(i + 1) % 50}"],
                source="test",
            )
            for i in range(50)
        ]
        result = compute_edges(notes)
        assert len(result["all_pairs"]) == 50
        assert all(d >= 1 for d in result["degrees"])

    def test_all_pairs_sorted(self) -> None:
        notes = _make_linked_notes()
        result = compute_edges(notes)
        for a, b in result["all_pairs"]:
            assert a < b

    def test_display_pairs_subset_of_all(self) -> None:
        notes = _make_linked_notes()
        result = compute_edges(notes)
        all_set = set(result["all_pairs"])
        for pair in result["display_pairs"]:
            assert tuple(pair) in all_set

    def test_chain_topology(self) -> None:
        notes = [
            Note(
                id="a",
                title="A",
                description="",
                text="t",
                url="u",
                links=["b"],
                source="test",
            ),
            Note(
                id="b",
                title="B",
                description="",
                text="t",
                url="u",
                links=["a", "c"],
                source="test",
            ),
            Note(
                id="c",
                title="C",
                description="",
                text="t",
                url="u",
                links=["b", "d"],
                source="test",
            ),
            Note(
                id="d",
                title="D",
                description="",
                text="t",
                url="u",
                links=["c"],
                source="test",
            ),
        ]
        result = compute_edges(notes)
        assert len(result["all_pairs"]) == 3
        assert result["degrees"][0] == 1
        assert result["degrees"][1] == 2
        assert result["degrees"][2] == 2
        assert result["degrees"][3] == 1

    def test_hub_has_highest_degree(self) -> None:
        hub = Note(
            id="hub",
            title="Hub",
            description="",
            text="t",
            url="u",
            links=["a", "b", "c", "d"],
            source="test",
        )
        spokes = [
            Note(
                id=sid,
                title=sid.upper(),
                description="",
                text="t",
                url="u",
                links=["hub"],
                source="test",
            )
            for sid in ["a", "b", "c", "d"]
        ]
        result = compute_edges([hub] + spokes)
        max_degree = max(result["degrees"])
        assert result["degrees"][0] == max_degree
        assert max_degree == 4

    def test_fully_connected_graph(self) -> None:
        n = 5
        ids = [f"n{i}" for i in range(n)]
        notes = [
            Note(
                id=ids[i],
                title=f"N{i}",
                description="",
                text="t",
                url="u",
                links=[ids[j] for j in range(n) if j != i],
                source="test",
            )
            for i in range(n)
        ]
        result = compute_edges(notes)
        assert len(result["all_pairs"]) == n * (n - 1) // 2

    def test_chain_graph_pair_count(self) -> None:
        n = 6
        ids = [f"n{i}" for i in range(n)]
        notes = [
            Note(
                id=ids[i],
                title=f"N{i}",
                description="",
                text="t",
                url="u",
                links=[ids[i + 1]] if i < n - 1 else [],
                source="test",
            )
            for i in range(n)
        ]
        result = compute_edges(notes)
        assert len(result["all_pairs"]) == n - 1

    def test_single_node_graph(self) -> None:
        notes = [Note(id="only", title="Only", description="", text="t", url="u", source="test")]
        result = compute_edges(notes)
        assert result["all_pairs"] == []
        assert result["degrees"] == [0]

    def test_two_connected_nodes(self) -> None:
        notes = [
            Note(id="a", title="A", description="", text="t", url="u", links=["b"], source="test"),
            Note(id="b", title="B", description="", text="t", url="u", links=["a"], source="test"),
        ]
        result = compute_edges(notes)
        assert len(result["all_pairs"]) == 1
        assert result["degrees"] == [1, 1]

    def test_star_graph_degrees(self) -> None:
        n = 6
        ids = [f"n{i}" for i in range(n)]
        notes = [
            Note(
                id=ids[0],
                title="Center",
                description="",
                text="t",
                url="u",
                links=ids[1:],
                source="test",
            )
        ] + [
            Note(
                id=ids[i],
                title=f"S{i}",
                description="",
                text="t",
                url="u",
                links=[ids[0]],
                source="test",
            )
            for i in range(1, n)
        ]
        result = compute_edges(notes)
        assert result["degrees"][0] == n - 1
        for i in range(1, n):
            assert result["degrees"][i] == 1

    def test_all_pairs_unique(self) -> None:
        notes = _make_linked_notes()
        result = compute_edges(notes)
        assert len(result["all_pairs"]) == len(set(result["all_pairs"]))

    def test_pair_tuple_length(self) -> None:
        notes = _make_linked_notes()
        result = compute_edges(notes)
        for pair in result["all_pairs"]:
            assert len(pair) == 2

    def test_no_self_in_pairs(self) -> None:
        notes = [
            Note(id="a", title="A", description="", text="t", url="u", links=["a"], source="test"),
        ]
        result = compute_edges(notes)
        for pair in result["all_pairs"]:
            assert pair[0] != pair[1]

    def test_degrees_sum_even(self) -> None:
        notes = _make_linked_notes()
        result = compute_edges(notes)
        assert sum(result["degrees"]) % 2 == 0

    def test_adjacency_has_all_nodes(self) -> None:
        notes = _make_linked_notes()
        result = compute_edges(notes)
        assert len(result["adjacency"]) == len(notes)

    def test_two_isolated_nodes(self) -> None:
        notes = [
            Note(id="a", title="A", description="", text="t", url="u", links=[], source="test"),
            Note(id="b", title="B", description="", text="t", url="u", links=[], source="test"),
        ]
        result = compute_edges(notes)
        assert len(result["all_pairs"]) == 0
        assert all(d == 0 for d in result["degrees"])

    def test_duplicate_links_handled(self) -> None:
        notes = [
            Note(
                id="a", title="A", description="", text="t", url="u",
                links=["b", "b", "b"], source="test",
            ),
            Note(id="b", title="B", description="", text="t", url="u", links=[], source="test"),
        ]
        result = compute_edges(notes)
        assert len(result["all_pairs"]) == 1
        assert result["degrees"][0] == 1

    def test_mutual_pairs_subset_of_all(self) -> None:
        notes = _make_linked_notes()
        result = compute_edges(notes)
        all_set = set(result["all_pairs"])
        for pair in result["mutual_pairs"]:
            assert tuple(pair) in all_set

    def test_degree_sum_equals_twice_edges(self) -> None:
        notes = _make_linked_notes()
        result = compute_edges(notes)
        assert sum(result["degrees"]) == 2 * len(result["all_pairs"])

    def test_ring_topology(self) -> None:
        n = 8
        ids = [f"n{i}" for i in range(n)]
        notes = [
            Note(
                id=ids[i], title=f"N{i}", description="", text="t", url="u",
                links=[ids[(i + 1) % n], ids[(i - 1) % n]], source="test",
            )
            for i in range(n)
        ]
        result = compute_edges(notes)
        assert len(result["all_pairs"]) == n
        assert all(d == 2 for d in result["degrees"])

    def test_display_pairs_not_empty_when_edges_exist(self) -> None:
        notes = _make_linked_notes()
        result = compute_edges(notes)
        assert len(result["display_pairs"]) > 0

    def test_adjacency_contains_integers(self) -> None:
        notes = _make_linked_notes()
        result = compute_edges(notes)
        for adj_list in result["adjacency"]:
            for idx in adj_list:
                assert isinstance(idx, int)

    def test_degrees_all_non_negative(self) -> None:
        notes = _make_linked_notes()
        result = compute_edges(notes)
        for d in result["degrees"]:
            assert d >= 0

    def test_all_pairs_indices_in_range(self) -> None:
        notes = _make_linked_notes()
        result = compute_edges(notes)
        n = len(notes)
        for a, b in result["all_pairs"]:
            assert 0 <= a < n
            assert 0 <= b < n

    def test_vectors_dont_change_pair_count(self) -> None:
        notes = _make_linked_notes()
        rng = np.random.default_rng(42)
        vectors = rng.random((len(notes), 10)).astype(np.float32)
        result_no_vec = compute_edges(notes)
        result_vec = compute_edges(notes, node_vectors=vectors)
        assert len(result_no_vec["all_pairs"]) == len(result_vec["all_pairs"])

    def test_display_pairs_sorted(self) -> None:
        notes = _make_linked_notes()
        result = compute_edges(notes)
        for a, b in result["display_pairs"]:
            assert a < b

    def test_mutual_pairs_sorted(self) -> None:
        notes = _make_linked_notes()
        result = compute_edges(notes)
        for a, b in result["mutual_pairs"]:
            assert a < b

    def test_adjacency_no_self_loops(self) -> None:
        notes = _make_linked_notes()
        result = compute_edges(notes)
        for i, adj in enumerate(result["adjacency"]):
            assert i not in adj

    def test_degree_distribution(self) -> None:
        notes = _make_linked_notes()
        result = compute_edges(notes)
        degrees = result["degrees"]
        assert max(degrees) >= 1
        assert min(degrees) >= 0

    def test_triangle_all_degree_two(self) -> None:
        notes = [
            Note(
                id="a", title="A", description="", text="t", url="u",
                links=["b", "c"], source="test",
            ),
            Note(
                id="b", title="B", description="", text="t", url="u",
                links=["a", "c"], source="test",
            ),
            Note(
                id="c", title="C", description="", text="t", url="u",
                links=["a", "b"], source="test",
            ),
        ]
        result = compute_edges(notes)
        assert all(d == 2 for d in result["degrees"])

    def test_large_star_graph(self) -> None:
        n = 20
        ids = [f"n{i}" for i in range(n)]
        center = Note(
            id=ids[0], title="Hub", description="", text="t", url="u",
            links=ids[1:], source="test",
        )
        spokes = [
            Note(
                id=ids[i], title=f"S{i}", description="", text="t", url="u",
                links=[ids[0]], source="test",
            )
            for i in range(1, n)
        ]
        result = compute_edges([center] + spokes)
        assert result["degrees"][0] == n - 1
        assert len(result["all_pairs"]) == n - 1

    def test_bipartite_graph(self) -> None:
        a_ids = [f"a{i}" for i in range(3)]
        b_ids = [f"b{i}" for i in range(3)]
        a_notes = [
            Note(
                id=a_ids[i], title=f"A{i}", description="", text="t", url="u",
                links=b_ids, source="test",
            )
            for i in range(3)
        ]
        b_notes = [
            Note(
                id=b_ids[i], title=f"B{i}", description="", text="t", url="u",
                links=a_ids, source="test",
            )
            for i in range(3)
        ]
        result = compute_edges(a_notes + b_notes)
        assert len(result["all_pairs"]) == 9
        for d in result["degrees"]:
            assert d == 3

    def test_result_keys(self) -> None:
        notes = _make_linked_notes()
        result = compute_edges(notes)
        expected = {"all_pairs", "display_pairs", "mutual_pairs", "adjacency", "degrees"}
        assert set(result.keys()) == expected

    def test_linear_chain_degrees(self) -> None:
        n = 5
        notes = [
            Note(
                id=f"n{i}", title=f"N{i}", description="", text="t", url="u",
                links=[f"n{i+1}"] if i < n - 1 else [], source="test",
            )
            for i in range(n)
        ]
        result = compute_edges(notes)
        assert result["degrees"][0] == 1
        assert result["degrees"][-1] == 1
        for i in range(1, n - 1):
            assert result["degrees"][i] == 2

    def test_single_node_no_edges(self) -> None:
        notes = [
            Note(id="a", title="A", description="", text="t", url="u", links=[], source="test"),
        ]
        result = compute_edges(notes)
        assert len(result["all_pairs"]) == 0
        assert result["degrees"] == [0]

    def test_self_link_ignored_duplicate(self) -> None:
        notes = [
            Note(id="a", title="A", description="", text="t", url="u", links=["a"], source="test"),
        ]
        result = compute_edges(notes)
        assert len(result["all_pairs"]) == 0

    def test_link_to_nonexistent_ignored(self) -> None:
        notes = [
            Note(
                id="a", title="A", description="", text="t", url="u",
                links=["ghost"], source="test",
            ),
        ]
        result = compute_edges(notes)
        assert len(result["all_pairs"]) == 0

    def test_complete_graph_4(self) -> None:
        ids = ["a", "b", "c", "d"]
        notes = [
            Note(
                id=ids[i], title=ids[i].upper(), description="", text="t", url="u",
                links=[ids[j] for j in range(4) if j != i], source="test",
            )
            for i in range(4)
        ]
        result = compute_edges(notes)
        assert len(result["all_pairs"]) == 6
        assert all(d == 3 for d in result["degrees"])

    def test_adjacency_symmetric_bidirectional(self) -> None:
        notes = _make_linked_notes()
        result = compute_edges(notes)
        adj = result["adjacency"]
        for i, neighbors in enumerate(adj):
            for j in neighbors:
                assert i in adj[j], f"node {i} in adj[{j}] but not reverse"

    def test_pair_indices_ascending(self) -> None:
        notes = _make_linked_notes()
        result = compute_edges(notes)
        for a, b in result["all_pairs"]:
            assert a < b

    def test_edges_with_vectors_same_topology(self) -> None:
        notes = _make_linked_notes()
        rng = np.random.default_rng(42)
        vectors = rng.random((len(notes), 10)).astype(np.float32)
        r1 = compute_edges(notes)
        r2 = compute_edges(notes, node_vectors=vectors)
        assert set(r1["all_pairs"]) == set(r2["all_pairs"])

    def test_path_graph_5_has_4_edges(self) -> None:
        n = 5
        ids = [f"p{i}" for i in range(n)]
        notes = [
            Note(
                id=ids[i], title=f"P{i}", description="", text="t", url="u",
                links=([ids[i + 1]] if i < n - 1 else []) + ([ids[i - 1]] if i > 0 else []),
                source="test",
            )
            for i in range(n)
        ]
        result = compute_edges(notes)
        assert len(result["all_pairs"]) == n - 1

    def test_isolated_pair_plus_clique(self) -> None:
        notes = [
            Note(id="i1", title="I1", description="", text="t", url="u", links=[], source="test"),
            Note(id="i2", title="I2", description="", text="t", url="u", links=[], source="test"),
            Note(
                id="c1", title="C1", description="", text="t", url="u",
                links=["c2", "c3"], source="test",
            ),
            Note(
                id="c2", title="C2", description="", text="t", url="u",
                links=["c1", "c3"], source="test",
            ),
            Note(
                id="c3", title="C3", description="", text="t", url="u",
                links=["c1", "c2"], source="test",
            ),
        ]
        result = compute_edges(notes)
        assert result["degrees"][0] == 0
        assert result["degrees"][1] == 0
        assert all(d == 2 for d in result["degrees"][2:])

    def test_star_graph_center_degree(self) -> None:
        center = Note(
            id="center", title="Center", description="", text="t", url="u",
            links=[f"leaf{i}" for i in range(5)], source="test",
        )
        leaves = [
            Note(
                id=f"leaf{i}", title=f"Leaf{i}", description="", text="t", url="u",
                links=["center"], source="test",
            )
            for i in range(5)
        ]
        result = compute_edges([center] + leaves)
        assert result["degrees"][0] == 5
        for d in result["degrees"][1:]:
            assert d == 1

    def test_star_graph_all_mutual(self) -> None:
        center = Note(
            id="center", title="Center", description="", text="t", url="u",
            links=[f"leaf{i}" for i in range(3)], source="test",
        )
        leaves = [
            Note(
                id=f"leaf{i}", title=f"L{i}", description="", text="t", url="u",
                links=["center"], source="test",
            )
            for i in range(3)
        ]
        result = compute_edges([center] + leaves)
        assert len(result["mutual_pairs"]) == 3

    def test_cycle_graph_all_edges_mutual(self) -> None:
        n = 4
        ids = [f"n{i}" for i in range(n)]
        notes = [
            Note(
                id=ids[i], title=f"N{i}", description="", text="t", url="u",
                links=[ids[(i + 1) % n], ids[(i - 1) % n]], source="test",
            )
            for i in range(n)
        ]
        result = compute_edges(notes)
        assert len(result["all_pairs"]) == n
        assert len(result["mutual_pairs"]) == n

    def test_one_way_link_not_mutual(self) -> None:
        notes = [
            Note(id="a", title="A", description="", text="t", url="u", links=["b"], source="test"),
            Note(id="b", title="B", description="", text="t", url="u", links=[], source="test"),
        ]
        result = compute_edges(notes)
        assert len(result["all_pairs"]) == 1
        assert len(result["mutual_pairs"]) == 0

    def test_adjacency_is_symmetric(self) -> None:
        notes = _make_linked_notes()
        result = compute_edges(notes)
        adj = result["adjacency"]
        for i, neighbors in enumerate(adj):
            for j in neighbors:
                assert i in adj[j], f"{i} in adj[{j}]"

    def test_display_pairs_subset_of_all_pairs(self) -> None:
        notes = _make_linked_notes()
        result = compute_edges(notes)
        all_set = set(map(tuple, result["all_pairs"]))
        display_set = set(map(tuple, result["display_pairs"]))
        assert display_set.issubset(all_set)

    def test_all_pairs_sorted_order(self) -> None:
        notes = _make_linked_notes()
        result = compute_edges(notes)
        pairs = result["all_pairs"]
        assert pairs == sorted(pairs)

    def test_degrees_sum_twice_edges(self) -> None:
        notes = _make_linked_notes()
        result = compute_edges(notes)
        total_degree = sum(result["degrees"])
        assert total_degree == 2 * len(result["all_pairs"])

    def test_complete_graph_4_has_6_edges(self) -> None:
        ids = [f"k{i}" for i in range(4)]
        notes = [
            Note(
                id=ids[i], title=f"K{i}", description="", text="t", url="u",
                links=[ids[j] for j in range(4) if j != i], source="test",
            )
            for i in range(4)
        ]
        result = compute_edges(notes)
        assert len(result["all_pairs"]) == 6

    def test_complete_graph_all_mutual(self) -> None:
        ids = [f"k{i}" for i in range(4)]
        notes = [
            Note(
                id=ids[i], title=f"K{i}", description="", text="t", url="u",
                links=[ids[j] for j in range(4) if j != i], source="test",
            )
            for i in range(4)
        ]
        result = compute_edges(notes)
        assert len(result["mutual_pairs"]) == 6

    def test_no_self_loops_in_all_pairs(self) -> None:
        notes = _make_linked_notes()
        result = compute_edges(notes)
        for a, b in result["all_pairs"]:
            assert a != b

    def test_no_self_loops_in_mutual(self) -> None:
        notes = _make_linked_notes()
        result = compute_edges(notes)
        for a, b in result["mutual_pairs"]:
            assert a != b

    def test_all_pairs_contain_valid_indices(self) -> None:
        notes = _make_linked_notes()
        result = compute_edges(notes)
        n = len(notes)
        for a, b in result["all_pairs"]:
            assert 0 <= a < n
            assert 0 <= b < n

    def test_degrees_values_are_non_negative(self) -> None:
        notes = _make_linked_notes()
        result = compute_edges(notes)
        for d in result["degrees"]:
            assert d >= 0

    def test_degrees_length_matches_notes(self) -> None:
        notes = _make_linked_notes()
        result = compute_edges(notes)
        assert len(result["degrees"]) == len(notes)

    def test_adjacency_length_matches_notes(self) -> None:
        notes = _make_linked_notes()
        result = compute_edges(notes)
        assert len(result["adjacency"]) == len(notes)

    def test_mutual_pairs_all_in_all_pairs(self) -> None:
        notes = _make_linked_notes()
        result = compute_edges(notes)
        all_set = set(map(tuple, result["all_pairs"]))
        for pair in result["mutual_pairs"]:
            assert tuple(pair) in all_set

    def test_empty_notes_list(self) -> None:
        result = compute_edges([])
        assert len(result["all_pairs"]) == 0
        assert len(result["mutual_pairs"]) == 0

    def test_single_note_no_edges(self) -> None:
        notes = [
            Note(id="a", title="A", description="", text="t", url="u", links=[], source="test"),
        ]
        result = compute_edges(notes)
        assert len(result["all_pairs"]) == 0

    def test_result_keys_complete(self) -> None:
        notes = _make_linked_notes()
        result = compute_edges(notes)
        expected = {"all_pairs", "display_pairs", "mutual_pairs", "adjacency", "degrees"}
        assert set(result.keys()) == expected

    def test_two_mutual_links(self) -> None:
        notes = [
            Note(id="a", title="A", description="", text="t", url="u", links=["b"], source="test"),
            Note(id="b", title="B", description="", text="t", url="u", links=["a"], source="test"),
        ]
        result = compute_edges(notes)
        assert len(result["mutual_pairs"]) == 1

    def test_three_node_chain_no_mutual(self) -> None:
        notes = [
            Note(id="a", title="A", description="", text="t", url="u", links=["b"], source="test"),
            Note(id="b", title="B", description="", text="t", url="u", links=["c"], source="test"),
            Note(id="c", title="C", description="", text="t", url="u", links=[], source="test"),
        ]
        result = compute_edges(notes)
        assert len(result["all_pairs"]) == 2
        assert len(result["mutual_pairs"]) == 0

    def test_display_pairs_bounded(self) -> None:
        notes = _make_linked_notes()
        result = compute_edges(notes)
        assert len(result["display_pairs"]) <= len(result["all_pairs"])

    def test_adjacency_values_are_lists(self) -> None:
        notes = _make_linked_notes()
        result = compute_edges(notes)
        for neighbors in result["adjacency"]:
            assert isinstance(neighbors, list | set)

    def test_all_pairs_no_duplicates(self) -> None:
        notes = _make_linked_notes()
        result = compute_edges(notes)
        pairs = [tuple(p) for p in result["all_pairs"]]
        assert len(pairs) == len(set(pairs))

    def test_mutual_pairs_no_duplicates(self) -> None:
        notes = _make_linked_notes()
        result = compute_edges(notes)
        pairs = [tuple(p) for p in result["mutual_pairs"]]
        assert len(pairs) == len(set(pairs))

    def test_link_to_nonexistent_id_ignored(self) -> None:
        notes = [
            Note(
                id="a", title="A", description="", text="t", url="u",
                links=["nonexistent"], source="test",
            ),
        ]
        result = compute_edges(notes)
        assert len(result["all_pairs"]) == 0

    def test_five_node_path_has_4_edges(self) -> None:
        notes = [
            Note(
                id=f"n{i}", title=f"N{i}", description="", text="t", url="u",
                links=[f"n{i + 1}"] if i < 4 else [], source="test",
            )
            for i in range(5)
        ]
        result = compute_edges(notes)
        assert len(result["all_pairs"]) == 4

    def test_bidirectional_pair_is_mutual(self) -> None:
        notes = [
            Note(id="x", title="X", description="", text="t", url="u", links=["y"], source="test"),
            Note(id="y", title="Y", description="", text="t", url="u", links=["x"], source="test"),
        ]
        result = compute_edges(notes)
        assert len(result["mutual_pairs"]) == 1
        assert len(result["all_pairs"]) == 1

    def test_triangle_has_3_edges(self) -> None:
        notes = [
            Note(id="a", title="A", description="", text="t", url="u", links=["b"], source="test"),
            Note(id="b", title="B", description="", text="t", url="u", links=["c"], source="test"),
            Note(id="c", title="C", description="", text="t", url="u", links=["a"], source="test"),
        ]
        result = compute_edges(notes)
        assert len(result["all_pairs"]) == 3

    def test_display_pairs_is_list(self) -> None:
        notes = _make_linked_notes()
        result = compute_edges(notes)
        assert isinstance(result["display_pairs"], list)

    def test_all_pairs_is_list(self) -> None:
        notes = _make_linked_notes()
        result = compute_edges(notes)
        assert isinstance(result["all_pairs"], list)

    def test_mutual_pairs_is_list(self) -> None:
        notes = _make_linked_notes()
        result = compute_edges(notes)
        assert isinstance(result["mutual_pairs"], list)

    def test_degrees_is_list(self) -> None:
        notes = _make_linked_notes()
        result = compute_edges(notes)
        assert isinstance(result["degrees"], list)

    def test_adjacency_is_list(self) -> None:
        notes = _make_linked_notes()
        result = compute_edges(notes)
        assert isinstance(result["adjacency"], list)
