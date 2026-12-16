import unittest
from xml.etree import ElementTree as ET

from src.graph import Graph
from src.render import ascii_tree, d2, svg


class RenderTests(unittest.TestCase):
    def setUp(self):
        data = {"A": ["B", "C"], "B": ["C"], "C": ["A"]}
        self.graph = Graph("A").visit(data.__getitem__)

    def test_ascii(self):
        lines = ascii_tree(self.graph).splitlines()
        self.assertEqual(lines[-1], "+-- C [ref]")
        self.assertIn("A [cycle]", lines[-2])

    def test_d2(self):
        result = d2(self.graph)
        self.assertEqual(result.count(" -> "), 4)
        self.assertIn("p2 -> p0", result)

    def test_svg(self):
        root = ET.fromstring(svg(self.graph))
        self.assertEqual(len(root.findall("{*}path")), 4)
        self.assertIn("url(#red)", svg(self.graph))

    def test_single(self):
        graph = Graph("X").visit(lambda _: [])
        self.assertEqual(ascii_tree(graph), "X")
        self.assertIn('p0: "X"', d2(graph))
