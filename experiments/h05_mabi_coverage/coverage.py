"""Count H05 opportunities on S08 MABI annotations. No B response is scored."""

import argparse
from collections import Counter
import csv
from decimal import Decimal
import hashlib
from io import StringIO
import json
from pathlib import Path
from statistics import median
import sys
import zipfile

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))  # the repository, never the data directory

from experiments.h05_chorus import audit as chorus  # noqa: E402
from experiments.h05_mabi_coverage import convert  # noqa: E402

INPUTS = {
    "DatasetMABI_Annotations.zip": "0ee28c734691f3db8fac01e7affcd6f316822d03e6afb62a5477ff7e2391dcc7",
    "recording_metadata.csv": "805b890cf43956e0cbbc83e02c8c51c718b4fc314c49157d8bc8ee3f89a46c37",
    "species_metadata.csv": "0c2f5e5d2943da387bea343d15c300f822851b771e8a221a5619089da13de999",
}
CANDIDATES, ISOLATED, SUPPORT = 10, 30, 5
BANDS = ("in_band", "out_of_band")
NYQUIST, SHIFT = Decimal(16000), Decimal(300)


def candidates(files, birds):
    """Bird species in the most recordings. Ties go to box count, then code."""
    recordings, boxes = Counter(), Counter()
    for _, _, rows in files.values():
        boxes.update(row[0] for row in rows)
        recordings.update({row[0] for row in rows})
    ranked = sorted((s for s in recordings if s in birds),
                    key=lambda s: (-recordings[s], -boxes[s], s))[:CANDIDATES]
    return [{"species": s, "recordings": recordings[s], "boxes": boxes[s]} for s in ranked]


def bands(files, species):
    """Median low and high edge of boxes that no other box overlaps in time."""
    edges = {s: ([], []) for s in species}
    for _, _, rows in files.values():
        rows = sorted(rows, key=lambda row: row[1])
        reach = Decimal(-1)
        for i, (label, start, end, low, high) in enumerate(rows):
            later = rows[i + 1][1] if i + 1 < len(rows) else end
            if label in edges and reach <= start and later >= end:
                edges[label][0].append(low)
                edges[label][1].append(high)
            reach = max(reach, end)
    return {s: {"isolated_boxes": len(lows),
                "band_hz": [str(median(v).quantize(Decimal(1))) for v in (lows, highs)]
                if len(lows) >= ISOLATED else None}
            for s, (lows, highs) in edges.items()}


def shifted(a, b):
    """Move third-species boxes by 300 s inside a 600 s recording, splitting at the wrap."""
    def change(rows):
        moved = []
        for row in rows:
            label, start, end, low, high = row
            if label in (a, b):
                moved.append(row)
                continue
            start = (start + SHIFT) % convert.DURATION
            end = start + (row[2] - row[1])
            moved.append((label, start, min(end, convert.DURATION), low, high))
            if end > convert.DURATION:
                moved.append((label, Decimal(0), end - convert.DURATION, low, high))
        return sorted(set(moved), key=lambda r: (r[1], r[2], r[0], r[3], r[4]))
    return change


def funnel(files, a, b, low, high):
    """Count A bouts after each exclusion, written apart from the audit as a cross-check."""
    steps = Counter()
    for _, _, rows in files.values():
        rows = convert.merge(rows, a)
        for _, start, end, bottom, top in [row for row in rows if row[0] == a]:
            steps["a_bouts"] += 1
            if (min(top, high) - max(bottom, low)) * 2 < high - low:
                continue
            steps["cover_half_of_b_band"] += 1
            if end < chorus.HISTORY or end + chorus.FOLLOWUP > convert.DURATION:
                continue
            steps["inside_recording_margins"] += 1
            before = [row for row in rows if row[0] != a and row[1] < end]
            if any(row[0] == b and row[2] > end - chorus.HISTORY for row in before):
                continue
            steps["no_b_in_last_2s"] += 1
            third = [row for row in before if row[0] != b and row[2] > end - chorus.CONTEXT]
            if len(third) > 1:
                steps["dropped_several_other_boxes"] += 1
            elif not third:
                steps["none"] += 1
            else:
                share = max(0, min(third[0][4], high) - max(third[0][3], low)) / (high - low)
                steps["in_band" if share >= Decimal("0.5") else "out_of_band"
                      if share <= Decimal("0.1") else "dropped_partial_overlap"] += 1
    return dict(steps)


def observed(files, labels, codes):
    """What the tables hold, checked against the species list, before any matching."""
    kept, lengthy, last = Counter(), Counter(), Decimal(0)
    overlaps = gaps = 0
    for _, _, rows in files.values():
        reach = {}
        for label, start, end, _, _ in rows:
            kept[label] += 1
            lengthy[label] += end - start > 30
            last = max(last, end)
            if label in reach:
                overlaps += start < reach[label]
                gaps += 0 <= start - reach[label] < convert.JOIN
            reach[label] = max(reach.get(label, end), end)
    top = max(lengthy, key=lambda label: (lengthy[label], label))
    return {
        "labels": len(labels),
        "labels_missing_from_species_list": sorted(set(labels) - set(codes)),
        "label_counts_unlike_species_list": {
            label: [labels[label], codes[label][1]] for label in sorted(labels)
            if label in codes and labels[label] != codes[label][1]},
        "bird_labels": sum(codes.get(label, (False,))[0] for label in labels),
        "kept_boxes_without_bird_label": sum(
            n for label, n in kept.items() if not codes.get(label, (False,))[0]),
        "latest_box_end_s": str(last),
        "kept_boxes_over_30s": sum(lengthy.values()),
        "kept_boxes_over_30s_top_label": [top, lengthy[top]],
        "same_label_boxes_overlapping": overlaps,
        "same_label_gaps_under_2s": gaps,
        **units(files),
    }


def units(files):
    keys = {(site, day) for site, day, _ in files.values()}
    return {"sites": len({site for site, _ in keys}), "days": len({day for _, day in keys}),
            "site_days": len(keys)}


def summary(sites):
    """Totals and site support from per-site rows of the audit report."""
    pairs = {g: sum(s["potential_pairs"][g] for s in sites) for g in chorus.GROUPS}
    return {
        "eligible_ends": {g: sum(s["eligible_ends"][g] for s in sites) for g in chorus.GROUPS},
        "potential_pairs": pairs,
        "supporting_sites": sum(all(s["potential_pairs"][g] >= SUPPORT for g in BANDS)
                                for s in sites),
        "sites_with_both_bands": sum(all(s["potential_pairs"][g] for g in BANDS) for s in sites),
        "largest_site_share": {
            g: round(max(s["potential_pairs"][g] for s in sites) / pairs[g], 3) if pairs[g] else None
            for g in BANDS},
    }


def over_quarter(part, whole):
    """More than 25%, decided on the counts. A ratio rounded for the report can hide the excess."""
    return 4 * part > whole


def coupled(before, after):
    """Plan control 3: eligible endings of a band condition changed by more than 25%."""
    return any(over_quarter(abs(after[g] - before[g]), before[g]) for g in BANDS if before[g])


def verdict(full, reduced, sites):
    """Stop rule frozen in PLAN.md."""
    low = min(full["potential_pairs"][g] for g in BANDS)
    if full["supporting_sites"] < 8 or low < 100:
        return "thin"
    enough = all(part["supporting_sites"] >= 12
                 and min(part["potential_pairs"][g] for g in BANDS) >= 400
                 for part in (full, reduced))
    dominated = any(over_quarter(max(s["potential_pairs"][g] for s in sites),
                                 full["potential_pairs"][g]) for g in BANDS)
    if enough and not dominated:
        return "adequate"
    return "marginal"


def run(files, birds):
    ranked = candidates(files, birds)
    codes = [entry["species"] for entry in ranked]
    band = bands(files, codes)
    grid, reports, text = [], {}, {}
    for a in codes:
        text[a] = convert.normalized(files, a)
        for b in codes:
            if a == b or band[b]["band_hz"] is None:
                continue
            report = chorus.audit(StringIO(text[a]), a, b, *band[b]["band_hz"])
            reports[a, b] = report
            totals = summary(report["per_site"])
            grid.append([a, b, totals["supporting_sites"], totals["sites_with_both_bands"],
                         *(totals["potential_pairs"][g] for g in BANDS),
                         *(totals["eligible_ends"][g] for g in BANDS)])
    if not grid:
        raise ValueError("no candidate pair has a B band")
    a, b = min(grid, key=lambda r: (-r[2], -r[3], -min(r[4], r[5]), r[0], r[1]))[:2]
    primary = reports[a, b]
    sites = primary["per_site"]
    full = summary(sites)
    heaviest = max(sites, key=lambda s: (sum(s["potential_pairs"][g] for g in BANDS), s["site"]))
    reduced = summary([s for s in sites if s is not heaviest])
    left_out = [summary([s for s in sites if s is not out]) for out in sites]
    low, high = (Decimal(v) for v in band[b]["band_hz"])
    # Plan step 4: the same audit, pair and band on the files of every other site.
    others = {k: v for k, v in files.items() if v[0] != heaviest["site"]}
    rerun = chorus.audit(StringIO(convert.normalized(others, a)), a, b, low, high)
    if summary(rerun["per_site"]) != reduced:
        raise ValueError("the audit without the largest site disagrees with the per-site counts")
    silent = chorus.audit(StringIO(text[a]), a, b, low + NYQUIST, high + NYQUIST)
    moved = chorus.audit(StringIO(convert.normalized(files, a, shifted(a, b))), a, b, low, high)
    steps = funnel(files, a, b, low, high)
    if any(steps.get(g, 0) != primary["eligible_ends"][g] for g in chorus.GROUPS):
        raise ValueError("funnel and audit disagree on eligible endings")
    change = {g: round(moved["eligible_ends"][g] / primary["eligible_ends"][g] - 1, 3)
              if primary["eligible_ends"][g] else None for g in BANDS}
    return {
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
            **{key: rerun[key] for key in ("eligible_units", "paired_units", "both_bands")}},
        "leave_one_site_out": {
            "supporting_sites": [min(s["supporting_sites"] for s in left_out),
                                 max(s["supporting_sites"] for s in left_out)],
            **{"pairs_" + g: [min(s["potential_pairs"][g] for s in left_out),
                              max(s["potential_pairs"][g] for s in left_out)] for g in BANDS}},
        "controls": {
            "band_above_nyquist": {"eligible_ends": sum(silent["eligible_ends"].values()),
                                   "potential_pairs": sum(silent["potential_pairs"].values())},
            "third_species_shifted_300s": {
                "eligible_ends": moved["eligible_ends"],
                "potential_pairs": moved["potential_pairs"],
                "eligible_change": change,
                "coupled": coupled(primary["eligible_ends"], moved["eligible_ends"])}},
        "verdict": verdict(full, reduced, sites),
    }


def dump(value, indent=0):
    """JSON with short values kept on one line."""
    flat = json.dumps(value, sort_keys=True)
    if len(flat) + indent <= 100 or not isinstance(value, (dict, list)):
        return flat
    pad = " " * (indent + 1)
    if isinstance(value, dict):
        parts = [f"{pad}{json.dumps(k)}: {dump(v, indent + 1)}" for k, v in sorted(value.items())]
    else:
        parts = [pad + dump(v, indent + 1) for v in value]
    return "{["[isinstance(value, list)] + "\n" + ",\n".join(parts) + "\n" + " " * indent \
        + "}]"[isinstance(value, list)]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path, help="directory holding the three S08 files")
    args = parser.parse_args()
    try:
        for name, digest in INPUTS.items():
            if hashlib.sha256((args.folder / name).read_bytes()).hexdigest() != digest:
                raise ValueError(f"{name} is not the pinned S08 version")
        with open(args.folder / "recording_metadata.csv", encoding="utf-8-sig", newline="") as f:
            listed = convert.read_recordings(f)
        with open(args.folder / "species_metadata.csv", encoding="utf-8-sig", newline="") as f:
            codes = convert.read_species(f)
        files, attrition, labels = convert.load(args.folder / "DatasetMABI_Annotations.zip", listed)
        birds = {code for code, (bird, _) in codes.items() if bird}
        report = {"source": "S08 Zenodo 20038954 DatasetMABI", "attrition": attrition,
                  "observed": observed(files, labels, codes), **run(files, birds)}
    except (OSError, ValueError, KeyError, csv.Error, zipfile.BadZipFile) as error:
        parser.exit(1, f"ERROR  {error}\n")
    print(dump(report))


if __name__ == "__main__":
    main()
