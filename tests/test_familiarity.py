import unittest

from experiments.h01_familiarity.run import evaluate, panels


class FamiliarityTests(unittest.TestCase):
    def test_pool_and_duplicate_labels(self):
        x = {"a": {"P": 1, "Q": 4}, "b": {"P": 2, "Q": 3},
             "c": {"P": 5, "Q": 2}, "d": {"R": 2, "S": 2}}
        result = evaluate(x, {"a": "P", "b": "P", "c": "Q", "d": "R"})
        self.assertEqual(result["hits"], 3)
        self.assertEqual(result["allocations"], 3)
        self.assertEqual(result["as_many_hits"], 1)

    def test_adjustment(self):
        x = {"a": {"P": 1, "Q": 4}, "b": {"P": 2, "Q": 3}}
        known = {"a": "P", "b": "Q"}
        self.assertEqual(evaluate(x, known)["hits"], 1)
        self.assertEqual(evaluate(x, known, adjust=True)["hits"], 2)

    def test_filter_and_milliseconds(self):
        rows = [("a", "catch", 0, 0.1, 0, "unfam"),
                ("a", "StF1", 0, 0.2, 0, "fam"), ("a", "StF2", 0, 0.3, 0, "unfam")]
        x, known = panels(rows)
        self.assertEqual(x, {"a": {"StF1": 200, "StF2": 300}})
        self.assertEqual(known["a"], "StF1")
        with self.assertRaises(ValueError):
            panels(rows + [rows[-1]])
