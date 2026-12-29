import copy
import random
import unittest

from dijkstra import INF, dijkstra, parse, restore_path


def bellman_ford(graph: dict, start) -> dict:
    dist = {u: INF for u in graph}
    for edges in graph.values():
        for v, _ in edges:
            dist.setdefault(v, INF)
    dist[start] = 0
    for _ in range(len(dist)):
        for u, edges in graph.items():
            for v, weight in edges:
                dist[v] = min(dist[v], dist[u] + weight)
    return dist


class TestDijkstra(unittest.TestCase):
    def check(self, graph: dict, start, expected: dict) -> None:
        original = copy.deepcopy(graph)
        dist, parent = dijkstra(graph, start)
        self.assertEqual(graph, original)
        self.assertEqual(dist, expected)
        for v, d in dist.items():
            path = restore_path(parent, start, v)
            if d == INF:
                self.assertEqual(path, [])
                continue
            self.assertEqual((path[0], path[-1]), (start, v))
            self.assertEqual(len(path), len(set(path)))
            total = sum(min(w for to, w in graph[a] if to == b) for a, b in zip(path, path[1:]))
            self.assertEqual(total, d)

    def test_typical(self):
        graph = {"A": [("B", 4), ("C", 1)], "B": [("D", 1)], "C": [("B", 2), ("D", 7)],
                 "D": [("E", 3)], "E": []}
        self.check(graph, "A", {"A": 0, "B": 3, "C": 1, "D": 4, "E": 7})
        self.assertEqual(restore_path(dijkstra(graph, "A")[1], "A", "E"), ["A", "C", "B", "D", "E"])

    def test_undirected(self):
        graph = {1: [(2, 5), (3, 1)], 2: [(1, 5), (3, 1)], 3: [(1, 1), (2, 1)]}
        self.check(graph, 1, {1: 0, 2: 2, 3: 1})
        self.check(graph, 2, {1: 2, 2: 0, 3: 1})

    def test_single_vertex(self):
        self.check({1: []}, 1, {1: 0})

    def test_unreachable(self):
        self.check({1: [(2, 3)], 2: [], 3: [(1, 1)]}, 1, {1: 0, 2: 3, 3: INF})

    def test_edges_are_directed(self):
        self.check({1: [(2, 3)], 2: []}, 2, {1: INF, 2: 0})

    def test_vertex_only_in_edges(self):
        self.check({1: [(2, 3)]}, 1, {1: 0, 2: 3})
        self.check({1: [(2, 3)]}, 2, {1: INF, 2: 0})

    def test_zero_weights(self):
        self.check({1: [(2, 0)], 2: [(3, 0)], 3: [(1, 0)]}, 1, {1: 0, 2: 0, 3: 0})

    def test_self_loop(self):
        self.check({1: [(1, 5), (2, 1)], 2: [(2, 0)]}, 1, {1: 0, 2: 1})

    def test_parallel_edges(self):
        self.check({1: [(2, 9), (2, 3), (2, 6)], 2: []}, 1, {1: 0, 2: 3})

    def test_cycle(self):
        self.check({1: [(2, 1)], 2: [(3, 1)], 3: [(1, 1), (4, 5)], 4: []}, 1, {1: 0, 2: 1, 3: 2, 4: 7})

    def test_many_edges_cheaper_than_one(self):
        graph = {i: [(i + 1, 1)] for i in range(10)}
        graph[0].append((10, 11))
        self.check(graph, 0, {i: i for i in range(11)})

    def test_float_weights(self):
        self.check({1: [(2, 0.5), (3, 2.0)], 2: [(3, 0.25)], 3: []}, 1, {1: 0, 2: 0.5, 3: 0.75})

    def test_mixed_vertex_types(self):
        self.check({"a": [(1, 2), (None, 2), ((0, 0), 2)]}, "a", {"a": 0, 1: 2, None: 2, (0, 0): 2})

    def test_negative_weight(self):
        for graph in ({1: [(2, -1)], 2: []}, {1: [], 2: [(3, -5)]}):
            with self.assertRaises(ValueError):
                dijkstra(graph, 1)

    def test_unknown_start(self):
        for graph in ({}, {1: [(2, 1)]}):
            with self.assertRaises(ValueError):
                dijkstra(graph, 7)

    def test_long_chain(self):
        n = 50_000
        dist, parent = dijkstra({i: [(i + 1, 2)] for i in range(n)}, 0)
        self.assertEqual(dist[n], 2 * n)
        self.assertEqual(restore_path(parent, 0, n), list(range(n + 1)))

    def test_random(self):
        rng = random.Random(42)
        for _ in range(500):
            n = rng.randrange(1, 15)
            graph = {v: [] for v in range(n)}
            for _ in range(rng.randrange(3 * n)):
                graph[rng.randrange(n)].append((rng.randrange(n), rng.randrange(10)))
            start = rng.randrange(n)
            self.check(graph, start, bellman_ford(graph, start))

    def test_parse(self):
        self.assertEqual(parse("{1: [(2, 3)]} / 1\n"), ({1: [(2, 3)]}, 1))
        for text in ("{1: []}", "[1] / 1"):
            with self.assertRaises(ValueError):
                parse(text)


if __name__ == "__main__":
    unittest.main(verbosity=2)
