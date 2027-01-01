"""Checks for the A10 cross-listener script on invented names and scores. Software only."""

import copy
import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "experiments" / "h01_stimulus_names"))
import cross  # noqa: E402

# listener -> (mate, familiar, unfamiliar); every female is heard by three males
DESIGN = {"male1": ("1", "2", "3"), "male2": ("2", "3", "4"), "male3": ("3", "4", "5"),
          "male4": ("4", "5", "6"), "male5": ("5", "6", "1"), "male6": ("6", "1", "2")}
CODES = ("m", "f", "uf")
ROLES = ("mate", "familiar", "unfamiliar")


def listing(design=DESIGN, calls=("stack", "tet"), extra=()):
    members = []
    for male, females in design.items():
        members.append({"path": male, "bytes": 0, "type": "directory"})
        for code, female in zip(CODES, females):
            for call in calls:
                for i in (1, 2, 3):
                    members.append({"path": f"{male}/{code}_fem{female}_{call}_{i}.wav", "bytes": 1000 + int(female) * 10 + i, "type": "file"})
    members += [{"path": p, "bytes": 5, "type": "file"} for p in extra]
    return {"archives": {"all.tar": {"members": members}}, "text": {"help.txt": "code"}}


def scores(order, flip=None):
    """Mean latencies that follow a fixed order of females; `flip` names males who put the mate first instead."""
    out = {"trials": {}}
    for trial in cross.TRIALS:
        rows = []
        for male, females in DESIGN.items():
            means = {role: 0.3 + 0.1 * order.index(f) for role, f in zip(ROLES, females)}
            if flip and male in flip.get(trial, ()):
                means["mate"] = 0.1
            rows.append({"id": male, "mean_latency": means})
        out["trials"][trial] = {"per_male": rows}
    return out


ORDER = ["2", "4", "6", "1", "3", "5"]


class Names(unittest.TestCase):
    def test_parse_applies_the_code_and_reports_the_rest(self):
        extra = ("male1/notes.dbmpio", "male1/f_mal2_stack_1.wav", "male1/x_fem2_stack_1.wav", "male1/stack.wav",
                 "female9/m_mal9_stack_1.wav", "female9/sub/original_files/uf_mal2_tet_A.wav", "female9/sub/cluswav/tet.wav")
        stimuli, unparsed = cross.parse(listing(extra=extra))
        self.assertEqual(len([s for s in stimuli if s["listener_sex"] == "male"]), 6 * 3 * 2 * 3)
        self.assertEqual(len([s for s in stimuli if s["listener_sex"] == "female"]), 2)
        self.assertEqual(sorted(u.split("::")[1] for u in unparsed),
                         ["female9/sub/cluswav/tet.wav", "male1/f_mal2_stack_1.wav", "male1/stack.wav", "male1/x_fem2_stack_1.wav"])
        one = next(s for s in stimuli if s["listener"] == "male5" and s["role"] == "unfamiliar" and s["call"] == "stack")
        self.assertEqual((one["source"], one["id"]), ("female1", "1"))

    def test_conditions_pass_on_a_complete_design(self):
        result = cross.build(listing(), scores(ORDER))
        self.assertEqual(set(result["conditions_post_hoc"].values()), {"pass"})
        self.assertEqual(result["stack_sources"]["male5"], {"mate": "female5", "familiar": "female6", "unfamiliar": "female1"})
        self.assertTrue(all(v["same_ids_and_sizes_for_all"] and v["listeners"] == 3 for v in result["stack_exemplars"].values()))

    def test_conditions_fail_on_faults(self):
        extra = cross.build(listing(extra=("male2/stack.wav",)), scores(ORDER))["conditions_post_hoc"]
        self.assertEqual((extra["2_one_rule_parses_every_audio_member"], extra["2_for_male_listener_folders"]), ("fail", "fail"))
        outside = cross.build(listing(extra=("female9/sub/tet.wav",)), scores(ORDER))["conditions_post_hoc"]
        self.assertEqual((outside["2_one_rule_parses_every_audio_member"], outside["2_for_male_listener_folders"]), ("fail", "pass"))
        short = listing()
        short["archives"]["all.tar"]["members"] = [m for m in short["archives"]["all.tar"]["members"] if m["path"] != "male3/f_fem4_tet_2.wav"]
        self.assertEqual(cross.build(short, scores(ORDER))["conditions_post_hoc"]["5_constant_files_per_source_and_call"], "fail")
        two = listing(extra=("male1/f_fem6_stack_1.wav", "male1/f_fem6_stack_2.wav", "male1/f_fem6_stack_3.wav"))
        self.assertEqual(cross.build(two, scores(ORDER))["conditions_post_hoc"]["4_three_sources_for_each_male"], "fail")
        wrong = dict(DESIGN, male1=("2", "1", "3"))
        self.assertEqual(cross.build(listing(wrong), scores(ORDER))["conditions_post_hoc"]["4_three_sources_for_each_male"], "fail")
        fewer = {k: v for k, v in DESIGN.items() if k != "male6"}
        self.assertEqual(cross.build(listing(fewer), scores(ORDER))["conditions_post_hoc"]["4_three_sources_for_each_male"], "fail")

    def test_changed_exemplars_and_other_sources_are_reported(self):
        data = listing()
        for m in data["archives"]["all.tar"]["members"]:
            if m["path"] == "male5/uf_fem1_stack_2.wav":
                m["bytes"] += 1
            if m["path"].startswith("male2/f_fem3_tet_"):
                m["path"] = m["path"].replace("fem3", "fem6")
        result = cross.build(data, scores(ORDER))
        self.assertFalse(result["stack_exemplars"]["female1"]["same_ids_and_sizes_for_all"])
        self.assertTrue(result["stack_exemplars"]["female2"]["same_ids_and_sizes_for_all"])
        self.assertEqual(result["sources_that_differ_for_other_call_types"], {"male2": {"familiar": {"tet": "female6"}}})


class Table(unittest.TestCase):
    def test_rank_and_ties(self):
        self.assertEqual(cross.rank({"mate": 0.2, "familiar": 0.4, "unfamiliar": 0.3}), {"mate": 1, "familiar": 3, "unfamiliar": 2})
        self.assertEqual(cross.rank({"mate": 0.2, "familiar": 0.2, "unfamiliar": 0.3}), {"mate": 1, "familiar": 1, "unfamiliar": 3})

    def test_table_follows_a_fixed_order_of_recordings(self):
        result = cross.build(listing(), scores(ORDER))
        rows = result["table"]["female2"]
        self.assertEqual([(r["listener"], r["role"], r["trial1"]["rank"]) for r in rows],
                         [("male2", "mate", 1), ("male1", "familiar", 1), ("male6", "unfamiliar", 1)])
        summary = result["summary"]["trial1"]
        self.assertEqual((summary["mate_pairs"], summary["other_pairs"]), (6, 12))
        self.assertEqual(summary["mate_fastest"] + summary["other_fastest"], 6)
        self.assertEqual(summary["fastest_for_all_her_listeners"], 1)
        self.assertEqual(summary["females_with_two_or_more_listeners"], 6)

    def test_mates_only(self):
        every = {t: list(DESIGN) for t in cross.TRIALS}
        summary = cross.build(listing(), scores(ORDER, flip=every))["summary"]["trial2"]
        self.assertEqual((summary["mate_fastest"], summary["other_fastest"], summary["fastest_for_mate_only"],
                          summary["fastest_for_all_her_listeners"], summary["fastest_for_none"]), (6, 0, 6, 0, 0))


class RecordingOrder(unittest.TestCase):
    def test_a_fixed_order_is_recovered_and_carries_over(self):
        fit = cross.build(listing(), scores(ORDER))["recording_order"]["fits"]["fit_trial1_read_trial2"]
        self.assertEqual(fit["pairs_reproduced_where_fitted"], 18)
        self.assertEqual(fit["pairs_reproduced_in_other_trial"], {"min": 18, "max": 18})
        self.assertEqual(fit["fastest_female_predicted_in_other_trial"], {"min": 6, "max": 6, "males": 6})
        self.assertEqual(fit["of_those_mate_faster_in_other_trial"]["max"], 0)
        self.assertGreaterEqual(fit["pairs_where_order_puts_another_female_before_the_mate"]["min"], 1)

    def test_mate_effect_in_the_other_trial_shows_in_the_clashing_pairs(self):
        flip = {"trial2": list(DESIGN)}
        fit = cross.build(listing(), scores(ORDER, flip=flip))["recording_order"]["fits"]["fit_trial1_read_trial2"]
        self.assertEqual(fit["pairs_reproduced_where_fitted"], 18)
        clash = fit["pairs_where_order_puts_another_female_before_the_mate"]
        self.assertEqual(fit["of_those_mate_faster_in_other_trial"], clash)
        self.assertLess(fit["pairs_reproduced_in_other_trial"]["max"], 18)

    def test_agree_counts_pairs(self):
        self.assertEqual(cross.agree(("a", "b", "c", "d"), ["a", "c", "d"]), 3)
        self.assertEqual(cross.agree(("a", "b", "c", "d"), ["d", "c", "a"]), 0)
        self.assertEqual(cross.agree(("a", "b", "c", "d"), ["c", "a", "d"]), 2)

    def test_chance_reference_is_seeded(self):
        one = cross.build(listing(), scores(ORDER), simulations=20)["recording_order"]["chance_reference"]
        two = cross.build(listing(), scores(ORDER), simulations=20)["recording_order"]["chance_reference"]
        self.assertEqual(one, two)
        self.assertLess(one["share_with_fit_at_least_as_good"]["fit_trial1_read_trial2"], 0.5)
        self.assertNotIn("chance_reference", cross.build(listing(), scores(ORDER))["recording_order"])


class Committed(unittest.TestCase):
    def test_committed_table_is_what_the_script_gives(self):
        folder = ROOT / "experiments" / "h01_stimulus_names"
        nested = json.loads((folder / "nested.json").read_text(encoding="utf-8"))
        stored = json.loads((folder / "cross.json").read_text(encoding="utf-8"))
        scored = json.loads((ROOT / "experiments/h01_mate_test/reference.json").read_text(encoding="utf-8"))
        fresh = cross.build(copy.deepcopy(nested), scored, simulations=0)
        expected = copy.deepcopy(stored)
        expected["recording_order"].pop("chance_reference")
        self.assertEqual(json.loads(json.dumps(fresh)), expected)
        self.assertEqual(stored["conditions_post_hoc"]["4_three_sources_for_each_male"], "pass")
        self.assertEqual(stored["conditions_post_hoc"]["2_one_rule_parses_every_audio_member"], "fail")
        self.assertEqual(stored["audio_members"]["unparsed_in_male_folders"], 0)
        self.assertEqual(stored["stack_sources"]["male8"], {"mate": "female8", "familiar": "female11", "unfamiliar": "female1"})
        self.assertEqual(stored["summary"]["trial1"]["fastest_for_all_her_listeners"], 0)
        self.assertEqual(stored["recording_order"]["fits"]["fit_trial1_read_trial2"]["pairs_reproduced_where_fitted"], 17)
        frozen = json.loads((folder / "reference.json").read_text(encoding="utf-8"))
        self.assertEqual(frozen["counts"]["by_extension"], {".tar": 6, ".txt": 1})
        self.assertEqual(nested["file"], frozen["file"])


if __name__ == "__main__":
    unittest.main()
