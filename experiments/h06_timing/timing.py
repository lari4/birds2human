"""A03: check the playback phase of S09 songs against the recorded indicator.

Nothing here is computed by cycle number within a block. Standard library only.
"""

import argparse
import csv
from collections import Counter, defaultdict
from decimal import Decimal, InvalidOperation, ROUND_HALF_EVEN
import hashlib
from io import StringIO
import json
from pathlib import Path
import random
import sys

SHA256 = "9a8d0fc80ee1cae87b0ef42de412a14ad412031441bb80a187135ad8ae0fd273"
READ = ("Species", "Filename", "Playback", "BeginTime", "EndTime", "Begin", "Overlap",
        "treatmentOrder", "treatmentType")
TREATMENTS = ("I", "C", "R", "K", "pre")
PLAYBACK = ("I", "C", "R")
PRIMARY = ("I", "R")
TICK = 1_000_000            # ticks per second, so every threshold is compared on integers
PERIOD = 10 * TICK
WRONG_PERIOD = 10 * TICK + TICK // 10
STEP = TICK // 100
BLOCK = 150 * TICK
NEAR = TICK // 2            # a row within this of an on or off boundary is "near"
CLOSE = TICK // 4           # two offsets this far apart still count as one
AMBIGUOUS = TICK // 2       # best offsets spread wider than this do not name one offset
EDGE = TICK                 # rows this close to a nominal block edge are not checked
MIN_ROWS = 20
SHUFFLES = 200
SEED = 20261225


def seconds(ticks):
    return None if ticks is None else round(ticks / TICK, 6)


def ticks(text, comma):
    """Seconds as written in the table, to whole ticks."""
    value = Decimal(text.strip().replace(",", ".") if comma else text.strip())
    if not value.is_finite():
        raise InvalidOperation
    return int((value * TICK).to_integral_value(ROUND_HALF_EVEN))


def parse(text):
    """Rows of the columns this audit reads. The other columns are dropped unread."""
    first = text.split("\n", 1)[0]
    delimiter = max(",;\t", key=first.count)
    reader = csv.DictReader(StringIO(text, newline=""), delimiter=delimiter)
    header = [name.strip() for name in reader.fieldnames or []]
    missing = [name for name in READ if name not in header]
    if missing:
        raise ValueError(f"columns missing: {', '.join(missing)}. Found: {', '.join(header)}")
    rows, excluded, pre = [], Counter(), []
    total = 0
    for raw in reader:
        total += 1
        row = {name: (raw.get(name) or "").strip() for name in READ}
        kind = row["treatmentType"]
        if kind not in TREATMENTS:
            excluded["unknown_treatment"] += 1
            continue
        comma = delimiter != ","
        try:
            begin, end = ticks(row["BeginTime"], comma), ticks(row["EndTime"], comma)
        except (InvalidOperation, ValueError):
            begin = end = None
        if kind == "pre":                    # counted and dropped, with or without a time
            pre.append((row["Filename"], begin))
            continue
        if begin is None:
            excluded["time_missing_or_not_a_number"] += 1
            continue
        if end < begin:
            excluded["end_before_begin"] += 1
            continue
        if kind in PLAYBACK and (row["Begin"] not in ("0", "1") or row["Overlap"] not in ("0", "1")):
            excluded["begin_or_overlap_not_0_or_1"] += 1
            continue
        try:
            order = Decimal(row["treatmentOrder"])
            if order != order.to_integral_value():
                raise InvalidOperation
            order = int(order)
        except (InvalidOperation, ValueError):
            excluded["order_not_a_whole_number"] += 1
            continue
        rows.append({"species": row["Species"], "male": row["Filename"], "playback": row["Playback"],
                     "t": begin, "end": end, "begin": row["Begin"], "overlap": row["Overlap"],
                     "order": order, "kind": kind})
    causes = ("unknown_treatment", "time_missing_or_not_a_number", "end_before_begin",
              "begin_or_overlap_not_0_or_1", "order_not_a_whole_number")
    return {"header": header, "total": total, "rows": rows, "pre": pre,
            "excluded": {cause: excluded[cause] for cause in causes}}


def fit(pairs, period=PERIOD, step=STEP):
    """Agreement of every offset on the grid with the indicator, for (time, state) pairs.

    A row with state 1 agrees with the offsets in (phase - half, phase] and a row with
    state 0 with those in (phase, phase + half], around the circle.
    """
    grid, half = period // step, period // 2
    span = half // step
    marks = [0] * (2 * grid + 1)
    count = 0
    for t, state in pairs:
        count += 1
        phase = t % period
        low = phase - half if state else phase
        start = (low // step + 1) % grid
        marks[start] += 1
        marks[start + span] -= 1
    agree, running = [0] * grid, 0
    for i in range(2 * grid):
        running += marks[i]
        agree[i % grid] += running
    best = max(agree) if count else 0
    at = [i for i in range(grid) if agree[i] == best] if count else []
    runs = []
    for i in at:
        if runs and runs[-1][0] + runs[-1][1] == i:
            runs[-1][1] += 1
        else:
            runs.append([i, 1])
    if len(runs) > 1 and runs[0][0] == 0 and runs[-1][0] + runs[-1][1] == grid:
        runs[0] = [runs[-1][0], runs[-1][1] + runs[0][1]]
        runs.pop()
    if count and len(at) == grid:
        runs = [[0, grid]]
    return {"rows": count, "agree": best, "runs": [(lo * step, (n - 1) * step) for lo, n in runs],
            "period": period}


def midpoint(run, period=PERIOD):
    return (run[0] + run[1] // 2) % period


def gap(a, b, period=PERIOD):
    """Distance around the circle between the nearest ends of two runs, 0 when they meet."""
    def inside(point, run):
        return (point - run[0]) % period <= run[1]
    ends_a, ends_b = (a[0], (a[0] + a[1]) % period), (b[0], (b[0] + b[1]) % period)
    if any(inside(p, b) for p in ends_a) or any(inside(p, a) for p in ends_b):
        return 0
    return min(min((p - q) % period, (q - p) % period) for p in ends_a for q in ends_b)


def single(result):
    """The shortest arc that holds every best offset, or None when it is empty or ambiguous."""
    runs, period = result["runs"], result["period"]
    if not runs:
        return None
    if len(runs) == 1:
        arc = runs[0]
    else:
        # Leave out the widest stretch between two neighbouring runs.
        nxt = runs[1:] + runs[:1]
        free = [(b[0] - (a[0] + a[1])) % period for a, b in zip(runs, nxt)]
        first = free.index(max(free))
        start = nxt[first][0]
        arc = (start, period - max(free))
    return arc if arc[1] <= AMBIGUOUS else None


def on(t, offset, period=PERIOD):
    return (t - offset) % period < period // 2


def split(rows, offset):
    """Agreement near a boundary and away from it, under one offset."""
    out = {"near": [0, 0], "away": [0, 0]}
    half = PERIOD // 2
    for row in rows:
        phase = (row["t"] - offset) % half
        where = "near" if min(phase, half - phase) <= NEAR else "away"
        out[where][1] += 1
        out[where][0] += on(row["t"], offset) == (row["begin"] == "1")
    return out


def passes(rows, offset):
    agree, count = split(rows, offset)["away"]
    return count >= MIN_ROWS and agree * 100 >= 95 * count


def share(part):
    agree, count = part
    return {"rows": count, "agree": agree, "share": round(agree / count, 4) if count else None}


def describe(result):
    out = {"rows": result["rows"], "agree": result["agree"],
           "share": round(result["agree"] / result["rows"], 4) if result["rows"] else None,
           "best_runs_s": [[seconds(lo), seconds((lo + width) % result["period"])]
                           for lo, width in result["runs"]]}
    run = single(result)
    out["offset_s"] = seconds(signed(midpoint(run, result["period"]), result["period"])) if run else None
    out["width_s"] = seconds(run[1]) if run else None
    out["ambiguous"] = bool(result["rows"]) and run is None
    return out


def signed(offset, period=PERIOD):
    """The same offset written between minus and plus half a cycle."""
    return offset - period if offset > period // 2 else offset


def state_pairs(rows):
    return [(row["t"], row["begin"] == "1") for row in rows]


def blocks(rows, session_orders, shift=0):
    """Whether the order column follows the clock, and what it says about the playback start."""
    checked = matched = 0
    by_male = defaultdict(list)
    for row in rows:
        by_male[row["male"]].append(row)
        t = row["t"] - shift
        phase = t % BLOCK
        if min(phase, BLOCK - phase) < EDGE:
            continue
        checked += 1
        number = t // BLOCK
        matched += (number % 4 + 1 if session_orders else number + 1) == row["order"]
    interval = holds_zero = repeat = one_kind = 0
    lower, upper = [], []
    for group in by_male.values():
        kinds = defaultdict(set)
        for row in group:
            kinds[row["order"]].add(row["kind"])
        one_kind += all(len(found) == 1 for found in kinds.values())
        repeat += all(kinds[k] == kinds[k + 4] for k in kinds if k + 4 in kinds)
        if session_orders:
            continue
        low = max(row["t"] - BLOCK * row["order"] for row in group)       # T0 is above this
        high = min(row["t"] - BLOCK * (row["order"] - 1) for row in group)  # and not above this
        lower.append(low)
        upper.append(high)
        interval += low < high
        holds_zero += low < 0 <= high
    return {"rows_checked": checked, "rows_matching": matched,
            "share": round(matched / checked, 4) if checked else None,
            "males_with_one_treatment_per_order": one_kind,
            "males_repeating_the_order_every_four": repeat,
            "males_with_a_start_interval": None if session_orders else interval,
            "males_whose_interval_holds_zero": None if session_orders else holds_zero,
            "start_interval_s": None if session_orders or not lower else {
                "latest_lower_bound": seconds(max(lower)), "earliest_upper_bound": seconds(min(upper)),
                "narrowest_s": seconds(min(u - l for l, u in zip(lower, upper)))}}


def overlap(rows, offsets):
    """Share of each song in "on" seconds, against the Overlap column. Descriptive."""
    half = PERIOD // 2

    def lit(x):
        whole, rest = divmod(x, PERIOD)
        return whole * half + min(rest, half)
    out = {}
    for kind in PLAYBACK:
        agree = count = skipped = 0
        for row in rows:
            if row["kind"] != kind:
                continue
            length = row["end"] - row["t"]
            offset = offsets[row["male"]]
            if length <= 0 or offset is None:
                skipped += 1
                continue
            covered = lit(row["end"] - offset) - lit(row["t"] - offset)
            if abs(10 * covered - 5 * length) < length:   # within 0.1 of one half
                skipped += 1
                continue
            count += 1
            agree += (2 * covered > length) == (row["overlap"] == "1")
        out[kind] = {**share((agree, count)), "rows_not_compared": skipped}
    return out


def halves(rows, session_orders):
    """Rows of the first eight blocks and of the last eight."""
    def early(row):
        return row["t"] < 8 * BLOCK if session_orders else row["order"] <= 8
    return [r for r in rows if early(r)], [r for r in rows if not early(r)]


def drift(primary, males, session_orders):
    first, second = (fit(state_pairs(part)) for part in halves(primary, session_orders))
    pooled = None
    if single(first) and single(second):
        pooled = gap(single(first), single(second))
    apart = judged = 0
    per_male = {}
    for male in males:
        own = [row for row in primary if row["male"] == male]
        a, b = (single(fit(state_pairs(part))) for part in halves(own, session_orders))
        per_male[male] = None if a is None or b is None else gap(a, b)
        if per_male[male] is not None:
            judged += 1
            apart += per_male[male] > CLOSE
    return {"first_half": describe(first), "second_half": describe(second),
            "pooled_gap_s": seconds(pooled), "males_judged": judged, "males_apart": apart,
            "pooled_halves_apart": pooled is None or pooled > CLOSE,
            "males_apart_over_10_percent": apart * 10 > len(males)}, per_male


def shuffled(primary, seed=SEED, repeats=SHUFFLES):
    """Pooled maximum agreement after the indicator is permuted within male and treatment."""
    groups = defaultdict(list)
    for row in primary:
        groups[row["male"], row["kind"]].append(row)
    rng, best = random.Random(seed), []
    for _ in range(repeats):
        pairs = []
        for key in sorted(groups):
            states = [row["begin"] == "1" for row in groups[key]]
            rng.shuffle(states)
            pairs.extend(zip((row["t"] for row in groups[key]), states))
        best.append(fit(pairs)["agree"])
    return best


def decide(c):
    """The verdict fixed in PLAN.md, from the criteria computed in audit()."""
    if not (c["real_beats_every_shuffle"] and c["wrong_period_below_60_percent"]):
        return "not verifiable"
    if c["drift_in_over_10_percent_of_males"]:
        return "not verifiable"
    common = not c["drift_between_pooled_halves"]
    if (common and c["pooled_run_within_a_quarter_second_of_zero"] and c["away_98_percent_at_zero"]
            and c["males_90_percent_pass_at_zero"] and c["order_99_percent_at_zero"]):
        return "verified"
    if (common and c["pooled_run_is_single"] and c["away_98_percent_at_offset"]
            and c["males_90_percent_pass_at_offset"] and c["order_99_percent_at_offset"]
            and c["males_90_percent_within_a_quarter_second_of_offset"]):
        return "verified with a stated offset"
    if c["males_90_percent_narrow_and_pass_at_own"] and c["away_98_percent_at_own"]:
        return "verified with an offset per male"
    return "not verifiable"


def audit(parsed, shuffles=SHUFFLES):
    rows = parsed["rows"]
    species_of = {}
    for row in rows:
        if species_of.setdefault(row["male"], row["species"]) != row["species"]:
            raise ValueError("one recording carries two species")
    names = sorted(species_of, key=lambda m: (species_of[m], m))
    label, seen = {}, Counter()
    for male in names:                      # the source label stays out of the report
        seen[species_of[male]] += 1
        label[male] = f"{species_of[male]}-{seen[species_of[male]]:02d}"
    orders = sorted({row["order"] for row in rows})
    session_orders = bool(orders) and max(orders) <= 4

    primary = [row for row in rows if row["kind"] in PRIMARY]
    pooled = fit(state_pairs(primary))
    run = single(pooled)
    offset = signed(midpoint(run)) if run else None

    table, own, narrow_pass, pass_zero, pass_offset, near_offset = [], {}, 0, 0, 0, 0
    drifting, gaps = drift(primary, names, session_orders)
    for male in names:
        mine = [row for row in primary if row["male"] == male]
        result = fit(state_pairs(mine))
        best = single(result)
        own[male] = signed(midpoint(best)) if best else None
        at_zero, at_own = passes(mine, 0), best is not None and passes(mine, own[male])
        at_offset = offset is not None and passes(mine, offset)
        pass_zero += at_zero
        pass_offset += at_offset
        narrow_pass += best is not None and best[1] <= CLOSE and at_own
        near_offset += best is not None and run is not None and gap(best, (midpoint(run), 0)) <= CLOSE
        table.append({"male": label[male], **describe(result), "passes_at_zero": at_zero,
                      "passes_at_pooled_offset": at_offset, "passes_at_own_offset": at_own,
                      "gap_between_halves_s": seconds(gaps[male])})

    def pooled_split(offsets):
        total = {"near": [0, 0], "away": [0, 0]}
        for male in names:
            if offsets[male] is None:
                continue
            part = split([row for row in primary if row["male"] == male], offsets[male])
            for where in total:
                total[where] = [a + b for a, b in zip(total[where], part[where])]
        return total
    zero = pooled_split(dict.fromkeys(names, 0))
    stated = pooled_split(dict.fromkeys(names, offset))
    per_male = pooled_split(own)

    def ok(part, percent):
        return part[1] > 0 and part[0] * 100 >= percent * part[1]
    at_zero_blocks = blocks(rows, session_orders)
    at_offset_blocks = blocks(rows, session_orders, offset) if offset is not None else None
    real = pooled["agree"]
    null = shuffled(primary, repeats=shuffles)
    wrong = fit(state_pairs(primary), WRONG_PERIOD)
    count = len(names)
    criteria = {
        "pooled_run_is_single": run is not None,
        "pooled_run_within_a_quarter_second_of_zero": run is not None and gap(run, (0, 0)) <= CLOSE,
        "away_98_percent_at_zero": ok(zero["away"], 98),
        "males_90_percent_pass_at_zero": count > 0 and pass_zero * 10 >= 9 * count,
        "order_99_percent_at_zero": at_zero_blocks["rows_checked"] > 0
        and at_zero_blocks["rows_matching"] * 100 >= 99 * at_zero_blocks["rows_checked"],
        "away_98_percent_at_offset": ok(stated["away"], 98),
        "males_90_percent_pass_at_offset": count > 0 and pass_offset * 10 >= 9 * count,
        "order_99_percent_at_offset": at_offset_blocks is not None
        and at_offset_blocks["rows_checked"] > 0
        and at_offset_blocks["rows_matching"] * 100 >= 99 * at_offset_blocks["rows_checked"],
        "males_90_percent_within_a_quarter_second_of_offset": count > 0 and near_offset * 10 >= 9 * count,
        "males_90_percent_narrow_and_pass_at_own": count > 0 and narrow_pass * 10 >= 9 * count,
        "away_98_percent_at_own": ok(per_male["away"], 98),
        "drift_between_pooled_halves": drifting["pooled_halves_apart"],
        "drift_in_over_10_percent_of_males": drifting["males_apart_over_10_percent"],
        "real_beats_every_shuffle": bool(null) and real > max(null),
        "wrong_period_below_60_percent": wrong["rows"] > 0 and wrong["agree"] * 100 < 60 * wrong["rows"],
    }

    def group(key, values):
        out = {}
        for value in values:
            part = [row for row in rows if row[key] == value and row["kind"] in PLAYBACK]
            if key == "species":
                part = [row for row in part if row["kind"] in PRIMARY]
            result = fit(state_pairs(part))
            best = single(result)
            out[value] = {**describe(result),
                          "at_own_best": None if best is None else {
                              where: share(counts) for where, counts in
                              split(part, signed(midpoint(best))).items()}}
        return out
    species = sorted(set(species_of.values()))
    per_species = {}
    for name in species:
        mine = [row for row in rows if row["species"] == name]
        per_species[name] = {
            "males": len({row["male"] for row in mine}), "songs": len(mine),
            "playback_labels": len({row["playback"] for row in mine}),
            "by_treatment": {kind: sum(row["kind"] == kind for row in mine) for kind in TREATMENTS[:4]}}
    pre_times = [t for _, t in parsed["pre"] if t is not None]
    times = [row["t"] for row in rows]
    return {
        "columns": parsed["header"],
        "columns_read": list(READ),
        "rows": {"total": parsed["total"], "kept": len(rows), "excluded": parsed["excluded"],
                 "pre": {"rows": len(parsed["pre"]), "recordings": len({m for m, _ in parsed["pre"]}),
                         "begin_time_s": [seconds(min(pre_times)), seconds(max(pre_times))]
                         if pre_times else None},
                 "begin_time_s": [seconds(min(times)), seconds(max(times))] if times else None},
        "males": count,
        "species": per_species,
        "treatment_order_values": orders,
        "order_counts_within": "session" if session_orders else "experiment",
        "blocks": {"at_zero": at_zero_blocks, "at_pooled_offset": at_offset_blocks},
        "phase": {
            "primary": describe(pooled),
            "primary_at_zero": {where: share(part) for where, part in zero.items()},
            "primary_at_pooled_offset": {where: share(part) for where, part in stated.items()},
            "primary_at_own_offsets": {where: share(part) for where, part in per_male.items()},
            "by_treatment": group("kind", PLAYBACK),
            "by_species": group("species", species)},
        "per_male": table,
        "males_passing": {"at_zero": pass_zero, "at_pooled_offset": pass_offset,
                          "narrow_and_at_own_offset": narrow_pass,
                          "best_run_within_a_quarter_second_of_pooled_offset": near_offset},
        "drift": drifting,
        "control_blocks": {"rows": sum(row["kind"] == "K" for row in rows),
                           "begin_values": dict(sorted(Counter(
                               row["begin"] for row in rows if row["kind"] == "K").items()))},
        "overlap_at_own_offsets": overlap(rows, own),
        "controls": {
            "shuffled_indicator": {"repeats": len(null), "seed": SEED, "real_agree": real,
                                   "largest_shuffled_agree": max(null) if null else None},
            "wrong_period_10_1_s": describe(wrong)},
        "criteria": criteria,
        "verdict": decide(criteria),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("dataset", type=Path, help="dataset.csv of S09, Dryad version 4")
    args = parser.parse_args()
    data = args.dataset.read_bytes()
    digest = hashlib.sha256(data).hexdigest()
    if digest != SHA256:
        parser.exit(1, f"ERROR  {args.dataset.name} is not the pinned file. See SOURCES.md.\n")
    report = audit(parse(data.decode("utf-8-sig")))
    json.dump({"input": {"file": "dataset.csv", "sha256": digest, "bytes": len(data)}, **report},
              sys.stdout, indent=1, ensure_ascii=False)
    sys.stdout.write("\n")


if __name__ == "__main__":
    main()
