"""Small synthetic H2 tests. No external files required."""

import unittest
from pathlib import Path
from unittest.mock import Mock

from experiments.h02_memory.run import audit, fisher_greater, load_trials


def panel(voice="A", kind="SO", label="Rewarded", distinct=4, interrupt=False):
    """The repeated rendition has a different filename on purpose."""
    file_type = "So" if kind == "SO" else "DC"
    renditions = [i % distinct + 1 for i in range(5)] + [6]
    return [
        {
            "Time": f"2020-01-01 09:00:0{i}", "Condition": "None", "Subject": "L",
            "Subject Sex": "F", "Stimulus Call Type": kind, "Stimulus Class": label,
            "Test Context": f"{file_type}vs{file_type}_1v1",
            "Stimulus Vocalizer": voice,
            "Stimulus File": f"{file_type}_Stim_{r}_{voice}_norm_{i}.wav",
            "Interrupt": str(interrupt if i == 5 else not interrupt),
        }
        for i, r in enumerate(renditions)
    ]


def final_day(subject, kind, table, condition="None"):
    """Final-day trials for one listener from [int. nonrew., int. rew., waited nonrew., waited rew.]."""
    file_type = "So" if kind == "SO" else "DC"
    context = "SovsSo_8v8_d2" if kind == "SO" else "DCvsDC_6v6_d2"
    outcomes = [(i // 2 == 0, "Rewarded" if i % 2 else "Nonrewarded")
                for i, count in enumerate(table) for _ in range(count)]
    return [
        {
            "Time": f"2020-02-01 09:{i:02}:00", "Condition": condition, "Subject": subject,
            "Subject Sex": "F", "Stimulus Call Type": kind, "Stimulus Class": label,
            "Test Context": context, "Stimulus Vocalizer": label,
            "Stimulus File": f"{file_type}_Stim_1_{label}_norm_0.wav", "Interrupt": str(interrupted),
        }
        for i, (interrupted, label) in enumerate(outcomes)
    ]


class MemoryTest(unittest.TestCase):
    def test_hash_verification(self):
        path = Mock(spec=Path)
        path.read_bytes.return_value = b"wrong file\n"
        with self.assertRaisesRegex(ValueError, "Git blob mismatch"):
            load_trials(path)

    def test_sort_copy_suffix_and_context_filter(self):
        rows = panel(interrupt=True)
        other = dict(rows[0], **{"Test Context": "SovsSo_1v1_S2", "Condition": "MonthLater"})
        result = audit([other] + rows[::-1], repeats=3)
        self.assertEqual(result["month_later"], {"listeners": 1, "trials": 1})
        self.assertEqual(result["initial_trials"], 6)
        self.assertEqual(result["filename_disagreements"], 1)
        self.assertEqual(result["prior_diversity"], {"4": 1})
        self.assertEqual(sum(r["interrupted"] for r in result["cells"]), 1)
        self.assertIsNone(result["equal_weight_effect"])
        self.assertEqual(result["listener_bootstrap"]["valid"], 0)

    def test_novel_sixth_and_exclusions(self):
        familiar = panel()
        familiar[-1]["Stimulus File"] = "So_Stim_2_A_norm_99.wav"
        rows = familiar + panel("B")[:5] + panel("C", distinct=3)
        result = audit(rows, repeats=0)
        self.assertEqual(result["panels"], 3)
        self.assertEqual(result["short_panels"], 1)
        self.assertEqual(result["novel_sixth"], 1)
        self.assertEqual(result["analyzed"], 0)

    def test_equal_weight_and_listener_bootstrap(self):
        # SO selectivity increases by 1. DC selectivity does not change.
        rows = []
        for kind in ("SO", "DC"):
            for label in ("Rewarded", "Nonrewarded"):
                for d in (4, 5):
                    y = kind == "SO" and label == "Nonrewarded" and d == 5
                    rows += panel(label + str(d), kind, label, d, y)
        rows += panel("extra", "DC", distinct=4)
        second = [dict(r, Subject="L2") for r in rows]
        result = audit(rows + second, repeats=25)
        self.assertEqual(result["effects"], {"SO": 1.0, "DC": 0.0})
        self.assertEqual(result["equal_weight_effect"], 0.5)
        self.assertEqual(result["listener_bootstrap"]["interval_95"], [0.5, 0.5])
        self.assertEqual(result["female_exclusions"], {"valid": 2, "range": [0.5, 0.5]})

    def test_stimulus_selection_exclusion_is_per_modality(self):
        """Invented listeners. Dropping one bird from songs leaves her distance calls in.

        Each dropped bird responds only in the modality she stays in, so a drop that
        reaches the other modality, or the wrong one, changes an effect.
        """
        def blocks(subject, interrupt_song, interrupt_dc):
            rows = []
            for kind, interrupt_kind in (("SO", interrupt_song), ("DC", interrupt_dc)):
                for label in ("Rewarded", "Nonrewarded"):
                    for distinct in (4, 5):
                        hit = interrupt_kind and label == "Nonrewarded" and distinct == 5
                        rows += [
                            dict(row, Subject=subject)
                            for row in panel(label + str(distinct) + subject, kind, label, distinct, hit)
                        ]
            return rows

        rows = (
            blocks("S", False, True)
            + blocks("D", True, False)
            + blocks("K", False, False)
        )
        primary = audit(rows, repeats=0)
        self.assertFalse(primary["stimulus_selection_exclusion"]["applied"])
        self.assertIsNone(primary["stimulus_selection_exclusion"]["equal_weight_effect"])
        self.assertEqual(primary["effects"], {"SO": 1 / 3, "DC": 1 / 3})
        self.assertAlmostEqual(primary["equal_weight_effect"], 1 / 3)

        excluded = audit(rows, repeats=25, drops={"SO": "S", "DC": "D"})
        block = excluded["stimulus_selection_exclusion"]
        self.assertTrue(block["applied"])
        self.assertEqual(block["song_subject"], "S")
        self.assertEqual(block["distance_call_subject"], "D")
        self.assertEqual(block["trials_removed"], {"SO": 4, "DC": 4})
        self.assertEqual(block["effects"], {"SO": 0.5, "DC": 0.5})
        self.assertEqual(block["equal_weight_effect"], 0.5)
        # The draws apply the same two drops. A leak, a swap or no drop at all
        # gives another count or another interval.
        self.assertEqual(block["listener_bootstrap"]["valid"], 22)
        low, high = block["listener_bootstrap"]["interval_95"]
        self.assertAlmostEqual(low, 1 / 6)
        self.assertAlmostEqual(high, 1.0)
        # The 20-listener-style average stays the primary result.
        self.assertEqual(excluded["effects"], primary["effects"])
        self.assertEqual(excluded["equal_weight_effect"], primary["equal_weight_effect"])

    def test_final_day_cohorts(self):
        """Invented listeners. S has no usable final song day, D no final distance-call day."""
        rows = (
            final_day("S", "DC", [8, 1, 2, 9])
            + final_day("S", "SO", [1, 0, 0, 1], condition="MonthLater")
            + final_day("D", "SO", [4, 0, 1, 4])
            + [dict(r, Subject="D") for r in panel("early", "DC")]
            + final_day("K", "SO", [8, 1, 2, 9])
            + final_day("K", "DC", [8, 1, 2, 9])
        )
        cohorts = audit(rows, repeats=0)["final_day_cohorts"]
        song, call = cohorts["SO"], cohorts["DC"]
        self.assertEqual(song["absent"], [{"listener": "S", "sex": "F"}])
        self.assertEqual(call["absent"], [{"listener": "D", "sex": "F"}])
        self.assertEqual((song["listeners"], call["listeners"]), (2, 2))
        # D has p = 5/126, below 0.05 but not below 0.05 / 2.
        self.assertEqual((song["significant"], call["significant"]), (1, 2))
        self.assertEqual((song["tables_with_zero"], call["tables_with_zero"]), (1, 0))
        # 0.5 in every cell: K 8.5 * 9.5 / (1.5 * 2.5), D 4.5 * 4.5 / (0.5 * 1.5).
        k, d = 80.75 / 3.75, 27.0
        center = (k * d) ** 0.5
        spread = (d / k) ** (0.5 ** 0.5)
        self.assertAlmostEqual(song["odds_ratio"]["mean"], center, places=5)
        self.assertAlmostEqual(song["odds_ratio"]["interval"][0], center / spread, places=5)
        self.assertAlmostEqual(song["odds_ratio"]["interval"][1], center * spread, places=5)
        # 0.5 only where a table has a zero: K stays 8 * 9 / (1 * 2).
        self.assertAlmostEqual(
            song["odds_ratio_zero_tables_only"]["mean"], (36 * d) ** 0.5, places=5)
        self.assertEqual(song["without_other_absentee"]["listeners"], 1)
        self.assertAlmostEqual(
            song["without_other_absentee"]["odds_ratio"]["mean"], k, places=5)
        empty = audit(panel(), repeats=0)["final_day_cohorts"]["SO"]
        self.assertEqual((empty["listeners"], empty["odds_ratio"]), (0, None))

    def test_one_sided_fisher(self):
        self.assertAlmostEqual(fisher_greater([3, 1, 1, 3]), 17 / 70)
        self.assertAlmostEqual(fisher_greater([1, 3, 3, 1]), 69 / 70)

    def test_class_change_raises(self):
        rows = panel()
        rows[-1]["Stimulus Class"] = "Nonrewarded"
        with self.assertRaisesRegex(ValueError, "stimulus class"):
            audit(rows, repeats=0)


if __name__ == "__main__":
    unittest.main()
