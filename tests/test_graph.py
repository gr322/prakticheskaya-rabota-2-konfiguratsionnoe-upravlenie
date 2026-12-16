import unittest

from src.graph import Graph, local


class GraphTests(unittest.TestCase):
    def example(self, file):
        data = local(f"examples/{file}.json", "A")
        return Graph("A").visit(data.__getitem__)

    def test_shared(self):
        graph = self.example("diamond")
        self.assertEqual(list(graph.edges), list("ABDC"))
        self.assertEqual(graph.edges["C"], ["D"])
        self.assertFalse(graph.cycles)

    def test_self(self):
        self.assertEqual(self.example("self").cycles, [["A", "A"]])

    def test_cycle(self):
        graph = self.example("cycle")
        self.assertEqual(graph.cycles, [list("ABCA")])
        self.assertIn("D", graph.edges)

    def test_deep(self):
        depth = 3000
        data = {n: [n + 1] for n in range(depth)}
        data[depth] = []
        graph = Graph(0).visit(data.__getitem__)
        self.assertEqual(len(graph.edges), depth + 1)

    def test_duplicate_edge(self):
        data = {"A": ["B", "B"], "B": []}
        graph = Graph("A").visit(data.__getitem__)
        self.assertEqual(graph.edges["A"], ["B"])

    def test_order(self):
        from src.graph import load_order

        self.assertEqual(load_order(self.example("diamond")), list("DBCA"))
        self.assertEqual(load_order(self.example("leaf")), ["A"])
        with self.assertRaises(ValueError):
            load_order(self.example("cycle"))
