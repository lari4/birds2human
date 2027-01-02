#!/usr/bin/env python3
"""A09, post hoc · How the S02 tables code a male's silence, and three design checks.

Written after the frozen verdict and after post_hoc.py. It reads the design
columns of the two decisive tables and, from the outcome column `total`, only
whether a series count is missing, zero or above zero. It prints counts of
series and never a latency or a count.

    python3 -I experiments/h01_mate_audit/silence.py PATH
"""

import argparse
import collections
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import inventory  # noqa: E402

LATENCY = ("m_f_latencies_data.tar", "latency_males_tot.csv")
COUNTS = ("m_f_n_calls_data.tar", "ncalls_male_female.csv")
TRIAL = {"1": "trial1", "2": "trial2"}


def rows(archives, where):
    archive, name = where
    members = [m for m in archives[archive] if Path(m["path"]).name == name]
    if len(members) != 1:
        raise inventory.AuditError(f"{name}: expected one member")
    table = inventory.parse_table(inventory.decode(members[0]["data"]))
    if table is None or table["header"] is None:
        raise inventory.AuditError(f"{name}: no readable table")
    return [dict(zip(table["header"], row)) for row in table["rows"]]


def missing(value):
    return value.strip() in inventory.MISSING


def state(row):
    if missing(row["total"]):
        return "count_missing"
    return "count_zero" if float(row["total"]) == 0 else "count_positive"


def tally(values):
    return dict(sorted(collections.Counter(values).items()))


def run(directory, inputs=None):
    files, problems, archives = inventory.load(directory, inputs or inventory.INPUTS)
    if problems:
        raise inventory.AuditError("inputs differ from the pins: " + ", ".join(problems))
    with_latency = {(r["id"], r["trial"], r["pb_type"], r["familiarity"]) for r in rows(archives, LATENCY)}
    males = [r for r in rows(archives, COUNTS) if r["sex"] == "m"]
    cell = lambda r: (r["id"], TRIAL.get(r["trial"], r["trial"]), r["pb_type"], r["familiarity"])
    absent = [r for r in males if cell(r) not in with_latency]
    present = [r for r in males if cell(r) in with_latency]
    codes = collections.defaultdict(set)
    per_trial, per_male = collections.defaultdict(set), collections.defaultdict(set)
    for r in males:
        codes[r["pb_cluster"]].add((r["pb_type"], r["familiarity"]))
        per_trial[(r["id"], r["trial"])].add(r["audience"])
        per_male[r["id"]].add(r["audience"])
    return {
        "run": inventory.RUN,
        "post_hoc": "silence coding and design checks; series counts only",
        "male_series_in_count_table": len(males),
        "male_series_per_listener_and_trial": sorted(set(collections.Counter((r["id"], r["trial"]) for r in males).values())),
        "with_latency_rows": {"series": len(present), "count_state": tally(state(r) for r in present)},
        "without_latency_rows": {
            "series": len(absent),
            "count_state": tally(state(r) for r in absent),
            "count_missing_and_order_missing": sum(missing(r["total"]) and missing(r["pb_order"]) for r in absent),
            "by_call_type": tally(r["pb_type"] for r in absent),
            "by_trial": tally(r["trial"] for r in absent),
            "by_familiarity": tally(r["familiarity"] for r in absent),
            "males_affected": len({r["id"] for r in absent}),
        },
        "pb_cluster": {
            "distinct_for_males": len(codes),
            "each_is_one_call_type_and_familiarity": all(len(v) == 1 for v in codes.values()),
        },
        "audience": {
            "values_per_male_and_trial": sorted({len(v) for v in per_trial.values()}),
            "values_per_male": sorted({len(v) for v in per_male.values()}),
        },
    }


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("directory", type=Path)
    args = parser.parse_args(argv)
    try:
        result = run(args.directory)
    except (inventory.AuditError, KeyError, ValueError) as exc:
        print(f"STOP: {type(exc).__name__}: {exc}", file=sys.stderr)
        return 2
    sys.stdout.write(inventory.dump(result))
    return 0


if __name__ == "__main__":
    sys.exit(main())
