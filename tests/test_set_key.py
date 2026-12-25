"""Invented tables in the S06 layout. No row of the record is bundled."""

import contextlib
import io
import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest import mock

from experiments.h04_set_key import inventory

HEADER = ["date", "caller_ID", "trt", "2m", "wing", "flock_size", "shrike", "call_source"]
SCRIPT = ('d<-read.table("{table}",T)\n'
          "m<-glmer({left}~trt+flock_size+call_source+(1|{group})+(1|shrike),"
          'family=binomial("logit"),data=d)\n'
          "r<-glmer({left}~flock_size+call_source+(1|{group})+(1|shrike),"
          'family=binomial("logit"),data=d)\n')
SENTINEL = "777"  # stands in every outcome and flock-size cell


def design(sets=16):
    """One row per set and treatment: odd sets from one bird, two specimens, one day per set."""
    return [{"date": f"2020/11/{label}", "caller_ID": str(label), "trt": treatment,
             "shrike": "AB"[label % 4 in (2, 3)], "call_source": ("solo", "mix")[label % 2 == 0]}
            for label in range(1, sets + 1) for treatment in inventory.TREATMENTS]


def text(rows, header=HEADER):
    lines = ["\t".join(header)]
    lines += ["\t".join(row.get(name, SENTINEL) for name in header) for row in rows]
    return "\r\n".join(lines)


def checks(rows, header=HEADER):
    return inventory.audit(*inventory.read_table(text(rows, header)))["checks"]


def record(binary=None, proportion=None, group="caller_ID", left="X2m", reads=None, header=HEADER):
    tables = {"merge_binary.txt": design() if binary is None else binary,
              "merge_proportion.txt": design() if proportion is None else proportion}
    contents = {name: text(rows, header).encode() for name, rows in tables.items()}
    for table, script in inventory.TABLES.items():
        contents[script] = SCRIPT.format(table=reads or table, left=left, group=group).encode()
    return inventory.run(contents)


def failed(**kwargs):
    verdict = record(**kwargs)["verdict"]
    return verdict["go"], " | ".join(verdict["failed"])


class KeyTests(unittest.TestCase):
    def test_a_complete_design_is_go(self):
        report = record()
        self.assertEqual(report["verdict"]["go"], True)
        self.assertEqual(report["verdict"]["failed"], [])
        table = report["tables"]["merge_binary.txt"]
        self.assertEqual((table["rows"], table["sets"], table["rows_per_set"]), (64, 16, {"4": 16}))
        self.assertEqual(table["set_by_treatment"]["counts"][9], {
            "set": "10", "rows": [1, 1, 1, 1], "call_source": ["mix"], "shrike": ["B"], "dates": 1})
        self.assertEqual(table["call_source"]["sets"], {"solo": 8, "mix": 8})
        self.assertEqual(table["date"]["sets_by_number_of_dates"], {"1": 16})
        self.assertIs(table["blocks_match_supplementary_table_3"], True)
        self.assertTrue(all(table["checks"].values()))

    def test_a_set_missing_a_treatment_is_no_go(self):
        rows = design()
        dropped = rows.pop(5)  # set 2 loses one treatment
        go, why = failed(binary=rows, proportion=rows)
        self.assertFalse(go)
        self.assertIn("merge_binary.txt: one_row_per_cell", why)
        self.assertIn("merge_proportion.txt: rows_and_sets", why)
        table = inventory.audit(*inventory.read_table(text(rows)))
        self.assertEqual(table["cells_missing"], [["2", dropped["trt"]]])
        # 64 rows and 16 sets of four, yet set 2 hears one treatment twice and one never.
        rows = design()
        rows[5] = {**rows[5], "trt": rows[4]["trt"]}
        found = checks(rows)
        self.assertEqual((found["rows_and_sets"], found["treatments"]), (True, True))
        self.assertFalse(found["one_row_per_cell"])
        self.assertFalse(failed(binary=rows, proportion=rows)[0])
        # One table alone is enough.
        go, why = failed(proportion=rows)
        self.assertFalse(go)
        self.assertNotIn("merge_binary.txt: one_row_per_cell", why)

    def test_a_treatment_twice_in_a_set_is_no_go(self):
        rows = design()
        rows.append(dict(rows[0]))
        table = inventory.audit(*inventory.read_table(text(rows)))
        self.assertEqual(table["cells_repeated"], [["1", rows[0]["trt"]]])
        self.assertFalse(table["checks"]["one_row_per_cell"])
        self.assertFalse(failed(binary=rows, proportion=rows)[0])
        # Still 64 rows: a row of set 3 is relabelled as set 4.
        rows = design()
        rows[8] = {**rows[8], "caller_ID": "4", "call_source": "mix"}
        table = inventory.audit(*inventory.read_table(text(rows)))
        self.assertEqual((table["rows"], table["sets"]), (64, 16))
        self.assertEqual(table["cells_missing"], [["3", rows[8]["trt"]]])
        self.assertEqual(table["cells_repeated"], [["4", rows[8]["trt"]]])
        self.assertFalse(failed(binary=rows, proportion=rows)[0])

    def test_a_row_without_a_set_is_no_go(self):
        for blank in ("", "NA", " "):
            rows = design()
            rows[20] = {**rows[20], "caller_ID": blank}
            table = inventory.audit(*inventory.read_table(text(rows)))
            self.assertEqual((table["rows"], table["rows_without_set"], table["sets"]), (64, 1, 16))
            self.assertEqual(table["columns"][1]["empty"], 1)
            self.assertFalse(table["checks"]["rows_and_sets"])
            self.assertFalse(failed(binary=rows, proportion=rows)[0])
        # A 65th row without a set leaves every set complete and still fails.
        rows = design() + [{**design()[0], "caller_ID": ""}]
        found = checks(rows)
        self.assertEqual((found["one_row_per_cell"], found["rows_and_sets"]), (True, False))

    def test_a_row_number_or_a_two_level_factor_is_not_a_key(self):
        numbered = [{**row, "caller_ID": str(i)} for i, row in enumerate(design(), 1)]
        halves = [{**row, "caller_ID": row["shrike"]} for row in design()]
        for rows in (numbered, halves, design(15), design(17)):
            self.assertFalse(checks(rows)["rows_and_sets"])
            self.assertFalse(failed(binary=rows, proportion=rows)[0])

    def test_no_key_column_is_no_go(self):
        header = [name for name in HEADER if name != "caller_ID"]
        go, why = failed(header=header)
        self.assertFalse(go)
        self.assertIn("merge_binary.txt: key_column", why)
        self.assertIn("no script uses the key", why)

    def test_the_scripts_must_group_by_the_key(self):
        self.assertTrue(failed()[0])
        go, why = failed(group="shrike")
        self.assertFalse(go)
        self.assertIn("merge_binary.txt: no script uses the key as the term for call set", why)
        self.assertFalse(failed(reads="another.txt")[0])
        self.assertFalse(failed(group="flock")[0])  # a variable the table lacks
        with self.assertRaises(ValueError):  # a design column used as a response
            record(left="trt")

    def test_unknown_treatment_labels_are_no_go(self):
        rows = [{**row, "trt": row["trt"].lower()} for row in design()]
        found = checks(rows)
        self.assertEqual((found["rows_and_sets"], found["treatments"]), (True, False))
        self.assertFalse(failed(binary=rows, proportion=rows)[0])
        rows = [{**row, "trt": "1A-R" if row["trt"] == "2A-R" else row["trt"]} for row in design()]
        self.assertFalse(checks(rows)["treatments"])


class CallerTests(unittest.TestCase):
    def test_source_birds_must_be_constant_and_split_evenly(self):
        rows = design()
        rows[0] = {**rows[0], "call_source": "mix"}
        table = inventory.audit(*inventory.read_table(text(rows)))
        self.assertEqual(table["call_source"]["sets_with_several_values"], ["1"])
        self.assertEqual((table["checks"]["source_birds"], table["checks"]["shared_callers"],
                          table["checks"]["one_row_per_cell"]), (False, False, True))
        self.assertFalse(failed(binary=rows, proportion=rows)[0])
        uneven = [{**row, "call_source": "solo" if row["caller_ID"] == "2" else row["call_source"]}
                  for row in design()]
        self.assertFalse(checks(uneven)["source_birds"])
        other = [{**row, "call_source": "trio"} for row in design()]
        self.assertFalse(checks(other)["source_birds"])

    def test_a_contradiction_with_the_article_is_no_go(self):
        # Eight and eight, but the one-bird sets sit on even blocks, against Supplementary Table 3.
        swapped = [{**row, "call_source": ("mix", "solo")[row["call_source"] == "mix"]}
                   for row in design()]
        table = inventory.audit(*inventory.read_table(text(swapped)))
        self.assertIs(table["blocks_match_supplementary_table_3"], False)
        self.assertEqual((table["checks"]["source_birds"], table["checks"]["shared_callers"]),
                         (True, False))
        go, why = failed(binary=swapped, proportion=swapped)
        self.assertFalse(go)
        self.assertNotIn("source_birds", why)
        # Labels that are not block numbers cannot be compared. That alone is no contradiction.
        named = [{**row, "caller_ID": "set" + row["caller_ID"]} for row in design()]
        table = inventory.audit(*inventory.read_table(text(named)))
        self.assertIsNone(table["blocks_match_supplementary_table_3"])
        self.assertTrue(all(table["checks"].values()))


class AgreementTests(unittest.TestCase):
    def test_the_two_tables_must_assign_the_same_cells(self):
        named = [{**row, "caller_ID": "set" + row["caller_ID"]} for row in design()]
        go, why = failed(proportion=named)  # each table passes alone
        self.assertFalse(go)
        self.assertEqual(why, "the two tables assign sets and treatments differently")
        # The same rows in another order are the plan's fallback: cells are compared.
        verdict = record(proportion=design()[::-1])["verdict"]
        self.assertEqual((verdict["go"], verdict["tables_agree"]), (True, {
            "row_by_row_on_design_columns": False, "set_by_treatment": True}))


class ReadingTests(unittest.TestCase):
    def test_no_outcome_or_flock_size_value_leaves_the_reader(self):
        header, rows, empty = inventory.read_table(text(design()))
        self.assertEqual(header, HEADER)
        self.assertEqual({name for row in rows for name in row}, set(inventory.DESIGN))
        self.assertEqual(sum(empty.values()), 0)
        self.assertNotIn(SENTINEL, inventory.dump(record()))
        blank = text(design()).replace(f"1A-R\t{SENTINEL}\t", "1A-R\t\t", 1)
        report = inventory.audit(*inventory.read_table(blank))
        self.assertEqual([c["empty"] for c in report["columns"]], [0, 0, 0, 1, 0, 0, 0, 0])
        self.assertEqual([c["kind"] for c in report["columns"]], [
            "design", "design", "design", "outcome", "outcome", "observed covariate",
            "design", "design"])
        self.assertNotIn("distinct", report["columns"][3])
        self.assertNotIn("distinct", report["columns"][5])

    def test_an_unsorted_column_or_a_ragged_row_stops_the_run(self):
        with self.assertRaises(ValueError):
            inventory.read_table(text(design(), HEADER + ["distance"]))
        with self.assertRaises(ValueError):
            inventory.read_table(text(design(), HEADER + ["trt"]))
        with self.assertRaises(ValueError):
            inventory.read_table(text(design()) + "\r\n2020/11/1\t1")
        with self.assertRaises(ValueError):
            inventory.read_table("")
        with self.assertRaises(ValueError):
            inventory.audit(*inventory.read_table(text([{**design()[0], "date": "1 Nov"}])))
        # Blank lines and a missing final newline are fine, as they are for read.table.
        self.assertEqual(len(inventory.read_table(text(design()) + "\r\n\r\n")[1]), 64)

    def test_script_formulas_are_read_as_text(self):
        script = inventory.read_script(SCRIPT.format(
            table="t.txt", left="cbind(X2m, flock_size - X2m)", group="caller_ID"))
        self.assertEqual(script, {
            "reads": ["t.txt"], "models": 2, "responses": ["cbind(X2m,flock_size-X2m)"],
            "response_variables": ["X2m", "flock_size"],
            "fixed_terms": ["call_source", "flock_size", "trt"],
            "random_terms": ["caller_ID", "shrike"],
            "random_terms_in_every_model": ["caller_ID", "shrike"], "family": ["binomial logit"]})
        # The key has to group every model, not just one.
        partial = SCRIPT.format(table="merge_binary.txt", left="X2m", group="caller_ID").replace(
            "(1|caller_ID)+(1|shrike)", "(1|shrike)", 1)
        found = inventory.read_script(partial)
        self.assertEqual((found["random_terms"], found["random_terms_in_every_model"]),
                         (["caller_ID", "shrike"], ["shrike"]))
        self.assertFalse(inventory.script_names_key(found, "merge_binary.txt", HEADER))
        whole = inventory.read_script(partial.replace("(1|shrike)", "(1|caller_ID)+(1|shrike)", 1))
        self.assertTrue(inventory.script_names_key(whole, "merge_binary.txt", HEADER))
        self.assertEqual(inventory.r_name("2m"), "X2m")
        self.assertEqual(inventory.r_name("wing"), "wing")

    def test_only_the_pinned_files_are_read(self):
        with tempfile.TemporaryDirectory() as folder:
            for name in inventory.INPUTS:
                Path(folder, name).write_text(text(design()), encoding="ascii")
            error = io.StringIO()
            with mock.patch.object(sys, "argv", ["inventory.py", folder]), \
                    contextlib.redirect_stderr(error), self.assertRaises(SystemExit) as stop:
                inventory.main()
            self.assertEqual(stop.exception.code, 1)
            self.assertIn("is not the pinned S06 version", error.getvalue())

    def test_reference_matches_the_pinned_files(self):
        folder = Path(inventory.__file__).parent
        reference = json.loads((folder / "reference.json").read_text(encoding="utf-8"))
        self.assertEqual({f["name"]: (f["bytes"], f["md5"], f["sha256"])
                          for f in reference["files"]}, inventory.INPUTS)
        self.assertEqual(reference["verdict"]["go"], not reference["verdict"]["failed"])
        for table in reference["tables"].values():
            self.assertEqual(table["rows"], sum(
                sum(cell["rows"]) for cell in table["set_by_treatment"]["counts"])
                + table["rows_without_set"])


if __name__ == "__main__":
    unittest.main()
