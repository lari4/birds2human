"""Count feasible H5 pairs on development annotations without scoring B responses."""

import argparse
import csv
import json
from collections import Counter, defaultdict
from decimal import Decimal, InvalidOperation
from typing import NamedTuple

FIELDS = "park,site,day,file_id,duration_s,species,start_s,end_s,low_hz,high_hz"
GROUPS = ("in_band", "out_of_band", "none")
HISTORY, CONTEXT, FOLLOWUP = Decimal("2"), Decimal("0.2"), Decimal("1.5")


class Box(NamedTuple):
    species: str
    start: Decimal
    end: Decimal
    low: Decimal
    high: Decimal


def number(value):
    try:
        result = Decimal(value)
    except InvalidOperation as error:
        raise ValueError("invalid number") from error
    if not result.is_finite() or result < 0:
        raise ValueError("expected finite nonnegative numbers")
    return result


def recordings(stream):
    rows = csv.DictReader(stream)
    columns = FIELDS.split(",")
    if rows.fieldnames != columns:
        raise ValueError("expected header " + FIELDS)
    files, metadata = defaultdict(list), {}
    park = None
    for row in rows:
        if None in row or not all(v and v.strip() == v for v in row.values()):
            raise ValueError(f"line {rows.line_num} has missing or malformed fields")
        if row["park"] not in ("MABI", "SYNTHETIC") or park not in (None, row["park"]):
            raise ValueError("provide only MABI or only SYNTHETIC data")
        park = row["park"]
        key = row["file_id"]
        info = row["site"], row["day"], number(row["duration_s"])
        if metadata.setdefault(key, info) != info:
            raise ValueError("inconsistent recording metadata")
        box = Box(row["species"], *(number(row[k]) for k in columns[6:]))
        if not (box.start < box.end <= info[2] and box.low < box.high):
            raise ValueError(f"invalid bounds on line {rows.line_num}")
        files[key].append(box)
    if not files:
        raise ValueError("no events supplied")
    return park, files, metadata


def coverage(box, low, high):
    width = max(0, min(high, box.high) - max(low, box.low))
    return width / (high - low)


def context(t, others, b, low, high):
    """Only annotations before t contribute to B history and the C category."""
    last_b, c = None, None
    for event in others:
        if event.start >= t:
            break
        if event.species == b:
            if event.end > t - HISTORY:
                return None
            last_b = max(last_b or 0, event.end)
        elif event.end > t - CONTEXT:
            if c is not None:
                return None
            c = event
    recency = t - last_b if last_b is not None else None
    if c is None:
        return "none", None, recency
    overlap = coverage(c, low, high)
    if overlap >= Decimal("0.5"):
        return "in_band", c.species, recency
    if overlap <= Decimal("0.1"):
        return "out_of_band", c.species, recency
    return None


def match_file(events, duration, a, b, low, high):
    if len(set(events)) != len(events):
        raise ValueError("duplicate annotation")
    bouts = sorted(row for row in events if row.species == a)
    if any(y.start - x.end < HISTORY for x, y in zip(bouts, bouts[1:])):
        raise ValueError("combine A bouts separated by less than 2 s first")
    bouts = [row for row in bouts if coverage(row, low, high) >= Decimal("0.5")]
    others = sorted((row for row in events if row.species != a), key=lambda r: r.start)
    eligible, matched, used = Counter(), Counter(), set()
    for real in bouts:
        if real.end < HISTORY or real.end + FOLLOWUP > duration:
            continue
        left = context(real.end, others, b, low, high)
        if left is None:
            continue
        eligible[left[0]] += 1
        if real in used:
            continue
        candidates = []
        for control in bouts:
            if control == real or control in used:
                continue
            t = control.start + (real.end - real.start)
            if t < HISTORY or t + FOLLOWUP > control.end:
                continue
            right = context(t, others, b, low, high)
            if right is None or left[:2] != right[:2]:
                continue
            x, y = left[2], right[2]
            if x is None or y is None:
                if x != y:
                    continue
            elif abs(x - y) > 5:
                continue
            candidates.append((abs(t - real.end), control))
        if candidates:
            matched[left[0]] += 1
            used.update((real, min(candidates)[1]))
    return eligible, matched


def audit(stream, a, b, low, high):
    if not a or not b or a == b or a != a.strip() or b != b.strip():
        raise ValueError("supply two distinct species codes")
    low, high = number(low), number(high)
    if high <= low:
        raise ValueError("B band must have positive width")
    park, files, metadata = recordings(stream)
    present = {row.species for events in files.values() for row in events}
    if not {a, b} <= present:
        raise ValueError("both species must occur in the development input")
    eligible, matched = Counter(), Counter()
    sites = {g: set() for g in GROUPS}
    for key, events in files.items():
        site, day, duration = metadata[key]
        ends, pairs = match_file(events, duration, a, b, low, high)
        eligible.update(ends)
        matched.update(pairs)
        for group in pairs:
            sites[group].add((site, day))
    return {
        "park": park, "files": len(files), "a": a, "b": b,
        "b_band_hz": [str(low), str(high)],
        "eligible_ends": {g: eligible[g] for g in GROUPS},
        "potential_pairs": {g: matched[g] for g in GROUPS},
        "paired_site_days": {g: len(sites[g]) for g in GROUPS},
        "site_days_with_both_bands": len(sites["in_band"] & sites["out_of_band"]),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("csv")
    parser.add_argument("--a", required=True)
    parser.add_argument("--b", required=True)
    parser.add_argument("--band", required=True, nargs=2, metavar=("LOW_HZ", "HIGH_HZ"))
    args = parser.parse_args()
    try:
        with open(args.csv, encoding="utf-8-sig", newline="") as stream:
            report = audit(stream, args.a, args.b, *args.band)
    except (OSError, ValueError, csv.Error) as error:
        parser.error(str(error))
    print(json.dumps(report, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
