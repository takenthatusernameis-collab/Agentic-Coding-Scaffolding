import unittest

from pprint_utils import isreadable, isrecursive, pformat, pp, pprint, saferepr


class TestPprintUtils(unittest.TestCase):
    def test_pformat(self):
        self.assertEqual(pformat({"a": 1, "b": 2}), "{'a': 1, 'b': 2}")

    def test_pprint_returns_none(self):
        import io

        buf = io.StringIO()
        self.assertIsNone(pprint({"a": 1}, stream=buf))

    def test_pp_returns_none_and_writes(self):
        import io

        buf = io.StringIO()
        self.assertIsNone(pp({"b": 1, "a": 2}, stream=buf))
        self.assertEqual(buf.getvalue(), "{'b': 1, 'a': 2}\n")

    def test_pp_sorts_dicts_when_requested(self):
        import io

        buf = io.StringIO()
        pp({"b": 1, "a": 2}, stream=buf, sort_dicts=True)
        self.assertEqual(buf.getvalue(), "{'a': 2, 'b': 1}\n")

    def test_pp_returns_none(self):
        import io

        buf = io.StringIO()
        self.assertIsNone(pp([1, 2, 3], stream=buf))

    def test_isreadable(self):
        self.assertTrue(isreadable([1, 2, 3]))

    def test_isrecursive(self):
        d = {}
        d["self"] = d
        self.assertTrue(isrecursive(d))

    def test_saferepr(self):
        d = {}
        d["self"] = d
        self.assertIn("Recursion", saferepr(d))


if __name__ == "__main__":
    unittest.main()
