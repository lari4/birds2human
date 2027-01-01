"""Post hoc checks of A07, written after its verdicts. Not part of the frozen plan.

`recount` counts the annotation table again without the parser in coverage.py.
`sensitivity` drops only the malformed rows, keeps their recordings and reruns
the frozen audit on the rest. Neither scores a B start.
"""

import argparse
from collections import Counter, defaultdict
import csv
from datetime import date
from decimal import Decimal
from io import StringIO
import json
from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from experiments.h05_ghats_coverage import coverage  # noqa: E402

NAME = re.compile(r"WGH_\d+_([A-Z]*\d+[A-Z]?)_(\d{4})(\d\d)(\d\d)_\d{6}(?:\.flac|\.wav)?")
FILE, START, END, LOW, HIGH, LABEL = range(6)
LIMIT = Decimal(300)


def project(day):
    if date(2018, 7, 1) <= day <= date(2019, 7, 31):
        return "palani"
    if date(2020, 3, 1) <= day <= date(2021, 1, 31) and (day.year, day.month) != (2020, 4):
        return "anamalai"
    raise ValueError(f"date outside both projects: {day}")


def table(text):
    header, *rows = csv.reader(StringIO(text))
    return header, rows


def recount(text):
    """Count rows, recordings and boxes, kept and excluded, per project."""
    _, rows = table(text)
    causes, zero_length = Counter(), 0
    boxes, malformed = defaultdict(list), set()
    for row in rows:
        name, label = row[FILE].strip(), row[LABEL].strip().lower()
        start, end, low, high = (Decimal(row[i].strip()) for i in (START, END, LOW, HIGH))
        found = [cause for cause, hit in (
            ("end_not_after_start", end <= start), ("high_not_above_low", high <= low),
            ("start_at_or_after_300s", start >= LIMIT), ("empty_label", not label)) if hit]
        causes.update(found)
        zero_length += end == start
        if found:
            malformed.add(name)
        boxes[name].append((label, start, min(end, LIMIT), low, high))

    kept = {name: set(found) for name, found in boxes.items() if name not in malformed}
    projects = defaultdict(lambda: {
        "kept": Counter(), "excluded": Counter(), "sites": set(), "days": set(),
        "site_days": set(), "excluded_sites": set(), "latest": Decimal(0),
        "in_recordings": Counter(), "in_boxes": Counter()})
    for name, found in boxes.items():
        match = NAME.fullmatch(name)
        if not match:
            raise ValueError("unreadable recording name")
        site, day = match[1], date(*(int(part) for part in match.groups()[1:4]))
        info = projects[project(day)]
        if name in malformed:
            info["excluded"].update(recordings=1, rows=len(found))
            info["excluded_sites"].add(site)
            continue
        info["kept"].update(
            recordings=1, boxes=len(kept[name]), rows=len(found),
            boxes_over_5s=sum(end - start > 5 for _, start, end, _, _ in kept[name]))
        info["sites"].add(site)
        info["days"].add(day)
        info["site_days"].add((site, day))
        info["latest"] = max(info["latest"], *(box[2] for box in kept[name]))
        info["in_boxes"].update(box[0] for box in kept[name])
        info["in_recordings"].update({box[0] for box in kept[name]})

    return {
        "rows": len(rows),
        "recordings": len(boxes),
        "malformed_rows_by_cause": dict(sorted(causes.items())),
        "zero_length_rows": zero_length,
        "malformed_recordings": len(malformed),
        "rows_in_malformed_recordings": sum(len(boxes[name]) for name in malformed),
        "duplicate_boxes": sum(len(boxes[name]) - len(kept[name]) for name in kept),
        "kept_recordings": len(kept),
        "kept_boxes": sum(map(len, kept.values())),
        "projects": {name: {
            "kept_recordings": info["kept"]["recordings"],
            "kept_boxes": info["kept"]["boxes"],
            "kept_boxes_over_5s": info["kept"]["boxes_over_5s"],
            "sites": len(info["sites"]),
            "days": len(info["days"]),
            "site_days": len(info["site_days"]),
            "latest_box_end_s": str(info["latest"]),
            "top_ten_labels": sorted(info["in_recordings"], key=lambda s: (
                -info["in_recordings"][s], -info["in_boxes"][s], s))[:10],
            "excluded_recordings": info["excluded"]["recordings"],
            "excluded_rows": info["excluded"]["rows"],
            "excluded_rows_share": round(info["excluded"]["rows"] / (
                info["excluded"]["rows"] + info["kept"]["rows"]), 4),
            "sites_with_an_excluded_recording": len(info["excluded_sites"]),
        } for name, info in sorted(projects.items())},
    }


def sensitivity(text, species):
    """Rerun the frozen audit without the malformed rows, keeping their recordings."""
    header, rows = table(text)
    good = [row for row in rows if Decimal(row[END]) > Decimal(row[START])
            and Decimal(row[HIGH]) > Decimal(row[LOW])]
    filtered = StringIO(newline="")
    csv.writer(filtered, lineterminator="\n").writerows([header, *good])
    report = coverage.audit_streams(StringIO(filtered.getvalue()), StringIO(species))
    if "projects" not in report:
        raise ValueError("the filtered table is not auditable")
    result = {"rows_dropped": len(rows) - len(good), "projects": {}}
    for name, found in report["projects"].items():
        if not found.get("primary"):
            result["projects"][name] = {"verdict": found["verdict"]}
            continue
        # Grid columns 2 to 5: supporting sites, sites with both bands, pairs in and out of band.
        most = [max(row[i] for row in found["grid"]) for i in range(2, 6)]
        pairs = found["primary"]["potential_pairs"]
        result["projects"][name] = {
            "kept_recordings": found["observed"]["kept_recordings"],
            "kept_boxes": found["observed"]["kept_boxes"],
            "sites": found["observed"]["sites"],
            "pairs_audited": len(found["grid"]),
            "most_supporting_sites": most[0],
            "most_sites_with_pairs_in_both_bands": most[1],
            "most_pairs_in_band": most[2],
            "most_pairs_out_of_band": most[3],
            "primary": [found["primary"]["a"], found["primary"]["b"]],
            "primary_supporting_sites": found["primary_summary"]["supporting_sites"],
            "primary_pairs_in_band": pairs["in_band"],
            "primary_pairs_out_of_band": pairs["out_of_band"],
            "verdict": found["verdict"],
        }
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path,
                        help="directory holding only annotation.csv and species.csv")
    args = parser.parse_args()
    try:
        raw, _ = coverage.check_folder(args.folder)
        text, species = (raw[name].decode("utf-8-sig") for name in ("annotation.csv", "species.csv"))
        report = {"post_hoc": True, "recount": recount(text),
                  "sensitivity": sensitivity(text, species)}
    except (OSError, ValueError, UnicodeDecodeError, csv.Error) as error:
        parser.exit(1, f"ERROR  {error}\n")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
