"""Count H05 opportunities on S15 Western Ghats annotations. No B response is scored."""

import argparse
from collections import Counter, defaultdict
import csv
from datetime import date
from decimal import Decimal, InvalidOperation
import hashlib
from io import StringIO
from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))  # the repository, never the data directory

from experiments.h05_chorus import audit as chorus  # noqa: E402
from experiments.h05_mabi_coverage import convert as mabi_convert  # noqa: E402
from experiments.h05_mabi_coverage import coverage as mabi_coverage  # noqa: E402

EXPECTED_MD5 = {
    "annotation.csv": "182546495037a4d4fe4c88323a15c32b",
    "species.csv": "36ee4fc9fea4c32dc11be987d7b6c030",
}
MAX_DURATION = Decimal(300)
USABLE_SPAN = Decimal(240)
SHIFT = Decimal(120)
CLIP_STEP = Decimal(10)
CLIP_MARGIN = Decimal("0.1")
MIN_PROJECT_MAX_END = Decimal(230)
MAX_KHZ_MEDIAN = Decimal(24)
LONG_BOX = Decimal(5)
KHZ = Decimal(1000)

PROJECTS = ("anamalai", "palani")
PALANI_START, PALANI_END = date(2018, 7, 1), date(2019, 7, 31)
ANAMALAI_MAR_START, ANAMALAI_MAR_END = date(2020, 3, 1), date(2020, 3, 31)
ANAMALAI_MAY_START, ANAMALAI_END = date(2020, 5, 1), date(2021, 1, 31)
PALANI_ARUS = 11

# WGH_<seq>_<site>_<YYYYMMDD>_<HHMMSS> after stripping optional .flac or .wav
FILENAME_RE = re.compile(
    r"^WGH_(?P<seq>\d+)_(?P<site>[A-Z]*\d+[A-Z]?)_(?P<date>\d{8})_(?P<time>\d{6})$"
)
SITE_PARTS_RE = re.compile(r"^([A-Z]*)(\d+)([A-Z]?)$")

ANNOTATION_ROLES = {
    "filename": {"filename", "file", "file name", "recording", "recording filename",
                 "audio file", "begin file"},
    "start": {"start", "start s", "start time", "start time s", "begin time",
              "begin time s", "start sec", "start seconds"},
    "end": {"end", "end s", "end time", "end time s", "end sec", "end seconds"},
    "low": {"low", "low freq", "low freq khz", "low freq hz", "low khz", "low hz",
            "low frequency", "low frequency khz", "low frequency hz",
            "min freq", "min freq khz", "min freq hz"},
    "high": {"high", "high freq", "high freq khz", "high freq hz", "high khz", "high hz",
             "high frequency", "high frequency khz", "high frequency hz",
             "max freq", "max freq khz", "max freq hz"},
    "species": {"species", "species code", "species ebird code", "ebird code",
                "code", "label", "primary label"},
}
SPECIES_ROLES = {
    "species": {"species", "species code", "species ebird code", "ebird code",
                "code", "primary label"},
}

CAUSES = (
    "wrong_field_count",
    "missing_or_non_numeric_bounds",
    "negative_or_non_finite_bounds",
    "empty_label",
    "end_not_after_start",
    "high_not_above_low",
    "start_at_or_after_300s",
)
STEPS = ("clipped_at_300s", "duplicate", "label_normalized")


def normalize_header(name):
    return re.sub(r"[^a-z0-9]+", " ", name.strip().lower()).strip()


def resolve_columns(header, role_map):
    """Map each required role to a single column index, or return (None, errors)."""
    if not header:
        return None, ["empty_header"]
    normalized = [normalize_header(col) for col in header]
    if any(not col for col in normalized) or len(set(normalized)) != len(normalized):
        return None, ["duplicate_or_empty_header"]
    indices, errors = {}, []
    for role, aliases in role_map.items():
        hits = [i for i, col in enumerate(normalized) if col in aliases]
        if len(hits) != 1:
            errors.append(f"column_{role}_matched_{len(hits)}")
        else:
            indices[role] = hits[0]
    if not errors and len(set(indices.values())) != len(indices):
        errors.append("overlapping_column_roles")
    return (None, errors) if errors else (indices, [])


def header_claims_hz(col_name):
    tokens = normalize_header(col_name).split()
    return "hz" in tokens and "khz" not in tokens


def parse_filename(raw):
    """Parse WGH_<seq>_<site>_<YYYYMMDD>_<HHMMSS>[.flac|.wav]. Raises ValueError if invalid."""
    name = raw.strip()
    if not name or "/" in name or "\\" in name:
        raise ValueError("path separator or empty filename")
    ext = ""
    for suffix in (".flac", ".wav"):
        if name.endswith(suffix):
            ext = suffix
            name = name[:-len(suffix)]
            break
    if "." in name:
        raise ValueError("unexpected extension or dot in filename")
    match = FILENAME_RE.fullmatch(name)
    if not match:
        raise ValueError("filename does not match WGH_<seq>_<site>_<YYYYMMDD>_<HHMMSS>")
    seq, site, day_str, time_str = match.group("seq", "site", "date", "time")
    # Validate calendar date and 24-hour clock time.
    date(int(day_str[:4]), int(day_str[4:6]), int(day_str[6:8]))
    hh, mm, ss = int(time_str[:2]), int(time_str[2:4]), int(time_str[4:6])
    if not (0 <= hh <= 23 and 0 <= mm <= 59 and 0 <= ss <= 59):
        raise ValueError("invalid clock time in filename")
    return name, seq, site, day_str, time_str, ext


def assign_project(day_str):
    """Assign a validated YYYYMMDD date to palani or anamalai, or None if outside both."""
    d = date(int(day_str[:4]), int(day_str[4:6]), int(day_str[6:8]))
    if PALANI_START <= d <= PALANI_END:
        return "palani"
    if (ANAMALAI_MAR_START <= d <= ANAMALAI_MAR_END
            or ANAMALAI_MAY_START <= d <= ANAMALAI_END):
        return "anamalai"
    return None


def read_species(stream):
    """Read species.csv and return (header, species_set, errors)."""
    rows = list(csv.reader(stream, strict=True))
    if not rows:
        return [], set(), ["empty_species_file"]
    header = rows[0]
    cols, errors = resolve_columns(header, SPECIES_ROLES)
    if errors:
        return header, set(), [f"species_{e}" for e in errors]
    idx = cols["species"]
    species = set()
    for line_no, row in enumerate(rows[1:], 2):
        if len(row) != len(header):
            return header, set(), [f"species_wrong_field_count_line_{line_no}"]
        code = row[idx].strip().lower()
        if not code:
            return header, set(), [f"species_empty_code_line_{line_no}"]
        if code in species:
            return header, set(), ["species_duplicate_code"]
        species.add(code)
    if not species:
        return header, set(), ["species_no_rows"]
    return header, species, []


def frequency_unit(header_says_hz, raw_highs):
    """Decide the unit of the frequency columns from the header and the values together.

    Returns ("khz" or "hz", None) when they agree and (None, reason) when they do not.
    A header naming Hz with values that only make sense in Hz is read as Hz, although the
    record description says kilohertz. Every other disagreement stops the audit.
    """
    if not raw_highs:
        return ("hz" if header_says_hz else "khz"), None
    ordered = sorted(raw_highs)
    mid = len(ordered) // 2
    median = (ordered[mid] if len(ordered) % 2
              else (ordered[mid - 1] + ordered[mid]) / Decimal(2))
    looks_like_hz = median > MAX_KHZ_MEDIAN
    if header_says_hz and looks_like_hz:
        return "hz", None
    if not header_says_hz and not looks_like_hz:
        return "khz", None
    return None, "frequency_unit_contradiction"


def parse_annotations(stream):
    """Parse annotation.csv without opening any audio or location table.

    Returns (header, recordings, attrition, labels, unit, errors).
    Each entry in `recordings` is `raw_filename -> sorted list of (label, start, end, low_hz, high_hz)`.
    """
    rows = list(csv.reader(stream, strict=True))
    if not rows:
        return [], {}, {}, Counter(), None, ["empty_annotation_file"]
    header = rows[0]
    cols, errors = resolve_columns(header, ANNOTATION_ROLES)
    if errors:
        return header, {}, {}, Counter(), None, [f"annotation_{e}" for e in errors]
    n_cols = len(header)
    fi, si, ei, li, hi, spi = (cols[k] for k in ("filename", "start", "end", "low", "high", "species"))

    # The unit is fixed from the header and the frequency columns alone, before any box is built.
    raw_highs = []
    for row in rows[1:]:
        if len(row) != n_cols:
            continue
        try:
            low_raw, high_raw = Decimal(row[li].strip()), Decimal(row[hi].strip())
        except InvalidOperation:
            continue
        if low_raw.is_finite() and high_raw.is_finite() and high_raw > low_raw >= 0:
            raw_highs.append(high_raw)
    says_hz = header_claims_hz(header[li]) or header_claims_hz(header[hi])
    unit, unit_error = frequency_unit(says_hz, raw_highs)
    if unit_error:
        return header, {}, {}, Counter(), None, [unit_error]
    to_hz = Decimal(1) if unit == "hz" else KHZ
    attrition = Counter({
        "rows": len(rows) - 1,
        **dict.fromkeys(STEPS, 0),
        **{"excluding_rows_" + c: 0 for c in CAUSES},
    })
    per_file_boxes = defaultdict(set)
    per_file_rows = Counter()
    bad_files = set()
    labels = Counter()

    for row in rows[1:]:
        if len(row) != n_cols:
            fname = row[fi].strip() if fi < len(row) else ""
            if not fname:
                return header, {}, dict(sorted(attrition.items())), labels, unit, [
                    "wrong_field_count_without_filename"]
            attrition["excluding_rows_wrong_field_count"] += 1
            per_file_rows[fname] += 1
            bad_files.add(fname)
            continue
        fname = row[fi].strip()
        if not fname:
            return header, {}, dict(sorted(attrition.items())), labels, unit, [
                "empty_filename_row"]
        per_file_rows[fname] += 1
        raw_label = row[spi]
        label = raw_label.strip().lower()
        if label and raw_label != label:
            attrition["label_normalized"] += 1
        if label:
            labels[label] += 1
        try:
            start, end, low_khz, high_khz = (
                Decimal(row[idx].strip()) for idx in (si, ei, li, hi))
        except InvalidOperation:
            causes = {"missing_or_non_numeric_bounds"}
        else:
            if all(v.is_finite() and v >= 0 for v in (start, end, low_khz, high_khz)):
                found = {
                    "end_not_after_start": end <= start,
                    "high_not_above_low": high_khz <= low_khz,
                    "start_at_or_after_300s": start >= MAX_DURATION,
                }
            else:
                found = {"negative_or_non_finite_bounds": True}
            causes = {cause for cause, hit in found.items() if hit}
        if not label:
            causes.add("empty_label")
        if causes:
            attrition.update("excluding_rows_" + cause for cause in causes)
            bad_files.add(fname)
            continue
        if end > MAX_DURATION:
            attrition["clipped_at_300s"] += 1
            end = MAX_DURATION
        box = (label, start, end, low_khz * to_hz, high_khz * to_hz)
        if box in per_file_boxes[fname]:
            attrition["duplicate"] += 1
        per_file_boxes[fname].add(box)

    attrition["recordings_seen"] = len(per_file_rows)
    attrition["malformed_recordings"] = len(bad_files)
    attrition["rows_in_malformed_recordings"] = sum(per_file_rows[f] for f in bad_files)

    kept = {}
    for fname, boxes in sorted(per_file_boxes.items()):
        if fname in bad_files:
            continue
        kept[fname] = sorted(boxes, key=lambda b: (b[1], b[2], b[0], b[3], b[4]))
    attrition["kept_recordings"] = len(kept)
    attrition["kept_boxes"] = sum(len(b) for b in kept.values())
    return header, kept, dict(sorted(attrition.items())), labels, unit, []


def quantiles(values):
    """Exact linear-interpolation quantiles of a non-empty sequence of Decimals, to 3 dp."""
    if not values:
        return None
    ordered = sorted(values)
    n = len(ordered)

    def at(pct):
        pos = Decimal(pct) * Decimal(n - 1) / Decimal(100)
        lo = int(pos)
        hi = min(lo + 1, n - 1)
        val = ordered[lo] + (ordered[hi] - ordered[lo]) * (pos - lo)
        return str(val.quantize(Decimal("0.001")))

    return {
        "count": n, "min": at(0), "p25": at(25), "median": at(50),
        "p75": at(75), "p90": at(90), "p95": at(95), "max": at(100),
    }


def check_site_consistency(project_meta):
    """Verify unambiguous site IDs and unique (site, date, time) within one project."""
    reasons = []
    patterns = set()
    by_numeric = {}
    seen_timestamps = {}
    for stem, (site, day, clock) in sorted(project_meta.items()):
        prefix, digits, suffix = SITE_PARTS_RE.fullmatch(site).groups()
        patterns.add((prefix, bool(suffix)))
        num_key = (prefix, int(digits), suffix)
        prev = by_numeric.setdefault(num_key, site)
        if prev != site:
            reasons.append("ambiguous_site_id_padding")
        ts_key = (site, day, clock)
        if ts_key in seen_timestamps:
            reasons.append("duplicate_site_timestamp")
        else:
            seen_timestamps[ts_key] = stem
    if len(patterns) > 1:
        reasons.append("inconsistent_site_id_format")
    return sorted(set(reasons))


def project_usable_span(boxes, span=USABLE_SPAN):
    """Restrict merged boxes to [0, span], clipping any box that crosses `span`."""
    kept = set()
    for label, start, end, low, high in boxes:
        if start >= span:
            continue
        clipped_end = min(end, span)
        if clipped_end > start:
            kept.add((label, start, clipped_end, low, high))
    return sorted(kept, key=lambda b: (b[1], b[2], b[0], b[3], b[4]))


def shifted_120s(a, b):
    """Move third-species boxes by 120 s inside the 240 s usable span, splitting at wrap."""
    def change(rows):
        moved = []
        for row in rows:
            label, start, end, low, high = row
            if label in (a, b):
                moved.append(row)
                continue
            new_start = (start + SHIFT) % USABLE_SPAN
            new_end = new_start + (end - start)
            moved.append((label, new_start, min(new_end, USABLE_SPAN), low, high))
            if new_end > USABLE_SPAN:
                moved.append((label, Decimal(0), new_end - USABLE_SPAN, low, high))
        return sorted(set(moved), key=lambda r: (r[1], r[2], r[0], r[3], r[4]))
    return change


def on_10s_boundary(t):
    return t % CLIP_STEP == 0


def within_clip_margin(t):
    rem = t % CLIP_STEP
    return min(rem, CLIP_STEP - rem) <= CLIP_MARGIN


def over_tenth(part, whole):
    """More than 10%, decided on exact counts."""
    return 10 * part > whole


def audit_pair(files, a, b, low, high, project_name, transform=None):
    """Run the A01 matching rule on one project's files inside the 240 s usable span.

    Reuses `mabi_convert.merge` and `chorus.match_file`. Never reads any B box
    starting at or after an anchor.
    """
    eligible, matched = Counter(), Counter()
    seen = {"eligible": {g: set() for g in chorus.GROUPS},
            "paired": {g: set() for g in chorus.GROUPS}}
    by_site = defaultdict(lambda: {"days": set(), "files": 0,
                                   "eligible": Counter(), "paired": Counter()})
    for stem, (site, day, boxes) in sorted(files.items()):
        projected = project_usable_span(mabi_convert.merge(boxes, a), USABLE_SPAN)
        if transform is not None:
            projected = transform(projected)
        events = [chorus.Box(*row) for row in projected]
        ends, pairs = chorus.match_file(events, USABLE_SPAN, a, b, low, high)
        eligible.update(ends)
        matched.update(pairs)
        entry = by_site[site]
        entry["days"].add(day)
        entry["files"] += 1
        for name, counts in (("eligible", ends), ("paired", pairs)):
            entry[name].update(counts)
            for group in counts:
                seen[name][group].add((site, day))
    return {
        "project": project_name,
        "files": len(files),
        "a": a,
        "b": b,
        "b_band_hz": [str(low), str(high)],
        "input_units": chorus.units((site, day) for site, day, _ in files.values()),
        "eligible_ends": {g: eligible[g] for g in chorus.GROUPS},
        "potential_pairs": {g: matched[g] for g in chorus.GROUPS},
        "eligible_units": {g: chorus.units(seen["eligible"][g]) for g in chorus.GROUPS},
        "paired_units": {g: chorus.units(seen["paired"][g]) for g in chorus.GROUPS},
        "both_bands": {name: chorus.both(seen[name]) for name in ("eligible", "paired")},
        "per_site": [
            {"site": site, "days": len(entry["days"]), "files": entry["files"],
             "eligible_ends": {g: entry["eligible"][g] for g in chorus.GROUPS},
             "potential_pairs": {g: entry["paired"][g] for g in chorus.GROUPS}}
            for site, entry in sorted(by_site.items())
        ],
    }


def funnel_and_controls(files, a, b, low, high):
    """Independent cross-check of eligible endings plus clip-boundary and long-C counts.

    Only boxes starting strictly before each A-bout end are inspected.
    """
    steps = Counter()
    in_margins = 0
    in_margins_on_10s = 0
    in_margins_within = 0
    ends_on_10s = Counter()
    ends_within = Counter()
    long_c = Counter()

    for _, _, boxes in files.values():
        rows = project_usable_span(mabi_convert.merge(boxes, a), USABLE_SPAN)
        for _, start, end, bottom, top in [row for row in rows if row[0] == a]:
            steps["a_bouts"] += 1
            inside = end >= chorus.HISTORY and end + chorus.FOLLOWUP <= USABLE_SPAN
            if inside:
                in_margins += 1
                in_margins_on_10s += on_10s_boundary(end)
                in_margins_within += within_clip_margin(end)
            if (min(top, high) - max(bottom, low)) * 2 < high - low:
                continue
            steps["cover_half_of_b_band"] += 1
            if not inside:
                continue
            steps["inside_recording_margins"] += 1
            before = [row for row in rows if row[0] != a and row[1] < end]
            if any(row[0] == b and row[2] > end - chorus.HISTORY for row in before):
                continue
            steps["no_b_in_last_2s"] += 1
            third = [row for row in before if row[0] != b and row[2] > end - chorus.CONTEXT]
            if len(third) > 1:
                steps["dropped_several_other_boxes"] += 1
                continue
            if not third:
                group = "none"
            else:
                share = max(0, min(third[0][4], high) - max(third[0][3], low)) / (high - low)
                if share >= Decimal("0.5"):
                    group = "in_band"
                elif share <= Decimal("0.1"):
                    group = "out_of_band"
                else:
                    steps["dropped_partial_overlap"] += 1
                    continue
                if third[0][2] - third[0][1] > LONG_BOX:
                    long_c[group] += 1
            steps[group] += 1
            if on_10s_boundary(end):
                ends_on_10s[group] += 1
            if within_clip_margin(end):
                ends_within[group] += 1

    clip = {
        "a_bouts_in_margins": in_margins,
        "a_bouts_in_margins_on_10s": in_margins_on_10s,
        "a_bouts_in_margins_within_0_1s": in_margins_within,
        "eligible_ends_on_10s": {g: ends_on_10s[g] for g in chorus.GROUPS},
        "eligible_ends_within_0_1s": {g: ends_within[g] for g in chorus.GROUPS},
        "eligible_ends_on_10s_share": {
            g: round(ends_on_10s[g] / steps[g], 4) if steps[g] else None
            for g in mabi_coverage.BANDS},
        "eligible_ends_within_0_1s_share": {
            g: round(ends_within[g] / steps[g], 4) if steps[g] else None
            for g in mabi_coverage.BANDS},
        "artifact_exact_10s": any(
            over_tenth(ends_on_10s[g], steps[g])
            for g in mabi_coverage.BANDS if steps[g]),
        "artifact_within_0_1s": any(
            over_tenth(ends_within[g], steps[g])
            for g in mabi_coverage.BANDS if steps[g]),
    }
    return dict(steps), clip, {g: long_c[g] for g in mabi_coverage.BANDS}


def observed_project(files, birds, project_name):
    """Table-level diagnostics for one project (no anchor, no B outcome)."""
    kept = Counter()
    durations = []
    nonneg_gaps = []
    over_2s = over_5s = over_10s = 0
    over_5s_by_label = Counter()
    boxes_above_nyquist = 0
    overlaps = gaps_under_2s = gaps_ge_2s = 0
    max_ends = []
    empty_in_usable = 0
    last_end = Decimal(0)

    for _, _, rows in files.values():
        file_last = Decimal(0)
        has_usable = False
        reach = {}
        for label, start, end, _, high in rows:
            kept[label] += 1
            dur = end - start
            durations.append(dur)
            over_2s += dur > Decimal(2)
            if dur > LONG_BOX:
                over_5s += 1
                over_5s_by_label[label] += 1
            over_10s += dur > Decimal(10)
            boxes_above_nyquist += high > mabi_coverage.NYQUIST
            file_last = max(file_last, end)
            if start < USABLE_SPAN:
                has_usable = True
            if label in reach:
                gap = start - reach[label]
                if gap < 0:
                    overlaps += 1
                else:
                    nonneg_gaps.append(gap)
                    if gap < mabi_convert.JOIN:
                        gaps_under_2s += 1
                    else:
                        gaps_ge_2s += 1
            reach[label] = max(reach.get(label, end), end)
        max_ends.append(file_last)
        last_end = max(last_end, file_last)
        empty_in_usable += not has_usable

    total_boxes = len(durations)
    top_over_5s = (
        list(max(over_5s_by_label.items(), key=lambda kv: (kv[1], kv[0])))
        if over_5s_by_label else None
    )
    unit_counts = mabi_coverage.units(files)
    info = {
        "kept_recordings": len(files),
        "kept_boxes": total_boxes,
        "recordings_empty_in_usable_span": empty_in_usable,
        "labels": len(kept),
        "bird_labels": sum(label in birds for label in kept),
        "labels_missing_from_species_list": sorted(set(kept) - birds),
        "kept_boxes_without_species_list_label": sum(
            n for label, n in kept.items() if label not in birds),
        "boxes_above_16khz": boxes_above_nyquist,
        "latest_box_end_s": str(last_end),
        "recording_max_end_s": quantiles(max_ends),
        "recordings_with_box_past_240s": sum(end > USABLE_SPAN for end in max_ends),
        "box_duration_s": quantiles(durations),
        "kept_boxes_over_2s": over_2s,
        "kept_boxes_over_5s": over_5s,
        "kept_boxes_over_5s_share": round(over_5s / total_boxes, 4) if total_boxes else None,
        "kept_boxes_over_5s_top_label": top_over_5s,
        "kept_boxes_over_10s": over_10s,
        "same_label_pairs": overlaps + gaps_under_2s + gaps_ge_2s,
        "same_label_boxes_overlapping": overlaps,
        "same_label_gaps_under_2s": gaps_under_2s,
        "same_label_gaps_at_least_2s": gaps_ge_2s,
        "same_label_nonneg_gap_s": quantiles(nonneg_gaps),
        **unit_counts,
    }
    if project_name == "palani":
        info["exceeds_11_arus"] = unit_counts["sites"] > PALANI_ARUS
    return info


def run_project(files, birds, project_name, site_meta=None):
    """Run the complete frozen coverage audit on one project (never pooled)."""
    if not files:
        return {"kept_recordings": 0, "verdict": "absent"}

    obs = observed_project(files, birds, project_name)
    reasons = []
    if site_meta is not None:
        reasons.extend(check_site_consistency(site_meta))
    if Decimal(obs["latest_box_end_s"]) < MIN_PROJECT_MAX_END:
        reasons.append("max_end_below_230s")
    if reasons:
        return {
            "observed": obs,
            "not_auditable_reasons": sorted(set(reasons)),
            "verdict": "not auditable",
        }

    ranked = mabi_coverage.candidates(files, birds)
    codes = [entry["species"] for entry in ranked]
    band = mabi_coverage.bands(files, codes)
    grid, reports = [], {}
    for a in codes:
        for b in codes:
            if a == b or band[b]["band_hz"] is None:
                continue
            low, high = (Decimal(v) for v in band[b]["band_hz"])
            report = audit_pair(files, a, b, low, high, project_name)
            reports[a, b] = report
            totals = mabi_coverage.summary(report["per_site"])
            grid.append([
                a, b, totals["supporting_sites"], totals["sites_with_both_bands"],
                *(totals["potential_pairs"][g] for g in mabi_coverage.BANDS),
                *(totals["eligible_ends"][g] for g in mabi_coverage.BANDS),
            ])

    if not grid:
        return {
            "observed": obs,
            "candidates": ranked,
            "b_bands": band,
            "grid_columns": ["a", "b", "supporting_sites", "sites_with_both_bands",
                             "pairs_in_band", "pairs_out_of_band",
                             "eligible_in_band", "eligible_out_of_band"],
            "grid": [],
            "primary": None,
            "verdict": "thin",
            "note": "no_candidate_pair_with_b_band",
        }

    a, b = min(grid, key=lambda r: (-r[2], -r[3], -min(r[4], r[5]), r[0], r[1]))[:2]
    primary = reports[a, b]
    sites = primary["per_site"]
    full = mabi_coverage.summary(sites)
    heaviest = max(sites, key=lambda s: (
        sum(s["potential_pairs"][g] for g in mabi_coverage.BANDS), s["site"]))
    reduced = mabi_coverage.summary([s for s in sites if s is not heaviest])
    left_out = [mabi_coverage.summary([s for s in sites if s is not out]) for out in sites]
    low, high = (Decimal(v) for v in band[b]["band_hz"])

    others = {k: v for k, v in files.items() if v[0] != heaviest["site"]}
    rerun = audit_pair(others, a, b, low, high, project_name)
    if mabi_coverage.summary(rerun["per_site"]) != reduced:
        raise ValueError("the audit without the largest site disagrees with the per-site counts")

    silent = audit_pair(
        files, a, b, low + mabi_coverage.NYQUIST, high + mabi_coverage.NYQUIST, project_name)
    moved = audit_pair(files, a, b, low, high, project_name, transform=shifted_120s(a, b))
    steps, clip_control, long_c = funnel_and_controls(files, a, b, low, high)
    if any(steps.get(g, 0) != primary["eligible_ends"][g] for g in chorus.GROUPS):
        raise ValueError("funnel and audit disagree on eligible endings")

    change = {
        g: round(moved["eligible_ends"][g] / primary["eligible_ends"][g] - 1, 3)
        if primary["eligible_ends"][g] else None
        for g in mabi_coverage.BANDS
    }
    long_box_control = {
        "threshold_s": str(LONG_BOX),
        "project_boxes_over_5s": obs["kept_boxes_over_5s"],
        "project_kept_boxes": obs["kept_boxes"],
        "project_share_over_5s": obs["kept_boxes_over_5s_share"],
        "c_box_over_5s": long_c,
        "c_box_over_5s_share": {
            g: round(long_c[g] / primary["eligible_ends"][g], 4)
            if primary["eligible_ends"][g] else None
            for g in mabi_coverage.BANDS},
        "unreadable_200ms": (
            (bool(obs["kept_boxes"])
             and mabi_coverage.over_quarter(obs["kept_boxes_over_5s"], obs["kept_boxes"]))
            or any(mabi_coverage.over_quarter(long_c[g], primary["eligible_ends"][g])
                   for g in mabi_coverage.BANDS if primary["eligible_ends"][g])),
    }

    return {
        "observed": obs,
        "candidates": ranked,
        "b_bands": band,
        "grid_columns": ["a", "b", "supporting_sites", "sites_with_both_bands",
                         "pairs_in_band", "pairs_out_of_band",
                         "eligible_in_band", "eligible_out_of_band"],
        "grid": grid,
        "primary": primary,
        "primary_summary": full,
        "primary_funnel": steps,
        "without_largest_site": {
            "site": heaviest["site"], **reduced,
            **{key: rerun[key] for key in ("eligible_units", "paired_units", "both_bands")},
        },
        "leave_one_site_out": {
            "supporting_sites": [min(s["supporting_sites"] for s in left_out),
                                 max(s["supporting_sites"] for s in left_out)],
            **{"pairs_" + g: [min(s["potential_pairs"][g] for s in left_out),
                              max(s["potential_pairs"][g] for s in left_out)]
               for g in mabi_coverage.BANDS},
        },
        "controls": {
            "band_above_nyquist": {
                "eligible_ends": sum(silent["eligible_ends"].values()),
                "potential_pairs": sum(silent["potential_pairs"].values()),
            },
            "third_species_shifted_120s": {
                "eligible_ends": moved["eligible_ends"],
                "potential_pairs": moved["potential_pairs"],
                "eligible_change": change,
                "coupled": mabi_coverage.coupled(
                    primary["eligible_ends"], moved["eligible_ends"]),
            },
            "clip_boundary_10s": clip_control,
            "long_boxes_over_5s": long_box_control,
        },
        "verdict": mabi_coverage.verdict(full, reduced, sites),
    }


def audit_streams(ann_stream, species_stream, inputs_meta=None):
    """Run the full S15 audit from open text streams (used by CLI and unit tests)."""
    sp_header, birds, sp_errors = read_species(species_stream)
    ann_header, kept, attrition, _, unit, ann_errors = parse_annotations(ann_stream)

    base = {
        "source": "S15 Zenodo 16881041 Western Ghats",
        "usable_span_s": str(USABLE_SPAN),
        "max_duration_s": str(MAX_DURATION),
        "annotation_header": ann_header,
        "species_header": sp_header,
        "attrition": attrition,
        "frequency_unit": unit,
    }
    if inputs_meta is not None:
        base["inputs"] = inputs_meta

    reasons = list(sp_errors) + list(ann_errors)
    if not kept and not ann_errors:
        reasons.append("no_kept_recordings")

    by_project = {p: {} for p in PROJECTS}
    meta_by_project = {p: {} for p in PROJECTS}
    unparseable = []
    unassignable = []
    extensions = Counter()

    if not reasons:
        for raw_name, boxes in sorted(kept.items()):
            try:
                stem, _, site, day, clock, ext = parse_filename(raw_name)
            except ValueError:
                unparseable.append(raw_name)
                continue
            extensions[ext or "(none)"] += 1
            project = assign_project(day)
            if project is None:
                unassignable.append(raw_name)
                continue
            if stem in by_project[project]:
                reasons.append("duplicate_recording_stem")
                continue
            by_project[project][stem] = (site, day, boxes)
            meta_by_project[project][stem] = (site, day, clock)
        if unparseable:
            reasons.append("unparseable_filename")
        if unassignable:
            reasons.append("unassignable_project_date")

    if reasons:
        stop = {
            **base,
            "not_auditable_reasons": sorted(set(reasons)),
            "verdict": "not auditable",
        }
        if unparseable:
            stop["unparseable_recordings"] = len(unparseable)
        if unassignable:
            stop["unassignable_recordings"] = len(unassignable)
        return stop

    project_reports = {
        p: run_project(by_project[p], birds, p, meta_by_project[p])
        for p in PROJECTS
    }
    verdicts = {p: project_reports[p]["verdict"] for p in PROJECTS}
    return {
        **base,
        "filename_extensions": dict(sorted(extensions.items())),
        "projects": project_reports,
        "project_verdicts": verdicts,
    }


def check_folder(folder):
    """Verify the directory holds only annotation.csv and species.csv with expected MD5s."""
    if not folder.is_dir():
        raise ValueError(f"{folder} is not a directory")
    entries = list(folder.iterdir())
    names = {p.name for p in entries}
    expected = set(EXPECTED_MD5)
    extra = sorted(names - expected)
    if extra:
        raise ValueError(f"refusing unexpected file(s) in input directory: {', '.join(extra)}")
    missing = sorted(expected - names)
    if missing:
        raise ValueError(f"missing required file(s): {', '.join(missing)}")
    meta = {}
    raw_bytes = {}
    for name in sorted(EXPECTED_MD5):
        path = folder / name
        if not path.is_file():
            raise ValueError(f"{name} is not a regular file")
        data = path.read_bytes()
        md5 = hashlib.md5(data).hexdigest()
        if md5 != EXPECTED_MD5[name]:
            raise ValueError(f"{name} MD5 mismatch: got {md5}, expected {EXPECTED_MD5[name]}")
        meta[name] = {
            "bytes": len(data),
            "md5": md5,
            "sha256": hashlib.sha256(data).hexdigest(),
        }
        raw_bytes[name] = data
    return raw_bytes, meta


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path,
                        help="directory holding only annotation.csv and species.csv")
    args = parser.parse_args()
    try:
        raw_bytes, inputs_meta = check_folder(args.folder)
        ann_text = raw_bytes["annotation.csv"].decode("utf-8-sig")
        sp_text = raw_bytes["species.csv"].decode("utf-8-sig")
        report = audit_streams(StringIO(ann_text), StringIO(sp_text), inputs_meta=inputs_meta)
    except (OSError, ValueError, KeyError, UnicodeDecodeError, csv.Error) as error:
        parser.exit(1, f"ERROR  {error}\n")
    print(mabi_coverage.dump(report))


if __name__ == "__main__":
    main()
