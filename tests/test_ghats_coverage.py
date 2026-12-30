"""Synthetic tests for S15 Western Ghats H05 coverage audit. No real data bundled."""

from decimal import Decimal
import hashlib
from io import StringIO
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from experiments.h05_chorus import audit as chorus
from experiments.h05_ghats_coverage import coverage as ghats
from experiments.h05_ghats_coverage import post_hoc
from experiments.h05_mabi_coverage import coverage as mabi_coverage

ANN_HEADER = "Filename,Start Time (s),End Time (s),Low Freq (kHz),High Freq (kHz),Species eBird Code"
SP_HEADER = "Species eBird Code,Scientific Name,Common Name"

# A01 pattern in kilohertz (frequencies / 1000), yielding 1 in_band, 1 out_of_band, 1 none pair.
# Includes a late box at 235..236 so the recording reaches >= 230 s.
EXAMPLE_KHZ = (
    ("spb", "0", "2", "2.0", "3.0"),
    ("spa", "4", "4.5", "1.5", "2.5"),
    ("spa", "4.2", "5", "1.8", "3.0"),
    ("spa", "5.5", "6", "1.6", "2.0"),
    ("spc", "5.85", "6.1", "2.2", "2.7"),
    ("spa", "9", "13", "1.5", "3.0"),
    ("spc", "10.85", "11.1", "2.2", "2.7"),
    ("spb", "13", "14", "2.0", "3.0"),
    ("spa", "16", "18", "1.5", "3.0"),
    ("spc", "17.85", "18.1", "2.9", "3.9"),
    ("spa", "21", "25", "1.5", "3.0"),
    ("spc", "22.85", "23.1", "2.9", "3.9"),
    ("spb", "25", "26", "2.0", "3.0"),
    ("spa", "28", "30", "1.5", "3.0"),
    ("spa", "33", "37", "1.5", "3.0"),
    ("spc", "235", "236", "0.5", "1.0"),
)


def wgh(seq, site="001", day="20181201", clock="072000", ext=".flac"):
    return f"WGH_{seq:04d}_{site}_{day}_{clock}{ext}"


def make_species(*codes):
    rows = [SP_HEADER] + [f"{c},Sci {c},Com {c}" for c in codes]
    return "\n".join(rows) + "\n"


def make_annotations(records, header=ANN_HEADER):
    """records: iterable of (filename, [(species, start, end, low_khz, high_khz), ...])."""
    rows = [header]
    for fname, boxes in records:
        for sp, start, end, low, high in boxes:
            rows.append(f"{fname},{start},{end},{low},{high},{sp}")
    return "\n".join(rows) + "\n"


def isolated_b(species="spb", n=30, start=60, low="2.0", high="3.0"):
    """Non-overlapping B boxes to establish a B band without touching early anchors."""
    return [(species, str(start + 3 * i), str(start + 3 * i + 1), low, high) for i in range(n)]


def khz_to_boxes(rows):
    return [(sp, Decimal(s), Decimal(e), Decimal(lo) * ghats.KHZ, Decimal(hi) * ghats.KHZ)
            for sp, s, e, lo, hi in rows]


class FilenameAndAuditabilityTests(unittest.TestCase):
    def test_valid_filenames_and_rejections(self):
        self.assertEqual(
            ghats.parse_filename("WGH_0106_001_20181201_072000.flac"),
            ("WGH_0106_001_20181201_072000", "0106", "001", "20181201", "072000", ".flac"),
        )
        self.assertEqual(
            ghats.parse_filename("WGH_0106_S01_20200515_235959.wav"),
            ("WGH_0106_S01_20200515_235959", "0106", "S01", "20200515", "235959", ".wav"),
        )
        self.assertEqual(
            ghats.parse_filename("WGH_12_PAL01A_20190105_000000"),
            ("WGH_12_PAL01A_20190105_000000", "12", "PAL01A", "20190105", "000000", ""),
        )
        for bad in (
            "",
            "ABC_0106_001_20181201_072000.flac",       # wrong prefix
            "WGH_0106_20181201_072000.flac",           # missing site token
            "WGH_0106_001_20181201_072000_extra.flac", # extra token
            "WGH_0106_001_20180230_072000.flac",       # invalid calendar date
            "WGH_0106_001_20181201_240000.flac",       # invalid hour
            "WGH_0106_001_20181201_076000.flac",       # invalid minute
            "WGH_0106_001_20181201_072060.flac",       # invalid second
            "WGH_0106_001_20181201_072000.mp3",        # unexpected extension
            "sub/WGH_0106_001_20181201_072000.flac",   # path separator
            "WGH_0106_s01_20181201_072000.flac",       # lowercase site prefix
        ):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    ghats.parse_filename(bad)

    def test_unparseable_filename_stops_as_not_auditable(self):
        ann = make_annotations([
            (wgh(1, "001", "20181201"), EXAMPLE_KHZ),
            ("mystery_recording.flac", EXAMPLE_KHZ),
        ])
        report = ghats.audit_streams(StringIO(ann), StringIO(make_species("spa", "spb", "spc")))
        self.assertEqual(report["verdict"], "not auditable")
        self.assertIn("unparseable_filename", report["not_auditable_reasons"])
        self.assertEqual(report["unparseable_recordings"], 1)

    def test_ambiguous_site_ids_stop_as_not_auditable(self):
        sp = make_species("spa", "spb", "spc")
        # Mixed numeric (001) and S-prefixed (S01) within one project.
        mixed = make_annotations([
            (wgh(1, "001", "20181201", "070000"), EXAMPLE_KHZ),
            (wgh(2, "S01", "20181202", "070000"), EXAMPLE_KHZ),
        ])
        rep = ghats.audit_streams(StringIO(mixed), StringIO(sp))
        self.assertEqual(rep["project_verdicts"]["palani"], "not auditable")
        self.assertIn("inconsistent_site_id_format", rep["projects"]["palani"]["not_auditable_reasons"])

        # Ambiguous zero-padding (01 vs 001).
        padded = make_annotations([
            (wgh(1, "01", "20181201", "070000"), EXAMPLE_KHZ),
            (wgh(2, "001", "20181202", "070000"), EXAMPLE_KHZ),
        ])
        rep = ghats.audit_streams(StringIO(padded), StringIO(sp))
        self.assertEqual(rep["project_verdicts"]["palani"], "not auditable")
        self.assertIn("ambiguous_site_id_padding", rep["projects"]["palani"]["not_auditable_reasons"])

        # Two distinct files with the exact same (site, date, time).
        dup_ts = make_annotations([
            (wgh(1, "001", "20181201", "070000"), EXAMPLE_KHZ),
            (wgh(2, "001", "20181201", "070000"), EXAMPLE_KHZ),
        ])
        rep = ghats.audit_streams(StringIO(dup_ts), StringIO(sp))
        self.assertEqual(rep["project_verdicts"]["palani"], "not auditable")
        self.assertIn("duplicate_site_timestamp", rep["projects"]["palani"]["not_auditable_reasons"])

        # Suffix letters (01A, 01B) are accepted. The plan would stop here: README, Deviations.
        alnum = make_annotations([
            (wgh(1, "01A", "20181201", "070000"), EXAMPLE_KHZ),
            (wgh(2, "01B", "20181202", "070000"), EXAMPLE_KHZ),
        ])
        rep = ghats.audit_streams(StringIO(alnum), StringIO(sp))
        self.assertEqual(rep["project_verdicts"]["palani"], "thin")

    def test_folder_guard_refuses_extra_files_and_bad_md5(self):
        ann = make_annotations([(wgh(1, "001", "20181201"), EXAMPLE_KHZ + tuple(isolated_b()))])
        sp = make_species("spa", "spb", "spc")
        with TemporaryDirectory() as tmp:
            folder = Path(tmp)
            (folder / "annotation.csv").write_text(ann, encoding="utf-8")
            (folder / "species.csv").write_text(sp, encoding="utf-8")
            # Wrong MD5 against pinned S15 digests is refused.
            with self.assertRaisesRegex(ValueError, "MD5 mismatch"):
                ghats.check_folder(folder)

            md5s = {
                "annotation.csv": hashlib.md5(ann.encode("utf-8")).hexdigest(),
                "species.csv": hashlib.md5(sp.encode("utf-8")).hexdigest(),
            }
            with patch.dict(ghats.EXPECTED_MD5, md5s):
                raw, meta = ghats.check_folder(folder)
                self.assertEqual(meta["annotation.csv"]["sha256"],
                                 hashlib.sha256(ann.encode("utf-8")).hexdigest())
                self.assertEqual(meta["species.csv"]["sha256"],
                                 hashlib.sha256(sp.encode("utf-8")).hexdigest())
                self.assertEqual(set(raw), {"annotation.csv", "species.csv"})

                # Any extra file (e.g. recording_location.txt) is refused.
                (folder / "recording_location.txt").write_text("UTM 0 0\n", encoding="utf-8")
                with self.assertRaisesRegex(ValueError, "unexpected file"):
                    ghats.check_folder(folder)

    def test_schema_errors_stop_as_not_auditable(self):
        good_ann = make_annotations([(wgh(1, "001", "20181201"), EXAMPLE_KHZ)])
        good_sp = make_species("spa", "spb", "spc")
        # Missing required column in annotation.csv.
        bad_ann = "Filename,Start Time (s),End Time (s),Low Freq (kHz),Species eBird Code\n"
        rep = ghats.audit_streams(StringIO(bad_ann), StringIO(good_sp))
        self.assertEqual(rep["verdict"], "not auditable")
        self.assertIn("annotation_column_high_matched_0", rep["not_auditable_reasons"])

        # Duplicate species code in species.csv.
        dup_sp = SP_HEADER + "\nspa,Sci a,Com a\nSPA,Sci a2,Com a2\n"
        rep2 = ghats.audit_streams(StringIO(good_ann), StringIO(dup_sp))
        self.assertEqual(rep2["verdict"], "not auditable")
        self.assertIn("species_duplicate_code", rep2["not_auditable_reasons"])

        # Empty filename row stops as not auditable.
        empty_fn = ANN_HEADER + "\n,1,2,1.0,2.0,spa\n"
        rep3 = ghats.audit_streams(StringIO(empty_fn), StringIO(good_sp))
        self.assertEqual(rep3["verdict"], "not auditable")
        self.assertIn("empty_filename_row", rep3["not_auditable_reasons"])

    def test_isolated_mode_cli_refuses_wrong_md5_with_exit_1(self):
        with TemporaryDirectory() as tmp:
            folder = Path(tmp)
            (folder / "annotation.csv").write_text(ANN_HEADER + "\n", encoding="utf-8")
            (folder / "species.csv").write_text(SP_HEADER + "\n", encoding="utf-8")
            proc = subprocess.run(
                [sys.executable, "-I", str(Path(ghats.__file__).resolve()), str(folder)],
                capture_output=True, text=True, check=False,
            )
            self.assertEqual(proc.returncode, 1)
            self.assertIn("MD5 mismatch", proc.stderr)


class ProjectAssignmentAndNoPoolingTests(unittest.TestCase):
    def test_project_date_boundaries_and_unassignable_stop(self):
        self.assertEqual(ghats.assign_project("20180701"), "palani")
        self.assertEqual(ghats.assign_project("20190731"), "palani")
        self.assertEqual(ghats.assign_project("20200301"), "anamalai")
        self.assertEqual(ghats.assign_project("20200331"), "anamalai")
        self.assertIsNone(ghats.assign_project("20200401"))  # excluded April 2020
        self.assertIsNone(ghats.assign_project("20200430"))
        self.assertEqual(ghats.assign_project("20200501"), "anamalai")
        self.assertEqual(ghats.assign_project("20210131"), "anamalai")
        for outside in ("20180630", "20190801", "20200229", "20210201"):
            self.assertIsNone(ghats.assign_project(outside))

        ann = make_annotations([
            (wgh(1, "001", "20181201"), EXAMPLE_KHZ),
            (wgh(2, "001", "20191015"), EXAMPLE_KHZ),  # in the gap between projects
        ])
        rep = ghats.audit_streams(StringIO(ann), StringIO(make_species("spa", "spb", "spc")))
        self.assertEqual(rep["verdict"], "not auditable")
        self.assertIn("unassignable_project_date", rep["not_auditable_reasons"])
        self.assertEqual(rep["unassignable_recordings"], 1)

    def test_projects_are_never_pooled_for_bands_candidates_or_verdict(self):
        # Put 20 isolated B boxes in Palani and 20 in Anamalai (40 if pooled, <30 each).
        # Neither project should get a B band, proving zero pooling across projects.
        pal_boxes = list(EXAMPLE_KHZ) + isolated_b("spb", n=20, start=60)
        ana_boxes = list(EXAMPLE_KHZ) + isolated_b("spb", n=20, start=60)
        ann = make_annotations([
            (wgh(1, "001", "20181201"), pal_boxes),
            (wgh(2, "001", "20200601"), ana_boxes),
        ])
        rep = ghats.audit_streams(StringIO(ann), StringIO(make_species("spa", "spb", "spc")))
        self.assertNotIn("verdict", rep)  # no pooled verdict
        self.assertEqual(rep["project_verdicts"], {"anamalai": "thin", "palani": "thin"})
        for p in ("anamalai", "palani"):
            self.assertEqual(rep["projects"][p]["b_bands"]["spb"]["isolated_boxes"], 23)
            self.assertIsNone(rep["projects"][p]["b_bands"]["spb"]["band_hz"])
            self.assertIsNone(rep["projects"][p]["primary"])

        # Same site label "001" in both projects stays separate and absent project is marked absent.
        only_ana = make_annotations([
            (wgh(1, "001", "20200601"), list(EXAMPLE_KHZ) + isolated_b("spb", n=30, start=60)),
        ])
        rep2 = ghats.audit_streams(StringIO(only_ana), StringIO(make_species("spa", "spb", "spc")))
        self.assertEqual(rep2["project_verdicts"]["palani"], "absent")
        self.assertEqual(rep2["projects"]["palani"]["kept_recordings"], 0)
        self.assertEqual(rep2["project_verdicts"]["anamalai"], "thin")
        self.assertEqual(rep2["projects"]["anamalai"]["primary"]["potential_pairs"],
                         {"in_band": 1, "out_of_band": 1, "none": 1})

    def test_palani_exceeds_11_arus_flag(self):
        sp = make_species("spa", "spb", "spc")
        recs_11 = [(wgh(i, f"{i:03d}", "20181201"), EXAMPLE_KHZ) for i in range(1, 12)]
        rep11 = ghats.audit_streams(StringIO(make_annotations(recs_11)), StringIO(sp))
        self.assertFalse(rep11["projects"]["palani"]["observed"]["exceeds_11_arus"])

        recs_12 = [(wgh(i, f"{i:03d}", "20181201"), EXAMPLE_KHZ) for i in range(1, 13)]
        rep12 = ghats.audit_streams(StringIO(make_annotations(recs_12)), StringIO(sp))
        self.assertTrue(rep12["projects"]["palani"]["observed"]["exceeds_11_arus"])


class UsableSpanAndControlsTests(unittest.TestCase):
    def test_usable_span_excludes_file_end_anchors_and_merges_before_clipping(self):
        # 1) A bout ending at 238.5 s has 1.5 s inside [0, 240] -> eligible.
        # 2) A bout ending at 238.6 s has only 1.4 s inside [0, 240] -> NOT eligible.
        # 3) A bout at 236..238.4 followed by A at 240.2..242 (gap 1.8 s < 2 s) merges
        #    on [0, 300] BEFORE clipping to 240, so 238.4 is NOT a false anchor.
        # 4) A bout entirely in [245, 250] is outside [0, 240] -> NOT eligible.
        f1 = khz_to_boxes([("spa", "236", "238.5", "2.0", "3.0")])
        f2 = khz_to_boxes([("spa", "236", "238.6", "2.0", "3.0")])
        f3 = khz_to_boxes([("spa", "236", "238.4", "2.0", "3.0"),
                           ("spa", "240.2", "242", "2.0", "3.0")])
        f4 = khz_to_boxes([("spa", "245", "250", "2.0", "3.0")])
        low, high = Decimal(2000), Decimal(3000)
        for name, boxes, expected_none in (
            ("f1_238_5", f1, 1),
            ("f2_238_6", f2, 0),
            ("f3_merged_past_240", f3, 0),
            ("f4_past_240", f4, 0),
        ):
            with self.subTest(case=name):
                res = ghats.audit_pair({name: ("001", "20181201", boxes)},
                                       "spa", "spb", low, high, "palani")
                self.assertEqual(res["eligible_ends"]["none"], expected_none)

        # Project with max_end < 230 s stops as "not auditable".
        short_ann = make_annotations([(wgh(1, "001", "20181201"), EXAMPLE_KHZ[:-1])])
        rep = ghats.audit_streams(StringIO(short_ann), StringIO(make_species("spa", "spb", "spc")))
        self.assertEqual(rep["project_verdicts"]["palani"], "not auditable")
        self.assertIn("max_end_below_230s", rep["projects"]["palani"]["not_auditable_reasons"])

    def test_clip_boundary_10s_control_counts_and_flags(self):
        # Build 10 in_band anchors: 1 exact at 10.0 s (10%, NOT >10%), 1 near at 20.05 s
        # (total 2/10 = 20% within 0.1 s -> artifact_within_0_1s True, artifact_exact_10s False).
        boxes = []
        end_times = ["10", "20.05", "34", "44", "54", "64", "74", "84", "94", "104"]
        for t in end_times:
            end = Decimal(t)
            boxes.append(("spa", str(end - 2), str(end), "1.5", "3.0"))
            boxes.append(("spc", str(end - Decimal("0.15")), str(end + Decimal("0.1")),
                          "2.0", "3.0"))
        boxes.append(("spc", "235", "236", "0.5", "1.0"))
        boxes += isolated_b("spb", n=30, start=120)
        ann = make_annotations([(wgh(1, "001", "20200601"), boxes)])
        rep = ghats.audit_streams(StringIO(ann), StringIO(make_species("spa", "spb", "spc")))
        clip = rep["projects"]["anamalai"]["controls"]["clip_boundary_10s"]
        self.assertEqual(clip["a_bouts_in_margins"], 10)
        self.assertEqual(clip["a_bouts_in_margins_on_10s"], 1)
        self.assertEqual(clip["a_bouts_in_margins_within_0_1s"], 2)
        self.assertEqual(clip["eligible_ends_on_10s"]["in_band"], 1)
        self.assertEqual(clip["eligible_ends_within_0_1s"]["in_band"], 2)
        self.assertFalse(clip["artifact_exact_10s"])   # 1/10 == 10% (not >10%)
        self.assertTrue(clip["artifact_within_0_1s"])  # 2/10 == 20% (>10%)

        # Adding one more exact 10 s ending makes 2/11 (>10%) -> artifact_exact_10s True.
        boxes.append(("spa", "108", "110", "1.5", "3.0"))
        boxes.append(("spc", "109.85", "110.1", "2.0", "3.0"))
        ann2 = make_annotations([(wgh(1, "001", "20200601"), boxes)])
        rep2 = ghats.audit_streams(StringIO(ann2), StringIO(make_species("spa", "spb", "spc")))
        clip2 = rep2["projects"]["anamalai"]["controls"]["clip_boundary_10s"]
        self.assertEqual(clip2["eligible_ends_on_10s"]["in_band"], 2)
        self.assertTrue(clip2["artifact_exact_10s"])

    def test_kilohertz_handling_and_unit_contradiction_stops(self):
        # Standard kHz values convert cleanly to Hz (2.0..3.0 kHz -> 2000..3000 Hz).
        boxes = list(EXAMPLE_KHZ) + isolated_b("spb", n=30, start=60, low="2.25", high="3.75")
        ann = make_annotations([(wgh(1, "001", "20200601"), boxes)])
        rep = ghats.audit_streams(StringIO(ann), StringIO(make_species("spa", "spb", "spc")))
        self.assertEqual(rep["projects"]["anamalai"]["b_bands"]["spb"]["band_hz"], ["2250", "3750"])

        self.assertEqual(rep["frequency_unit"], "khz")

        # A header naming Hz over kilohertz-sized values contradicts itself and stops.
        hz_header = ANN_HEADER.replace("(kHz)", "(Hz)")
        rep_hdr = ghats.audit_streams(
            StringIO(make_annotations([(wgh(1, "001", "20200601"), boxes)], header=hz_header)),
            StringIO(make_species("spa", "spb", "spc")),
        )
        self.assertEqual(rep_hdr["verdict"], "not auditable")
        self.assertIn("frequency_unit_contradiction", rep_hdr["not_auditable_reasons"])

        hz_boxes = [(sp, s, e, str(Decimal(lo) * 1000), str(Decimal(hi) * 1000))
                    for sp, s, e, lo, hi in boxes]

        # A header naming Hz over hertz-sized values agrees with itself: read as Hz, and
        # the result equals the kilohertz table exactly.
        rep_hz = ghats.audit_streams(
            StringIO(make_annotations([(wgh(1, "001", "20200601"), hz_boxes)], header=hz_header)),
            StringIO(make_species("spa", "spb", "spc")),
        )
        self.assertEqual(rep_hz["frequency_unit"], "hz")
        self.assertEqual(rep_hz["projects"], rep["projects"])

        # The unit boundary is the median high edge: exactly 24 is kilohertz, above it is not.
        self.assertEqual(ghats.frequency_unit(False, [Decimal(24)]), ("khz", None))
        self.assertEqual(ghats.frequency_unit(False, [Decimal("24.001")]),
                         (None, "frequency_unit_contradiction"))
        self.assertEqual(ghats.frequency_unit(True, [Decimal("24.001")]), ("hz", None))
        self.assertEqual(ghats.frequency_unit(True, [Decimal(24)]),
                         (None, "frequency_unit_contradiction"))

        # Values in Hz (e.g. 2000..3000) under a unitless header stop as not auditable.
        unitless = "filename,start,end,low,high,species"
        rep_val = ghats.audit_streams(
            StringIO(make_annotations([(wgh(1, "001", "20200601"), hz_boxes)], header=unitless)),
            StringIO(make_species("spa", "spb", "spc")),
        )
        self.assertEqual(rep_val["verdict"], "not auditable")
        self.assertIn("frequency_unit_contradiction", rep_val["not_auditable_reasons"])

    def test_nyquist_control_gives_zero_and_shift_wraps_at_240s(self):
        boxes = list(EXAMPLE_KHZ) + isolated_b("spb", n=30, start=60)
        ann = make_annotations([(wgh(1, "001", "20200601"), boxes)])
        rep = ghats.audit_streams(StringIO(ann), StringIO(make_species("spa", "spb", "spc")))
        controls = rep["projects"]["anamalai"]["controls"]
        self.assertEqual(controls["band_above_nyquist"],
                         {"eligible_ends": 0, "potential_pairs": 0})
        self.assertEqual(controls["third_species_shifted_120s"]["eligible_ends"],
                         {"in_band": 0, "out_of_band": 0, "none": 6})
        self.assertTrue(controls["third_species_shifted_120s"]["coupled"])

        # Direct wrap test for shifted_120s across 240 s boundary.
        rows = [
            ("spa", Decimal(1), Decimal(2), Decimal(1000), Decimal(2000)),
            ("spb", Decimal(3), Decimal(4), Decimal(1000), Decimal(2000)),
            ("spc", Decimal(119), Decimal(122), Decimal(1000), Decimal(2000)),
        ]
        moved = ghats.shifted_120s("spa", "spb")(rows)
        self.assertEqual([r[1:3] for r in moved if r[0] == "spc"],
                         [(Decimal(0), Decimal(2)), (Decimal(239), Decimal(240))])

    def test_long_box_unreadability_and_duration_gap_distributions(self):
        # 4 in_band anchors: 1 uses a 6 s C box (25%, readable); change a 2nd C box to 5.1 s
        # (2/4 = 50% > 25% -> unreadable_200ms True).
        def build(long_count):
            boxes = []
            for i in range(4):
                end = Decimal(20 + 20 * i)
                dur = Decimal("5.5") if i < long_count else Decimal("1.0")
                boxes.append(("spa", str(end - 2), str(end), "1.5", "3.0"))
                boxes.append(("spc", str(end - dur), str(end + Decimal("0.1")), "2.0", "3.0"))
            # Add a same-species gap <2 s and >=2 s plus overlap for observed stats.
            boxes += [
                ("spd", "10", "12", "1.0", "2.0"),
                ("spd", "11", "13", "1.0", "2.0"),      # overlap
                ("spd", "14", "15", "1.0", "2.0"),      # gap 1 s (<2 s)
                ("spd", "235", "236", "1.0", "2.0"),    # gap 220 s (>=2 s)
            ]
            boxes += isolated_b("spb", n=30, start=100)
            return make_annotations([(wgh(1, "001", "20200601"), boxes)])

        sp = make_species("spa", "spb", "spc", "spd")
        rep1 = ghats.audit_streams(StringIO(build(1)), StringIO(sp))["projects"]["anamalai"]
        self.assertFalse(rep1["controls"]["long_boxes_over_5s"]["unreadable_200ms"])
        self.assertEqual(rep1["controls"]["long_boxes_over_5s"]["c_box_over_5s"]["in_band"], 1)
        obs = rep1["observed"]
        self.assertEqual(obs["same_label_boxes_overlapping"], 1)
        self.assertEqual(obs["same_label_gaps_under_2s"], 1)
        self.assertIsNotNone(obs["box_duration_s"]["median"])
        self.assertIsNotNone(obs["same_label_nonneg_gap_s"]["median"])

        rep2 = ghats.audit_streams(StringIO(build(2)), StringIO(sp))["projects"]["anamalai"]
        self.assertTrue(rep2["controls"]["long_boxes_over_5s"]["unreadable_200ms"])
        self.assertEqual(rep2["controls"]["long_boxes_over_5s"]["c_box_over_5s"]["in_band"], 2)


class DuplicateMalformedAndStopRuleTests(unittest.TestCase):
    def test_duplicate_and_malformed_rows_attrition(self):
        f_ok = wgh(1, "001", "20181201")
        f_high = wgh(2, "001", "20181202")
        f_end = wgh(3, "001", "20181203")
        f_late = wgh(4, "001", "20181204")
        f_nan = wgh(5, "001", "20181205")
        f_neg = wgh(6, "001", "20181206")
        f_empty = wgh(7, "001", "20181207")
        f_cols = wgh(8, "001", "20181208")

        rows = [
            ANN_HEADER,
            # Valid recording: one uppercase/padded label, one exact duplicate, one clipped at 300s.
            f"{f_ok},1,2,1.0,2.0, SPA ",
            f"{f_ok},1,2,1.0,2.0,spa",
            f"{f_ok},299,300.5,1.0,2.0,spb",
            # One bad row per exclusion cause, each drops its whole recording.
            f"{f_high},1,2,2.0,2.0,spa",
            f"{f_high},3,4,1.0,2.0,spb",
            f"{f_end},5,4,1.0,2.0,spa",
            f"{f_late},300,301,1.0,2.0,spa",
            f"{f_nan},x,2,1.0,2.0,spa",
            f"{f_neg},-1,2,1.0,2.0,spa",
            f"{f_empty},1,2,1.0,2.0,   ",
            f"{f_cols},1,2,1.0",  # wrong field count
        ]
        _, kept, attrition, _, _, errors = ghats.parse_annotations(StringIO("\n".join(rows) + "\n"))
        self.assertEqual(errors, [])
        self.assertEqual(list(kept), [f_ok])
        self.assertEqual(kept[f_ok], [
            ("spa", Decimal(1), Decimal(2), Decimal(1000), Decimal(2000)),
            ("spb", Decimal(299), Decimal(300), Decimal(1000), Decimal(2000)),
        ])
        expected = dict(
            rows=11,
            recordings_seen=8,
            malformed_recordings=7,
            rows_in_malformed_recordings=8,
            kept_recordings=1,
            kept_boxes=2,
            duplicate=1,
            clipped_at_300s=1,
            label_normalized=1,
            excluding_rows_high_not_above_low=1,
            excluding_rows_end_not_after_start=1,
            excluding_rows_start_at_or_after_300s=1,
            excluding_rows_missing_or_non_numeric_bounds=1,
            excluding_rows_negative_or_non_finite_bounds=1,
            excluding_rows_empty_label=1,
            excluding_rows_wrong_field_count=1,
        )
        self.assertEqual({k: attrition[k] for k in expected}, expected)

    def test_stop_rule_exact_thresholds_including_just_above_25_percent(self):
        def site(inside, outside):
            return {
                "eligible_ends": {"in_band": inside, "out_of_band": outside, "none": 0},
                "potential_pairs": {"in_band": inside, "out_of_band": outside, "none": 0},
            }

        def decide(sites):
            ordered = sorted(sites, key=lambda s: sum(s["potential_pairs"].values()))
            return mabi_coverage.verdict(
                mabi_coverage.summary(sites), mabi_coverage.summary(ordered[:-1]), sites)

        # Thin boundary: <8 supporting sites or <100 pairs in either band condition.
        self.assertEqual(decide([site(40, 40)] * 7), "thin")
        self.assertEqual(decide([site(5, 5)] * 19 + [site(5, 4)]), "thin")  # 99 out_of_band
        self.assertEqual(decide([site(40, 40)] * 8), "marginal")           # exact 8 sites
        self.assertEqual(decide([site(5, 5)] * 20), "marginal")            # exact 100 pairs

        # Leave-largest-site-out boundary for 12 supporting sites and 400 pairs.
        self.assertEqual(decide([site(40, 40)] * 12), "marginal")  # 11 sites without largest
        self.assertEqual(decide([site(40, 40)] * 13), "adequate")  # 12 sites, 480 pairs left
        self.assertEqual(decide([site(21, 21)] * 20), "marginal")  # 399 pairs without largest
        self.assertEqual(decide([site(20, 20)] * 21), "adequate")  # 400 pairs without largest

        # Exact 25% share boundary: 250/1000 is adequate; 251/1002 (25.05%, rounds to 0.25) is marginal.
        rest = [site(58, 58)] * 12
        self.assertEqual(decide(rest + [site(54, 54), site(250, 250)]), "adequate")
        just_over = rest + [site(55, 55), site(251, 251)]
        self.assertEqual(mabi_coverage.summary(just_over)["largest_site_share"]["in_band"], 0.25)
        self.assertEqual(decide(just_over), "marginal")
        for heavy in (site(251, 250), site(250, 251)):
            self.assertEqual(decide(rest + [site(55, 55), heavy]), "marginal")


class ProjectVerdictTests(unittest.TestCase):
    """The verdict and the primary pair as run_project returns them, on invented boxes."""

    @staticmethod
    def project(recordings_per_site):
        boxes = khz_to_boxes(EXAMPLE_KHZ)  # one pair in each band condition
        return {f"{site:03d}_{i}": (f"{site:03d}", f"202006{1 + i % 30:02d}", boxes)
                for site, n in enumerate(recordings_per_site, 1) for i in range(n)}

    def test_run_project_reaches_every_verdict(self):
        for recordings_per_site, verdict in (
            ([15] * 7, "thin"),              # 105 pairs, 7 supporting sites
            ([13] * 8, "marginal"),          # 104 pairs, 8 supporting sites
            ([34] * 13, "adequate"),         # 408 pairs on 12 sites without the largest
            ([37] * 12, "marginal"),         # 444 pairs, but 11 sites without the largest
            ([34] * 12 + [140], "marginal"), # 408 on 12 without it, but it holds 140 of 548
        ):
            with self.subTest(sites=recordings_per_site):
                report = ghats.run_project(
                    self.project(recordings_per_site), {"spa", "spb"}, "anamalai")
                self.assertEqual((report["primary"]["a"], report["primary"]["b"]), ("spa", "spb"))
                total = sum(recordings_per_site)
                self.assertEqual(report["primary_summary"]["potential_pairs"],
                                 {"in_band": total, "out_of_band": total, "none": total})
                self.assertEqual(report["verdict"], verdict)

    def test_run_project_selects_the_primary_pair_by_the_frozen_order(self):
        # The layout of the A02 test, with one tie made harder: each sort key decides once.
        rows = khz_to_boxes(EXAMPLE_KHZ[:15])
        inside, both, bare = rows[:8], rows[:13], rows[12:]  # pairs: in, in and out, none

        def recording(block, a, b, shift):
            names = {"spa": a, "spb": b, "spc": "CCCC"}
            boxes = [(names[sp], s, e, lo + shift, hi + shift) for sp, s, e, lo, hi in block]
            boxes += [(b, Decimal(100 + 3 * i), Decimal(101 + 3 * i),
                       Decimal(2000 + shift), Decimal(3000 + shift)) for i in range(5)]
            return boxes + [("CCCC", Decimal(235), Decimal(236), Decimal(500), Decimal(900))]

        layout = [
            ("AAAA", "BBBB", 0, {"001": [both] * 5 + [inside] * 4, "002": [both]}),
            ("DDDD", "EEEE", 3000, {"003": [both] * 7, "004": [both] + [bare] * 13}),
            ("GGGG", "HHHH", 6000, {"005": [both] * 12}),
            ("JJJJ", "KKKK", 9000, {"006": [both] * 4, "007": [both] * 4, "008": [both] * 4}),
            # In more recordings than DDDD, so it comes first in the grid and only the code decides.
            ("MMMM", "EEEE", 3000, {"009": [both] * 7, "010": [both] + [bare] * 14}),
        ]
        files = {}
        for a, b, shift, sites in layout:
            for site, blocks in sites.items():
                for i, block in enumerate(blocks):
                    files[f"r{len(files):03d}"] = (
                        site, f"202006{10 + i}", recording(block, a, b, shift))
        birds = {code for a, b, *_ in layout for code in (a, b)} | {"CCCC"}
        report = ghats.run_project(files, birds, "anamalai")
        # Columns: supporting sites, sites with both bands, pairs in band, pairs out of band.
        grid = {(row[0], row[1]): row[2:6] for row in report["grid"]}
        self.assertEqual(grid["DDDD", "EEEE"], [1, 2, 8, 8])
        self.assertEqual(grid["JJJJ", "KKKK"], [0, 3, 12, 12])  # loses on supporting sites
        self.assertEqual(grid["GGGG", "HHHH"], [1, 1, 12, 12])  # then on sites with both bands
        self.assertEqual(grid["AAAA", "BBBB"], [1, 2, 10, 6])   # then on the smaller pair total
        self.assertEqual(grid["MMMM", "EEEE"], [1, 2, 8, 8])    # then on codes
        self.assertEqual((report["primary"]["a"], report["primary"]["b"]), ("DDDD", "EEEE"))
        self.assertEqual(report["verdict"], "thin")
        # 004 holds the most pairs once `none` is counted. Only the two band conditions rank.
        reduced = report["without_largest_site"]
        self.assertEqual(reduced["site"], "003")
        self.assertEqual(reduced["potential_pairs"], {"in_band": 1, "out_of_band": 1, "none": 13})


class PostHocTests(unittest.TestCase):
    def test_malformed_rows_are_counted_and_only_they_are_dropped(self):
        header = ANN_HEADER.replace("kHz", "Hz")
        hertz = [(sp, s, e, str(int(Decimal(lo) * 1000)), str(int(Decimal(hi) * 1000)))
                 for sp, s, e, lo, hi in EXAMPLE_KHZ + tuple(isolated_b())]
        text = make_annotations([
            (wgh(1, "001", "20200601"), hertz + hertz[:1]),                      # one duplicate
            (wgh(2, "002", "20200602"), hertz + [("spa", "50", "50", "1500", "3000")]),
            (wgh(3, "001", "20181201"), hertz + [("spa", "50", "51", "3000", "1500")]),
        ], header)
        n = len(hertz)
        count = post_hoc.recount(text)
        self.assertEqual(
            [count[k] for k in ("rows", "recordings", "malformed_recordings", "zero_length_rows",
                                "rows_in_malformed_recordings", "duplicate_boxes", "kept_boxes")],
            [3 * n + 3, 3, 2, 1, 2 * n + 2, 1, n])
        self.assertEqual(count["malformed_rows_by_cause"],
                         {"end_not_after_start": 1, "high_not_above_low": 1})
        anamalai = count["projects"]["anamalai"]
        self.assertEqual((anamalai["kept_recordings"], anamalai["excluded_recordings"],
                          anamalai["excluded_rows"]), (1, 1, n + 1))
        self.assertEqual(count["projects"]["palani"]["excluded_recordings"], 1)

        rerun = post_hoc.sensitivity(text, make_species("spa", "spb"))
        self.assertEqual(rerun["rows_dropped"], 2)
        self.assertEqual(rerun["projects"]["anamalai"]["kept_recordings"], 2)
        self.assertEqual(rerun["projects"]["anamalai"]["kept_boxes"], 2 * n)
        self.assertEqual(rerun["projects"]["palani"]["kept_recordings"], 1)
        self.assertEqual(rerun["projects"]["anamalai"]["verdict"], "thin")


class NoPostAnchorLeakageTests(unittest.TestCase):
    def test_b_boxes_at_or_after_anchor_never_influence_audit_pair(self):
        # Real anchor at 6 s (in_band, B recency = 4 s) and control bout [235, 240]
        # (pseudo-anchor at t = 237 s, B at [231, 233] giving recency = 4 s). Because
        # control ends at 240 s, 240 s is outside the 1.5 s margin and is not an anchor.
        # Adding/moving B boxes at >=6 s (clear of 231..233) or >=237 s lies strictly at
        # or after all anchors and must never change the audit output.
        base = khz_to_boxes([
            ("spb", "0", "2", "2.0", "3.0"),
            ("spa", "4", "6", "1.5", "3.0"),
            ("spc", "5.85", "6.1", "2.2", "2.7"),
            ("spb", "231", "233", "2.0", "3.0"),
            ("spa", "235", "240", "1.5", "3.0"),
            ("spc", "236.85", "237.1", "2.2", "2.7"),
        ])
        low, high = Decimal(2000), Decimal(3000)
        ref_files = {"f1": ("001", "20200601", base)}
        ref_audit = ghats.audit_pair(ref_files, "spa", "spb", low, high, "anamalai")
        ref_funnel = ghats.funnel_and_controls(ref_files, "spa", "spb", low, high)
        self.assertEqual(ref_audit["potential_pairs"]["in_band"], 1)

        variants = [
            base + khz_to_boxes([("spb", "6.0", "6.8", "2.0", "3.0")]),
            base + khz_to_boxes([("spb", "6.5", "7.4", "2.1", "2.9"),
                                 ("spb", "237.0", "238.0", "2.0", "3.0")]),
            base + khz_to_boxes([("spb", "237.5", "238.4", "0.5", "8.0"),
                                 ("spb", "241", "245", "2.0", "3.0")]),
        ]
        for idx, boxes in enumerate(variants):
            with self.subTest(variant=idx):
                files = {"f1": ("001", "20200601", boxes)}
                self.assertEqual(
                    ghats.audit_pair(files, "spa", "spb", low, high, "anamalai"),
                    ref_audit,
                )
                self.assertEqual(
                    ghats.funnel_and_controls(files, "spa", "spb", low, high),
                    ref_funnel,
                )

    def test_opposite_post_anchor_b_outcomes_yield_identical_h05_report(self):
        # Compare four datasets spanning opposite B responses in [anchor+0.5, anchor+1.3]:
        # silent, B after in_band only, B after out_of_band only, and B after both.
        # B at [10, 12] keeps control recency at t=16 fixed at 4 s regardless of B at [6.5, 7.3],
        # and spd at [6.4, 7.6] keeps any post-anchor B non-isolated so B's band is unchanged.
        def build_dataset(b_after_in, b_after_out):
            in_rec = [
                ("spb", "0", "2", "2.0", "3.0"),
                ("spa", "4", "6", "1.5", "3.0"),
                ("spc", "5.85", "6.1", "2.2", "2.7"),
                ("nonbird", "6.4", "7.6", "0.5", "0.9"),
                ("spb", "10", "12", "2.0", "3.0"),
                ("spa", "14", "18", "1.5", "3.0"),
                ("spc", "15.85", "16.1", "2.2", "2.7"),
                ("spc", "235", "236", "0.5", "0.9"),
            ] + isolated_b("spb", n=15, start=60)
            out_rec = [
                ("spb", "0", "2", "2.0", "3.0"),
                ("spa", "4", "6", "1.5", "3.0"),
                ("spc", "5.85", "6.1", "2.9", "3.9"),
                ("nonbird", "6.4", "7.6", "0.5", "0.9"),
                ("spb", "10", "12", "2.0", "3.0"),
                ("spa", "14", "18", "1.5", "3.0"),
                ("spc", "15.85", "16.1", "2.9", "3.9"),
                ("spc", "235", "236", "0.5", "0.9"),
            ] + isolated_b("spb", n=15, start=60)
            if b_after_in:
                in_rec.append(("spb", "6.5", "7.3", "2.0", "3.0"))
            if b_after_out:
                out_rec.append(("spb", "6.5", "7.3", "2.0", "3.0"))
            ann = make_annotations([
                (wgh(1, "001", "20200601", "060000"), in_rec),
                (wgh(2, "001", "20200601", "061000"), out_rec),
            ])
            return ghats.audit_streams(
                StringIO(ann), StringIO(make_species("spa", "spb", "spc"))
            )["projects"]["anamalai"]

        r_none = build_dataset(False, False)
        r_in = build_dataset(True, False)
        r_out = build_dataset(False, True)
        r_both = build_dataset(True, True)
        self.assertEqual(r_none["primary"]["potential_pairs"],
                         {"in_band": 1, "out_of_band": 1, "none": 0})
        # Opposite behavioral outcomes (B after in_band vs B after out_of_band) give the exact
        # same complete project report down to every field.
        self.assertEqual(r_in, r_out)
        # Adding or deleting post-anchor B boxes leaves every opportunity count and control intact.
        audit_keys = (
            "b_bands", "grid", "primary", "primary_summary", "primary_funnel",
            "without_largest_site", "leave_one_site_out", "verdict",
        )
        for other in (r_in, r_out, r_both):
            for key in audit_keys:
                self.assertEqual(other[key], r_none[key], msg=f"mismatch in {key}")
            for ctrl in ("band_above_nyquist", "third_species_shifted_120s", "clip_boundary_10s"):
                self.assertEqual(other["controls"][ctrl], r_none["controls"][ctrl])
            self.assertEqual(
                other["controls"]["long_boxes_over_5s"]["c_box_over_5s"],
                r_none["controls"]["long_boxes_over_5s"]["c_box_over_5s"],
            )


if __name__ == "__main__":
    unittest.main()
