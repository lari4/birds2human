"""Audit A05: clocks, pose before the call and call coverage in S10.

Reads the JSON lines that extract.py wrote and prints an aggregate report.
Standard library only. No orientation feature and no model.

    python3 -I experiments/h07_sync/audit.py OUT_DIR
"""

import argparse
from collections import Counter, defaultdict
from datetime import datetime
import json
from math import ceil, floor
from pathlib import Path
import re
from statistics import median

SEALED = "juvExpBP02"
RATE = 24414.0625 / 512  # 47.6837158203125 Hz, as the release metadata state
FILE_FRAMES = 20_000  # step of the frame offset in recording stems
FILE_SECONDS = FILE_FRAMES / RATE
BEFORE = (38, 8)  # frames before onset: 800 ms to 150 ms at RATE
ENOUGH = 20  # events needed near or past the file end to call a scale physical, not in the plan
RULES = {f"{mode.__name__}_{label}": (rate, mode)
         for label, rate in (("47", 47.0), ("documented", RATE))
         for mode in (floor, round, ceil)}
CONTROL_RATE = 48.0
STEM = re.compile(r"BP_(\d{4}-\d{2}-\d{2})_(\d{2}-\d{2}-\d{2})_(\d+)_(\d+)$")

# From the dataset cards at the pinned revisions. Whole release, all three groups.
CARD = {"reviewed": 39_329, "rejected_in_review": 1_768, "overlap": 3_784,
        "removed_for_reprojection": 152, "released_single_caller": 33_625}
# Bird names per experiment in metadata.json of songbirdini/v33da at the pinned revision.
DOCUMENTED_BIRDS = {"juvExpBP01": ["red", "peach", "white", "blue"],
                    "juvExpBP05": ["purple", "red", "yellow", "brown"]}
# What the public papers and code show. Each comment names the README.md section that argues it.
DOCUMENTS = {
    # "Recording clocks": no public code computes a frame index or cuts a video, pose or
    # radio window.
    "window_cut_shown": False,
    # "Pose before the call": the preprint describes the pipeline in its appendix. The code
    # is not public.
    "pose_pipeline_described": True,
    # "Pose before the call": bird identity uses a centred 1 s window, a 3 s minimum run and
    # the dominant colour of a track. Cross-view matching is chosen once per event.
    "pose_uses_no_later_frame": False,
    # "Continuous call coverage": the preprint says missed proposals reduce coverage. Raw
    # recordings are not released.
    "complete_annotation_stated": False,
}


def share(part, whole):
    return round(part / whole, 6) if whole else None


def spread(values):
    values = sorted(values)
    if not values:
        return None
    return {"n": len(values), "min": round(values[0], 6), "median": round(median(values), 6),
            "max": round(values[-1], 6)}


def load(folder, name):
    path = Path(folder) / f"events_{name}.jsonl"
    rows = [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line]
    if any(row["experiment"] == SEALED for row in rows):
        raise ValueError(f"{path.name} holds rows of the sealed group {SEALED}")
    return rows


def stem(text):
    """Date and time, session number and frame offset of a recording stem."""
    match = STEM.match(text)
    if not match:
        raise ValueError(f"unreadable stem {text!r}")
    day, clock, session, offset = match.groups()
    return datetime.strptime(f"{day} {clock}", "%Y-%m-%d %H-%M-%S"), session, int(offset)


def file_structure(stems):
    """Step 1. Offsets and the frame rate implied by them, per session."""
    sessions = defaultdict(list)
    for text in stems:
        when, session, offset = stem(text)
        sessions[session].append((offset, when))
    rates, missing, steps = [], 0, Counter()
    for files in sessions.values():
        files.sort()
        steps.update(b[0] - a[0] for a, b in zip(files, files[1:]))
        seconds = (files[-1][1] - files[0][1]).total_seconds()
        if seconds >= 3600:
            rates.append((files[-1][0] - files[0][0]) / seconds)
        missing += (files[-1][0] - files[0][0]) // FILE_FRAMES + 1 - len(files)
    offsets = [offset for files in sessions.values() for offset, _ in files]
    return {"files": len(offsets), "sessions": len(sessions),
            "dates": len({stem(text)[0].date() for text in stems}),
            "offsets_multiple_of_file_frames": sum(o % FILE_FRAMES == 0 for o in offsets),
            "smallest_offset_step": min(steps) if steps else None,
            "rate_from_sessions_of_an_hour_or_more": spread(rates),
            "files_absent_inside_sessions": missing,
            "hours_with_released_events": round(len(offsets) * FILE_SECONDS / 3600, 2)}


def timed(row):
    values = [row.get(key) for key in ("event_onset_sec", "event_offset_sec",
                                       "event_onset_frame", "event_offset_frame")]
    if any(value is None for value in values):
        return "time_missing"
    if not values[0] < values[1]:
        return "onset_not_before_offset"
    return None


def third(seconds):
    return min(2, max(0, int(seconds // (FILE_SECONDS / 3))))


def frame_scale(rows):
    """Step 2. Which constant rate maps published seconds to published frames."""
    labels = ("first", "middle", "last")
    cells = {label: Counter() for label in labels}
    control = Counter()
    sums = [0.0] * 5
    for row in rows:
        on, off = row["event_onset_sec"], row["event_offset_sec"]
        f_on, f_off = row["event_onset_frame"], row["event_offset_frame"]
        cell = cells[labels[third(on)]]
        cell["events"] += 1
        for name, (rate, mode) in RULES.items():
            gaps = (abs(mode(rate * on) - f_on), abs(mode(rate * off) - f_off))
            cell[name + "_within_1"] += max(gaps) <= 1
            cell[name + "_exact"] += max(gaps) == 0
        if on > 10:
            control["events"] += 1
            control["within_1"] += (abs(floor(CONTROL_RATE * on) - f_on) <= 1
                                    and abs(floor(CONTROL_RATE * off) - f_off) <= 1)
        for i, term in enumerate((1, on, f_on, on * on, on * f_on)):
            sums[i] += term
    n, sx, sy, sxx, sxy = sums
    spreadx = n * sxx - sx * sx
    slope = (n * sxy - sx * sy) / spreadx if spreadx else None
    total = Counter()
    for cell in cells.values():
        total.update(cell)
    order = sorted(RULES, key=lambda r: (-total[r + "_within_1"], -total[r + "_exact"], r))
    best = order[0] if total["events"] else None
    return {
        "events": total["events"],
        "best_rule": best,
        "best_rule_rate": "documented" if best and best.endswith("documented") else "47",
        "thirds": {label: {"events": cell["events"],
                           **{rule: {"within_1": share(cell[rule + "_within_1"], cell["events"]),
                                     "exact": share(cell[rule + "_exact"], cell["events"])}
                              for rule in RULES}}
                   for label, cell in cells.items()},
        "least_squares_frames_per_second": round(slope, 6) if slope is not None else None,
        "least_squares_frame_at_zero": (round((sy - slope * sx) / n, 3)
                                        if slope is not None else None),
        "control_48_hz": {"events_after_10_s": control["events"],
                          "within_1": share(control["within_1"], control["events"])},
    }


def extent(rows, clips):
    """Step 3. How far published seconds and frames reach inside a file."""
    last_second, last_frame = defaultdict(float), defaultdict(int)
    for row in rows:
        key = row["video_stem"]
        last_second[key] = max(last_second[key], row["event_offset_sec"])
        last_frame[key] = max(last_frame[key], row["event_offset_frame"])
    names = [int(Path(name).stem) for files in clips.values() for name in files]
    limit_47 = floor(47 * FILE_SECONDS)
    return {
        "file_seconds": round(FILE_SECONDS, 3),
        "frames_in_file_seconds_at_47_hz": limit_47,
        "events_starting_before_the_file": sum(
            r["event_onset_sec"] < 0 or r["event_onset_frame"] < 0 for r in rows),
        "events_ending_after_the_file": sum(r["event_offset_sec"] > FILE_SECONDS for r in rows),
        "events_in_last_2_percent_of_file_seconds": sum(
            r["event_onset_sec"] > 0.98 * FILE_SECONDS for r in rows),
        "events_with_frame_at_or_past_file_frames": sum(
            r["event_offset_frame"] >= FILE_FRAMES for r in rows),
        "events_with_frame_past_47_hz_limit": sum(
            r["event_offset_frame"] > limit_47 + 1 for r in rows),
        "largest_second": round(max(last_second.values(), default=0), 3),
        "largest_frame": max(last_frame.values(), default=0),
        "largest_clip_name": max(names, default=None),
        "clip_names_past_47_hz_limit": sum(name > limit_47 + 1 for name in names),
    }


def top(counter, n=6):
    return {str(key): value for key, value in counter.most_common(n)}


def array_length(rows, timing):
    """Step 4. n_frames against the pose array, the frame span and the duration."""
    out = Counter(rows=0, n_frames_equals_pose_length=0, rows_with_times=0)
    span, at_47, at_rate, middle = Counter(), Counter(), Counter(), Counter()
    for row in rows:
        out["rows"] += 1
        out["n_frames_equals_pose_length"] += (row["pose_shape"] or [None])[0] == row["n_frames"]
        when = row if row.get("event_onset_frame") is not None else timing.get(row["id"])
        if not when or timed(when):
            continue
        out["rows_with_times"] += 1
        frames = when["event_offset_frame"] - when["event_onset_frame"] + 1
        seconds = when["event_offset_sec"] - when["event_onset_sec"]
        span[row["n_frames"] - frames] += 1
        at_47[row["n_frames"] - round(47 * seconds)] += 1
        at_rate[row["n_frames"] - round(RATE * seconds)] += 1
        mid = int(row["id"].split("/")[2])
        middle[mid - (when["event_onset_frame"] + when["event_offset_frame"]) // 2] += 1
    return {**out, "n_frames_minus_frame_span": top(span),
            "n_frames_minus_duration_at_47_hz": top(at_47),
            "n_frames_minus_duration_at_documented_rate": top(at_rate),
            "id_mid_frame_minus_span_midpoint": top(middle)}


def sample_media(rows, timing):
    """Step 5. Containers of the sample clips against the table."""
    out = Counter(rows=0, clips=0, clip_frames_equal_n_frames=0, clip_rate_within_1_percent=0,
                  wavs_with_times=0)
    rates, extra, wav_rates = [], [], Counter()
    for row in rows:
        out["rows"] += 1
        video, audio = row.get("video_container"), row.get("audio_container")
        if video and video["ticks"]:
            out["clips"] += 1
            out["clip_frames_equal_n_frames"] += video["frames"] == row["n_frames"]
            rate = video["timescale"] * video["frames"] / video["ticks"]
            rates.append(rate)
            out["clip_rate_within_1_percent"] += abs(rate / RATE - 1) <= 0.01
        when = timing.get(row["id"])
        if audio and audio["frames"] and when and not timed(when):
            out["wavs_with_times"] += 1
            seconds = audio["frames"] / audio["rate"]
            extra.append(seconds - (when["event_offset_sec"] - when["event_onset_sec"]))
            wav_rates[audio["rate"]] += 1
    return {**out, "clip_rate": spread(rates), "wav_rates": top(wav_rates),
            "wav_seconds_minus_published_duration": spread(extra)}


def window(row):
    """Frames of pose before the onset, and whether every slot is valid from 38 to 8 before it.

    Assumes the call sits in the middle of the array. Lengths alone cannot show that.
    """
    slots = row["pose"]
    if not slots or timed(row):
        return None, False
    length = len(slots[0])
    pad = (length - (row["event_offset_frame"] - row["event_onset_frame"] + 1)) / 2
    if pad != int(pad) or pad < BEFORE[0]:
        return pad, False
    onset = int(pad)
    return pad, all(set(slot[onset - BEFORE[0]:onset - BEFORE[1] + 1]) <= {"v", "V"}
                    for slot in slots)


def pose_before_call(rows):
    """Step 6. Does valid pose reach back over the window before the call?"""
    out, pads, letters = Counter(), Counter(), Counter()
    for row in rows:
        out["events"] += 1
        pad, valid = window(row)
        pads[pad] += 1
        out["pose_reaches_38_frames_back"] += pad is not None and pad >= BEFORE[0]
        out["every_slot_valid_in_window"] += valid
        for slot in row["pose"] or []:
            letters.update(slot)
    frames = sum(letters.values())
    return {**{k: out[k] for k in ("events", "pose_reaches_38_frames_back",
                                   "every_slot_valid_in_window")},
            "share_valid_in_window": share(out["every_slot_valid_in_window"], out["events"]),
            "frames_of_pose_before_onset": top(pads),
            "slot_frames": frames,
            "slot_frames_all_zero": letters["z"] + letters["Z"],
            "slot_frames_not_finite": letters["n"] + letters["N"],
            "slot_frames_equal_to_previous": sum(v for k, v in letters.items() if k.isupper())}


def key(row, bird=None, on=None, off=None):
    return (row["experiment"], row["video_stem"], bird or row["bird_name"],
            row["event_onset_frame"] if on is None else on,
            row["event_offset_frame"] if off is None else off)


def duplicates(main, padded, overlap, overlap_padded):
    """Step 7. Unique calls across the four buckets and the overlap lists."""
    single = {key(row) for row in padded}
    multi = {key(row) for row in overlap}
    listed, own = set(), 0
    for row in overlap:
        entries = {key(row, *entry) for entry in zip(row["overlap_caller_bird_names"],
                                                     row["overlap_caller_onset_frame"],
                                                     row["overlap_caller_offset_frame"])}
        own += key(row) in entries
        listed |= entries
    by_file = defaultdict(list)
    for row in padded:
        pad = row.get("context_pad_sec") or 0
        by_file[row["video_stem"]].append((row["event_onset_sec"] - pad,
                                           row["event_offset_sec"] + pad))
    shared = 0
    for spans in by_file.values():
        spans.sort()
        reach = float("-inf")
        for i, (start, end) in enumerate(spans):
            after = spans[i + 1][0] if i + 1 < len(spans) else float("inf")
            shared += start < reach or after < end
            reach = max(reach, end)
    ids = lambda rows: {row["id"] for row in rows}
    return {
        "v33da_rows": len(main), "padded_rows": len(padded),
        "padded_ids_also_in_v33da": len(ids(padded) & ids(main)),
        "v33da_ids_not_in_padded": len(ids(main) - ids(padded)),
        "repeated_ids_in_v33da": len(main) - len(ids(main)),
        "overlap_rows": len(overlap), "overlap_padded_rows": len(overlap_padded),
        "overlap_padded_ids_also_in_overlap": len(ids(overlap_padded) & ids(overlap)),
        "single_caller_calls": len(single),
        "overlap_row_calls": len(multi),
        "calls_in_overlap_lists": len(listed),
        "overlap_rows_listing_their_own_call": own,
        "listed_calls_that_are_single_caller_events": len(listed & single),
        "listed_calls_that_are_overlap_rows": len(listed & multi),
        "listed_calls_in_no_row": len(listed - single - multi),
        "calls_in_both_single_and_overlap_rows": len(single & multi),
        "unique_calls": len(single | multi | listed),
        "rows_in_all_buckets": len(main) + len(padded) + len(overlap) + len(overlap_padded),
        "padded_windows_sharing_time_with_another": shared,
        "share_of_padded_windows_sharing_time": share(shared, len(padded)),
    }


def caller_labels(group, rows):
    """Step 8. Pose slots against documented birds and birds with a labelled call."""
    slots, callers, index = Counter(), Counter(), defaultdict(set)
    valid, frames, listed = Counter(), Counter(), set()
    for row in rows:
        slots[(row["pose_shape"] or [None, None])[1]] += 1
        callers[row["bird_color"]] += 1
        index[row["vocalizer_idx"]].add(row["bird_color"])
        listed |= {(key(row, name, on, off), color) for name, color, on, off in zip(
            row.get("overlap_caller_bird_names") or [], row.get("overlap_caller_bird_colors") or [],
            row.get("overlap_caller_onset_frame") or [],
            row.get("overlap_caller_offset_frame") or [])}
        for i, slot in enumerate(row["pose"] or []):
            frames[i] += len(slot)
            valid[i] += sum(letter in "vV" for letter in slot)
    documented = DOCUMENTED_BIRDS.get(group, [])
    named = Counter(color for _, color in listed)
    return {"pose_slots_per_row": top(slots),
            "documented_birds": documented,
            "birds_with_a_labelled_call": dict(sorted(callers.items())),
            "calls_in_overlap_lists_by_bird": dict(sorted(named.items())),
            "documented_birds_without_a_labelled_call": sorted(
                set(documented) - set(callers) - set(named)),
            "colors_per_vocalizer_idx": {str(k): sorted(v) for k, v in sorted(index.items())},
            "slots_with_no_labelled_caller": sorted(set(frames) - set(index)),
            "share_of_valid_frames_per_slot": {str(i): share(valid[i], frames[i])
                                               for i in sorted(frames)}}


def coverage(rows):
    """Step 9. Released events per file. A file without events is not shown to be silent."""
    files = Counter(row["video_stem"] for row in rows)
    return {"released_events": len(rows), "files_with_events": len(files),
            "events_per_file": spread(files.values()),
            "dates": len({row["date"] for row in rows})}


def verdicts(report):
    """One verdict per criterion, by the rule frozen in PLAN.md."""
    scale, extent_, length = report["frame_scale"], report["extent"], report["array_length"]
    media, structure = report["sample_media"], report["file_structure"]
    rates = structure["rate_from_sessions_of_an_hour_or_more"]
    best = scale["best_rule"]
    clock = {
        "rate_from_file_structure_within_0.2_percent": bool(rates) and all(
            abs(rates[k] / RATE - 1) <= 0.002 for k in ("min", "max")),
        "best_rule_uses_documented_rate": scale["best_rule_rate"] == "documented",
        "best_rule_matches_99.9_percent_in_each_third": bool(best) and all(
            cell["events"] and cell[best]["within_1"] >= 0.999
            for cell in scale["thirds"].values()),
        "no_event_beyond_its_file": (extent_["events_starting_before_the_file"] == 0
                                     and extent_["events_ending_after_the_file"] == 0
                                     and extent_["events_with_frame_at_or_past_file_frames"] == 0),
        "n_frames_equals_pose_length_99.9_percent": any(b["rows"] for b in length.values()) and all(
            b["n_frames_equals_pose_length"] / b["rows"] >= 0.999
            for b in length.values() if b["rows"]),
        "sample_clips_match_95_percent": bool(media.get("clips")) and (
            media["clip_frames_equal_n_frames"] / media["clips"] >= 0.95
            and media["clip_rate_within_1_percent"] / media["clips"] >= 0.95),
        "control_48_hz_at_most_5_percent": (scale["control_48_hz"]["within_1"] or 0) <= 0.05,
    }
    direct = all(clock.values())
    # One stray event must not decide which scale is physical, so both sides need ENOUGH.
    seconds_on_clock = (extent_["events_starting_before_the_file"] == 0
                        and extent_["events_ending_after_the_file"] == 0
                        and extent_["events_with_frame_past_47_hz_limit"] == 0
                        and extent_["events_in_last_2_percent_of_file_seconds"] >= ENOUGH)
    frames_on_clock = (extent_["events_starting_before_the_file"] == 0
                       and extent_["events_ending_after_the_file"] >= ENOUGH
                       and extent_["events_with_frame_at_or_past_file_frames"] == 0)
    # Another rate waives the documented rate. Events inside the file are then judged on the
    # physical scale only, by the two conditions above. Every other check still holds.
    waived = ("best_rule_uses_documented_rate", "no_event_beyond_its_file")
    by_conversion = (not clock["best_rule_uses_documented_rate"]
                     and all(ok for name, ok in clock.items() if name not in waived)
                     and seconds_on_clock != frames_on_clock
                     and DOCUMENTS["window_cut_shown"])
    pose = report["pose_before_call"]["padded"]
    pose_checks = {
        "every_slot_valid_in_window_95_percent": (pose["share_valid_in_window"] or 0) >= 0.95,
        "pose_pipeline_described": DOCUMENTS["pose_pipeline_described"],
        "pose_uses_no_later_frame": DOCUMENTS["pose_uses_no_later_frame"],
    }
    cover_checks = {
        "complete_annotation_stated": DOCUMENTS["complete_annotation_stated"],
        "no_known_call_missing_from_release": CARD["removed_for_reprojection"] == 0,
    }
    word = lambda ok: "verified" if ok else "not verified"
    return {
        "recording_clocks": {"verdict": word(direct or by_conversion), "checks": clock,
                             "scale_on_the_recording_clock": (
                                 "seconds" if seconds_on_clock and not frames_on_clock else
                                 "frames" if frames_on_clock and not seconds_on_clock else
                                 "undetermined"),
                             "window_cut_shown_in_public_material": DOCUMENTS["window_cut_shown"]},
        "pose_before_the_call": {"verdict": word(all(pose_checks.values())),
                                 "checks": pose_checks},
        "continuous_call_coverage": {"verdict": word(all(cover_checks.values())),
                                     "checks": cover_checks},
    }


def audit(buckets, clips):
    """buckets: rows per bucket name. clips: {group: {stem: [clip names]}}."""
    groups = sorted({row["experiment"] for rows in buckets.values() for row in rows}
                    | set(clips))
    if SEALED in groups:
        raise ValueError(f"the sealed group {SEALED} must not reach the audit")
    report = {"sealed_group_not_read": SEALED, "documented_rate_hz": RATE,
              "card_counts_whole_release": CARD, "documents": DOCUMENTS, "groups": {}}
    for group in groups:
        mine = {name: [row for row in rows if row["experiment"] == group]
                for name, rows in buckets.items()}
        excluded = Counter()
        timed_rows = {}
        for name in ("padded", "overlap", "overlap_padded"):
            causes = [timed(row) for row in mine[name]]
            excluded.update(f"{name}_{cause}" for cause in causes if cause)
            timed_rows[name] = [row for row, cause in zip(mine[name], causes) if not cause]
        both = timed_rows["padded"] + timed_rows["overlap"]
        timing = {row["id"]: row for row in timed_rows["padded"]}
        # The clip listing holds single-caller events only, so files with overlap rows are added.
        stems = set(clips.get(group, {})) | {row["video_stem"]
                                             for row in mine["v33da"] + mine["overlap"]}
        report["groups"][group] = part = {
            "rows": {name: len(rows) for name, rows in mine.items()},
            "excluded": dict(sorted(excluded.items())),
            "file_structure": file_structure(stems),
            "frame_scale": frame_scale(both),
            "extent": extent(both, clips.get(group, {})),
            "array_length": {name: array_length(mine[name], timing)
                             for name in ("v33da", "padded", "overlap", "overlap_padded")},
            "sample_media": sample_media(mine["sample"], timing),
            "pose_before_call": {name: pose_before_call(timed_rows[name])
                                 for name in ("padded", "overlap_padded")},
            "duplicates": duplicates(mine["v33da"], timed_rows["padded"], timed_rows["overlap"],
                                     timed_rows["overlap_padded"]),
            "caller_labels": caller_labels(group, mine["v33da"] + mine["overlap"]),
            "coverage": coverage(mine["v33da"] + mine["overlap"]),
        }
        part["verdicts"] = verdicts(part)
    return report


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path, help="output folder of extract.py")
    args = parser.parse_args()
    names = ("v33da", "padded", "overlap", "overlap_padded", "sample")
    listing = json.loads((args.folder / "clips.json").read_text(encoding="utf-8"))
    print(json.dumps(audit({name: load(args.folder, name) for name in names}, listing),
                     indent=1, sort_keys=True))
