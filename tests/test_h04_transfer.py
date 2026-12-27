"""Invented flocks in the S06 layout. No row of the record is bundled."""

import hashlib
from math import log
from pathlib import Path
import random
import tempfile
import unittest
from unittest import mock

from experiments.h04_transfer import run

HEADER = ["date", "caller_ID", "trt", "2m", "wing", "flock_size", "shrike", "call_source"]
ONE_CELL = {"1A-R": 1, "2A-R": 0, "1R-A": 0, "2R-A": 0}
BY_ORDER = {"1A-R": 1, "2A-R": 1, "1R-A": 0, "2R-A": 0}
NOTHING = dict.fromkeys(run.ORDER, 0)


def study(pattern=ONE_CELL, sets=16):
    return {str(label): dict(pattern) for label in range(1, sets + 1)}


def logit(p):
    return log(p / (1 - p))


def rows(sets, wing=None, days=None, flock="5"):
    """Table rows for {set: {treatment: 0 or 1}}: one day per set unless days says otherwise."""
    return [{"date": (days or {}).get(label, f"2020/11/{label}"), "caller_ID": label,
             "trt": cell, "2m": str(value), "wing": str((wing or sets)[label][cell]),
             "flock_size": flock, "shrike": "A",
             "call_source": ("solo", "mix")[int(label) % 2 == 0]}
            for label, own in sets.items() for cell, value in own.items()]


def text(table, scale=1):
    lines = ["\t".join(HEADER)]
    lines += ["\t".join(str(int(row[name]) * scale) if name in ("2m", "wing") else row[name]
                        for name in HEADER) for row in table]
    return "\r\n".join(lines).encode()


def report(table, counts=None, scale=3):
    """Run the whole script on invented files, with the pins moved to them."""
    files = {"merge_binary.txt": text(table),
             "merge_proportion.txt": text(counts or table, scale)}
    pins = {name: hashlib.sha256(data).hexdigest() for name, data in files.items()}
    with tempfile.TemporaryDirectory() as folder:
        for name, data in files.items():
            (Path(folder) / name).write_bytes(data)
        with mock.patch.dict(run.SHA256, pins), mock.patch.object(run, "SHUFFLES", 20):
            return run.run(folder)


class Models(unittest.TestCase):
    def test_the_logit_fit_has_no_interaction_on_the_logit_scale(self):
        both, speakers, order, neither = run.logit_additive((30, 4, 6, 1), (40, 40, 40, 40), 0.5)
        self.assertAlmostEqual(logit(both) - logit(speakers), logit(order) - logit(neither), 9)

    def test_the_logit_fit_keeps_the_smoothed_margins(self):
        hits, sizes = (30, 4, 6, 1), (40, 40, 40, 40)
        fitted = run.logit_additive(hits, sizes, 0.5)
        self.assertAlmostEqual(sum(q * 41 for q in fitted), sum(hits) + 2)
        self.assertAlmostEqual((fitted[0] + fitted[1]) * 41, hits[0] + hits[1] + 1)
        self.assertAlmostEqual((fitted[0] + fitted[2]) * 41, hits[0] + hits[2] + 1)

    def test_the_sum_of_shifts_has_no_interaction_in_probability(self):
        both, speakers, order, neither = run.models((30, 18, 14, 2), (40, 40, 40, 40))["sum"]
        self.assertAlmostEqual(both - speakers, order - neither, 12)
        self.assertAlmostEqual(both, (49 + 45) / 82 - 66 / 164, 12)

    def test_the_sum_of_shifts_stays_inside_what_the_cell_model_can_state(self):
        fitted = run.models((15, 0, 0, 0), (15, 15, 15, 15))
        self.assertEqual(fitted["sum"][3], 0.5 / 16)
        self.assertEqual(min(fitted["cell"]), 0.5 / 16)
        top = run.models((15, 15, 15, 0), (15, 15, 15, 15))
        self.assertEqual(top["sum"][0], 15.5 / 16)

    def test_data_without_interaction_are_fitted_alike_by_the_three_models(self):
        fitted = run.models((28, 20, 20, 12), (40, 40, 40, 40))
        for rival in ("sum", "logit"):
            for a, b in zip(fitted[rival], fitted["cell"]):
                self.assertAlmostEqual(a, b, 2, rival)

    def test_two_independent_requirements_are_additive_on_the_logit_scale_only(self):
        fitted = run.models((640, 160, 160, 40), (1000, 1000, 1000, 1000))
        self.assertLess(abs(fitted["logit"][0] - fitted["cell"][0]), 0.03)
        self.assertGreater(abs(fitted["sum"][0] - fitted["cell"][0]), 0.08)

    def test_the_cell_model_is_the_smoothed_share_of_each_cell(self):
        fitted = run.models((15, 0, 3, 0), (15, 15, 15, 15))
        self.assertEqual(fitted["cell"], (15.5 / 16, 0.5 / 16, 3.5 / 16, 0.5 / 16))
        self.assertEqual(fitted["null"], (20 / 64,) * 4)
        self.assertEqual(fitted["order"], (16 / 32, 16 / 32, 4 / 32, 4 / 32))
        self.assertEqual(fitted["speakers"], (19 / 32, 1 / 32, 19 / 32, 1 / 32))

    def test_unequal_cells_stop_the_fit(self):
        with self.assertRaises(ValueError):
            run.models((1, 0, 0, 0), (15, 15, 15, 14))

    def test_every_model_gets_the_same_prior(self):
        fitted = run.models((0, 0, 0, 0), (15, 15, 15, 15), prior=1.0)
        for name in run.MODELS:
            for q in fitted[name]:
                self.assertAlmostEqual(q, 1 / 17, 9, name)


class Split(unittest.TestCase):
    def test_a_set_is_scored_by_a_fit_that_never_saw_it(self):
        sets = study(NOTHING)
        sets["7"] = dict.fromkeys(run.ORDER, 1)
        scores = run.held_out(sets)
        # Fifteen silent sets predict 0.5 / 16 in every cell, whatever set 7 did.
        for name in run.MODELS:
            self.assertAlmostEqual(scores["7"][name], (1 - 0.5 / 16) ** 2, 9, name)
        # The other sets are fitted with set 7: one response among fifteen flocks per cell.
        self.assertAlmostEqual(scores["1"]["cell"], (1.5 / 16) ** 2)

    def test_sets_that_share_a_day_can_stay_out_of_the_fit_too(self):
        sets = study(NOTHING)
        sets["7"] = sets["8"] = dict.fromkeys(run.ORDER, 1)
        plain = run.held_out(sets)["1"]["cell"]
        blocked = run.held_out(sets, {"1": ["7", "8"]})
        self.assertAlmostEqual(plain, (2.5 / 16) ** 2)
        self.assertAlmostEqual(blocked["1"]["cell"], (0.5 / 14) ** 2)
        self.assertAlmostEqual(blocked["2"]["cell"], plain)

    def test_shared_days_link_sets_in_both_directions(self):
        table = rows(study(NOTHING, 4), days={"1": "d1", "2": "d1", "3": "d2", "4": "d3"})
        table[8]["date"] = "d3"  # one trial of set 3 on the day of set 4
        self.assertEqual(run.shared_days(table), {"1": ["2"], "2": ["1"], "3": ["4"], "4": ["3"]})

    def test_withholding_the_only_set_is_an_error(self):
        with self.assertRaises(ValueError):
            run.held_out(study(sets=1))


class Contrast(unittest.TestCase):
    def test_a_planted_interaction_gives_a_gain_in_every_set(self):
        per_set = run.gains(run.held_out(study(ONE_CELL)))
        self.assertTrue(all(g > 0.03 for g in per_set.values()))

    def test_a_response_confined_to_one_cell_is_nearly_additive_on_the_logit_scale(self):
        # The reason the logit rival is the strict contrast and not the primary one.
        self.assertLess(run.mean_gain(study(ONE_CELL), "logit"), run.THRESHOLD / 2)
        self.assertGreater(run.mean_gain(study(ONE_CELL), "sum"), 5 * run.THRESHOLD)

    def test_planted_main_effects_give_no_gain(self):
        for pattern in (BY_ORDER, NOTHING):
            for rival in ("sum", "logit"):
                self.assertLess(abs(run.mean_gain(study(pattern), rival)), 1e-3)

    def test_the_gain_is_the_rival_minus_the_cell_model(self):
        scores = {"1": {"sum": 0.3, "logit": 0.2, "cell": 0.1}}
        self.assertEqual(run.gains(scores), {"1": 0.3 - 0.1})
        self.assertEqual(run.gains(scores, "logit"), {"1": 0.2 - 0.1})

    def test_dropping_a_set_removes_it_from_the_fit_and_from_the_score(self):
        sets = study(NOTHING)
        sets["7"] = dict(ONE_CELL)
        without = run.drop_one(sets)
        self.assertAlmostEqual(without["7"], 0)
        self.assertEqual(set(without), set(sets))
        self.assertNotAlmostEqual(without["1"], 0, 6)

    def test_shuffling_keeps_each_set_and_breaks_the_treatment_labels(self):
        sets = study(ONE_CELL)
        seen = []
        with mock.patch.object(run, "mean_gain", side_effect=lambda mixed: seen.append(mixed) or 0):
            run.shuffled(sets, random.Random(1), 30)
        self.assertTrue(all(sum(mixed[label].values()) == 1 and list(mixed[label]) == list(run.ORDER)
                            for mixed in seen for label in sets))
        self.assertGreater(len({tuple(mixed["1"].values()) for mixed in seen}), 1)
        self.assertLess(sum(run.shuffled(sets, random.Random(1), 30)) / 30, run.THRESHOLD)

    def test_the_reading_follows_the_frozen_rule(self):
        stable, fragile = {"a": 0.02, "b": 0.001}, {"a": 0.02, "b": 0.0}
        self.assertEqual(run.reading(run.THRESHOLD, stable, 0.0), "consistent")
        self.assertEqual(run.reading(run.THRESHOLD, fragile, 0.0), "unresolved")
        self.assertEqual(run.reading(run.THRESHOLD - 1e-9, stable, 0.0), "unresolved")
        self.assertEqual(run.reading(0.0, stable, 0.0), "against")
        self.assertEqual(run.reading(-0.01, stable), "against")
        self.assertEqual(run.reading(0.05, stable, run.THRESHOLD), "void")
        self.assertEqual(run.reading(0.05, stable, run.THRESHOLD - 1e-9), "consistent")


class Tables(unittest.TestCase):
    def test_a_planted_interaction_is_read_as_consistent(self):
        out = report(rows(study(ONE_CELL), wing=study(NOTHING)))
        primary, secondary = out["outcomes"]["2m"], out["outcomes"]["wing"]
        self.assertEqual((primary["role"], secondary["role"]), ("primary", "secondary"))
        self.assertEqual(primary["primary"]["rival"], "sum")
        self.assertEqual(primary["strict"]["rival"], "logit")
        self.assertEqual(primary["primary"]["reading"], "consistent")
        self.assertEqual(primary["strict"]["reading"], "unresolved")
        self.assertEqual(primary["primary"]["sets_with_gain"],
                         {"positive": 16, "zero": 0, "negative": 0})
        self.assertEqual(primary["flocks_responding_by_treatment"],
                         {"1A-R": 16, "2A-R": 0, "1R-A": 0, "2R-A": 0})
        self.assertEqual(secondary["primary"]["reading"], "against")
        self.assertEqual(out["rows_where_the_two_tables_agree"], 64)
        self.assertEqual(set(primary["primary"]["mean_gain_by_call_source"]), {"mix", "solo"})
        self.assertEqual(primary["date_blocked"]["primary"]["gain"], primary["primary"]["gain"])
        self.assertEqual(primary["date_blocked"]["brier"], primary["brier"])
        self.assertEqual(out["sets_that_share_a_date_with_another"], 0)

    def test_one_salient_set_cannot_carry_the_reading(self):
        sets = study(NOTHING)
        sets["7"] = dict(ONE_CELL)
        primary = report(rows(sets))["outcomes"]["2m"]
        self.assertNotEqual(primary["primary"]["reading"], "consistent")
        self.assertEqual(primary["primary"]["gain_without_each_set"]["7"], 0)
        self.assertEqual(primary["strict"]["gain_without_each_set"]["7"], 0)

    def test_flock_size_and_specimen_never_reach_the_models(self):
        table = rows(study(ONE_CELL))
        changed = [{**row, "flock_size": "99", "shrike": "B"} for row in table]
        self.assertEqual(report(table), report(changed))

    def test_days_change_only_the_date_blocked_fit(self):
        sets = study(NOTHING)
        sets["7"] = dict(ONE_CELL)
        apart, together = report(rows(sets)), report(rows(sets, days={"1": "d", "7": "d"}))
        self.assertEqual(together["sets_that_share_a_date_with_another"], 2)
        a, b = apart["outcomes"]["2m"], together["outcomes"]["2m"]
        self.assertNotEqual(a["date_blocked"], b["date_blocked"])
        self.assertEqual({k: v for k, v in a.items() if k != "date_blocked"},
                         {k: v for k, v in b.items() if k != "date_blocked"})

    def test_the_count_table_is_compared_row_by_row(self):
        table = rows(study(ONE_CELL))
        counts = [dict(row) for row in table]
        counts[0]["2m"] = "0"
        self.assertEqual(report(table, counts)["rows_where_the_two_tables_agree"], 63)
        counts[0]["trt"] = "2A-R"
        with self.assertRaises(ValueError):
            report(table, counts)

    def test_a_table_outside_the_design_stops_the_run(self):
        good = rows(study(ONE_CELL))
        for bad in (good[:-4],                                   # fifteen sets
                    [{**good[0], "trt": "2A-R"}] + good[1:],     # a repeated treatment
                    [{**good[0], "trt": "3A-R"}] + good[1:],     # an unknown treatment
                    [{**good[0], "2m": "2"}] + good[1:]):        # an outcome that is not 0 or 1
            with self.assertRaises(ValueError):
                run.by_set(bad, "2m")

    def test_another_version_of_a_file_is_refused(self):
        with tempfile.TemporaryDirectory() as folder:
            for name in run.SHA256:
                (Path(folder) / name).write_bytes(text(rows(study(ONE_CELL))))
            with self.assertRaises(ValueError):
                run.run(folder)


class Power(unittest.TestCase):
    def test_the_simulation_separates_no_effect_from_a_strong_interaction(self):
        with mock.patch.dict(run.SCENARIOS, clear=True, values={
                "no effect": (0.3, 0.3, 0.3, 0.3), "strong": (0.9, 0.1, 0.1, 0.1)}):
            out = run.power(replicates=60, resamples=50, spreads=(0.5,))["scenarios"]
        nothing, strong = out["no effect, spread 0.5"], out["strong, spread 0.5"]
        self.assertGreater(nothing["primary"]["against"], strong["primary"]["against"])
        self.assertGreater(strong["primary"]["consistent"], nothing["primary"]["consistent"])
        self.assertGreater(strong["primary"]["consistent"], strong["strict"]["consistent"])
        for shares in (*nothing.values(), *strong.values()):
            self.assertAlmostEqual(shares["consistent"] + shares["unresolved"] + shares["against"], 1, 2)

    def test_an_invented_study_has_the_real_layout(self):
        sets = run.simulate((0.5,) * 4, 1.0, random.Random(3))
        self.assertEqual(len(sets), run.SETS)
        self.assertTrue(all(list(own) == list(run.ORDER) and set(own.values()) <= {0, 1}
                            for own in sets.values()))


if __name__ == "__main__":
    unittest.main()
