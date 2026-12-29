import copy
import random
import unittest

from graph import components, normalize, parse


def union_find(graph: dict) -> set[frozenset]:
    parent = {}

    def find(v):
        while parent[v] != v:
            parent[v] = parent[parent[v]]
            v = parent[v]
        return v

    for u, neighbors in graph.items():
        parent.setdefault(u, u)
        for v in neighbors:
            parent.setdefault(v, v)
            parent[find(u)] = find(v)
    groups = {}
    for v in parent:
        groups.setdefault(find(v), set()).add(v)
    return {frozenset(group) for group in groups.values()}


class TestComponents(unittest.TestCase):
    def check(self, graph: dict, expected: list[set]) -> None:
        original = copy.deepcopy(graph)
        result = components(graph)
        self.assertEqual(graph, original)
        self.assertEqual(len(result), len(expected))
        self.assertEqual({frozenset(c) for c in result}, {frozenset(c) for c in expected})
        self.assertEqual(sum(map(len, result)), sum(map(len, expected)))

    def test_typical(self):
        self.check({1: [2, 3], 2: [1], 3: [1], 4: [5], 5: [4], 6: []}, [{1, 2, 3}, {4, 5}, {6}])

    def test_empty_graph(self):
        self.assertEqual(components({}), [])

    def test_single_vertex(self):
        self.check({1: []}, [{1}])

    def test_only_isolated_vertices(self):
        self.check({1: [], 2: [], 3: []}, [{1}, {2}, {3}])

    def test_self_loop(self):
        self.check({1: [1], 2: []}, [{1}, {2}])

    def test_repeated_edges(self):
        self.check({1: [2, 2, 2], 2: [1, 1]}, [{1, 2}])

    def test_edge_written_once(self):
        self.check({1: [], 2: [1], 3: [2]}, [{1, 2, 3}])

    def test_vertex_only_in_neighbors(self):
        self.check({1: [2], 3: [4, 5]}, [{1, 2}, {3, 4, 5}])

    def test_late_edge_joins_vertices(self):
        self.check({1: [], 2: [], 3: [], 4: [1, 2, 3]}, [{1, 2, 3, 4}])

    def test_cycle(self):
        self.check({1: [2, 4], 2: [1, 3], 3: [2, 4], 4: [3, 1]}, [{1, 2, 3, 4}])

    def test_complete_graph(self):
        self.check({u: [v for v in range(50) if v != u] for u in range(50)}, [set(range(50))])

    def test_mixed_vertex_types(self):
        self.check({"a": [1], 1: ["a"], (0, 0): [None], None: []}, [{"a", 1}, {(0, 0), None}])

    def test_falsy_vertices(self):
        self.check({0: [""], "": [0], None: []}, [{0, ""}, {None}])

    def test_order_of_answer(self):
        self.assertEqual(components({3: [1], 1: [3, 2], 2: [1], 9: [], 5: [4]}), [[3, 1, 2], [9], [5, 4]])

    def test_long_chain(self):
        n = 100_000
        self.check({i: [i + 1] for i in range(n)}, [set(range(n + 1))])

    def test_random(self):
        rng = random.Random(42)
        for _ in range(500):
            n = rng.randrange(1, 30)
            graph = {v: [] for v in range(n)}
            for _ in range(rng.randrange(n + 1)):
                graph[rng.randrange(n)].append(rng.randrange(n))
            result = components(graph)
            self.assertEqual(sorted(v for c in result for v in c), list(range(n)))
            self.assertEqual({frozenset(c) for c in result}, union_find(graph))

    def test_normalize(self):
        links = normalize({1: [2, 2], 3: [3]})
        self.assertEqual({v: list(near) for v, near in links.items()}, {1: [2], 2: [1], 3: [3]})

    def test_parse(self):
        self.assertEqual(parse("{1: [2], 2: []}\n"), {1: [2], 2: []})
        with self.assertRaises(ValueError):
            parse("[1, 2]")


if __name__ == "__main__":
    unittest.main(verbosity=2)
