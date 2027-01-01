"""Unit tests for experiments/h05_mabi_coverage/label_counts.py on invented tables only."""

from io import BytesIO, StringIO
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
import zipfile

from experiments.h05_mabi_coverage import convert, label_counts

LISTING = ("Dataset_ID,ItemID,Recording_FileName,Annotation_FileName,Year,Date,Time,"
           "SiteID,ParkID,Round1_Annotator,Round2_Annotator,Round3_Annotator,ExtraCol")
SPECIES_UNFILTERED = ("AOU_Code,IsBird,Common_Name,Scientific_Name,Family,"
                      "N_DatasetACAD,N_DatasetMABI,N_DatasetSIMR,ExtraCol")
SPECIES_FILTERED = "AOU_Code,IsBird,Common_Name,Scientific_Name,Family,N_DatasetMABI"


def stem(item, site="MABI1001", day="20220520"):
    return f"{item}.01.01x.{site}_{day}_060000"


def make_table(name, rows):
    """Build a Raven TSV table from tuples of (sel, view, ch, start, end, low, high, label, bg)."""
    lines = ["\t".join(convert.HEADER)]
    for sel, view, ch, start, end, low, high, label, bg in rows:
        lines.append("\t".join([str(sel), view, str(ch), str(start), str(end),
                                str(low), str(high), name + ".flac", label, bg]))
    return "\r\n".join(lines) + "\r\n"


def make_zip(tables, folder="DatasetMABI"):
    buf = BytesIO()
    with zipfile.ZipFile(buf, "w") as archive:
        for name, text in tables.items():
            archive.writestr(f"{folder}/{name}.txt", text)
    buf.seek(0)
    return buf


def make_listing(*names, extra_rows=()):
    rows = [LISTING]
    for name in names:
        item, site, day = convert.MEMBER.fullmatch(f"DatasetMABI/{name}.txt").groups()[1:]
        rows.append(f"DatasetMABI,{item},{name}.flac,{name}.txt,2022,{day},0601,{site},"
                    f"MABI,A10_Amateur,A02_Experienced,A01_Experienced,ignored")
    rows.extend(extra_rows)
    return "\n".join(rows) + "\n"


class LabelCountsTests(unittest.TestCase):
    def test_streaming_metadata_filters_unfiltered_and_filtered_tables(self):
        unfiltered = "\n".join([
            SPECIES_UNFILTERED,
            "BCCH,Yes,Black-capped Chickadee,Poecile atricapillus,Paridae,10,5,3,x",
            "ACADONLY,Yes,Other Bird,Genus sp,Fam,99,0,12,y",
            "EMPTYMABI,Yes,Other Bird 2,Genus sp2,Fam,4,,1,z",
            "EACH,No,Eastern Chipmunk,Tamias striatus,NA,1,2,0,w",
            "????,Maybe,Unknown,NA,NA,7,1,4,v",
        ])
        filtered = "\n".join([
            SPECIES_FILTERED,
            "BCCH,Yes,Black-capped Chickadee,Poecile atricapillus,Paridae,5",
            "EACH,No,Eastern Chipmunk,Tamias striatus,NA,2",
            "????,Maybe,Unknown,NA,NA,1",
        ])
        expected = {"BCCH": ("Yes", 5), "EACH": ("No", 2), "????": ("Maybe", 1)}
        self.assertEqual(label_counts.read_species_table(StringIO(unfiltered)), expected)
        self.assertEqual(label_counts.read_species_table(StringIO(filtered)), expected)

        dup = "\n".join([SPECIES_FILTERED, "BCCH,Yes,a,b,c,2", "bcch ,Yes,a,b,c,3"])
        with self.assertRaises(ValueError):
            label_counts.read_species_table(StringIO(dup))

    def test_other_parks_and_mismatches_are_refused(self):
        mabi = stem(5001)
        acad = "6001.41.01x.ACAD3002_20220519_050000"
        good = make_table(mabi, [(1, "Spectrogram 1", 1, "1", "2", "1000", "2000", "BCCH", "")])
        listed = convert.read_recordings(StringIO(make_listing(
            mabi,
            extra_rows=[
                "DatasetACAD,6001,a.flac,a.txt,2022,20220519,0541,ACAD3002,ACAD,a,b,c,x",
                "DatasetSIMR,7001,s.flac,s.txt,2022,20220601,0700,MABI1001,MABI,a,b,c,y",
            ],
        )))
        species = {"BCCH": ("Yes", 1)}
        for archive in (
            make_zip({acad: good}, folder="DatasetACAD"),
            make_zip({mabi: good}, folder="DatasetSIMR"),
            make_zip({mabi: good, acad: good}),
            make_zip({mabi: good.replace(mabi, acad)}),
            make_zip({mabi: good, stem(5002): good}),
        ):
            with self.assertRaises(ValueError):
                label_counts.count_all(archive, listed, species)

    def test_counts_sites_species_and_every_rule_on_invented_tables(self):
        f1 = stem(5001, site="MABI1001", day="20220520")
        f2 = stem(5002, site="MABI1002", day="20220521")

        # File 1: valid recording exercising views, channels, trimming, duplicates, background,
        # boundary edges, long boxes, rounded-1s collisions and non-bird codes.
        rows_f1 = [
            (1, "Spectrogram 1", 1, "0", "1.2", "2000", "4000", "BCCH", ""),           # start == 0
            (2, "Spectrogram 1", 1, "10.1", "11.1", "2000", "4000", "BCCH", ""),       # base
            (3, "Spectrogram 1", 1, "10.1", "11.1", "2000", "4000", "BCCH", ""),       # exact dup
            (4, "Spectrogram 1", 1, "10.2", "11.2", "2100", "4100", "BCCH", ""),       # rounded-1s dup of #2
            (5, "Spectrogram 1", 1, "20", "55", "0", "3000", "BCCH", "CALL"),          # >30s, low==0, bg
            (6, "Waveform 1", 2, "598", "600", "1000", "17000", "BCCH", ""),           # non-spec, ch2, end==600, >16k
            (7, "Spectrogram 1", 1, "70", "72", "1000", "3000", " AAAA ", "BCCH"),     # trimmed, mentions BCCH in bg
            (8, "Spectrogram 1", 1, "80", "82", "1000", "3000", "EACH", ""),           # mammal
            (9, "Spectrogram 1", 1, "90", "92", "1000", "3000", "????", ""),           # unknown
        ]
        # File 2: malformed recording (high <= low on AAAA) carrying 1 BCCH and 1 EACH.
        rows_f2 = [
            (1, "Spectrogram 1", 1, "5", "6", "2000", "4000", "BCCH", ""),
            (2, "Spectrogram 1", 1, "7", "8", "3000", "3000", "AAAA", ""),             # invalid: high <= low
            (3, "Spectrogram 1", 1, "9", "10", "1000", "2000", "EACH", ""),
        ]

        listed = convert.read_recordings(StringIO(make_listing(f1, f2)))
        species = label_counts.read_species_table(StringIO("\n".join([
            SPECIES_UNFILTERED,
            "BCCH,Yes,Chickadee,Poecile atricapillus,Paridae,100,6,50,x",
            "AAAA,Yes,Bird A,Genus a,Fam,0,2,0,x",
            "EACH,No,Chipmunk,Tamias striatus,NA,0,2,0,x",
            "????,Maybe,Unknown,NA,NA,0,1,0,x",
        ])))
        report = label_counts.count_all(
            make_zip({f1: make_table(f1, rows_f1), f2: make_table(f2, rows_f2)}),
            listed,
            species,
        )

        # Sites
        self.assertEqual(report["sites"]["recording_metadata_rows"], 2)
        self.assertEqual(report["sites"]["recording_metadata_sites"], 2)
        self.assertEqual(report["sites"]["annotation_table_sites"], 2)
        self.assertTrue(report["sites"]["site_counts_match"])
        self.assertEqual(report["sites"]["site_ids"], ["MABI1001", "MABI1002"])
        self.assertEqual(report["sites"]["date_range"], ["20220520", "20220521"])

        # Species
        sp = report["species"]
        self.assertEqual(sp["metadata_positive_codes"], 4)
        self.assertEqual(sp["metadata_is_bird_counts"], {"Maybe": 1, "No": 1, "Yes": 2})
        self.assertEqual(sp["metadata_total_boxes"], 11)
        self.assertEqual(sp["table_total_boxes"], 12)
        self.assertEqual(sp["table_bird_boxes"], 9)
        self.assertEqual(sp["table_non_bird_boxes_all_files"], 3)
        self.assertEqual(sp["table_non_bird_boxes_kept_files"], 2)
        self.assertEqual(sp["codes_missing_from_metadata"], [])
        self.assertEqual(sp["codes_missing_from_tables"], [])

        # Table checks
        tc = report["table_checks"]
        self.assertEqual(tc["views"], {"Spectrogram 1": 11, "Waveform 1": 1})
        self.assertEqual(tc["channels"], {"1": 11, "2": 1})
        self.assertEqual(tc["trimmed_label_rows"], 1)
        self.assertEqual(tc["trimmed_raw_labels"], {" AAAA ": 1})
        self.assertEqual(tc["duplicates"]["exact_box_within_file"], 1)
        self.assertEqual(tc["malformed_recordings"], 1)
        self.assertEqual(tc["rows_in_malformed_recordings"], 3)
        self.assertEqual(tc["bcch_rows_in_malformed_recordings"], 1)
        self.assertEqual(tc["labels_in_malformed_recordings"], 3)
        self.assertEqual(tc["invalid_bound_rows_by_label"], {"AAAA": {"high_not_above_low": 1}})

        # BCCH summary and rule comparisons
        bcch = report["bcch"]
        self.assertEqual(bcch["metadata_boxes"], 6)
        self.assertEqual(bcch["table_boxes"], 7)
        self.assertEqual(bcch["recordings_with_bcch"], 2)
        self.assertEqual(bcch["nonempty_background_boxes"], 1)
        self.assertEqual(bcch["nonempty_background_values"], {"CALL": 1})
        self.assertEqual(bcch["non_bcch_rows_mentioning_bcch_in_background"], 1)

        rules = bcch["rules"]
        self.assertEqual(rules["all_rows_trimmed_upper"], {
            "bcch_boxes": 7, "bcch_diff": 1, "other_labels_matching": 3,
            "other_labels_mismatched": 0, "unlisted_labels": 0, "total_boxes": 12,
        })
        self.assertEqual(rules["all_rows_raw_exact"], {
            "bcch_boxes": 7, "bcch_diff": 1, "other_labels_matching": 2,
            "other_labels_mismatched": 1, "unlisted_labels": 1, "total_boxes": 12,
        })
        self.assertEqual(rules["spectrogram_view_only"]["bcch_boxes"], 6)
        self.assertEqual(rules["channel_1_only"]["bcch_boxes"], 6)
        self.assertEqual(rules["dedup_exact_box"]["bcch_boxes"], 6)
        self.assertEqual(rules["drop_invalid_bound_rows"]["other_labels_matching"], 2)
        self.assertEqual(rules["exclude_malformed_recordings"]["bcch_boxes"], 6)
        self.assertEqual(rules["exclude_malformed_recordings"]["other_labels_matching"], 1)
        self.assertEqual(rules["drop_clipped_or_above_nyquist"]["bcch_boxes"], 6)
        self.assertEqual(rules["drop_nonempty_background"]["bcch_boxes"], 6)
        self.assertEqual(rules["drop_start_zero"]["bcch_boxes"], 6)
        self.assertEqual(rules["drop_end_600"]["bcch_boxes"], 6)
        self.assertEqual(rules["drop_low_zero"]["bcch_boxes"], 6)
        self.assertEqual(rules["drop_duration_over_30s"]["bcch_boxes"], 6)
        self.assertEqual(rules["dedup_rounded_1s_time"]["bcch_boxes"], 5)

    def test_cli_rejects_wrong_zip_sha256(self):
        script = Path(__file__).resolve().parents[1] / "experiments/h05_mabi_coverage/label_counts.py"
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            f1 = stem(5001)
            (folder / "DatasetMABI_Annotations.zip").write_bytes(
                make_zip({f1: make_table(f1, [(1, "Spectrogram 1", 1, "1", "2", "1000", "2000", "BCCH", "")])}).getvalue()
            )
            (folder / "recording_metadata.csv").write_text(make_listing(f1), encoding="utf-8")
            (folder / "species_metadata.csv").write_text(
                SPECIES_FILTERED + "\nBCCH,Yes,Chickadee,Poecile atricapillus,Paridae,1\n",
                encoding="utf-8",
            )
            proc = subprocess.run(
                [sys.executable, "-I", str(script), str(folder)],
                capture_output=True,
                text=True,
            )
            self.assertNotEqual(proc.returncode, 0)
            self.assertIn("DatasetMABI_Annotations.zip is not the pinned S08 version", proc.stderr)


if __name__ == "__main__":
    unittest.main()
