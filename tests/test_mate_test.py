"""Checks for the B05 script on invented rows, plus the committed S02 result the report quotes (added after scoring)."""

import hashlib
import io
import json
import sys
import tarfile
import tempfile
import unittest
from fractions import Fraction
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "experiments" / "h01_mate_test"))
import run as study  # noqa: E402

MALES = ["male1", "male2", "male5", "male8", "male9", "male11"]
CATS = ("mate", "familiar", "unfamiliar")


def lat(male, trial, call, fam, values, order="1", position="4", audience="x", answer="stack"):
    return [{"id": male, "trial": trial, "pb_type": call, "familiarity": fam, "pb_order": position,
             "familiarity_order": order, "audience": audience, "answer_calltype": answer, "latency": str(v)}
            for v in values]


def design(winners, trial="trial1", call="stack", order=None):
    """Rows in which `winners[male]` has the shortest mean latency."""
    rows = []
    for male in MALES:
        for i, fam in enumerate(CATS):
            base = 0.2 if fam == winners[male] else 0.5 + 0.1 * i
            played = (order or {}).get(male, {}).get(fam, str(i + 1))
            rows += lat(male, trial, call, fam, [base, base + 0.02], order=played)
    return rows


def count_rows(total=3):
    rows = []
    for male in MALES:
        for trial in ("1", "2"):
            for fam in CATS:
                rows.append({"id": male, "sex": "m", "trial": trial, "pb_type": "stack", "familiarity": fam, "total": str(total)})
    return rows


class Rule(unittest.TestCase):
    def test_points_go_to_the_shortest_and_split_on_ties(self):
        self.assertEqual(study.points({"mate": 0.2, "familiar": 0.3, "unfamiliar": 0.4})["mate"], 1)
        tied = study.points({"mate": 0.2, "familiar": 0.2, "unfamiliar": 0.4})
        self.assertEqual((tied["mate"], tied["familiar"], tied["unfamiliar"]), (Fraction(1, 2), Fraction(1, 2), 0))
        self.assertEqual(sum(study.points({"mate": 1, "familiar": 1, "unfamiliar": 1}).values()), 1)

    def test_exact_tails(self):
        self.assertEqual(study.tail(6, 5, Fraction(1, 3)), Fraction(13, 729))
        self.assertEqual(study.tail(6, 4, Fraction(1, 3)), Fraction(73, 729))
        self.assertEqual(study.tail(6, 0, Fraction(1, 3)), 1)
        self.assertEqual(study.tail(6, 6, Fraction(1, 9)), Fraction(1, 9**6))

    def test_readings(self):
        self.assertEqual(study.reading(6, Fraction(6)), "consistent")
        self.assertEqual(study.reading(6, Fraction(5)), "consistent")
        self.assertEqual(study.reading(6, Fraction(11, 2)), "consistent")
        self.assertEqual(study.reading(6, Fraction(9, 2)), "inconclusive")
        self.assertEqual(study.reading(6, Fraction(4)), "inconclusive")
        self.assertEqual(study.reading(6, Fraction(3)), "inconclusive")
        self.assertEqual(study.reading(6, Fraction(5, 2)), "inconclusive")
        self.assertEqual(study.reading(6, Fraction(2)), "at or below chance")
        self.assertEqual(study.reading(6, Fraction(0)), "at or below chance")
        self.assertEqual(study.reading(5, Fraction(5)), "not tested")


class Analysis(unittest.TestCase):
    def analyze(self, latency, counts=None):
        return study.analyze(latency, count_rows() if counts is None else counts)

    def test_mates_first_in_five_of_six(self):
        winners = dict.fromkeys(MALES, "mate")
        winners["male9"] = "unfamiliar"
        result = self.analyze(design(winners) + design(dict.fromkeys(MALES, "familiar"), trial="trial2"))
        primary = result["primary"]
        self.assertEqual((primary["trial"], primary["males_ranked"], primary["mate_points"]), ("trial1", 6, 5.0))
        self.assertEqual(primary["reading"], "consistent")
        self.assertAlmostEqual(primary["exact_tail_vs_one_third"], 13 / 729, places=6)
        self.assertEqual(result["trials"]["trial1"]["points"], {"mate": 5.0, "familiar": 0.0, "unfamiliar": 1.0})
        row = next(r for r in result["trials"]["trial1"]["per_male"] if r["id"] == "male9")
        self.assertEqual(row["first"], ["unfamiliar"])
        self.assertEqual(row["mean_latency"]["unfamiliar"], 0.21)

    def test_trials_do_not_mix(self):
        result = self.analyze(design(dict.fromkeys(MALES, "mate")) + design(dict.fromkeys(MALES, "familiar"), trial="trial2"))
        self.assertEqual(result["trials"]["trial1"]["points"]["mate"], 6.0)
        self.assertEqual(result["trials"]["trial2"]["points"], {"mate": 0.0, "familiar": 6.0, "unfamiliar": 0.0})
        self.assertEqual(result["trials"]["trial2"]["reading"], "at or below chance")
        self.assertEqual(result["both_trials"]["mate_first_in_both"], 0)
        self.assertEqual(result["primary"]["reading"], "consistent")

    def test_other_call_types_do_not_enter_the_ranking(self):
        rows = design(dict.fromkeys(MALES, "familiar")) + design(dict.fromkeys(MALES, "mate"), call="tet")
        result = self.analyze(rows)
        self.assertEqual(result["primary"]["mate_points"], 0.0)
        self.assertEqual(result["other_call_types"]["tet"]["trial1"]["points"]["mate"], 6.0)
        self.assertNotIn("stack", result["other_call_types"])

    def test_both_trials_counts_males_whose_mate_wins_twice(self):
        second = dict.fromkeys(MALES, "mate")
        second["male1"] = "familiar"
        result = self.analyze(design(dict.fromkeys(MALES, "mate")) + design(second, trial="trial2"))
        both = result["both_trials"]
        self.assertEqual((both["males_ranked_in_both"], both["mate_first_in_both"]), (6, 5))
        self.assertEqual(both["mate_points_by_male"]["male1"], [1.0, 0.0])

    def test_male_without_a_category_is_excluded_and_named(self):
        rows = [r for r in design(dict.fromkeys(MALES, "mate")) if not (r["id"] == "male5" and r["familiarity"] == "familiar")]
        rows += design(dict.fromkeys(MALES, "mate"), trial="trial2")  # the other trial must not fill the gap
        result = self.analyze(rows)
        self.assertEqual(result["trials"]["trial2"]["males_ranked"], 6)
        self.assertEqual(result["both_trials"]["males_ranked_in_both"], 5)
        trial = result["trials"]["trial1"]
        self.assertEqual((trial["males_ranked"], trial["males_excluded"]), (5, ["male5"]))
        self.assertEqual(result["primary"]["reading"], "not tested")

    def test_rows_without_a_number_are_dropped_and_counted(self):
        rows = design(dict.fromkeys(MALES, "mate"))
        rows += lat("male1", "trial1", "stack", "familiar", ["NA", "", "nan", "inf"])
        result = self.analyze(rows)
        self.assertEqual(result["latency_check"]["rows_without_a_number"], 4)
        self.assertEqual(result["latency_check"]["rows_used"], 36)
        self.assertEqual(result["primary"]["mate_points"], 6.0)

    def test_latency_check_reports_range_without_categories(self):
        rows = design(dict.fromkeys(MALES, "mate")) + lat("male1", "trial1", "stack", "unfamiliar", [1.7, 0.0])
        check = self.analyze(rows)["latency_check"]
        self.assertEqual((check["above_limit"], check["at_or_below_zero"], check["max"], check["min"]), (1, 1, 1.7, 0.0))

    def test_row_order_does_not_matter(self):
        rows = design(dict.fromkeys(MALES, "mate")) + design(dict.fromkeys(MALES, "unfamiliar"), trial="trial2")
        self.assertEqual(self.analyze(rows), self.analyze(list(reversed(rows))))

    def test_order_control_counts_the_series_played_first(self):
        order = {m: {"mate": "2", "familiar": "1", "unfamiliar": "3"} for m in MALES}
        order["male1"] = {"mate": "1", "familiar": "2", "unfamiliar": "3"}
        control = self.analyze(design(dict.fromkeys(MALES, "mate"), order=order))["trials"]["trial1"]["order_control"]
        self.assertEqual(control["males_with_order"], 6)
        self.assertEqual(control["points_by_position_in_block"], {"1": 1.0, "2": 5.0, "3": 0.0})
        self.assertEqual((control["mate_played_first"], control["mate_points_when_played_first"],
                          control["mate_points_when_played_later"]), (1, 1.0, 5.0))

    def test_leave_one_male_out(self):
        winners = dict.fromkeys(MALES, "mate")
        winners["male2"] = "familiar"
        loo = self.analyze(design(winners))["trials"]["trial1"]["leave_one_male_out"]
        self.assertEqual(len(loo), 6)
        self.assertEqual(next(r for r in loo if r["without"] == "male2")["mate_points"], 5.0)
        self.assertEqual(sorted({r["mate_points"] for r in loo}), [4.0, 5.0])

    def test_paired_differences_and_familiarity_check(self):
        trial = self.analyze(design(dict.fromkeys(MALES, "mate")))["trials"]["trial1"]
        self.assertEqual(trial["mate_minus_familiar"]["mate_faster"], 6)
        self.assertEqual(trial["mate_minus_familiar"]["median"], -0.4)
        self.assertEqual(trial["mate_minus_unfamiliar"]["min"], -0.5)
        self.assertEqual(trial["unfamiliar_slowest"], 6)
        self.assertEqual(trial["familiar_minus_unfamiliar"]["familiar_faster"], 6)

    def test_sensitivities(self):
        rows = design(dict.fromkeys(MALES, "mate"))
        rows += lat("male1", "trial1", "stack", "mate", [5.0])  # one slow answer moves the mean, not the median
        trial = self.analyze(rows)["trials"]["trial1"]
        self.assertEqual(trial["points"]["mate"], 5.0)
        self.assertEqual(trial["sensitivity"]["median_latency"]["points"]["mate"], 6.0)
        self.assertEqual(trial["sensitivity"]["at_least_5_answers"]["males"], 0)
        many = []
        for male in MALES:
            for i, fam in enumerate(CATS):
                many += lat(male, "trial1", "stack", fam, [0.2 + 0.1 * i] * 6, answer="stack" if male != "male8" else "tet")
        trial = self.analyze(many)["trials"]["trial1"]
        self.assertEqual(trial["sensitivity"]["at_least_5_answers"]["points"]["mate"], 6.0)
        stack_only = trial["sensitivity"]["stack_answers_only_at_least_5"]
        self.assertEqual((stack_only["males"], stack_only["excluded"], stack_only["points"]["mate"]), (5, ["male8"], 5.0))

    def test_answer_thresholds_are_inclusive(self):
        one, five = [], []
        for male in MALES:
            for i, fam in enumerate(CATS):
                one += lat(male, "trial1", "stack", fam, [0.2 + 0.1 * i])
                five += lat(male, "trial1", "stack", fam, [0.2 + 0.1 * i] * 5)
        self.assertEqual(self.analyze(one)["trials"]["trial1"]["males_ranked"], 6)
        trial = self.analyze(five)["trials"]["trial1"]
        self.assertEqual(trial["sensitivity"]["at_least_5_answers"]["males"], 6)
        self.assertEqual(trial["sensitivity"]["stack_answers_only_at_least_5"]["males"], 6)

    def test_answer_counts_are_reported_apart(self):
        counts = count_rows()
        for row in counts:
            if row["trial"] == "1" and row["familiarity"] == "unfamiliar":
                row["total"] = "9"
            if row["id"] == "male1" and row["trial"] == "1" and row["familiarity"] == "mate":
                row["total"] = "NA"
        counts.append({"id": "male2", "sex": "f", "trial": "1", "pb_type": "stack", "familiarity": "mate", "total": "99"})
        trial = self.analyze(design(dict.fromkeys(MALES, "mate")), counts)["trials"]["trial1"]
        self.assertEqual(trial["most_answers"]["males"], 5)
        self.assertEqual(trial["most_answers"]["points"], {"mate": 0.0, "familiar": 0.0, "unfamiliar": 5.0})
        self.assertIsNone(next(r for r in trial["per_male"] if r["id"] == "male1")["answer_count"]["mate"])
        self.assertEqual(trial["points"]["mate"], 6.0)

    def test_unknown_trial_label_stops(self):
        with self.assertRaises(study.inventory.AuditError):
            self.analyze(design(dict.fromkeys(MALES, "mate"), trial="A"))
        bad = count_rows()
        bad[0]["trial"] = "first"
        with self.assertRaises(study.inventory.AuditError):
            self.analyze(design(dict.fromkeys(MALES, "mate")), bad)

    def test_largest_male_share(self):
        rows = design(dict.fromkeys(MALES, "mate")) + lat("male1", "trial1", "stack", "mate", [0.2] * 6)
        self.assertEqual(self.analyze(rows)["trials"]["trial1"]["largest_male_share_of_answers"], round(12 / 42, 4))


def tar_bytes(members):
    buffer = io.BytesIO()
    with tarfile.open(fileobj=buffer, mode="w") as tar:
        for name, text in members.items():
            data = text.encode()
            info = tarfile.TarInfo(name)
            info.size = len(data)
            tar.addfile(info, io.BytesIO(data))
    return buffer.getvalue()


def csv_text(rows):
    header = list(rows[0])
    return "\n".join([",".join(header)] + [",".join(row[h] for h in header) for row in rows]) + "\n"


class Files(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.TemporaryDirectory()
        self.addCleanup(self.dir.cleanup)
        archives = {
            study.LATENCY[0]: tar_bytes({study.LATENCY[1]: csv_text(design(dict.fromkeys(MALES, "mate"))),
                                         "latency_females_tot.csv": csv_text(design(dict.fromkeys(MALES, "familiar")))}),
            study.COUNTS[0]: tar_bytes({study.COUNTS[1]: csv_text(count_rows())}),
        }
        self.inputs, self.sha = {}, {}
        for name, raw in archives.items():
            (Path(self.dir.name) / name).write_bytes(raw)
            self.inputs[name] = {"bytes": len(raw), "md5": hashlib.md5(raw).hexdigest()}
            self.sha[name] = hashlib.sha256(raw).hexdigest()

    def test_reads_the_male_table_from_pinned_archives(self):
        result = study.run(self.dir.name, inputs=self.inputs, sha256=self.sha)
        self.assertEqual(result["primary"]["mate_points"], 6.0)
        self.assertEqual(sorted(result["inputs"]), sorted(self.inputs))
        json.dumps(result)

    def test_changed_archive_stops(self):
        wrong = dict(self.sha)
        wrong[study.LATENCY[0]] = "0" * 64
        with self.assertRaises(study.inventory.AuditError):
            study.run(self.dir.name, inputs=self.inputs, sha256=wrong)
        path = Path(self.dir.name) / study.COUNTS[0]
        path.write_bytes(path.read_bytes() + b"\0" * 512)
        with self.assertRaises(study.inventory.AuditError):
            study.run(self.dir.name, inputs=self.inputs, sha256=self.sha)

    def test_committed_result(self):
        reference = json.loads((ROOT / "experiments/h01_mate_test/reference.json").read_text(encoding="utf-8"))
        primary = reference["primary"]
        self.assertEqual((primary["trial"], primary["males_ranked"], primary["mate_points"], primary["reading"]),
                         ("trial1", 6, 4.0, "inconclusive"))
        self.assertAlmostEqual(primary["exact_tail_vs_one_third"], 73 / 729, places=6)
        self.assertEqual(study.reading(6, Fraction(4)), primary["reading"])
        self.assertEqual(reference["trials"]["trial2"]["points"], {"mate": 4.0, "familiar": 1.0, "unfamiliar": 1.0})
        self.assertEqual(reference["both_trials"]["mate_first_in_both"], 4)
        self.assertEqual(reference["latency_check"]["rows_used"], 11659)
        positions = {t: v["order_control"]["points_by_position_in_block"] for t, v in reference["trials"].items()}
        self.assertEqual(positions, {"trial1": {"1": 1.0, "2": 2.0, "3": 3.0}, "trial2": {"1": 4.0, "2": 0.0, "3": 2.0}})
        sums = {t: v["most_answers"]["answer_count_sum"] for t, v in reference["trials"].items()}
        self.assertEqual(sums, {"trial1": {"mate": 1031, "familiar": 178, "unfamiliar": 414},
                                "trial2": {"mate": 780, "familiar": 826, "unfamiliar": 727}})
        stack = {t: sum(sum(row["answers_with_latency"].values()) for row in v["per_male"]) for t, v in reference["trials"].items()}
        self.assertEqual(stack, {"trial1": 1162, "trial2": 1610})
        overlap = {t: sum(max(row["answer_count"], key=row["answer_count"].get) in row["first"] for row in v["per_male"])
                   for t, v in reference["trials"].items()}
        self.assertEqual(overlap, {"trial1": 5, "trial2": 4})
        mate_position = {row["id"]: [v["per_male"][i]["played_position"]["mate"] for v in reference["trials"].values()]
                         for i, row in enumerate(reference["trials"]["trial1"]["per_male"])}
        self.assertEqual({m: mate_position[m] for m in ("male2", "male8", "male9", "male11")},
                         {"male2": ["3", "1"], "male8": ["2", "1"], "male9": ["2", "1"], "male11": ["3", "3"]})
        self.assertAlmostEqual(reference["both_trials"]["exact_tail_vs_one_ninth"], 0.001899, places=6)
        for trial in reference["trials"].values():
            self.assertEqual(sum(trial["points"].values()), trial["males_ranked"])
            self.assertEqual(sum(row["mate_points"] for row in trial["per_male"]), trial["points"]["mate"])

    def test_pins_are_the_audited_files(self):
        columns = json.loads((ROOT / "experiments/h01_mate_audit/columns.json").read_text(encoding="utf-8"))
        for name, digest in study.SHA256.items():
            self.assertEqual(columns["files"][name]["sha256"], digest)
            self.assertEqual(columns["files"][name]["bytes"], study.INPUTS[name]["bytes"])


if __name__ == "__main__":
    unittest.main()
