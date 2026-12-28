"""Small synthetic H2 tests. No external files required."""

import unittest
from pathlib import Path
from unittest.mock import Mock

from experiments.h02_memory.run import audit, load_trials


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
        """Invented listeners. Dropping one bird from songs leaves her distance calls in."""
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
            blocks("S", True, True)
            + blocks("D", False, True)
            + blocks("K", False, False)
        )
        primary = audit(rows, repeats=0)
        self.assertFalse(primary["stimulus_selection_exclusion"]["applied"])
        self.assertIsNone(primary["stimulus_selection_exclusion"]["equal_weight_effect"])
        self.assertEqual(primary["effects"], {"SO": 1 / 3, "DC": 2 / 3})
        self.assertEqual(primary["equal_weight_effect"], 0.5)

        excluded = audit(rows, repeats=0, drops={"SO": "S", "DC": "D"})
        block = excluded["stimulus_selection_exclusion"]
        self.assertTrue(block["applied"])
        self.assertEqual(block["song_subject"], "S")
        self.assertEqual(block["distance_call_subject"], "D")
        self.assertEqual(block["trials_removed"], {"SO": 4, "DC": 4})
        self.assertEqual(block["effects"], {"SO": 0.0, "DC": 0.5})
        self.assertEqual(block["equal_weight_effect"], 0.25)
        self.assertEqual(block["listener_bootstrap"]["valid"], 0)
        self.assertIsNone(block["listener_bootstrap"]["interval_95"])
        # The 20-listener-style average stays the primary result.
        self.assertEqual(excluded["effects"], primary["effects"])
        self.assertEqual(excluded["equal_weight_effect"], primary["equal_weight_effect"])

    def test_class_change_raises(self):
        rows = panel()
        rows[-1]["Stimulus Class"] = "Nonrewarded"
        with self.assertRaisesRegex(ValueError, "stimulus class"):
            audit(rows, repeats=0)


if __name__ == "__main__":
    unittest.main()
