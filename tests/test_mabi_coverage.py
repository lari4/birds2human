"""Synthetic Raven tables in the S08 layout. No real annotation is bundled."""

from decimal import Decimal
from io import BytesIO, StringIO
import unittest
import zipfile

from experiments.h05_chorus import audit as chorus
from experiments.h05_mabi_coverage import convert, coverage

LISTING = ("Dataset_ID,ItemID,Recording_FileName,Annotation_FileName,Year,Date,Time,"
           "SiteID,ParkID,Round1_Annotator,Round2_Annotator,Round3_Annotator")
SPECIES = ("AOU_Code,IsBird,Common_Name,Scientific_Name,Family,"
           "N_DatasetACAD,N_DatasetMABI,N_DatasetSIMR")
# The A01 example with the first A bout drawn as three boxes.
EXAMPLE = ("BBBB,0,2,2000,3000", "AAAA,4,4.5,1500,2500", "AAAA,4.2,5,1800,3000",
           "AAAA,5.5,6,1600,2000", "CCCC,5.85,6.1,2200,2700", "AAAA,9,13,1500,3000",
           "CCCC,10.85,11.1,2200,2700", "BBBB,13,14,2000,3000", "AAAA,16,18,1500,3000",
           "CCCC,17.85,18.1,2900,3900", "AAAA,21,25,1500,3000", "CCCC,22.85,23.1,2900,3900",
           "BBBB,25,26,2000,3000", "AAAA,28,30,1500,3000", "AAAA,33,37,1500,3000")


def stem(item, site="MABI1001", day="20220520"):
    return f"{item}.01.01x.{site}_{day}_060000"


def table(name, boxes, view="Spectrogram 1"):
    rows = ["\t".join(convert.HEADER)]
    for i, box in enumerate(boxes, 1):
        label, start, end, low, high = box.split(",")
        rows.append("\t".join([str(i), view, "1", start, end, low, high, name + ".flac", label, ""]))
    return "\r\n".join(rows) + "\r\n"


def bundle(tables, folder="DatasetMABI"):
    data = BytesIO()
    with zipfile.ZipFile(data, "w") as archive:
        for name, text in tables.items():
            archive.writestr(f"{folder}/{name}.txt", text)
    data.seek(0)
    return data


def listing(*names, dataset="DatasetMABI", park="MABI", third="A01_Experienced"):
    rows = [LISTING]
    for name in names:
        item, site, day = convert.MEMBER.fullmatch(f"DatasetMABI/{name}.txt").groups()[1:]
        rows.append(f"{dataset},{item},{name}.flac,{name}.txt,2022,{day},0601,{site},"
                    f"{park},A10_Amateur,A02_Experienced,{third}")
    return "\n".join(rows) + "\n"


def load(tables, **kwargs):
    listed = convert.read_recordings(StringIO(listing(*tables, **kwargs)))
    return convert.load(bundle(tables), listed)[:2]


class SealTests(unittest.TestCase):
    def test_other_parks_never_pass(self):
        mabi = stem(5001)
        held = "6001.41.01x.ACAD3002_20220519_050000"
        listed = convert.read_recordings(StringIO(listing(mabi)))
        good = table(mabi, EXAMPLE)
        for archive in [
            bundle({held: good}, "DatasetACAD"),             # another park's archive
            bundle({mabi: good, held: good}),                # one stray member
            bundle({mabi: good}, "DatasetSIMR"),             # MABI site in the mixed dataset
            bundle({mabi: good.replace(mabi, held)}),        # rows that name another file
            bundle({mabi: good, stem(5002): good}),          # a table the listing lacks
            bundle({}),
        ]:
            with self.assertRaises(ValueError):
                convert.load(archive, listed)
        with self.assertRaises(ValueError):
            convert.normalized({held: ("ACAD3002", "20220519", [])}, "AAAA")
        # Each guard holds alone: the name pattern, then the listing.
        self.assertIsNone(convert.MEMBER.fullmatch(f"DatasetMABI/{held}.txt"))
        self.assertIsNotNone(convert.MEMBER.fullmatch(f"DatasetMABI/{mabi}.txt"))
        with self.assertRaises(ValueError):
            convert.read_recordings(StringIO(
                listing(mabi).replace("MABI1001,MABI", "ACAD3002,MABI")))

    def test_shared_tables_keep_only_mabi(self):
        mixed = listing(stem(5001)) + "\n".join([
            "DatasetACAD,6001,x.flac,x.txt,2022,20220519,0541,ACAD3002,ACAD,a,b,c",
            "DatasetSIMR,7001,y.flac,y.txt,2022,20220601,0700,MABI1001,MABI,a,b,c"])
        self.assertEqual(list(convert.read_recordings(StringIO(mixed))), [stem(5001) + ".txt"])
        with self.assertRaises(ValueError):
            convert.read_recordings(StringIO(listing(stem(5001), park="ACAD")))
        with self.assertRaises(ValueError):
            convert.read_recordings(StringIO(listing(stem(5001), stem(5001))))
        species = "\n".join([SPECIES, "AAAA,Yes,a,a,f,9,12,3", "DDDD,Yes,d,d,f,40,0,7",
                             "EACH,No,chipmunk,t,f,1,5,1", "????,Maybe,Unknown,,,2,6,2"])
        self.assertEqual(convert.read_species(StringIO(species)), {
            "AAAA": (True, 12), "EACH": (False, 5), "????": (False, 6)})

    def test_attrition_and_exclusions(self):
        names = [stem(5001 + i, day=f"202205{20 + i}") for i in range(6)]
        tables = {
            names[0]: table(names[0], [" bbbb ,1,2,1000,2000", "BBBB,1,2,1000,2000",
                                       "BBBB,599,600.4,1000,2000"]),
            names[1]: table(names[1], ["BBBB,1,2,1000,2000", "BBBB,3,4,2000,2000"]),
            names[2]: table(names[2], ["BBBB,1,2,1000,2000", "BBBB,600,601,1000,2000"]),
            names[3]: table(names[3], ["BBBB,1,2,1000,2000", "BBBB,x,4,1000,2000"]),
            names[4]: table(names[4], ["BBBB,1,2,1000,2000"], view="Waveform 1"),
            names[5]: table(names[5], ["BBBB,5,4,1000,2000"]),
        }
        files, attrition = load(tables)
        self.assertEqual(list(files), [names[0]])
        self.assertEqual(files[names[0]], ("MABI1001", "20220520", [
            ("BBBB", Decimal(1), Decimal(2), Decimal(1000), Decimal(2000)),
            ("BBBB", Decimal(599), Decimal(600), Decimal(1000), Decimal(2000))]))
        expected = dict(listed=6, tables=6, rows=11, duplicate=1, label_trimmed=1, clipped=1,
                        malformed_recordings=4, empty_recordings=1, other_view=1,
                        kept_recordings=1, kept_boxes=2, missing_tables=0)
        self.assertEqual({k: attrition[k] for k in expected}, expected)
        self.assertEqual(load({names[0]: tables[names[0]]}, third="")[0], {})
        with self.assertRaises(ValueError):
            load({names[0]: tables[names[0]].replace("Species", "Label")})
        with self.assertRaises(ValueError):
            convert.load(bundle({names[0]: tables[names[0]]}), convert.read_recordings(
                StringIO(listing(names[0]).replace("MABI1001,MABI", "MABI1002,MABI"))))


class BoutTests(unittest.TestCase):
    def box(self, text):
        label, *numbers = text.split(",")
        return (label, *map(Decimal, numbers))

    def test_merge_joins_overlaps_and_short_gaps_only(self):
        rows = [self.box(t) for t in [
            "AAAA,0,10,2000,3000",     # long box
            "AAAA,1,2,1000,2500",      # nested, must not shorten the bout
            "AAAA,11.99,13,2400,4000",  # 1.99 s after the long box ends
            "AAAA,15,16,500,600",      # exactly 2 s later starts a new bout
            "BBBB,1,2,1,2", "BBBB,2.5,3,1,2", "CCCC,0,10,1,2"]]
        merged = convert.merge(list(reversed(rows)), "AAAA")
        self.assertEqual([r for r in merged if r[0] == "AAAA"],
                         [self.box("AAAA,0,13,1000,4000"), self.box("AAAA,15,16,500,600")])
        self.assertEqual(sorted(r for r in merged if r[0] != "AAAA"), sorted(rows[4:]))
        self.assertEqual(convert.merge(rows, "DDDD"), sorted(rows, key=lambda r: (r[1], r[2], r)))

    def test_source_tables_reproduce_the_synthetic_audit(self):
        files, _ = load({stem(5001): table(stem(5001), EXAMPLE)})
        text = convert.normalized(files, "AAAA")
        self.assertEqual(text.splitlines()[0], chorus.FIELDS)
        self.assertIn(f"MABI,MABI1001,20220520,{stem(5001)},600,AAAA,4,6,1500,3000", text)
        report = chorus.audit(StringIO(text), "AAAA", "BBBB", "2000", "3000")
        self.assertEqual(report["park"], "MABI")
        # Same counts as the A01 reference for these rows.
        self.assertEqual(report["eligible_ends"], {"in_band": 1, "out_of_band": 1, "none": 4})
        self.assertEqual(report["potential_pairs"], {"in_band": 1, "out_of_band": 1, "none": 1})
        self.assertEqual(report["both_bands"]["paired"], {"sites": 1, "site_days": 1})
        steps = coverage.funnel(files, "AAAA", "BBBB", Decimal(2000), Decimal(3000))
        self.assertEqual(steps["a_bouts"], 6)
        self.assertEqual({g: steps.get(g, 0) for g in chorus.GROUPS}, report["eligible_ends"])
        # Unmerged A boxes are refused by the audit, so a skipped merge cannot pass silently.
        with self.assertRaises(ValueError):
            chorus.audit(StringIO(convert.normalized(files, "DDDD")), "AAAA", "BBBB", "2000", "3000")


class CoverageTests(unittest.TestCase):
    def test_band_uses_isolated_boxes_only(self):
        rows = [("BBBB", Decimal(i * 10), Decimal(i * 10 + 1), Decimal(1000 + i), Decimal(3000 + i))
                for i in range(30)]
        rows += [("BBBB", Decimal(400), Decimal(402), Decimal(9), Decimal(99)),    # overlapped
                 ("CCCC", Decimal(401), Decimal(403), Decimal(5000), Decimal(6000)),
                 ("DDDD", Decimal(500), Decimal(501), Decimal(1), Decimal(2))]
        found = coverage.bands({"f": ("MABI1001", "d", rows)}, ["BBBB", "CCCC", "DDDD"])
        # Medians 1014.5 and 3014.5 round half to even.
        self.assertEqual(found["BBBB"], {"isolated_boxes": 30, "band_hz": ["1014", "3014"]})
        self.assertEqual(found["CCCC"], {"isolated_boxes": 0, "band_hz": None})
        self.assertEqual(found["DDDD"], {"isolated_boxes": 1, "band_hz": None})

    def test_candidates_rank_birds_by_recordings(self):
        def rows(*labels):
            return [(label, Decimal(i), Decimal(i + 1), Decimal(1), Decimal(2))
                    for i, label in enumerate(labels)]
        files = {"f1": ("MABI1001", "d1", rows("AAAA", "BBBB", "EACH", "CCCC", "CCCC")),
                 "f2": ("MABI1002", "d1", rows("BBBB", "EACH", "CCCC")),
                 "f3": ("MABI1002", "d2", rows("EACH", "AAAA", "AAAA", "AAAA"))}
        ranked = coverage.candidates(files, {"AAAA", "BBBB", "CCCC"})
        self.assertEqual([e["species"] for e in ranked], ["AAAA", "CCCC", "BBBB"])
        self.assertEqual(ranked[0], {"species": "AAAA", "recordings": 2, "boxes": 4})

    def test_observed_checks_labels_against_the_species_list(self):
        name = stem(5001)
        boxes = ["AAAA,0,40,1,2", "AAAA,10,11,1,2", "AAAA,41,42,1,2", "AAAA,44,45,1,2",
                 "EACH,5,6,1,2", "ZZZZ,7,8,1,2"]
        files, _, labels = convert.load(
            bundle({name: table(name, boxes)}),
            convert.read_recordings(StringIO(listing(name))))
        seen = coverage.observed(files, labels, {"AAAA": (True, 3), "EACH": (False, 1)})
        self.assertEqual(seen["labels_missing_from_species_list"], ["ZZZZ"])
        self.assertEqual(seen["label_counts_unlike_species_list"], {"AAAA": [4, 3]})
        self.assertEqual((seen["bird_labels"], seen["kept_boxes_without_bird_label"]), (1, 2))
        self.assertEqual((seen["kept_boxes_over_30s"], seen["kept_boxes_over_30s_top_label"]),
                         (1, ["AAAA", 1]))
        # The nested box overlaps, the next starts 1 s after the long box and the last 2 s later.
        self.assertEqual((seen["same_label_boxes_overlapping"], seen["same_label_gaps_under_2s"]),
                         (1, 1))
        self.assertEqual((seen["sites"], seen["days"], seen["site_days"]), (1, 1, 1))

    def test_shift_moves_only_third_species(self):
        rows = [("AAAA", Decimal(1), Decimal(2), Decimal(1), Decimal(2)),
                ("BBBB", Decimal(3), Decimal(4), Decimal(1), Decimal(2)),
                ("CCCC", Decimal(10), Decimal(12), Decimal(1), Decimal(2)),
                ("CCCC", Decimal(299), Decimal(302), Decimal(1), Decimal(2))]
        moved = coverage.shifted("AAAA", "BBBB")(rows)
        self.assertEqual(moved[1:3], rows[:2])
        self.assertEqual([r[1:3] for r in moved if r[0] == "CCCC"],
                         [(0, 2), (310, 312), (599, 600)])

    def test_stop_rule(self):
        def site(inside, outside):
            return {"eligible_ends": {"in_band": inside, "out_of_band": outside, "none": 0},
                    "potential_pairs": {"in_band": inside, "out_of_band": outside, "none": 0}}

        def decide(sites):
            ordered = sorted(sites, key=lambda s: sum(s["potential_pairs"].values()))
            return coverage.verdict(coverage.summary(sites), coverage.summary(ordered[:-1]))
        self.assertEqual(coverage.summary([site(5, 5), site(9, 4), site(0, 3)])["supporting_sites"], 1)
        self.assertEqual(decide([site(40, 40)] * 7), "thin")              # too few sites
        self.assertEqual(decide([site(40, 5)] * 19), "thin")              # 95 pairs out of band
        self.assertEqual(decide([site(40, 40)] * 8), "marginal")
        self.assertEqual(decide([site(40, 40)] * 12), "marginal")         # falls to 11 sites
        self.assertEqual(decide([site(40, 40)] * 13), "adequate")
        self.assertEqual(decide([site(40, 40)] * 13 + [site(400, 400)]), "marginal")  # one site dominates
        self.assertEqual(decide([site(40, 4)] * 13 + [site(40, 40)] * 8), "marginal")


if __name__ == "__main__":
    unittest.main()
