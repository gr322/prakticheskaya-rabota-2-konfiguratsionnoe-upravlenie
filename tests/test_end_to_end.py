import io
import json
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path
from unittest.mock import patch
from xml.etree import ElementTree as ET

from src.__main__ import main
from src.config import arguments
from src.graph import build, local


class IntegrationTests(unittest.TestCase):
    def test_remote(self):
        index = {"resources": [{"@type": "PackageBaseAddress/3.0.0",
                                "@id": "https://example.org/v3/"}]}
        root = b"""<package><metadata><dependencies>
          <dependency id="B" version="[2.0,3.0)" />
          </dependencies></metadata></package>"""
        leaf = b"<package><metadata/></package>"
        replies = [json.dumps(index), root, '{"versions":["1","2"]}', leaf]
        with patch("src.nuget.fetch", side_effect=replies) as get:
            graph = build(arguments(["-p", "A", "-v", "1.2"]))
        self.assertEqual(graph.edges, {"A@1.2.0": ["B@2.0.0"], "B@2.0.0": []})
        get.assert_called_with("https://example.org/v3/b/2.0.0/b.nuspec")

    def test_window(self):
        with tempfile.TemporaryDirectory() as folder:
            base = Path(folder) / "diagram"
            args = ["src", "-p", "A", "-v", "1", "--ascii", "--test",
                    "-r", "examples/cycle.json", "-o", str(base)]
            out = io.StringIO()
            with patch("sys.argv", args), patch("webbrowser.open") as show:
                with redirect_stderr(io.StringIO()), redirect_stdout(out):
                    main()
            image = base.with_suffix(".svg")
            show.assert_called_once_with(image.resolve().as_uri())
            ET.parse(image)
            self.assertIn("[cycle]", out.getvalue())
            self.assertTrue(base.with_suffix(".d2").exists())

    def test_invalid_repo(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "data.json"
            for value in ['{"A":["B"]}', '{"A":[],"A":[]}', '{"a":[]}', '[]']:
                path.write_text(value, encoding="utf-8")
                with self.assertRaises(ValueError):
                    local(path, "A")

    def test_retry(self):
        from src.nuget import fetch

        with patch("src.nuget.download", side_effect=[TimeoutError(), b"ok"]):
            self.assertEqual(fetch("https://example.org"), b"ok")
