import unittest

from statistics import mean

from experiments.h01_familiarity.run import evaluate, leave_one_male_out, panel_gaps, panels

# Invented rows. Male "a" has a second panel, "a_2", with a large miss. "ab" is another male.
X = {"a": {"P": 1, "Q": 4}, "a_2": {"R": 90, "S": 2}, "ab": {"P": 2, "Q": 3},
     "b": {"P": 5, "Q": 2}, "c": {"R": 1, "S": 3}, "d": {"R": 2, "S": 5}}
KNOWN = {"a": "P", "a_2": "R", "ab": "P", "b": "Q", "c": "R", "d": "R"}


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

    def test_leave_one_male_out_drops_every_panel_of_that_male(self):
        runs = leave_one_male_out(X, KNOWN)
        self.assertEqual([r["male"] for r in runs], ["a", "ab", "b", "c", "d"] * 2)
        self.assertEqual([r["adjusted"] for r in runs], [False] * 5 + [True] * 5)
        plain = runs[0]
        self.assertEqual(plain["omitted"], ["a", "a_2"])
        self.assertEqual((plain["panels"], plain["hits"]), (4, 4))
        self.assertEqual((plain["mean_gap_ms"], plain["median_gap_ms"]), (2.25, 2.5))
        self.assertEqual(runs[1]["omitted"], ["ab"])
        self.assertEqual((runs[1]["panels"], runs[1]["mean_gap_ms"]), (5, -15.4))
        # The scores must come from the remaining panels only, under both rules.
        rest = {i: X[i] for i in ("ab", "b", "c", "d")}
        for run in (runs[0], runs[5]):
            alone = evaluate(rest, KNOWN, adjust=run["adjusted"])
            self.assertEqual(run, {**alone, "male": "a", "omitted": ["a", "a_2"]})

    def test_panel_gaps(self):
        rows = panel_gaps(X, KNOWN)
        seen = [(r["panel"], r["male"], r["voices"], r["hit"], r["gap_ms"]) for r in rows]
        self.assertEqual(seen, [("a", "a", 2, True, 3), ("a_2", "a", 2, False, -88),
                                ("ab", "ab", 2, True, 1), ("b", "b", 2, True, 3),
                                ("c", "c", 2, True, 2), ("d", "d", 2, True, 3)])
        for key, adjust in (("", False), ("adjusted_", True)):
            whole = evaluate(X, KNOWN, adjust=adjust)
            self.assertEqual(sum(r[key + "hit"] for r in rows), whole["hits"])
            self.assertAlmostEqual(mean(r[key + "gap_ms"] for r in rows), whole["mean_gap_ms"], 5)
