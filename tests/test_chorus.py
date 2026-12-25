from io import StringIO
from pathlib import Path
import unittest

from experiments.h05_chorus import audit as chorus

EXAMPLE = Path(chorus.__file__).with_name("example.csv").read_text(encoding="utf-8")
BASE = (
    "B,0,2,2000,3000",
    "A,4,6,1500,3000",
    "A,9,12.5,1500,3000",
)


def fixture(*events):
    rows = ["SYNTHETIC,S1,d1,f1,18," + event for event in events]
    return "\n".join([chorus.FIELDS, *rows])


def audit(text):
    return chorus.audit(StringIO(text), "A", "B", "2000", "3000")


# One recording each. IN and OUT yield one matched pair in their condition and
# BOTH yields one of each. LONE has an eligible in-band ending and no second A
# bout to pair it with.
IN = ("B,0,2,2000,3000", "A,4,6,1500,3000", "C,5.85,6.1,2200,2700",
      "A,9,13,1500,3000", "C,10.85,11.1,2200,2700")
OUT = ("A,4,6,1500,3000", "C,5.85,6.1,2900,3900",
       "A,9,13,1500,3000", "C,10.85,11.1,2900,3900")
LONE = IN[:3]
BOTH = IN + ("B,13,14,2000,3000", "A,16,18,1500,3000", "C,17.85,18.1,2900,3900",
             "A,21,25,1500,3000", "C,22.85,23.1,2900,3900")


def survey(*files):
    """Build an input from (site, day, events) recordings."""
    rows = [f"SYNTHETIC,{site},{day},f{i},30,{event}"
            for i, (site, day, events) in enumerate(files) for event in events]
    return audit("\n".join([chorus.FIELDS, *rows]))


def count(sites, days, site_days):
    return {"sites": sites, "days": days, "site_days": site_days}


class ChorusTests(unittest.TestCase):
    def test_synthetic_counts_and_row_order(self):
        report = audit(EXAMPLE)
        self.assertEqual(report["potential_pairs"], {"in_band": 1, "out_of_band": 1, "none": 1})
        self.assertEqual(report["input_units"], count(1, 1, 1))
        self.assertEqual(report["both_bands"]["paired"], count(1, 1, 1))
        self.assertEqual(report["per_site"], [{
            "site": "S1", "days": 1, "files": 1,
            "eligible_ends": report["eligible_ends"],
            "potential_pairs": report["potential_pairs"]}])
        header, *rows = EXAMPLE.splitlines()
        self.assertEqual(report, audit("\n".join([header, *reversed(rows)])))

    def test_development_only(self):
        for park in ["ACAD", "KAWW", "HBEF", "unknown"]:
            with self.assertRaises(ValueError):
                audit(EXAMPLE.replace("SYNTHETIC", park))
        with self.assertRaises(ValueError):
            audit(EXAMPLE.replace("SYNTHETIC", "MABI", 1))
        self.assertEqual(audit(EXAMPLE.replace("SYNTHETIC", "MABI"))["park"], "MABI")

    def test_validation(self):
        for bad in [
            fixture(), fixture(*BASE, BASE[0]), fixture(*BASE, "A,7,8,1000,2000"),
            fixture(*BASE, "C,-1,1,1,2"), fixture(*BASE, "C,1,19,1,2"),
            fixture(*BASE, "C,1,3,nan,4"), fixture(*BASE, "C,1,2,3,3"),
            fixture(*BASE).replace("d1", "d2", 1),
        ]:
            with self.assertRaises(ValueError):
                audit(bad)
        with self.assertRaises(ValueError):
            chorus.audit(StringIO(EXAMPLE), "A", "B", "3000", "2000")

    def test_b_history_and_recording_edges(self):
        # The B annotation may end exactly at the start of the history window.
        valid = fixture(*BASE, "B,3,4,2000,3000")
        self.assertEqual(audit(valid)["potential_pairs"]["none"], 1)
        self.assertEqual(audit(valid.replace("B,3,4,", "B,3,4.01,"))["potential_pairs"]["none"], 0)
        self.assertEqual(audit(fixture(*BASE).replace("12.5", "12.49"))["potential_pairs"]["none"], 0)
        self.assertEqual(audit(fixture(*BASE).replace(",18,", ",12.5,"))["eligible_ends"]["none"], 1)

    def test_no_future_c_required_or_b_outcome_scored(self):
        ending = fixture(*BASE, "C,5.9,6,2000,3000", "C,10.9,11,2000,3000")
        extended = ending.replace("5.9,6,", "5.9,8,")
        self.assertEqual(audit(ending)["potential_pairs"]["in_band"], 1)
        self.assertEqual(audit(ending), audit(extended))
        self.assertEqual(audit(ending), audit(ending + "\nSYNTHETIC,S1,d1,f1,18,C,6,8,2200,2400"))
        # B at 12 s lies after the pseudo-anchor at 11 s. Exclude the late A
        # end from eligibility by clipping the complete recording to 12.5 s.
        short = ending.replace(",18,", ",12.5,")
        self.assertEqual(audit(short), audit(short + "\nSYNTHETIC,S1,d1,f1,12.5,B,12,12.4,1,2"))

    def test_c_ambiguity_and_identity(self):
        real = "C,5.85,6,2000,3000"
        control = "C,10.8,11,2000,3000"
        for other in ["D,5.8,5.9,2000,3000", "C,5.85,6.1,2000,3000"]:
            self.assertEqual(audit(fixture(*BASE, real, control, other))["eligible_ends"]["in_band"], 0)
        partial = fixture(*BASE, "C,5.9,6,2000,2300")
        self.assertEqual(audit(partial)["eligible_ends"]["none"], 1)
        different = fixture(*BASE, real, control.replace("C,", "D,"))
        self.assertEqual(audit(different)["potential_pairs"]["in_band"], 0)

    def test_never_match_across_files_or_reuse_control_bout(self):
        split = fixture(*BASE).replace("f1,18,A,9", "f2,18,A,9")
        self.assertEqual(audit(split)["potential_pairs"]["none"], 0)
        two_real = fixture("B,0,1,1,2", "A,1,3,2000,3000",
                           "A,5,7,2000,3000", "A,9,13,2000,3000")
        # Give each A start the same B recency.
        report = audit(two_real + "\nSYNTHETIC,S1,d1,f1,18,B,4,5,1,2\nSYNTHETIC,S1,d1,f1,18,B,8,9,1,2")
        self.assertEqual(report["potential_pairs"]["none"], 1)

    def test_one_site_ten_days_differs_from_ten_sites_one_day(self):
        # Both layouts hold ten site-days with pairs in both band conditions.
        # Only the second holds ten independent sites.
        deep = survey(*(("S1", f"d{i:02}", BOTH) for i in range(10)))
        wide = survey(*((f"S{i:02}", "d01", BOTH) for i in range(10)))
        self.assertEqual(deep["potential_pairs"], wide["potential_pairs"])
        self.assertEqual(deep["potential_pairs"]["in_band"], 10)
        for report, sites, days in ((deep, 1, 10), (wide, 10, 1)):
            self.assertEqual(report["input_units"], count(sites, days, 10))
            for name in ("eligible_units", "paired_units"):
                for group in ("in_band", "out_of_band"):
                    self.assertEqual(report[name][group], count(sites, days, 10))
            for name in ("eligible", "paired"):
                self.assertEqual(report["both_bands"][name], count(sites, days, 10))
            self.assertEqual(len(report["per_site"]), sites)
            self.assertEqual(sum(s["potential_pairs"]["in_band"] for s in report["per_site"]), 10)
        self.assertEqual(deep["per_site"][0]["days"], 10)
        self.assertEqual([s["site"] for s in wide["per_site"]], [f"S{i:02}" for i in range(10)])

    def test_mixed_sites_days_and_unpaired_endings(self):
        # X meets both bands on different days. Y has one condition. Z has an
        # in-band ending that never finds a control. d1 is one day at every site.
        # W comes last in the input, sorts first and has no eligible ending.
        report = survey(("X", "d1", IN), ("X", "d2", OUT), ("Y", "d1", IN),
                        ("Z", "d1", LONE), ("Z", "d3", OUT), ("Y", "d1", LONE),
                        ("W", "d1", ("B,0,2,2000,3000",)))
        self.assertEqual(report["files"], 7)
        self.assertEqual(report["input_units"], count(4, 3, 6))
        self.assertEqual(report["eligible_ends"]["in_band"], 4)
        self.assertEqual(report["potential_pairs"], {"in_band": 2, "out_of_band": 2, "none": 0})
        self.assertEqual(report["eligible_units"]["in_band"], count(3, 1, 3))
        self.assertEqual(report["paired_units"]["in_band"], count(2, 1, 2))
        self.assertEqual(report["paired_units"]["out_of_band"], count(2, 2, 2))
        self.assertEqual(report["paired_units"]["none"], count(0, 0, 0))
        # No day or site-day holds both conditions. Sites X and Z do by ending, only X by pair.
        self.assertEqual(report["both_bands"], {"eligible": count(2, 0, 0),
                                                "paired": count(1, 0, 0)})
        self.assertEqual([(s["site"], s["days"], s["files"]) for s in report["per_site"]],
                         [("W", 1, 1), ("X", 2, 2), ("Y", 1, 2), ("Z", 2, 2)])
        w, _, y, _ = report["per_site"]
        for name in ("eligible_ends", "potential_pairs"):
            self.assertEqual(w[name], dict.fromkeys(chorus.GROUPS, 0))
        self.assertEqual((y["eligible_ends"]["in_band"], y["potential_pairs"]["in_band"]), (2, 1))
        self.assertEqual(y["potential_pairs"]["out_of_band"], 0)

    def test_a_day_holds_both_bands_through_two_sites(self):
        # d1 has in-band pairs at P and out-of-band pairs at Q. No site or
        # site-day holds both conditions.
        report = survey(("P", "d1", IN), ("Q", "d1", OUT))
        for name in ("eligible", "paired"):
            self.assertEqual(report["both_bands"][name], count(0, 1, 0))
