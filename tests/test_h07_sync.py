import importlib.util
import io
import json
from math import floor
from pathlib import Path
import struct
import subprocess
import sys
import tempfile
import unittest
from unittest import mock

from experiments.h07_sync import audit as a
from experiments.h07_sync import extract

STEMS = [f"BP_2021-01-01_{6 + i * 7 // 60:02d}-{i * 7 % 60:02d}-00_77_{i * 20000:07d}" for i in range(12)]


def event(on, off, rate=a.RATE, mode=floor, pad=0, slots=2, bird="b1", color="red", idx=0,
          group="juvExpBP01", stem=STEMS[0], pose=None, pad_sec=None):
    """An invented call. Frames follow the given rate, pose is valid everywhere unless given."""
    f_on, f_off = mode(rate * on), mode(rate * off)
    length = f_off - f_on + 1 + 2 * pad
    pose = pose or ["v" * length] * slots
    return {"id": f"{group}/{stem}/{(f_on + f_off) // 2}/{bird}", "experiment": group,
            "date": "2021-01-01", "video_stem": stem, "bird_name": bird, "bird_color": color,
            "vocalizer_idx": idx, "n_frames": len(pose[0]), "pose_shape": [len(pose[0]), slots, 5, 3],
            "pose": pose, "event_onset_sec": on, "event_offset_sec": off,
            "event_onset_frame": f_on, "event_offset_frame": f_off,
            "context_pad_sec": pad / a.RATE if pad_sec is None else pad_sec}


def overlapping(row, *others):
    """The row as an overlap row that lists itself and others as (bird, color, on, off)."""
    calls = [(row["bird_name"], row["bird_color"], row["event_onset_frame"],
              row["event_offset_frame"]), *others]
    names, colors, on, off = map(list, zip(*calls))
    return {**row, "overlap_caller_bird_names": names, "overlap_caller_bird_colors": colors,
            "overlap_caller_onset_frame": on, "overlap_caller_offset_frame": off}


def spread_calls(**kw):
    """Calls through the whole file, so every third has events."""
    return [event(5 + 4.07 * i, 5.13 + 4.07 * i, **kw) for i in range(100)]


class FrameScaleTests(unittest.TestCase):
    def test_recovers_a_planted_47_hz_scale(self):
        scale = a.frame_scale(spread_calls(rate=47.0))
        self.assertEqual((scale["best_rule"], scale["best_rule_rate"]), ("floor_47", "47"))
        for cell in scale["thirds"].values():
            self.assertGreater(cell["events"], 20)
            self.assertEqual(cell["floor_47"]["exact"], 1)
            self.assertLess(cell["floor_documented"]["within_1"], 0.1)
        self.assertAlmostEqual(scale["least_squares_frames_per_second"], 47, 1)
        self.assertLess(scale["control_48_hz"]["within_1"], 0.05)

    def test_recovers_the_documented_rate(self):
        scale = a.frame_scale(spread_calls())
        self.assertEqual(scale["best_rule_rate"], "documented")
        self.assertEqual(scale["thirds"]["last"]["floor_documented"]["exact"], 1)
        self.assertLess(scale["thirds"]["last"]["floor_47"]["within_1"], 0.05)

    def test_control_rate_is_seen_when_planted(self):
        scale = a.frame_scale(spread_calls(rate=48.0))
        self.assertEqual(scale["control_48_hz"]["within_1"], 1)
        self.assertEqual(scale["control_48_hz"]["events_after_10_s"], 98)

    def test_both_boundaries_must_fit(self):
        calls = spread_calls(rate=47.0)
        for row in calls:
            row["event_offset_frame"] += 9
        self.assertEqual(a.frame_scale(calls)["thirds"]["middle"]["floor_47"]["within_1"], 0)

    def test_thirds_are_cut_on_published_seconds(self):
        cut = a.FILE_SECONDS / 3
        self.assertEqual([a.third(s) for s in (0, cut - 0.01, cut + 0.01, 2 * cut + 0.01, 500)],
                         [0, 0, 1, 2, 2])

    def test_missing_and_reversed_times_are_named(self):
        row = event(3, 3.2)
        self.assertIsNone(a.timed(row))
        self.assertEqual(a.timed({**row, "event_onset_sec": None}), "time_missing")
        self.assertEqual(a.timed({**row, "event_offset_sec": 3}), "onset_not_before_offset")


class ExtentTests(unittest.TestCase):
    def test_seconds_past_the_file_point_to_a_frame_scale(self):
        late = event(424.0, 424.2, rate=47.0)  # frame 19928 is inside 20,000, the second is not
        found = a.extent([late], {STEMS[0]: ["19932.mp4"]})
        self.assertEqual(found["events_ending_after_the_file"], 1)
        self.assertEqual(found["events_with_frame_at_or_past_file_frames"], 0)
        self.assertEqual(found["events_with_frame_past_47_hz_limit"], 1)
        self.assertEqual((found["largest_clip_name"], found["clip_names_past_47_hz_limit"]),
                         (19932, 1))

    def test_seconds_inside_the_file(self):
        found = a.extent([event(415.0, 415.2, rate=47.0)], {})
        self.assertEqual(found["events_ending_after_the_file"], 0)
        self.assertEqual(found["events_in_last_2_percent_of_file_seconds"], 1)
        self.assertEqual(found["events_with_frame_past_47_hz_limit"], 0)
        self.assertEqual(found["events_starting_before_the_file"], 0)

    def test_both_ends_are_held_to_the_file_without_slack(self):
        found = a.extent([event(419.3, a.FILE_SECONDS + 0.01, rate=47.0)], {})
        self.assertEqual(found["events_ending_after_the_file"], 1)
        row = event(0.1, 0.3)
        for early in ({"event_onset_sec": -0.01}, {"event_onset_frame": -1}):
            found = a.extent([{**row, **early}, row], {})
            self.assertEqual(found["events_starting_before_the_file"], 1, early)


class PoseWindowTests(unittest.TestCase):
    def test_short_pose_does_not_cover_the_window(self):
        self.assertEqual(a.window(event(50, 50.2, pad=1)), (1, False))
        self.assertEqual(a.window(event(50, 50.2, pad=37)), (37, False))

    def test_long_valid_pose_covers_it(self):
        self.assertEqual(a.window(event(50, 50.2, pad=38)), (38, True))

    def test_one_bad_frame_in_the_window_of_one_slot_fails(self):
        row = event(50, 50.2, pad=40)
        length = row["n_frames"]
        for letter in "znZN":
            for back in (38, 20, 8):
                bad = "v" * (40 - back) + letter + "v" * (length - 41 + back)
                self.assertEqual(a.window({**row, "pose": ["v" * length, bad]}), (40, False),
                                 (letter, back))

    def test_bad_frames_outside_the_window_are_ignored(self):
        row = event(50, 50.2, pad=40)
        length = row["n_frames"]
        for back in (39, 7, 0):  # earlier than 800 ms, later than 150 ms, the onset itself
            bad = "v" * (40 - back) + "n" + "v" * (length - 41 + back)
            self.assertEqual(a.window({**row, "pose": [bad, "V" * length]}), (40, True), back)

    def test_counts(self):
        zeroed = event(70, 70.2, pad=40)
        zeroed["pose"] = ["v" * zeroed["n_frames"], "z" * zeroed["n_frames"]]
        rows = [event(50, 50.2, pad=40), event(60, 60.2, pad=1), zeroed]
        found = a.pose_before_call(rows)
        self.assertEqual((found["events"], found["pose_reaches_38_frames_back"],
                          found["every_slot_valid_in_window"]), (3, 2, 1))
        self.assertEqual(found["slot_frames_all_zero"], zeroed["n_frames"])
        self.assertEqual(found["frames_of_pose_before_onset"], {"40.0": 2, "1.0": 1})


class DuplicateTests(unittest.TestCase):
    def test_calls_are_counted_once_across_buckets_and_lists(self):
        first, second = event(10, 10.2, pad=1, pad_sec=2.0), event(11, 11.2, pad=1, pad_sec=2.0)
        alone = event(100, 100.2, pad=1, pad_sec=2.0)
        # The same frames in another file, and the same frames by another bird.
        elsewhere = event(100, 100.2, pad=1, pad_sec=2.0, stem=STEMS[1])
        twin = event(10, 10.2, pad=1, pad_sec=2.0, bird="b9")
        multi = overlapping(event(30, 30.2, bird="b2"),
                            ("b1", "red", first["event_onset_frame"], first["event_offset_frame"]),
                            ("b3", "blue", 1500, 1510))
        single = [first, second, alone, elsewhere, twin]
        found = a.duplicates(single, single, [multi], [multi])
        self.assertEqual(found["rows_in_all_buckets"], 12)
        self.assertEqual(found["single_caller_calls"], 5)
        self.assertEqual(found["unique_calls"], 7)
        self.assertEqual(found["listed_calls_that_are_single_caller_events"], 1)
        self.assertEqual(found["listed_calls_that_are_overlap_rows"], 1)
        self.assertEqual(found["listed_calls_in_no_row"], 1)
        self.assertEqual(found["overlap_rows_listing_their_own_call"], 1)
        self.assertEqual(found["padded_ids_also_in_v33da"], 5)
        self.assertEqual(found["padded_windows_sharing_time_with_another"], 3)


class StructureAndLabelTests(unittest.TestCase):
    def test_rate_and_absent_files_from_stems(self):
        found = a.file_structure(STEMS[:3] + STEMS[4:])
        self.assertEqual((found["files"], found["sessions"], found["dates"]), (11, 1, 1))
        self.assertEqual(found["files_absent_inside_sessions"], 1)
        self.assertEqual(found["offsets_multiple_of_file_frames"], 11)
        self.assertAlmostEqual(found["rate_from_sessions_of_an_hour_or_more"]["median"],
                               220000 / 4620, 5)
        with self.assertRaises(ValueError):
            a.stem("BP_2021-01-01_notime_77_0000000")

    def test_a_file_with_only_an_overlap_row_is_not_absent(self):
        row = overlapping(event(10, 10.2, stem=STEMS[5]))
        empty = {name: [] for name in ("v33da", "padded", "overlap_padded", "sample")}
        report = a.audit({**empty, "overlap": [row]},
                         {"juvExpBP01": {s: ["10.mp4"] for s in STEMS if s != STEMS[5]}})
        found = report["groups"]["juvExpBP01"]["file_structure"]
        self.assertEqual((found["files"], found["files_absent_inside_sessions"]), (12, 0))

    def test_every_wav_rate_is_reported(self):
        rows = [event(10 * i, 10 * i + 0.2) for i in (1, 2, 3)]
        sample = [{**row, "audio_container": {"rate": rate, "frames": 5000}}
                  for row, rate in zip(rows, (48000, 24414, 24414))]
        found = a.sample_media(sample, {row["id"]: row for row in rows})
        self.assertEqual(found["wav_rates"], {"24414": 2, "48000": 1})

    def test_a_bird_named_only_in_an_overlap_list_has_a_labelled_call(self):
        row = event(10, 10.2, slots=4, color="purple", idx=0)
        found = a.caller_labels("juvExpBP05", [overlapping(row, ("b7", "red", 480, 490)),
                                               overlapping(row, ("b7", "red", 480, 490))])
        self.assertEqual(found["calls_in_overlap_lists_by_bird"], {"purple": 1, "red": 1})
        self.assertEqual(found["documented_birds_without_a_labelled_call"], ["brown", "yellow"])

    def test_slot_without_a_labelled_caller(self):
        rows = [event(10, 10.2, slots=4, color="purple", idx=0),
                event(20, 20.2, slots=4, color="yellow", idx=2, pose=["v" * 11] * 3 + ["z" * 11]),
                event(30, 30.2, slots=4, color="brown", idx=3)]
        found = a.caller_labels("juvExpBP05", rows)
        self.assertEqual(found["documented_birds_without_a_labelled_call"], ["red"])
        self.assertEqual(found["slots_with_no_labelled_caller"], [1])
        self.assertEqual(found["pose_slots_per_row"], {"4": 3})
        self.assertLess(found["share_of_valid_frames_per_slot"]["3"], 1)
        self.assertEqual(found["share_of_valid_frames_per_slot"]["1"], 1)


class VerdictTests(unittest.TestCase):
    def report(self, rate, pad=40, late=25, shift_last_third=0, change=None):
        calls = spread_calls(rate=rate, pad=pad)
        # Enough calls near the end of the file to show which scale stays inside it.
        calls += [event(411.5 + 0.3 * i, 411.6 + 0.3 * i, rate=rate, pad=pad) for i in range(late)]
        for row in calls:
            if a.third(row["event_onset_sec"]) == 2:
                row["event_onset_frame"] += shift_last_third
                row["event_offset_frame"] += shift_last_third
        for row in calls:
            row["context_pad_sec"] = 0.0
        sample = [{**row, "video_container": {"timescale": 48000, "frames": row["n_frames"],
                                              "ticks": round(row["n_frames"] * 48000 / a.RATE),
                                              "runs": []},
                   "audio_container": None} for row in calls[:10]]
        buckets = {"v33da": calls, "padded": calls, "overlap": [], "overlap_padded": [],
                   "sample": sample}
        clips = {"juvExpBP01": {s: ["10.mp4"] for s in STEMS}}
        if change:
            change(calls, sample, clips["juvExpBP01"])
        return a.audit(buckets, clips)["groups"]["juvExpBP01"]

    def breakages(self, rate):
        """One input broken at a time: the check that must fail and the change that breaks it."""
        def slow_files(calls, sample, clips):
            clips.clear()
            clips.update({f"BP_2021-01-01_{6 + i // 6:02d}-{i % 6}0-00_77_{i * 20000:07d}": []
                          for i in range(12)})

        def pose_length(calls, sample, clips):
            calls[-1]["n_frames"] += 1

        def clip_frames(calls, sample, clips):
            clip = sample[0]["video_container"]  # one frame more at the same rate
            clip["frames"] += 1
            clip["ticks"] = round(clip["frames"] * clip["timescale"] / a.RATE)

        def clip_rate(calls, sample, clips):
            sample[0]["video_container"]["ticks"] *= 2

        def add(on, off, **frames):
            return lambda calls, sample, clips: calls.append(
                {**event(on, off, rate=rate, pad=40), **frames})

        inside = "no_event_beyond_its_file"
        yield "rate_from_file_structure_within_0.2_percent", slow_files
        yield "n_frames_equals_pose_length_99.9_percent", pose_length
        yield "sample_clips_match_95_percent", clip_frames
        yield "sample_clips_match_95_percent", clip_rate
        yield inside, add(-0.1, 0.1)
        yield inside, add(419.3, a.FILE_SECONDS + 0.01)
        if rate == a.RATE:  # still within one frame of the rule
            yield inside, add(419.2, 419.42, event_offset_frame=a.FILE_FRAMES)

    def test_each_clock_check_can_fail_alone_and_blocks_the_verdict(self):
        for name, change in self.breakages(a.RATE):
            clocks = self.report(a.RATE, change=change)["verdicts"]["recording_clocks"]
            self.assertEqual([k for k, ok in clocks["checks"].items() if not ok], [name])
            self.assertEqual(clocks["verdict"], "not verified", name)
        with mock.patch.object(a, "CONTROL_RATE", a.RATE):
            clocks = self.report(a.RATE)["verdicts"]["recording_clocks"]
        self.assertEqual([k for k, ok in clocks["checks"].items() if not ok],
                         ["control_48_hz_at_most_5_percent"])
        self.assertEqual(clocks["verdict"], "not verified")

    def test_a_conversion_waives_no_other_clock_check(self):
        with mock.patch.dict(a.DOCUMENTS, {"window_cut_shown": True}):
            for name, change in self.breakages(47.0):
                clocks = self.report(47.0, change=change)["verdicts"]["recording_clocks"]
                self.assertFalse(clocks["checks"][name])
                self.assertEqual(clocks["verdict"], "not verified", name)
            with mock.patch.object(a, "CONTROL_RATE", 47.0):
                clocks = self.report(47.0)["verdicts"]["recording_clocks"]
        self.assertEqual(clocks["verdict"], "not verified")

    def test_frames_are_physical_only_with_enough_events_past_the_file(self):
        def past(count):
            return lambda calls, sample, clips: calls.extend(
                event(419.4 + 0.15 * i, 419.5 + 0.15 * i, rate=47.0, pad=40) for i in range(count))
        with mock.patch.dict(a.DOCUMENTS, {"window_cut_shown": True}):
            many, one = (self.report(47.0, change=past(n))["verdicts"]["recording_clocks"]
                         for n in (25, 1))
        self.assertEqual((many["scale_on_the_recording_clock"], many["verdict"]),
                         ("frames", "verified"))
        self.assertEqual((one["scale_on_the_recording_clock"], one["verdict"]),
                         ("undetermined", "not verified"))

    def test_documented_rate_verifies_the_clock_but_documents_gate_the_rest(self):
        verdicts = self.report(a.RATE)["verdicts"]
        self.assertTrue(all(verdicts["recording_clocks"]["checks"].values()))
        self.assertEqual(verdicts["recording_clocks"]["verdict"], "verified")
        pose = verdicts["pose_before_the_call"]
        self.assertTrue(pose["checks"]["every_slot_valid_in_window_95_percent"])
        self.assertEqual(pose["verdict"], "not verified")  # identity uses later frames
        self.assertEqual(verdicts["continuous_call_coverage"]["verdict"], "not verified")
        public = dict.fromkeys(a.DOCUMENTS, True)
        with mock.patch.object(a, "DOCUMENTS", public), \
                mock.patch.dict(a.CARD, {"removed_for_reprojection": 0}):
            verdicts = self.report(a.RATE)["verdicts"]
        self.assertEqual({v["verdict"] for v in verdicts.values()}, {"verified"})

    def test_another_rate_needs_both_the_physical_scale_and_the_documents(self):
        clocks = self.report(47.0)["verdicts"]["recording_clocks"]
        self.assertFalse(clocks["checks"]["best_rule_uses_documented_rate"])
        self.assertTrue(clocks["checks"]["best_rule_matches_99.9_percent_in_each_third"])
        self.assertEqual(clocks["verdict"], "not verified")
        with mock.patch.dict(a.DOCUMENTS, {"window_cut_shown": True}):
            clocks = self.report(47.0)["verdicts"]["recording_clocks"]
        self.assertEqual(clocks["scale_on_the_recording_clock"], "seconds")
        self.assertEqual(clocks["verdict"], "verified")

    def test_each_document_finding_gates_its_verdict(self):
        for flag, verdict in (("pose_pipeline_described", "pose_before_the_call"),
                              ("pose_uses_no_later_frame", "pose_before_the_call"),
                              ("complete_annotation_stated", "continuous_call_coverage")):
            shown = {**dict.fromkeys(a.DOCUMENTS, True), flag: False}
            with mock.patch.object(a, "DOCUMENTS", shown), \
                    mock.patch.dict(a.CARD, {"removed_for_reprojection": 0}):
                verdicts = self.report(a.RATE)["verdicts"]
            self.assertEqual(verdicts[verdict]["verdict"], "not verified", flag)
        with mock.patch.object(a, "DOCUMENTS", dict.fromkeys(a.DOCUMENTS, True)):
            cover = self.report(a.RATE)["verdicts"]["continuous_call_coverage"]
        self.assertEqual(cover["verdict"], "not verified")  # 152 known calls are in no bucket

    def test_a_conversion_counts_only_if_one_scale_is_shown_physical(self):
        with mock.patch.dict(a.DOCUMENTS, {"window_cut_shown": True}):
            few_late = self.report(47.0, late=3)["verdicts"]["recording_clocks"]
            drifting = self.report(47.0, shift_last_third=5)["verdicts"]["recording_clocks"]
        self.assertEqual(few_late["scale_on_the_recording_clock"], "undetermined")
        self.assertEqual(few_late["verdict"], "not verified")
        self.assertFalse(drifting["checks"]["best_rule_matches_99.9_percent_in_each_third"])
        self.assertEqual(drifting["verdict"], "not verified")

    def test_short_pose_fails_whatever_the_documents_say(self):
        with mock.patch.object(a, "DOCUMENTS", dict.fromkeys(a.DOCUMENTS, True)):
            pose = self.report(a.RATE, pad=1)["verdicts"]["pose_before_the_call"]
        self.assertEqual(pose["verdict"], "not verified")

    def test_sealed_group_is_refused(self):
        row = event(10, 10.2, group=a.SEALED)
        empty = {name: [] for name in ("v33da", "overlap", "overlap_padded", "sample")}
        with self.assertRaises(ValueError):
            a.audit({**empty, "padded": [row]}, {})
        with self.assertRaises(ValueError):
            a.audit({**empty, "padded": []}, {a.SEALED: {}})
        with tempfile.TemporaryDirectory() as folder:
            Path(folder, "events_padded.jsonl").write_text(json.dumps(row) + "\n", encoding="utf-8")
            with self.assertRaises(ValueError):
                a.load(folder, "padded")
        self.assertEqual(extract.SEALED, a.SEALED)


class ExtractTests(unittest.TestCase):
    def test_sealed_rows_are_dropped_before_their_pose_is_read(self):
        class Table:
            column_names = ["id", "experiment", "keypoints_3d"]

            def to_pylist(self):
                return [{"id": "s", "experiment": extract.SEALED, "keypoints_3d": b"sealed"},
                        {"id": "o", "experiment": "juvExpBP01", "keypoints_3d": b"open"}]
        with mock.patch.object(extract, "validity", return_value=([1, 1, 5, 3], ["v"])) as pose:
            rows = list(extract.records(Table()))
        self.assertEqual([row["id"] for row in rows], ["o"])
        pose.assert_called_once_with(b"open")

    def test_another_version_of_the_sample_is_refused(self):
        with tempfile.TemporaryDirectory() as folder:
            Path(folder, "v33da_sample.parquet").write_bytes(b"another version")
            with self.assertRaisesRegex(ValueError, "pinned"):
                extract.sample(Path(folder), Path(folder))
            self.assertFalse(Path(folder, "events_sample.jsonl").exists())

    def test_the_sample_folder_is_required(self):
        with tempfile.TemporaryDirectory() as folder:
            run = subprocess.run([sys.executable, extract.__file__, f"{folder}/out"],
                                 capture_output=True, text=True)
            self.assertEqual(run.returncode, 2)
            self.assertIn("--sample-dir", run.stderr)
            self.assertFalse(Path(folder, "out").exists())


def box(tag, payload):
    return struct.pack(">I4s", 8 + len(payload), tag) + payload


class ContainerTests(unittest.TestCase):
    def test_wav_header_without_samples(self):
        fmt = struct.pack("<HHIIHH", 3, 5, 24414, 24414 * 20, 20, 32)
        data = (b"RIFF" + struct.pack("<I", 0) + b"WAVE" + b"LIST" + struct.pack("<I", 3) + b"abc\0"
                + b"fmt " + struct.pack("<I", 16) + fmt + b"data" + struct.pack("<I", 20 * 3000))
        self.assertEqual(extract.wav_header(data),
                         {"format": 3, "channels": 5, "rate": 24414, "bits": 32, "align": 20,
                          "frames": 3000})
        with self.assertRaises(ValueError):
            extract.wav_header(b"OggS" + data[4:])

    def test_mp4_video_track_timing(self):
        def track(kind, runs, timescale):
            mdhd = box(b"mdhd", struct.pack(">IIIII", 0, 0, 0, timescale, 0))
            hdlr = box(b"hdlr", struct.pack(">II4s", 0, 0, kind))
            stts = box(b"stts", struct.pack(">II", 0, len(runs))
                       + b"".join(struct.pack(">II", *run) for run in runs))
            return box(b"trak", box(b"mdia", mdhd + hdlr + box(b"minf", box(b"stbl", stts))))
        data = box(b"ftyp", b"isom") + box(b"moov", track(b"soun", [(99, 1)], 24414)
                                           + track(b"vide", [(14, 1000), (1, 1007)], 47684))
        found = extract.mp4_video(data)
        self.assertEqual((found["frames"], found["timescale"], found["ticks"]),
                         (15, 47684, 15007))
        self.assertIsNone(extract.mp4_video(box(b"moov", track(b"soun", [(9, 1)], 8000))))

    @unittest.skipUnless(importlib.util.find_spec("numpy"), "numpy is an extract.py dependency")
    def test_validity_letters(self):
        import numpy as np
        pose = np.ones((4, 2, 5, 3), dtype="float32")
        pose[1, 0] = 0
        pose[2, 1, 3, 1] = np.nan
        pose[3, 0] = 2
        blob = io.BytesIO()
        np.save(blob, pose)
        self.assertEqual(extract.validity(blob.getvalue()), ([4, 2, 5, 3], ["vzvv", "vVnv"]))


if __name__ == "__main__":
    unittest.main()
