import copy
import random
import unittest
from collections import deque

from dag import analyze, parse


def vertices(graph: dict) -> set:
    return set(graph) | {v for neighbors in graph.values() for v in neighbors}


def kahn_has_cycle(graph: dict) -> bool:
    degree = dict.fromkeys(vertices(graph), 0)
    for neighbors in graph.values():
        for v in neighbors:
            degree[v] += 1
    queue = deque(v for v, d in degree.items() if d == 0)
    removed = 0
    while queue:
        removed += 1
        for v in graph.get(queue.popleft(), []):
            degree[v] -= 1
            if degree[v] == 0:
                queue.append(v)
    return removed < len(degree)


class TestDag(unittest.TestCase):
    def check(self, graph: dict, has_cycle: bool) -> None:
        original = copy.deepcopy(graph)
        cycle, order = analyze(graph)
        self.assertEqual(graph, original)
        if has_cycle:
            self.assertIsNone(order)
            self.assertGreaterEqual(len(cycle), 2)
            self.assertEqual(cycle[0], cycle[-1])
            self.assertEqual(len(set(cycle)), len(cycle) - 1)
            for u, v in zip(cycle, cycle[1:]):
                self.assertIn(v, graph[u])
        else:
            self.assertIsNone(cycle)
            self.assertEqual(len(order), len(set(order)))
            self.assertEqual(set(order), vertices(graph))
            position = {v: i for i, v in enumerate(order)}
            for u, neighbors in graph.items():
                for v in neighbors:
                    self.assertLess(position[u], position[v])

    def test_empty_graph(self):
        self.assertEqual(analyze({}), (None, []))

    def test_single_vertex(self):
        self.assertEqual(analyze({1: []}), (None, [1]))

    def test_isolated_vertices(self):
        self.check({1: [], 2: [], 3: []}, False)

    def test_self_loop(self):
        self.assertEqual(analyze({1: [1]}), ([1, 1], None))

    def test_two_vertices_cycle(self):
        self.assertEqual(analyze({1: [2], 2: [1]}), ([1, 2, 1], None))

    def test_chain(self):
        self.assertEqual(analyze({3: [4], 2: [3], 1: [2]}), (None, [1, 2, 3, 4]))

    def test_diamond_is_not_cycle(self):
        self.check({1: [2, 3], 2: [4], 3: [4], 4: []}, False)

    def test_repeated_edges_are_not_cycle(self):
        self.check({1: [2, 2], 2: []}, False)

    def test_vertex_only_in_neighbors(self):
        self.check({1: [2, 3]}, False)

    def test_tail_is_not_in_cycle(self):
        self.assertEqual(analyze({1: [2], 2: [3], 3: [4], 4: [2]}), ([2, 3, 4, 2], None))

    def test_cycle_after_dead_end(self):
        self.assertEqual(analyze({1: [2, 3], 2: [], 3: [1]}), ([1, 3, 1], None))

    def test_cycle_in_second_component(self):
        self.check({1: [2], 2: [], 3: [4], 4: [5], 5: [3]}, True)

    def test_several_cycles(self):
        self.check({1: [2, 3], 2: [1], 3: [4], 4: [3]}, True)

    def test_edge_to_finished_component(self):
        self.check({1: [2], 2: [], 3: [1, 2]}, False)

    def test_mixed_vertex_types(self):
        self.check({"a": [1, None], 1: [(0, 0)], None: [(0, 0)]}, False)
        self.check({"a": [1], 1: [None], None: ["a"]}, True)

    def test_long_chain(self):
        n = 100_000
        graph = {i: [i + 1] for i in range(n)}
        self.check(graph, False)
        graph[n] = [0]
        self.check(graph, True)

    def test_random_dag(self):
        rng = random.Random(42)
        for _ in range(300):
            n = rng.randrange(1, 30)
            names = rng.sample(range(100), n)
            graph = {v: [] for v in rng.sample(names, n)}
            for _ in range(rng.randrange(3 * n)):
                i, j = rng.randrange(n), rng.randrange(n)
                if i != j:
                    graph[names[min(i, j)]].append(names[max(i, j)])
            self.check(graph, False)

    def test_random(self):
        rng = random.Random(7)
        answers = set()
        for _ in range(500):
            n = rng.randrange(1, 12)
            graph = {v: [] for v in range(n)}
            for _ in range(rng.randrange(2 * n)):
                graph[rng.randrange(n)].append(rng.randrange(n))
            expected = kahn_has_cycle(graph)
            answers.add(expected)
            self.check(graph, expected)
        self.assertEqual(answers, {True, False})

    def test_parse(self):
        self.assertEqual(parse("{1: [2], 2: []}\n"), {1: [2], 2: []})
        with self.assertRaises(ValueError):
            parse("[1, 2]")


if __name__ == "__main__":
    unittest.main(verbosity=2)
