"""Guard the recording register against the leaks it exists to catch."""

import csv
from io import StringIO
from pathlib import Path
import tempfile
import unittest

from scripts.register import FIELDS, REGISTER, check, known_ids, read

SOURCES, RUNS = {"S08", "S10", "S11"}, ["R1", "R2"]


def row(run, source, kind, label, role, within="", alias="", flag="", day="2026-01-01"):
    return f"{day},{run},{source},v1,{kind},{label},{within},{role},{flag},{alias},1,"


def problems(*lines, runs=RUNS):
    return check(read(StringIO("\n".join([",".join(FIELDS), *lines]) + "\n")), SOURCES, runs)


def logged(*lines):
    with tempfile.TemporaryDirectory() as folder:
        Path(folder, "SOURCES.md").write_text("| S01 | a source |\n", encoding="utf-8")
        Path(folder, "LOG.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
        return known_ids(Path(folder))[1]


PARKS = [row("", "S08", "park", "ACAD", "sealed"), row("", "S08", "park", "MABI", "development")]
RELEASES = [row("", "S10", "dataset", "first", "unassigned", alias="aviary"),
            row("", "S10", "dataset", "padded", "unassigned", alias="aviary")]
RUN_TABLE = ["| Run | Source |", "| --- | --- |"]
# One aviary published as two aliased releases, and a second source that shares one recording.
AVIARY = {  # label: source, unit_type, within, alias_group
    "first": ("S10", "dataset", "", "aviary"),
    "padded": ("S10", "dataset", "", "aviary"),
    "copy": ("S11", "dataset", "", ""),
    "f1": ("S10", "recording", "dataset:first", "same-file"),
    "g7": ("S11", "recording", "dataset:copy", "same-file"),
    "g8": ("S11", "recording", "dataset:copy", ""),
    "BP01": ("S10", "group", "dataset:first", ""),
    "BP02": ("S10", "group", "dataset:first", "one-group"),
    "PP02": ("S10", "group", "dataset:padded", "one-group"),
    "b1": ("S10", "individual", "group:BP02", ""),
    "b2": ("S10", "individual", "group:PP02", ""),
    "e9": ("S10", "event", "dataset:padded", ""),
}
OVERLAPPING = [
    ("g7", "f1"),  # aliases
    ("f1", "first"), ("g7", "copy"), ("b1", "BP02"),  # a container and its content
    ("b1", "first"),  # two levels down
    ("g7", "first"),  # the alias of a part
    ("b1", "PP02"), ("f1", "padded"),  # a part and the alias of its container
    ("first", "padded"),  # aliased containers
    ("BP01", "e9"), ("f1", "e9"), ("b1", "b2"),  # parts of two aliased containers
    ("g7", "e9"),  # the alias of a part of one and a part of the other
    ("copy", "first"), ("copy", "padded"),  # containers that hold one recording under two names
    ("copy", "e9"),  # a container whose part overlaps the other unit
]
DISTINCT = [
    ("BP01", "f1"), ("g7", "g8"), ("e9", "PP02"),  # parts of one container
    ("g7", "BP01"),  # the alias of one such part
    ("BP01", "BP02"), ("BP01", "PP02"), ("g7", "PP02"),  # and when the other is in both releases
    ("e9", "BP02"), ("b1", "BP01"), ("b1", "e9"),
    ("g8", "e9"), ("g8", "first"), ("g8", "f1"),  # no alias leads from one to the other
    ("copy", "BP01"), ("copy", "b1"), ("copy", "b2"),  # its shared file is another part of first
]


def aviary(sealed=None):
    return [row("", source, kind, label, "sealed" if label == sealed else "unassigned", *rest)
            for label, (source, kind, *rest) in AVIARY.items()]


def use(run, label, role, day="2026-01-01"):
    return row(run, *AVIARY[label][:2], label, role, day=day)


class RegisterTests(unittest.TestCase):
    def test_committed_register_passes(self):
        with REGISTER.open(encoding="utf-8", newline="") as stream:
            rows = read(stream)
        sources, runs = known_ids()
        self.assertEqual(check(rows, sources, runs), [])
        # Contributors seal their own test units, so only ACAD's presence is pinned.
        self.assertIn(("S08", "park", "ACAD"), {r["unit"] for r in rows if r["role"] == "sealed"})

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
        # Registering the copy as a whole dataset does not hide the sealed file inside it.
        whole = [*twin[:2], row("", "S11", "recording", "g7", "unassigned", "dataset:copy",
                                "same-file"),
                 row("R1", "S11", "dataset", "copy", "development")]
        self.assertRegex(problems(*PARKS, *whole, runs=["R1"])[0], "S08 park ACAD is sealed")
        # Omitting the park is not a way around it, and reserved means no use at all.
        loose = row("R1", "S08", "site", "x1", "development")
        self.assertRegex(problems(*PARKS, loose, runs=["R1"])[0], "Place it within one")
        kept = row("", "S08", "park", "HBEF", "reserved")
        test = row("R1", "S08", "site", "h1", "held-out", within="park:HBEF")
        self.assertRegex(problems(*PARKS, kept, test, runs=["R1"])[0], "HBEF is reserved")
        plan = test.replace("held-out", "confirmation") + "plan abc"
        self.assertRegex(problems(*PARKS, kept, plan, runs=["R1"])[0], "closed to every run$")
        # The seal admits a confirmation that cites its plan, and open sites remain usable.
        fine = [row("R1", "S08", "site", "m1", "development", within="park:MABI"),
                row("R2", "S08", "park", "ACAD", "confirmation", day="2026-02-01") + "plan abc"]
        self.assertEqual(problems(*PARKS, *fine), [])

    def test_sealed_park_is_not_an_ordinary_test_split(self):
        part = row("R1", "S08", "site", "x1", "held-out", "park:ACAD")
        for spent in (row("R1", "S08", "park", "ACAD", "held-out"), part,
                      part.replace("held-out,,", "held-out,non-independent,")):
            self.assertRegex(problems(*PARKS, spent, runs=["R1"])[0],
                             "S08 park ACAD is sealed .* open only to confirmation$")
        twin = [row("", "S08", "recording", "f1", "unassigned", "park:ACAD", "same-file"),
                row("", "S11", "dataset", "copy", "unassigned"),
                row("R1", "S11", "recording", "g7", "held-out", "dataset:copy", "same-file")]
        self.assertRegex(problems(*PARKS, *twin, runs=["R1"])[0], "S08 park ACAD is sealed")
        plan = row("R1", "S08", "site", "x1", "confirmation", "park:ACAD")
        self.assertEqual(problems(*PARKS, plan + "plan abc", runs=["R1"]), [])
        self.assertRegex(problems(*PARKS, plan, runs=["R1"])[0], "cites its frozen plan")
        # A contributor's own sealed test unit takes either kind of test, and nothing else.
        own = row("", "S08", "site", "m2", "sealed", "park:MABI")
        for role, note in (("held-out", ""), ("confirmation", "plan abc")):
            scored = row("R1", "S08", "site", "m2", role) + note
            self.assertEqual(problems(*PARKS, own, scored, runs=["R1"]), [])
        self.assertRegex(problems(*PARKS, own, row("R1", "S08", "site", "m2", "exploratory"),
                                  runs=["R1"])[0], "m2 is sealed .* confirmation or held-out$")

    def test_declaring_a_unit_does_not_place_it(self):
        def outside(*lines):
            return "\n".join(problems(*PARKS, *lines, runs=["R1"]))

        # A recording declared without its park, and anything put inside it.
        loose = row("", "S08", "recording", "f1", "unassigned")
        self.assertRegex(outside(loose, row("R1", "S08", "recording", "f1", "development")),
                         "line 5: S08 recording f1 is outside every declared park of S08")
        clip = row("R1", "S08", "event", "e1", "development", "recording:f1")
        self.assertRegex(outside(loose, clip), "line 5: S08 event e1 is outside")
        # A session is not a container either, declared or not.
        night = row("", "S08", "session", "d1", "development")
        taped = row("R1", "S08", "recording", "f1", "development", "session:d1")
        self.assertRegex(outside(night, taped), "line 5: S08 recording f1 is outside")
        # A declared site without its park places nothing, itself included.
        site = row("", "S08", "site", "x1", "unassigned")
        inside = row("R1", "S08", "recording", "f1", "development", "site:x1")
        self.assertRegex(outside(site, inside), "line 5: S08 recording f1 is outside")
        self.assertRegex(outside(site, row("R1", "S08", "site", "x1", "development")),
                         "line 5: S08 site x1 is outside")
        # The declaration is refused too. Otherwise a parkless copy hides an alias from the seal.
        twin = [row("", "S08", "recording", "f1", "unassigned", alias="same-file"),
                row("", "S11", "dataset", "copy", "unassigned"),
                row("R1", "S11", "recording", "g7", "development", "dataset:copy", "same-file")]
        self.assertRegex(outside(*twin), "^line 4: S08 recording f1 is outside every declared park")
        # With the park named, each of these is fine.
        self.assertEqual(outside(site.replace(",,unassigned", ",park:MABI,unassigned"), inside), "")
        self.assertEqual(outside(loose.replace(",,unassigned", ",park:MABI,unassigned"), clip), "")
        self.assertEqual(outside(row("", "S08", "session", "d1", "development", "park:MABI"),
                                 taped), "")
        self.assertRegex(problems(*RELEASES, row("", "S10", "group", "BP01", "unassigned"),
                                  runs=[])[0], "line 4: .* outside every declared dataset of S10")
        # Where a source declares parks, a dataset is no home until it names its park.
        archive = row("", "S08", "dataset", "DatasetACAD", "unassigned")
        self.assertRegex(problems(*PARKS, archive, runs=[])[0],
                         "^line 4: S08 dataset DatasetACAD is outside every declared park of S08. "
                         "Place it within one$")
        filed = row("R1", "S08", "recording", "f1", "development", "dataset:DatasetACAD")
        self.assertRegex(outside(archive, filed), "line 5: S08 recording f1 is outside")
        self.assertRegex(outside(archive, row("R1", "S08", "dataset", "DatasetACAD",
                                              "development")), "line 5: .* is outside")
        placed = archive.replace(",,unassigned", ",park:ACAD,unassigned")
        self.assertRegex(outside(placed, filed), "^line 5: .* S08 park ACAD is sealed")
        self.assertEqual(outside(archive.replace("ACAD,,", "MABI,park:MABI,"),
                                 filed.replace("DatasetACAD", "DatasetMABI")), "")
        # A source that declares only groups or sites has those as its containers.
        flock = row("", "S11", "group", "g1", "development")
        bird = row("R1", "S11", "individual", "blue", "exploratory", "group:g1")
        self.assertEqual(outside(flock, bird, row("R1", "S11", "group", "g1", "exploratory")), "")
        self.assertRegex(outside(flock, bird.replace("group:g1", "")),
                         "line 5: S11 individual blue is outside every declared group of S11")
        self.assertRegex(outside(flock, row("R1", "S11", "group", "g2", "exploratory"),
                                 bird.replace("group:g1", "group:g2")), "line 5: .*\nline 6: ")
        # The advice to declare is given only to a unit whose own type can be a home.
        self.assertRegex(outside(flock, row("R1", "S11", "group", "g2", "exploratory")),
                         "S11 group g2 is outside .* Place it within one or declare it as well$")
        self.assertRegex(outside(flock, bird.replace("group:g1", "")), "Place it within one$")
        self.assertEqual(outside(flock, row("", "S11", "group", "g2", "sealed"),
                                 row("R1", "S11", "group", "g2", "held-out")), "")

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

    def test_two_groups_that_hold_one_bird_cannot_be_split(self):
        birds = [row("", "S11", "individual", "blue", "unassigned", "group:g1", "one-bird"),
                 row("", "S11", "individual", "b14", "unassigned", "group:g2", "one-bird"),
                 row("", "S11", "individual", "red", "unassigned", "group:g3")]
        flocks = {label: row("R1", "S11", "group", label, role)
                  for label, role in (("g1", "development"), ("g2", "held-out"),
                                      ("g3", "held-out"))}
        self.assertRegex(problems(*birds[:2], flocks["g1"], flocks["g2"], runs=["R1"])[0],
                         "S11 group g2 is held-out .* in the same run")
        # Both on the development side is fine, and a flock with other birds stays separable.
        self.assertEqual(problems(*birds, flocks["g1"], flocks["g3"],
                                  flocks["g2"].replace("held-out", "development"),
                                  runs=["R1"]), [])

    def test_overlap_follows_aliases_and_containers(self):
        """Each relation, in both orders: a later run, the same run and a sealed declaration."""
        for pairs, found in ((OVERLAPPING, True), (DISTINCT, False)):
            for a, b in pairs + [pair[::-1] for pair in pairs]:
                fit = use("R1", a, "development")
                cases = {
                    "run R1 already inspected it": problems(
                        *aviary(), fit, use("R2", b, "held-out", day="2026-02-01")),
                    "in the same run": problems(
                        *aviary(), fit, use("R1", b, "held-out"), runs=["R1"]),
                    f"{b} is sealed": problems(*aviary(sealed=b), fit, runs=["R1"]),
                }
                for message, errors in cases.items():
                    with self.subTest(fit=a, test=b, rule=message):
                        if found:
                            self.assertEqual(len(errors), 1, errors)
                            self.assertRegex(errors[0], message)
                        else:
                            self.assertEqual(errors, [])

    def test_every_row_of_a_run_table_names_a_run(self):
        forms = {"| [B01 · response latency](experiments/h01/) | S01 |": "B01",
                 "| B02 · rendition diversity | S03 |": "B02",
                 "| A01 · correction, 2026-12-25 | Same rows |": "A01",
                 "| [A01 · correction, 2026-12-25](experiments/h05/README.md#it) | `<a>` |": "A01",
                 "| [B03](experiments/h03/) | S04 |": "B03",
                 "| B04 | S05 |": "B04",
                 "| [B05](experiments/h05/) · later text | S05 |": "B05",
                 "| [A02-1 · MABI](experiments/h05/) | S08 |": "A02-1",
                 "|[B06 · unspaced](experiments/h06/) | S08 |": "B06"}
        for line, run in forms.items():
            with self.subTest(line=line):
                self.assertEqual(logged(*RUN_TABLE, line), [run])
        # Other tables are skipped, every table headed Run is read and a repeated ID is one run.
        log = ["| ID | Stage |", "| --- | --- |", "| [H01 · Familiarity](h01.md) | proposed |", "",
               *RUN_TABLE, "| [A01 · coverage audit](experiments/h05/) | none |",
               "| A01 · correction, 2026-12-25 | none |",
               "| [A01 · correction, 2026-12-26](experiments/h05/README.md#again) | none |", "",
               "A01 protocol: prose, not a row.", "",
               " | **Run** | Source |", "|:---|---:|", "| [A02 · MABI coverage](e/) | S08 |"]
        self.assertEqual(logged(*log), ["A01", "A02"])
        # A first cell with no readable ID stops the check instead of hiding a run.
        for cell in ("[A02: MABI](e/)", "A02: MABI", "[**B04** · bold](e/)", "**B04**",
                     "A02·MABI", "", "(see above)"):
            with self.subTest(cell=cell):
                with self.assertRaisesRegex(ValueError, "LOG.md line 3: no run ID can be read"):
                    logged(*RUN_TABLE, f"| {cell} | S08 |")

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
        # Two guards that keep a sealed unit from being relabelled out of the seal.
        self.assertRegex(problems(*PARKS, row("R1", "S08", "park", "ACAD", "synthetic"),
                                  runs=["R1"])[0], "line 4: source synthetic and role synthetic")
        self.assertRegex(problems(row("R1", "synthetic", "recording", "file1", "exploratory"),
                                  runs=["R1"])[0], "source synthetic and role synthetic")
        self.assertRegex(problems(*PARKS, row("", "S08", "site", "x", "unassigned", "park:MABI"),
                                  row("R1", "S08", "site", "x", "development", "park:ACAD"),
                                  runs=["R1"])[0], "line 5: .* placed within two different units")
        with self.assertRaisesRegex(ValueError, "expected header"):
            read(StringIO("run,source\n"))
        with self.assertRaisesRegex(ValueError, "line 2"):
            read(StringIO(",".join(FIELDS) + "\n2026-01-01, R1,S11\n"))

    def test_unclosed_quote_cannot_swallow_a_row(self):
        opened = row("R1", "S08", "site", "m1", "development", "park:MABI") + '"never closed'
        hidden = row("R1", "S08", "site", "x1", "development", "park:ACAD")
        head = ",".join(FIELDS) + "\n"
        # The file ends without a newline, or a later quoted note closes the quote.
        for text in (f"{head}{opened}\n{hidden}", f'{head}{opened}\n{hidden}"n"\n'):
            with self.subTest(text=text[-12:]), self.assertRaises(csv.Error):
                read(StringIO(text))


if __name__ == "__main__":
    unittest.main()
