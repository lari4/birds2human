"""H2: compare interruption selectivity after four vs five distinct renditions."""

import argparse
import csv
import hashlib
import io
import json
import re
from collections import Counter, defaultdict
from itertools import permutations
from math import comb, log2, sqrt
from pathlib import Path
from random import Random
from statistics import mean, pstdev

SOURCE_BLOB = "6b829595ff4b6e76d471e03327e6fe3abb832fd9"
SEED = 20261225
TYPES = ("SO", "DC")
CLASSES = ("Nonrewarded", "Rewarded")
INITIAL = re.compile(r"SovsSo_(1v1|4v4|8v8_d[12])|DCvsDC_(1v1|4v4|6v6_d[12])")
RENDITION = re.compile(r"^(So|DC)_Stim_(\d+)_")
FINAL_DAY = {"SO": "SovsSo_8v8_d2", "DC": "DCvsDC_6v6_d2"}
# Yu et al., Subjects: one female left out of the song analysis and a different
# female left out of the distance-call analysis. The paper names neither. These
# IDs are inferred: `final_day_cohorts` lists each as the only absent listener.
SELECTION_EXCLUSION = {"SO": "XXXBla0054F", "DC": "XXXOra0039F"}


def load_trials(path):
    """Check exact upstream bytes, including line endings, before parsing."""
    data = path.read_bytes()
    header = f"blob {len(data)}\0".encode("ascii")
    actual = hashlib.sha1(header + data, usedforsecurity=False).hexdigest()
    if actual != SOURCE_BLOB:
        raise ValueError(f"Git blob mismatch: expected {SOURCE_BLOB}, got {actual}")
    return csv.DictReader(io.TextIOWrapper(io.BytesIO(data), encoding="utf-8-sig", newline=""))


def effect(cells, listeners, kind):
    """Difference of class gaps (five minus four) in proportions."""
    gaps = []
    for diversity in (4, 5):
        rates = []
        for label in CLASSES:
            # Repeated listener IDs preserve bootstrap multiplicity.
            values = [cells.get((s, kind, diversity, label), (0, 0)) for s in listeners]
            n = sum(total for total, _ in values)
            if not n:
                return None
            rates.append(sum(y for _, y in values) / n)
        gaps.append(rates[0] - rates[1])
    return gaps[1] - gaps[0]


def uncertainty(cells, sex, repeats):
    listeners = sorted(sex)
    rng = Random(SEED)
    estimates = []
    for _ in range(repeats):
        batch = rng.choices(listeners, k=len(listeners))
        pair = [effect(cells, batch, kind) for kind in TYPES]
        if None not in pair:
            estimates.append(mean(pair))
    estimates.sort()
    n = len(estimates)

    # Every ordered pair of females, one dropped from songs and the other from
    # distance calls. The pair reconstructed from the final-day cohorts is separate.
    females = [s for s in listeners if sex[s] == "F"]
    sensitivity = []
    for omitted in permutations(females, 2):
        pair = [effect(cells, [s for s in listeners if s != drop], kind)
                for drop, kind in zip(omitted, TYPES)]
        if None not in pair:
            sensitivity.append(mean(pair))
    return {
        "listener_bootstrap": {
            "seed": SEED,
            "draws": repeats,
            "valid": n,
            "interval_95": [estimates[int(q * n)] for q in (0.025, 0.975)] if n else None,
        },
        "female_exclusions": {
            "valid": len(sensitivity),
            "range": [min(sensitivity), max(sensitivity)] if sensitivity else None,
        },
    }


def odds_summary(tables, always_correct):
    """Geometric mean odds ratio with a 2 SEM interval, as in the authors' notebook.

    Their `stats.py` adds 0.5 to every cell of every table (``always_correct``).
    The other variant adds it only to a table that contains a zero.
    """
    logs = []
    for table in tables:
        shift = 0.5 if always_correct or 0 in table else 0
        a, b, c, d = (cell + shift for cell in table)
        logs.append(log2(a * d / (b * c)))
    if not logs:
        return None
    center, half = mean(logs), 2 * pstdev(logs) / sqrt(len(logs))
    # Rounded: the last digits of pstdev differ between Python versions.
    return {"mean": round(2 ** center, 6),
            "interval": [round(2 ** (center + sign * half), 6) for sign in (-1, 1)]}


def fisher_greater(table):
    """One-sided Fisher exact p for a higher odds of interruption in column one."""
    a, b, c, d = table
    row, column, total = a + b, a + c, a + b + c + d
    tail = sum(comb(column, k) * comb(total - column, row - k)
               for k in range(a, min(row, column) + 1))
    return tail / comb(total, row)


def final_day_cohorts(final, sex):
    """Who took the final-day test behind Fig. 1D, who did not, and its odds ratios.

    ``final`` maps call type and listener to [interrupted nonrewarded, interrupted
    rewarded, waited nonrewarded, waited rewarded]. The absent listeners are the
    basis for SELECTION_EXCLUSION.
    """
    absent = {kind: sorted(set(sex) - set(final[kind])) for kind in TYPES}
    result = {}
    for kind, other in zip(TYPES, reversed(TYPES)):
        tables = list(final[kind].values())
        without = [t for s, t in final[kind].items() if s not in absent[other]]
        result[kind] = {
            "context": FINAL_DAY[kind],
            "listeners": len(tables),
            "absent": [{"listener": s, "sex": sex[s]} for s in absent[kind]],
            "tables_with_zero": sum(0 in t for t in tables),
            "significant": sum(fisher_greater(t) < 0.05 / len(tables) for t in tables),
            "odds_ratio": odds_summary(tables, True),
            "odds_ratio_zero_tables_only": odds_summary(tables, False),
            "without_other_absentee": {
                "listeners": len(without), "odds_ratio": odds_summary(without, True),
            },
        }
    return result


def selection_exclusion(cells, sex, drops, repeats):
    """Drop one listener from songs and another from distance calls.

    The primary effect is unchanged. ``applied`` is false when either ID is
    absent, which is the case for invented rows that do not use these birds.
    The interval resamples the same listener list as the primary bootstrap,
    then applies the two drops. It uses its own generator so the primary
    interval does not depend on this row.
    """
    missing = [drops[kind] for kind in TYPES if drops[kind] not in sex]
    block = {
        "song_subject": drops["SO"],
        "distance_call_subject": drops["DC"],
        "applied": not missing,
        "trials_removed": None,
        "effects": None,
        "equal_weight_effect": None,
        "listener_bootstrap": None,
    }
    if missing:
        return block
    effects = {}
    removed = {}
    for kind in TYPES:
        drop = drops[kind]
        listeners = [s for s in sorted(sex) if s != drop]
        effects[kind] = effect(cells, listeners, kind)
        removed[kind] = sum(
            values[0] for (listener, call_type, _, _), values in cells.items()
            if listener == drop and call_type == kind
        )
    block["trials_removed"] = removed
    block["effects"] = effects
    if None not in effects.values():
        block["equal_weight_effect"] = mean(effects.values())

    listeners = sorted(sex)
    rng = Random(SEED)
    estimates = []
    for _ in range(repeats):
        batch = rng.choices(listeners, k=len(listeners))
        pair = []
        for kind in TYPES:
            kept = [s for s in batch if s != drops[kind]]
            pair.append(effect(cells, kept, kind))
        if None not in pair:
            estimates.append(mean(pair))
    estimates.sort()
    n = len(estimates)
    block["listener_bootstrap"] = {
        "seed": SEED,
        "draws": repeats,
        "valid": n,
        "interval_95": [estimates[int(q * n)] for q in (0.025, 0.975)] if n else None,
    }
    return block


def audit(rows, repeats=10_000, drops=None):
    panels = defaultdict(list)
    conditions, sex = {}, {}
    trial_counts = Counter()
    later = Counter()
    first = {}
    final = {kind: {} for kind in TYPES}
    for row in rows:
        listener, kind = row["Subject"], row["Stimulus Call Type"]
        trial_counts[kind] += 1
        if row["Condition"] == "MonthLater":
            later[listener] += 1
        if not INITIAL.fullmatch(row["Test Context"]):
            continue

        key = (listener, kind, row["Stimulus Vocalizer"])
        label, filename = row["Stimulus Class"], row["Stimulus File"]
        if label not in CLASSES or conditions.setdefault(key, label) != label:
            raise ValueError(f"Invalid or changing stimulus class for {key}")
        if sex.setdefault(listener, row["Subject Sex"]) != row["Subject Sex"]:
            raise ValueError(f"Inconsistent sex for {listener}")
        match = RENDITION.match(filename)
        if not match or match[1].upper() != kind:
            raise ValueError(f"Invalid rendition filename for {key}")
        if row["Interrupt"] not in ("True", "False"):
            raise ValueError(f"Invalid interruption for {key}")
        # Upstream timestamps are ISO strings. Row order is not chronological.
        time = row["Time"]
        if listener not in first or time < first[listener][0]:
            first[listener] = (time, kind)
        panels[key].append((time, int(match[2]), filename, row["Interrupt"] == "True"))
        if row["Test Context"] == FINAL_DAY[kind] and row["Condition"] == "None":
            table = final[kind].setdefault(listener, [0, 0, 0, 0])
            table[2 * (row["Interrupt"] == "False") + (label == "Rewarded")] += 1

    cells = defaultdict(lambda: [0, 0])
    sizes = Counter()
    copies = short = 0
    for key, trials in panels.items():
        listener, kind, _ = key
        if len(trials) < 6:
            short += 1
            continue
        trials.sort(key=lambda t: t[0])
        if trials[4][0] == trials[5][0] or len(trials) > 6 and trials[5][0] == trials[6][0]:
            raise ValueError(f"Ambiguous sixth timestamp for {key}")
        previous = {t[1] for t in trials[:5]}
        if trials[5][1] in previous:
            continue
        diversity = len(previous)
        sizes[diversity] += 1
        copies += int(len({t[2] for t in trials[:5]}) != diversity)
        if diversity in (4, 5):
            cell = cells[listener, kind, diversity, conditions[key]]
            cell[0] += 1
            cell[1] += int(trials[5][3])

    table = []
    for kind in TYPES:
        for diversity in (4, 5):
            for label in CLASSES:
                values = [cells.get((s, kind, diversity, label), (0, 0)) for s in sex]
                table.append({
                    "type": kind, "distinct_prior": diversity, "class": label,
                    "n": sum(t[0] for t in values), "interrupted": sum(t[1] for t in values),
                })
    effects = {kind: effect(cells, sorted(sex), kind) for kind in TYPES}
    return {
        "trials": sum(trial_counts.values()),
        "trials_by_type": dict(trial_counts),
        "month_later": {"trials": sum(later.values()), "listeners": len(later)},
        "initial_trials": sum(map(len, panels.values())),
        "listeners": len(sex),
        "first_type": dict(Counter(kind for _, kind in first.values())),
        "panels": len(panels),
        "short_panels": short,
        "novel_sixth": sum(sizes.values()),
        "prior_diversity": {str(k): v for k, v in sizes.items()},
        "filename_disagreements": copies,
        "analyzed": sizes[4] + sizes[5],
        "cells": table,
        "effects": effects,
        "equal_weight_effect": mean(effects.values()) if None not in effects.values() else None,
        "final_day_cohorts": final_day_cohorts(final, sex),
        "stimulus_selection_exclusion": selection_exclusion(
            cells, sex, SELECTION_EXCLUSION if drops is None else drops, repeats),
        **uncertainty(cells, sex, repeats),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("csv", type=Path, help="Local copy of Yu et al. TrialData.csv")
    args = parser.parse_args()
    try:
        result = audit(load_trials(args.csv))
    except (OSError, ValueError, csv.Error) as exc:
        parser.error(str(exc))
    print(json.dumps({"git_blob": SOURCE_BLOB, **result}, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
