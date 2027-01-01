"""Checks for the A09 scripts on invented archives, plus the committed S02 counts the report quotes."""

import copy
import hashlib
import io
import json
import sys
import tarfile
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "experiments" / "h01_mate_audit"))
import inventory as audit  # noqa: E402

SENTINEL = "987654.321"
MALES = ["bird1", "bird2", "bird3", "bird4", "bird5", "bird6"]
ROLES = {"listener": "bird", "sex": None, "familiarity": "fam", "call_type": "calltype", "trial": "trial",
         "series": None, "order": "playback_order", "audience": "audience", "stimulus": None}


def latency_rows(drop=()):
    rows = ["bird\tfam\tcalltype\ttrial\tplayback_order\taudience\tlatency"]
    for bird in MALES:
        for trial in ("A", "B"):
            order = 0
            for call in ("stack", "tet", "distance"):
                for fam in ("m", "f", "uf"):
                    order += 1
                    if (bird, trial, call, fam) in drop:
                        continue
                    for _ in range(3):  # several answers in a series
                        rows.append(f"{bird}\t{fam}\t{call}\t{trial}\t{order}\taud1\t{SENTINEL}")
    return "\n".join(rows) + "\n"


def count_rows():
    rows = ["bird,fam,calltype,trial,playback_order,audience,n_answers"]
    for bird in MALES:
        for trial in ("A", "B"):
            order = 0
            for call in ("stack", "tet", "distance"):
                for fam in ("m", "f", "uf"):
                    order += 1
                    rows.append(f"{bird},{fam},{call},{trial},{order},aud1,{SENTINEL}")
    return "\n".join(rows) + "\n"


def tar_bytes(members, link=False):
    buffer = io.BytesIO()
    with tarfile.open(fileobj=buffer, mode="w") as tar:
        for name, text in members.items():
            data = text.encode("utf-8")
            info = tarfile.TarInfo(name)
            info.size = len(data)
            tar.addfile(info, io.BytesIO(data))
        if link:
            info = tarfile.TarInfo("link")
            info.type = tarfile.SYMTYPE
            info.linkname = "/etc/hosts"
            tar.addfile(info)
    return buffer.getvalue()


class Fixture:
    """An invented pair of archives, with the pins and columns file that fit them."""

    def __init__(self, latency=None, first30=True, counts=True, link=False, extra=None):
        self.dir = tempfile.TemporaryDirectory()
        members = {"latencies/males_whole.txt": latency if latency is not None else latency_rows()}
        if first30:
            members["latencies/males_first30.txt"] = latency_rows()
        members.update(extra or {})
        archives = {"lat.tar": tar_bytes(members, link=link)}
        if counts:
            archives["n.tar"] = tar_bytes({"males_whole_n.csv": count_rows()})
        self.inputs, files = {}, {}
        for name, raw in archives.items():
            (Path(self.dir.name) / name).write_bytes(raw)
            self.inputs[name] = {"bytes": len(raw), "md5": hashlib.md5(raw).hexdigest()}
            files[name] = {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}
        lat_cols = {"bird": "design", "fam": "design", "calltype": "design", "trial": "design",
                    "playback_order": "design", "audience": "design", "latency": "outcome"}
        tables = {"lat.tar::latencies/males_whole.txt": {"scope": "whole", "measure": "latency", "listener_sex": "male",
                                                         "columns": dict(lat_cols), "roles": dict(ROLES)}}
        if first30:
            tables["lat.tar::latencies/males_first30.txt"] = {"scope": "first30", "measure": "latency", "listener_sex": "male",
                                                             "columns": dict(lat_cols), "roles": dict(ROLES)}
        if counts:
            n_cols = dict(lat_cols)
            del n_cols["latency"]
            n_cols["n_answers"] = "outcome"
            tables["n.tar::males_whole_n.csv"] = {"scope": "whole", "measure": "n_answers", "listener_sex": "male",
                                                  "columns": n_cols, "roles": dict(ROLES)}
        self.config = {"files": files, "tables": tables}

    def audit(self, config=None):
        return audit.run_audit(self.dir.name, config or self.config, inputs=self.inputs)

    def inventory(self):
        return audit.run_inventory(self.dir.name, inputs=self.inputs)


class MateAudit(unittest.TestCase):
    def make(self, **kwargs):
        fixture = Fixture(**kwargs)
        self.addCleanup(fixture.dir.cleanup)
        return fixture

    def test_clean_design_is_go(self):
        result = self.make().audit()
        self.assertEqual(result["verdict"], "go", result["conditions"])
        self.assertEqual(result["males_complete_for_stack"], {"complete_trial_A": 6, "complete_trial_B": 6, "complete_both": 6})
        self.assertEqual(result["silence_coding"], "latency cell absent while the answer-count table has the series")
        self.assertEqual(result["latency_cells_absent_but_counted"], 0)

    def test_silent_series_are_counted_from_the_count_table(self):
        drop = {("bird1", "A", "tet", "uf")}
        result = self.make(latency=latency_rows(drop)).audit()
        self.assertEqual(result["verdict"], "go")
        self.assertEqual(result["latency_cells_absent_but_counted"], 1)

    def test_four_complete_males_is_no_go(self):
        drop = {("bird1", "A", "stack", "m"), ("bird2", "A", "stack", "uf")}
        result = self.make(latency=latency_rows(drop)).audit()
        self.assertEqual(result["males_complete_for_stack"]["complete_trial_A"], 4)
        self.assertEqual(result["males_complete_for_stack"]["complete_trial_B"], 6)
        self.assertEqual(result["males_complete_for_stack"]["complete_both"], 4)
        self.assertEqual(result["conditions"]["6_coverage"], "fail")
        self.assertEqual(result["verdict"], "no-go")

    def test_five_complete_males_is_go(self):
        result = self.make(latency=latency_rows({("bird1", "A", "stack", "m")})).audit()
        self.assertEqual(result["males_complete_for_stack"]["complete_trial_A"], 5)
        self.assertEqual(result["verdict"], "go")

    def test_no_listener_column_fails_condition_3(self):
        fixture = self.make()
        config = copy.deepcopy(fixture.config)
        config["tables"]["lat.tar::latencies/males_whole.txt"]["roles"]["listener"] = None
        result = fixture.audit(config)
        self.assertEqual(result["conditions"]["3_key_columns_present"], "fail")
        self.assertEqual(result["verdict"], "no-go")

    def test_undocumented_labels_fail_condition_3(self):
        text = latency_rows().replace("\tuf\t", "\tgroupX\t")
        result = self.make(latency=text).audit()
        self.assertEqual(result["conditions"]["3_key_columns_present"], "fail")
        table = result["tables"]["lat.tar::latencies/males_whole.txt"]
        self.assertEqual(table["labels"]["unmapped"], {"familiarity": ["groupX"]})

    def test_no_stack_calls_fails_condition_3(self):
        result = self.make(latency=latency_rows().replace("\tstack\t", "\tkackle\t")).audit()
        self.assertEqual(result["conditions"]["3_key_columns_present"], "fail")

    def test_more_listeners_than_the_methods_fails_condition_4(self):
        text = latency_rows() + "".join(f"bird{n}\tm\tstack\tA\t1\taud1\t{SENTINEL}\n" for n in range(7, 9))
        result = self.make(latency=text, counts=False).audit()
        self.assertEqual(result["conditions"]["4_listeners_link_trials"], "fail")

    def test_listeners_not_linked_across_trials_fails_condition_4(self):
        lines = latency_rows().splitlines()
        first, second = ("bird1\t", "bird2\t", "bird3\t"), ("bird4\t", "bird5\t", "bird6\t")
        kept = [lines[0]] + [line for line in lines[1:]
                             if (line.startswith(first) and "\tA\t" in line) or (line.startswith(second) and "\tB\t" in line)]
        result = self.make(latency="\n".join(kept) + "\n", counts=False).audit()
        table = result["tables"]["lat.tar::latencies/males_whole.txt"]
        self.assertEqual(table["stack"]["male"]["listeners"], 6)
        self.assertEqual(table["stack"]["male"]["listeners_in_both_trials"], 0)
        self.assertEqual(result["conditions"]["4_listeners_link_trials"], "fail")

    def test_without_a_count_table_silence_is_not_identifiable(self):
        result = self.make(counts=False).audit()
        self.assertEqual(result["conditions"]["5_silence_identifiable"], "fail")
        self.assertEqual(result["verdict"], "no-go")

    def test_count_table_that_lacks_a_latency_cell_does_not_identify_silence(self):
        fixture = self.make()
        path = Path(fixture.dir.name) / "n.tar"
        kept = [line for line in count_rows().splitlines() if not line.startswith("bird1,uf,tet,A,")]
        raw = tar_bytes({"males_whole_n.csv": "\n".join(kept) + "\n"})
        path.write_bytes(raw)
        fixture.inputs["n.tar"] = {"bytes": len(raw), "md5": hashlib.md5(raw).hexdigest()}
        fixture.config["files"]["n.tar"] = {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}
        result = fixture.audit()
        self.assertEqual(result["conditions"]["5_silence_identifiable"], "fail")
        self.assertEqual(result["verdict"], "no-go")

    def test_two_whole_series_tables_fail_condition_2(self):
        fixture = self.make()
        config = copy.deepcopy(fixture.config)
        config["tables"]["lat.tar::latencies/males_first30.txt"]["scope"] = "whole"
        result = fixture.audit(config)
        self.assertEqual(result["conditions"]["2_whole_series_latency_table_for_males"], "fail")

    def test_changed_input_is_no_go_before_anything_is_read(self):
        fixture = self.make()
        path = Path(fixture.dir.name) / "lat.tar"
        path.write_bytes(path.read_bytes() + b"\0" * 512)
        result = fixture.audit()
        self.assertEqual(result["conditions"]["1_inputs_match_pins"], "fail")
        self.assertNotIn("tables", result)

    def test_stops(self):
        fixture = self.make()
        config = copy.deepcopy(fixture.config)
        del config["tables"]["lat.tar::latencies/males_whole.txt"]["columns"]["latency"]
        with self.assertRaises(audit.AuditError):
            fixture.audit(config)
        config = copy.deepcopy(fixture.config)
        config["tables"]["lat.tar::latencies/males_whole.txt"]["roles"]["listener"] = "latency"
        with self.assertRaises(audit.AuditError):
            fixture.audit(config)
        config = copy.deepcopy(fixture.config)
        del config["tables"]["lat.tar::latencies/males_first30.txt"]
        with self.assertRaises(audit.AuditError):
            fixture.audit(config)
        config = copy.deepcopy(fixture.config)
        config["files"]["lat.tar"]["sha256"] = "0" * 64
        with self.assertRaises(audit.AuditError):
            fixture.audit(config)
        with self.assertRaises(audit.AuditError):
            self.make(link=True).inventory()

    def test_numeric_first_row_prints_no_cell(self):
        text = f"{SENTINEL}\t2.5\t3\n" + "\n".join(f"{SENTINEL}\t{SENTINEL}\t3" for _ in range(5)) + "\n"
        fixture = self.make(extra={"odd.txt": text})
        entry = [m for m in fixture.inventory()["members"] if m["table"].endswith("odd.txt")][0]
        self.assertIn("header not identifiable", entry["flags"])
        self.assertNotIn(SENTINEL, json.dumps(entry))
        with self.assertRaises(audit.AuditError):
            fixture.audit()
        config = copy.deepcopy(fixture.config)
        config["tables"]["lat.tar::odd.txt"] = {"scope": "other", "measure": "other", "listener_sex": "unknown",
                                                "columns": None, "roles": None}
        result = fixture.audit(config)
        self.assertEqual(result["tables"]["lat.tar::odd.txt"]["not_read"], "header not identifiable")
        self.assertEqual(result["verdict"], "go")
        self.assertNotIn(SENTINEL, audit.dump(result))

    def test_female_cells_do_not_enter_the_silence_check(self):
        text = latency_rows().replace("bird\tfam", "bird\tsex\tfam", 1)
        lines = text.splitlines()
        body = [line.replace("\t", "\tm\t", 1) for line in lines[1:]]
        body += [line.replace("bird", "hen", 1).replace("\tm\t", "\tf\t", 1) for line in body]
        fixture = self.make(latency="\n".join([lines[0]] + body) + "\n", first30=False)
        config = copy.deepcopy(fixture.config)
        spec = config["tables"]["lat.tar::latencies/males_whole.txt"]
        spec["listener_sex"] = "column"
        spec["columns"]["sex"] = "design"
        spec["roles"]["sex"] = "sex"
        result = fixture.audit(config)
        table = result["tables"]["lat.tar::latencies/males_whole.txt"]
        self.assertEqual(table["stack"]["female"]["complete_trial_A"], 6)
        self.assertEqual(result["verdict"], "go", result["conditions"])

    def test_row_names_are_recognized(self):
        short = "a b c\n1 x y z\n2 x y z\n"
        table = audit.parse_table(short)
        self.assertEqual(table["header"], ["(row names)", "a", "b", "c"])
        blank = '"","a","b"\n"1","x","y"\n"2","x","y"\n'
        self.assertEqual(audit.parse_table(blank)["header"], ["(row names)", "a", "b"])

    def test_outcome_values_never_reach_the_output(self):
        fixture = self.make(latency=latency_rows({("bird1", "A", "tet", "uf")}))
        for result in (fixture.inventory(), fixture.audit()):
            self.assertNotIn(SENTINEL, audit.dump(result))
            self.assertNotIn("987654", audit.dump(result))

    def test_other_member_kinds_are_listed_not_read(self):
        fixture = self.make(extra={"notes.bin": "\x00\x01" + SENTINEL, "README.txt": "Invented note about the files."})
        kinds = {m["table"].split("::")[1]: m for m in fixture.inventory()["members"]}
        self.assertEqual(kinds["notes.bin"]["kind"], "binary")
        self.assertEqual(kinds["README.txt"]["documentation"], "Invented note about the files.")
        self.assertNotIn(SENTINEL, audit.dump(fixture.inventory()))

    def test_post_hoc_adds_only_the_two_trial_labels(self):
        import post_hoc
        text = latency_rows().replace("\tA\t", "\ttrial1\t").replace("\tB\t", "\ttrial2\t")
        fixture = self.make(latency=text, first30=False)
        frozen = fixture.audit()
        self.assertEqual(frozen["conditions"]["3_key_columns_present"], "fail")
        self.assertEqual(frozen["verdict"], "no-go")
        later = post_hoc.run(fixture.dir.name, fixture.config, inputs=fixture.inputs)
        self.assertEqual(later["reading_post_hoc"], "go")
        self.assertEqual(later["males_complete_for_stack"]["complete_both"], 6)
        self.assertNotIn(SENTINEL, audit.dump(later))
        self.assertNotIn("trial1", audit.TRIAL["A"])
        other = self.make(latency=latency_rows().replace("\tA\t", "\tfirst\t"), first30=False)
        self.assertEqual(post_hoc.run(other.dir.name, other.config, inputs=other.inputs)["reading_post_hoc"], "no-go")

    @staticmethod
    def complete(stack):
        male = stack["male"]
        return male["complete_trial_A"], male["complete_trial_B"], male["complete_both"]

    def test_committed_results(self):
        folder = ROOT / "experiments" / "h01_mate_audit"
        reference = json.loads((folder / "reference.json").read_text(encoding="utf-8"))
        self.assertEqual(reference["verdict"], "no-go")
        self.assertEqual(reference["conditions"]["3_key_columns_present"], "fail")
        decisive = reference["tables"]["m_f_latencies_data.tar::latency_males_tot.csv"]
        self.assertEqual(decisive["labels"]["unmapped"], {"trial": ["trial1", "trial2"]})
        mapped = {name.split("::")[1]: table["cells"] for name, table in reference["tables"].items() if table.get("cells")}
        self.assertEqual(mapped, {"ncalls_male_female.csv": 396})
        later = json.loads((folder / "post_hoc.json").read_text(encoding="utf-8"))
        self.assertEqual(later["reading_post_hoc"], "go")
        self.assertEqual(later["males_complete_for_stack"], {"complete_trial_A": 6, "complete_trial_B": 6, "complete_both": 6})
        self.assertEqual(later["latency_cells_absent_but_counted"], 12)
        quiet = json.loads((folder / "silence.json").read_text(encoding="utf-8"))
        self.assertEqual(quiet["male_series_in_count_table"], 180)
        self.assertEqual(quiet["with_latency_rows"]["series"], 168)
        self.assertEqual(quiet["without_latency_rows"]["count_state"],
                         {"count_missing": 4, "count_positive": 1, "count_zero": 7})
        self.assertEqual(quiet, {
            "audience": {"values_per_male": [2], "values_per_male_and_trial": [1]},
            "male_series_in_count_table": 180,
            "male_series_per_listener_and_trial": [15],
            "pb_cluster": {"distinct_for_males": 15, "each_is_one_call_type_and_familiarity": True},
            "post_hoc": "silence coding and design checks; series counts only",
            "run": "A09",
            "with_latency_rows": {"count_state": {"count_positive": 168}, "series": 168},
            "without_latency_rows": {
                "by_call_type": {"hat": 5, "kackle": 5, "tet": 2},
                "by_familiarity": {"familiar": 6, "mate": 4, "unfamiliar": 2},
                "by_trial": {"1": 6, "2": 6},
                "count_missing_and_order_missing": 4,
                "count_state": {"count_missing": 4, "count_positive": 1, "count_zero": 7},
                "males_affected": 5,
                "series": 12,
            },
        })
        cells = {name.split("::")[1]: table["cells"] for name, table in later["tables"].items()}
        self.assertEqual({k: cells[k] for k in ("latency_males_tot.csv", "latency_males_first30calls.csv", "m_answers_last30.csv",
                                                "latency_females_tot.csv", "latency_females_first30calls.csv", "f_answers_last30.csv")},
                         {"latency_males_tot.csv": 168, "latency_males_first30calls.csv": 131, "m_answers_last30.csv": 129,
                          "latency_females_tot.csv": 190, "latency_females_first30calls.csv": 147, "f_answers_last30.csv": 150})
        stack = {name.split("::")[1]: table["stack"] for name, table in later["tables"].items()}
        self.assertEqual(self.complete(stack["latency_males_tot.csv"]), (6, 6, 6))
        self.assertEqual(self.complete(stack["latency_males_first30calls.csv"]), (2, 5, 2))
        self.assertEqual(self.complete(stack["m_answers_last30.csv"]), (2, 6, 2))
        columns = json.loads((folder / "columns.json").read_text(encoding="utf-8"))
        self.assertEqual({name: pin["bytes"] for name, pin in columns["files"].items()},
                         {name: pin["bytes"] for name, pin in audit.INPUTS.items()})
        for spec in columns["tables"].values():
            self.assertNotIn("latency", [c for c, kind in spec["columns"].items() if kind == "design"])

    def test_silence_counts_series_states(self):
        import silence
        latency = latency_rows().replace("\tA\t", "\ttrial1\t").replace("\tB\t", "\ttrial2\t")
        fixture = self.make(latency=latency, first30=False)
        files, problems, archives = audit.load(fixture.dir.name, fixture.inputs)
        self.assertEqual(problems, [])
        header = "id,sex,trial,pb_type,familiarity,pb_order,audience,pb_cluster,total"
        lat = "id,trial,pb_type,familiarity,latency\nmale1,trial1,stack,mate,0.2\nmale1,trial1,stack,mate,0.3\n"
        counts = "\n".join([
            header,
            "male1,m,1,stack,mate,1,x,0,2",
            "male1,m,1,stack,familiar,2,x,1,0",
            "male1,m,1,hat,mate,NA,x,2,NA",
            "male1,m,2,stack,mate,1,y,0,4",
            "male2,m,2,kackle,unfamiliar,3,y,5,NA",
            "female1,f,1,stack,mate,1,x,0,9",
        ]) + "\n"
        fake = {
            silence.LATENCY[0]: [{"path": silence.LATENCY[1], "data": lat.encode()}],
            silence.COUNTS[0]: [{"path": silence.COUNTS[1], "data": counts.encode()}],
        }
        original = audit.load
        audit.load = lambda directory, inputs: ({}, [], fake)
        try:
            result = silence.run("unused")
        finally:
            audit.load = original
        self.assertEqual(result["male_series_in_count_table"], 5)
        self.assertEqual(result["with_latency_rows"], {"series": 1, "count_state": {"count_positive": 1}})
        absent = result["without_latency_rows"]
        self.assertEqual(absent["series"], 4)
        self.assertEqual(absent["count_state"], {"count_missing": 2, "count_positive": 1, "count_zero": 1})
        # One of the two missing counts has a playback order, so it is not counted as unplayed.
        self.assertEqual(absent["count_missing_and_order_missing"], 1)
        self.assertEqual(absent["by_call_type"], {"hat": 1, "kackle": 1, "stack": 2})
        self.assertEqual(absent["by_familiarity"], {"familiar": 1, "mate": 2, "unfamiliar": 1})
        self.assertEqual(absent["by_trial"], {"1": 2, "2": 2})
        self.assertEqual(absent["males_affected"], 2)
        # Code 0 serves one series type in two trials; every code is one call type and familiarity.
        self.assertEqual(result["pb_cluster"], {"distinct_for_males": 4, "each_is_one_call_type_and_familiarity": True})
        self.assertEqual(result["audience"], {"values_per_male_and_trial": [1], "values_per_male": [1, 2]})
        self.assertNotIn("0.2", audit.dump(result))
        shared = counts.replace("male1,m,1,stack,familiar,2,x,1,0", "male1,m,1,stack,familiar,2,x,0,0")
        fake[silence.COUNTS[0]] = [{"path": silence.COUNTS[1], "data": shared.encode()}]
        audit.load = lambda directory, inputs: ({}, [], fake)
        try:
            mixed = silence.run("unused")
        finally:
            audit.load = original
        self.assertEqual(mixed["pb_cluster"], {"distinct_for_males": 3, "each_is_one_call_type_and_familiarity": False})

    def test_pins_are_the_published_ones(self):
        self.assertEqual(sum(pin["bytes"] for pin in audit.INPUTS.values()), 23416832 - 21430784)
        self.assertEqual(audit.MIN_COMPLETE_MALES, 5)
        self.assertEqual(audit.MAX_MALES, 6)


if __name__ == "__main__":
    unittest.main()
