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


class ChorusTests(unittest.TestCase):
    def test_synthetic_counts_and_row_order(self):
        report = audit(EXAMPLE)
        self.assertEqual(report["potential_pairs"], {"in_band": 1, "out_of_band": 1, "none": 1})
        self.assertEqual(report["site_days_with_both_bands"], 1)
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
