"""Guard the recording register against the leaks it exists to catch."""

from io import StringIO
import unittest

from scripts.register import FIELDS, REGISTER, check, known_ids, read

SOURCES, RUNS = {"S08", "S10", "S11"}, ["R1", "R2"]


def row(run, source, kind, label, role, within="", alias="", flag="", day="2026-01-01"):
    return f"{day},{run},{source},v1,{kind},{label},{within},{role},{flag},{alias},1,"


def problems(*lines, runs=RUNS):
    return check(read(StringIO("\n".join([",".join(FIELDS), *lines]) + "\n")), SOURCES, runs)


PARKS = [row("", "S08", "park", "ACAD", "sealed"), row("", "S08", "park", "MABI", "development")]
RELEASES = [row("", "S10", "dataset", "first", "unassigned", alias="aviary"),
            row("", "S10", "dataset", "padded", "unassigned", alias="aviary")]


class RegisterTests(unittest.TestCase):
    def test_committed_register_passes(self):
        with REGISTER.open(encoding="utf-8", newline="") as stream:
            rows = read(stream)
        sources, runs = known_ids()
        self.assertEqual(check(rows, sources, runs), [])
        self.assertEqual({r["unit_id"] for r in rows if r["role"] == "sealed"}, {"ACAD"})

    def test_alias_leak_between_development_and_held_out(self):
        fit = row("R1", "S11", "individual", "blue", "development", alias="one-bird")
        test = row("R1", "S11", "individual", "blue_2", "held-out", alias="one-bird")
        self.assertRegex(problems(fit, test, runs=["R1"])[0], "line 3: .* in the same run")
        # Different birds may be split, and a bird cannot hide behind a second alias.
        self.assertEqual(problems(fit, test.replace("held-out", "development"),
                                  row("R1", "S11", "individual", "red", "held-out"),
                                  runs=["R1"]), [])
        self.assertRegex(problems(fit, test, row("R2", "S11", "individual", "blue", "exploratory",
                                                 alias="other"))[0], "two alias groups")
        self.assertRegex(problems(fit, runs=["R1"])[0], "fewer than two units")

    def test_sealed_park_stays_out_of_development(self):
        site = row("R1", "S08", "site", "x1", "development", within="park:ACAD")
        self.assertRegex(problems(*PARKS, site, runs=["R1"])[0], "S08 park ACAD is sealed")
        # A recording inside a site inside the park inherits the seal.
        deep = [row("", "S08", "site", "x1", "unassigned", within="park:ACAD"),
                row("R1", "S08", "recording", "f1", "exploratory", within="site:x1")]
        self.assertRegex(problems(*PARKS, *deep, runs=["R1"])[0], "S08 park ACAD is sealed")
        # So does the same recording published under another name.
        twin = [row("", "S08", "recording", "f1", "unassigned", "park:ACAD", "same-file"),
                row("", "S11", "dataset", "copy", "unassigned"),
                row("R1", "S11", "recording", "g7", "development", "dataset:copy", "same-file")]
        self.assertRegex(problems(*PARKS, *twin, runs=["R1"])[0], "S08 park ACAD is sealed")
        # Omitting the park is not a way around it, and reserved means no use at all.
        loose = row("R1", "S08", "site", "x1", "development")
        self.assertRegex(problems(*PARKS, loose, runs=["R1"])[0], "Place it within one")
        kept = row("", "S08", "park", "HBEF", "reserved")
        test = row("R1", "S08", "site", "h1", "held-out", within="park:HBEF")
        self.assertRegex(problems(*PARKS, kept, test, runs=["R1"])[0], "HBEF is reserved")
        # The seal admits one test, and open sites remain usable.
        fine = [row("R1", "S08", "site", "m1", "development", within="park:MABI"),
                row("R2", "S08", "park", "ACAD", "held-out", day="2026-02-01")]
        self.assertEqual(problems(*PARKS, *fine), [])

    def test_unknown_source_or_run(self):
        self.assertRegex(problems(row("R1", "S99", "site", "a", "development"), runs=["R1"])[0],
                         "source S99 is not in SOURCES.md")
        self.assertRegex(problems(row("R9", "S11", "site", "a", "development"), runs=[])[0],
                         "run R9 is not in LOG.md")
        self.assertRegex(problems(runs=["R1"])[0], "run R1 is in LOG.md but has no row")

    def test_reused_test_units_must_say_so(self):
        seen = row("R1", "S11", "individual", "blue", "exploratory", alias="one-bird")
        again = row("R2", "S11", "individual", "b14", "held-out", alias="one-bird",
                    day="2026-02-01")
        self.assertRegex(problems(seen, again)[0], "run R1 already inspected it .* Flag it")
        flagged = again.replace("held-out,,", "held-out,non-independent,")
        self.assertEqual(problems(seen, flagged), [])
        self.assertRegex(problems(seen, again.replace("held-out", "confirmation") + "plan abc")[0],
                         "It confirms nothing")
        # A spent test set may feed later development. Row order breaks a tie on dates.
        first = row("R1", "S11", "individual", "blue", "held-out")
        later = row("R2", "S11", "individual", "blue", "development")
        self.assertEqual(problems(first, later), [])
        self.assertRegex(problems(later, first)[0], "run R2 already inspected it")

    def test_two_releases_of_one_recording_are_not_independent(self):
        fit = row("R1", "S10", "group", "BP01", "development", within="dataset:first")
        clip = row("R2", "S10", "event", "e9", "held-out", within="dataset:padded")
        self.assertRegex(problems(*RELEASES, fit, clip)[0], "run R1 already inspected it")
        other = row("R2", "S10", "group", "BP02", "held-out", within="dataset:first")
        self.assertEqual(problems(*RELEASES, fit, other), [])

    def test_malformed_rows(self):
        twice = row("R1", "S11", "site", "a", "development")
        self.assertRegex(problems(twice, twice, runs=["R1"])[0], "line 3: repeats line 2")
        self.assertRegex(problems(row("", "S11", "site", "a", "held-out"), runs=[])[0],
                         "role held-out is not allowed without a run")
        self.assertRegex(problems(row("R1", "S11", "site", "a", "exploratory",
                                      flag="non-independent"), runs=["R1"])[0], "flag can only be")
        self.assertRegex(problems(row("R1", "S11", "nest", "a", "exploratory"), runs=["R1"])[0],
                         "unit_type from the vocabulary")
        self.assertRegex(problems(row("R1", "S11", "site", "a", "exploratory", within="park:P"),
                                  runs=["R1"])[0], "container S11 park P has no row")
        with self.assertRaisesRegex(ValueError, "expected header"):
            read(StringIO("run,source\n"))
        with self.assertRaisesRegex(ValueError, "line 2"):
            read(StringIO(",".join(FIELDS) + "\n2026-01-01, R1,S11\n"))


if __name__ == "__main__":
    unittest.main()
