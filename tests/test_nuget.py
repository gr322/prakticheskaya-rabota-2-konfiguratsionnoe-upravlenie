import unittest

from src.nuget import dependencies
from src.versions import choose, normalize


class NuGetTests(unittest.TestCase):
    def test_group(self):
        xml = """<package xmlns="urn:nuget"><metadata><dependencies>
          <group targetFramework="net8.0"><dependency id="A" version="1"/>
          </group><group targetFramework="net6.0"/>
          </dependencies></metadata></package>"""
        self.assertEqual(dependencies(xml, "net8.0"), [("A", "1")])
        self.assertEqual(dependencies(xml, "net6.0"), [])

    def test_range(self):
        versions = ["2.0", "1.5", "1.1-beta", "1.0"]
        self.assertEqual(choose("(1,2)", versions), "1.5.0")
        self.assertEqual(choose("[2]", versions), "2.0.0")
        self.assertEqual(choose("1.0", versions), "1.0.0")
        with self.assertRaises(ValueError):
            choose("[3,)", versions)

    def test_normalize(self):
        self.assertEqual(normalize("01.02.0.0-RC"), "1.2.0-rc")
