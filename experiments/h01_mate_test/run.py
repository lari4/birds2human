#!/usr/bin/env python3
"""B05 · Does a male's shortest mean latency pick his mate? H01 on S02.

Reads two of the S02 table archives from a folder and prints JSON. The rule,
the primary trial and the readings are fixed in PLAN.md. Standard library only.

    python3 -I experiments/h01_mate_test/run.py PATH_TO_S02_ARCHIVES
"""

import argparse
import math
import statistics
import sys
from fractions import Fraction
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "h01_mate_audit"))
import inventory  # noqa: E402

RUN = "B05"
LATENCY = ("m_f_latencies_data.tar", "latency_males_tot.csv")
COUNTS = ("m_f_n_calls_data.tar", "ncalls_male_female.csv")
INPUTS = {name: inventory.INPUTS[name] for name in (LATENCY[0], COUNTS[0])}
SHA256 = {
    "m_f_latencies_data.tar": "2a6f2d0e0266b7fec796c4af9e40625fd71da0fec0c3b24422e6234b6fb728a9",
    "m_f_n_calls_data.tar": "862aef0f2511b707faecbe64cf6625c1a38dba4422c27ebb106a372d18693ff5",
}
CATEGORIES = ("mate", "familiar", "unfamiliar")
TRIALS = ("trial1", "trial2")
COUNT_TRIAL = {"1": "trial1", "2": "trial2", "trial1": "trial1", "trial2": "trial2"}
TARGET = "stack"
PRIMARY_TRIAL = "trial1"
MIN_MALES = 6
CHANCE = Fraction(1, 3)
MIN_ANSWERS = 5
LIMIT = 1.5


def number(text):
    try:
        value = float(text)
    except (TypeError, ValueError):
        return None
    return value if math.isfinite(value) else None


def natural(label):
    digits = "".join(ch for ch in label if ch.isdigit())
    return (int(digits) if digits else -1, label)


def tail(n, k, p):
    """Exact P(X >= k) for X ~ Binomial(n, p), as a Fraction."""
    p = Fraction(p)
    return sum(Fraction(math.comb(n, i)) * p**i * (1 - p) ** (n - i) for i in range(max(k, 0), n + 1))


def points(values):
    """One point for the smallest value, split among ties. Other categories get zero."""
    best = min(values.values())
    winners = [name for name, value in values.items() if value == best]
    return {name: (Fraction(1, len(winners)) if name in winners else Fraction(0)) for name in values}


def reading(n, mate_points):
    """The frozen reading of the primary count."""
    if n < MIN_MALES:
        return "not tested"
    if tail(n, math.floor(mate_points), CHANCE) <= Fraction(1, 20):
        return "consistent"
    if mate_points <= n * CHANCE:
        return "at or below chance"
    return "inconclusive"


def collect(latency_rows):
    """Group latency rows into series keyed by (male, trial, call type, familiarity)."""
    series, bad = {}, 0
    for row in latency_rows:
        value = number(row["latency"])
        if value is None:
            bad += 1
            continue
        key = (row["id"], row["trial"], row["pb_type"], row["familiarity"])
        entry = series.setdefault(key, {"all": [], "stack": [], "order": set(), "position": set(), "audience": set()})
        entry["all"].append(value)
        if row.get("answer_calltype", "").strip().lower() == TARGET:
            entry["stack"].append(value)
        entry["order"].add(row.get("familiarity_order", "").strip())
        entry["position"].add(row.get("pb_order", "").strip())
        entry["audience"].add(row.get("audience", "").strip())
    return series, bad


def single(values):
    values = {v for v in values if v and v not in inventory.MISSING}
    return values.pop() if len(values) == 1 else None


def rank(series, males, trial, call, stat=statistics.fmean, answers="all", min_answers=1):
    """Rank the three categories for every male that has all of them."""
    ranked, excluded = [], []
    for male in males:
        cells = {cat: series.get((male, trial, call, cat)) for cat in CATEGORIES}
        values = {cat: (cell[answers] if cell else []) for cat, cell in cells.items()}
        if any(len(v) < min_answers for v in values.values()):
            excluded.append(male)
            continue
        scores = {cat: stat(v) for cat, v in values.items()}
        ranked.append({
            "id": male,
            "scores": scores,
            "answers": {cat: len(v) for cat, v in values.items()},
            "points": points(scores),
            "order": {cat: single(cells[cat]["order"]) for cat in CATEGORIES},
            "position": {cat: single(cells[cat]["position"]) for cat in CATEGORIES},
            "audience": single(set().union(*(cells[cat]["audience"] for cat in CATEGORIES))),
        })
    return ranked, excluded


def totals(ranked):
    return {cat: sum((m["points"][cat] for m in ranked), Fraction(0)) for cat in CATEGORIES}


def rounded(value, digits=4):
    return None if value is None else round(float(value), digits)


def brief(ranked, excluded):
    total = totals(ranked)
    return {
        "males": len(ranked),
        "excluded": excluded,
        "points": {cat: rounded(total[cat]) for cat in CATEGORIES},
    }


def order_control(ranked):
    """Points won by the series played first, second and third in the stack block."""
    won = {"1": Fraction(0), "2": Fraction(0), "3": Fraction(0)}
    known, mate_first_played, mate_won_when_first, mate_won_when_later = 0, 0, Fraction(0), Fraction(0)
    for male in ranked:
        order = male["order"]
        if sorted(v or "" for v in order.values()) != ["1", "2", "3"]:
            continue
        known += 1
        for cat in CATEGORIES:
            won[order[cat]] += male["points"][cat]
        if order["mate"] == "1":
            mate_first_played += 1
            mate_won_when_first += male["points"]["mate"]
        else:
            mate_won_when_later += male["points"]["mate"]
    return {
        "males_with_order": known,
        "points_by_position_in_block": {k: rounded(v) for k, v in won.items()},
        "mate_played_first": mate_first_played,
        "mate_points_when_played_first": rounded(mate_won_when_first),
        "mate_points_when_played_later": rounded(mate_won_when_later),
    }


def differences(ranked, other):
    values = [m["scores"]["mate"] - m["scores"][other] for m in ranked]
    if not values:
        return {"males": 0}
    return {
        "males": len(values),
        "mate_faster": sum(v < 0 for v in values),
        "ties": sum(v == 0 for v in values),
        "median": rounded(statistics.median(values)),
        "min": rounded(min(values)),
        "max": rounded(max(values)),
    }


def trial_report(series, males, trial, counts):
    ranked, excluded = rank(series, males, trial, TARGET)
    total = totals(ranked)
    n = len(ranked)
    mate = total["mate"]
    rows = []
    for m in ranked:
        count = {cat: counts.get((m["id"], trial, TARGET, cat)) for cat in CATEGORIES}
        rows.append({
            "id": m["id"],
            "mean_latency": {cat: rounded(m["scores"][cat]) for cat in CATEGORIES},
            "answers_with_latency": m["answers"],
            "answer_count": count,
            "first": sorted(cat for cat in CATEGORIES if m["points"][cat] > 0),
            "mate_points": rounded(m["points"]["mate"]),
            "played_position": m["order"],
            "series_position": m["position"],
            "audience": m["audience"],
        })
    loo = []
    for skip in ranked:
        rest = [m for m in ranked if m is not skip]
        loo.append({"without": skip["id"], "mate_points": rounded(totals(rest)["mate"]), "males": len(rest)})
    answers = sum(sum(m["answers"].values()) for m in ranked)
    countable = [m for m in rows if all(v is not None for v in m["answer_count"].values())]
    most = {cat: Fraction(0) for cat in CATEGORIES}
    for m in countable:
        for cat, value in points({cat: -m["answer_count"][cat] for cat in CATEGORIES}).items():
            most[cat] += value
    median_ranked, median_excluded = rank(series, males, trial, TARGET, stat=statistics.median)
    min_ranked, min_excluded = rank(series, males, trial, TARGET, min_answers=MIN_ANSWERS)
    stack_ranked, stack_excluded = rank(series, males, trial, TARGET, answers="stack", min_answers=MIN_ANSWERS)
    return {
        "males_ranked": n,
        "males_excluded": excluded,
        "points": {cat: rounded(total[cat]) for cat in CATEGORIES},
        "mate_share": rounded(mate / n) if n else None,
        "exact_tail_vs_one_third": rounded(tail(n, math.floor(mate), CHANCE), 6) if n else None,
        "reading": reading(n, mate),
        "per_male": rows,
        "mate_minus_familiar": differences(ranked, "familiar"),
        "mate_minus_unfamiliar": differences(ranked, "unfamiliar"),
        "familiar_minus_unfamiliar": {
            "males": n,
            "familiar_faster": sum(m["scores"]["familiar"] < m["scores"]["unfamiliar"] for m in ranked),
        },
        "unfamiliar_slowest": sum(
            m["scores"]["unfamiliar"] > max(m["scores"]["mate"], m["scores"]["familiar"]) for m in ranked
        ),
        "order_control": order_control(ranked),
        "leave_one_male_out": loo,
        "largest_male_share_of_answers": rounded(max(sum(m["answers"].values()) for m in ranked) / answers) if answers else None,
        "most_answers": {
            "males": len(countable),
            "points": {cat: rounded(most[cat]) for cat in CATEGORIES},
            "answer_count_sum": {cat: sum(m["answer_count"][cat] for m in countable) for cat in CATEGORIES},
        },
        "sensitivity": {
            "median_latency": brief(median_ranked, median_excluded),
            f"at_least_{MIN_ANSWERS}_answers": brief(min_ranked, min_excluded),
            f"stack_answers_only_at_least_{MIN_ANSWERS}": brief(stack_ranked, stack_excluded),
        },
    }


def analyze(latency_rows, count_rows):
    series, bad = collect(latency_rows)
    males = sorted({key[0] for key in series}, key=natural)
    labels = sorted({key[1] for key in series})
    if not set(labels) <= set(TRIALS):
        raise inventory.AuditError("unexpected trial label in the latency table")
    counts = {}
    for row in count_rows:
        if row.get("sex") != "m":
            continue
        trial = COUNT_TRIAL.get(row["trial"].strip())
        if trial is None:
            raise inventory.AuditError("unexpected trial label in the count table")
        value = number(row["total"])
        counts[(row["id"], trial, row["pb_type"], row["familiarity"])] = None if value is None else int(value)
    every = [v for entry in series.values() for v in entry["all"]]
    trials = {trial: trial_report(series, males, trial, counts) for trial in TRIALS}
    in_both = [
        male for male in males
        if all(any(r["id"] == male for r in trials[t]["per_male"]) for t in TRIALS)
    ]
    mate_points = {
        male: [next(r["mate_points"] for r in trials[t]["per_male"] if r["id"] == male) for t in TRIALS]
        for male in in_both
    }
    both = sum(all(p == 1 for p in pts) for pts in mate_points.values())
    calls = sorted({key[2] for key in series} - {TARGET})
    other = {}
    for call in calls:
        other[call] = {}
        for trial in TRIALS:
            ranked, excluded = rank(series, males, trial, call)
            other[call][trial] = brief(ranked, excluded)
    primary = trials[PRIMARY_TRIAL]
    return {
        "run": RUN,
        "rule": "shortest mean latency to stack playback, one point, ties split",
        "latency_check": {
            "rows_used": len(every),
            "rows_without_a_number": bad,
            "min": rounded(min(every)) if every else None,
            "max": rounded(max(every)) if every else None,
            "above_limit": sum(v > LIMIT for v in every),
            "at_or_below_zero": sum(v <= 0 for v in every),
            "limit": LIMIT,
        },
        "males": males,
        "primary": {
            "trial": PRIMARY_TRIAL,
            "males_ranked": primary["males_ranked"],
            "mate_points": primary["points"]["mate"],
            "mate_share": primary["mate_share"],
            "chance": rounded(CHANCE),
            "exact_tail_vs_one_third": primary["exact_tail_vs_one_third"],
            "reading": primary["reading"],
        },
        "trials": trials,
        "both_trials": {
            "males_ranked_in_both": len(in_both),
            "mate_first_in_both": both,
            "mate_points_by_male": {male: pts for male, pts in mate_points.items()},
            "exact_tail_vs_one_ninth": rounded(tail(len(in_both), both, Fraction(1, 9)), 6) if in_both else None,
        },
        "other_call_types": other,
    }


def rows(archives, where):
    archive, name = where
    members = [m for m in archives[archive] if Path(m["path"]).name == name]
    if len(members) != 1:
        raise inventory.AuditError(f"{name}: expected one member")
    table = inventory.parse_table(inventory.decode(members[0]["data"]))
    if table is None or table["header"] is None:
        raise inventory.AuditError(f"{name}: no readable table")
    return [dict(zip(table["header"], row)) for row in table["rows"]]


def run(directory, inputs=None, sha256=None):
    inputs = INPUTS if inputs is None else inputs
    sha256 = SHA256 if sha256 is None else sha256
    files, problems, archives = inventory.load(directory, inputs)
    problems += [name for name in files if name not in problems and files[name]["sha256"] != sha256.get(name)]
    if problems:
        raise inventory.AuditError("inputs differ from the pins: " + ", ".join(sorted(problems)))
    result = analyze(rows(archives, LATENCY), rows(archives, COUNTS))
    result["inputs"] = {name: {"bytes": files[name]["bytes"], "sha256": files[name]["sha256"]} for name in sorted(files)}
    return result


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("directory", type=Path)
    args = parser.parse_args(argv)
    try:
        result = run(args.directory)
    except (inventory.AuditError, KeyError) as exc:
        print(f"STOP: {type(exc).__name__}: {exc}", file=sys.stderr)
        return 2
    sys.stdout.write(inventory.dump(result))
    return 0


if __name__ == "__main__":
    sys.exit(main())
