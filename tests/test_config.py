import io
import unittest
from contextlib import redirect_stderr

from src.config import arguments


class ConfigTests(unittest.TestCase):
    def test_bad_arguments(self):
        for extra in [["-p", "a b"], ["-r", "relative"], ["-v", "1.x"],
                      ["--test"], ["--test=true"], ["--ascii=no"],
                      ["-r", "https://x:bad"], ["-p", "a", "--test"]]:
            with self.subTest(extra=extra), redirect_stderr(io.StringIO()):
                with self.assertRaises(SystemExit) as result:
                    arguments(["-p", "A", "-v", "1.0", *extra])
                self.assertEqual(result.exception.code, 2)

    def test_flags(self):
        args = arguments(["-p", "Example.Core", "-v", "1.2.0", "--ascii"])
        self.assertTrue(args.ascii)
        self.assertFalse(args.test)
