"""B04: does the order-by-source interaction of S06 carry to a held-out sound set?

Leave one sound set out, fit smoothed models on the other sets and score the
four withheld flocks. The model that knows the treatment cell is compared with
two rivals: a sum of separate shifts in probability (the primary contrast) and
additive effects on the logit scale (the strict one). Sixteen sets cannot
carry an interval or a p-value (see --power and PLAN.md), so the report is
descriptive. Standard library only.

    python3 -I experiments/h04_transfer/run.py PATH_TO_S06_FILES
    python3 -I experiments/h04_transfer/run.py PATH_TO_S06_FILES --per-set
    python3 -I experiments/h04_transfer/run.py --power

--per-set adds the gain of every set and the split by number of source birds.
Both give outcomes of named sets away, and the reuse terms of S06 are unstated,
so keep that output out of Git.
"""

import argparse
from collections import Counter
from functools import lru_cache
import hashlib
import json
from math import exp, log
from pathlib import Path
import random
from statistics import fmean

SHA256 = {
    "merge_binary.txt": "102565780d1d48ed9c7e2060f7c0c9bc118e05312c312b0009002cb953896979",
    "merge_proportion.txt": "bafc9d74b5e636e86b1eb4c3e8c56eb52ca6d5e53eae4850a9df7aeeb10235c2",
}
KEY, TREATMENT, DAY, BIRDS = "caller_ID", "trt", "date", "call_source"
PRIMARY, SECONDARY = "2m", "wing"
# Per treatment: (alert call first, one speaker). The labels are the article's.
CELLS = {"1A-R": (1, 1), "2A-R": (1, 0), "1R-A": (0, 1), "2R-A": (0, 0)}
ORDER = tuple(CELLS)
MODELS = ("null", "order", "speakers", "sum", "logit", "cell")
PRIMARY_RIVAL, STRICT_RIVAL = "sum", "logit"
PRIOR = 0.5  # successes and failures added to every cell before any fit
OTHER_PRIORS = (0.25, 1.0)  # sensitivity only
THRESHOLD = 0.01  # practical reduction in Brier score, fixed in PLAN.md
SEED, SHUFFLES = 20261227, 1_000
SETS, ROWS = 16, 64


@lru_cache(maxsize=None)
def logit_additive(hits, sizes, prior):
    """Smoothed main effects of order and speaker count on the logit scale, by Newton steps.

    A response that needs two things at once, each met independently, is additive here.
    """
    design = [(1.0, *CELLS[cell]) for cell in ORDER]
    yes = [k + prior for k in hits]
    total = [n + 2 * prior for n in sizes]
    beta = [0.0, 0.0, 0.0]
    for _ in range(100):
        p = [1 / (1 + exp(-sum(b * x for b, x in zip(beta, row)))) for row in design]
        grad = [sum((y - n * q) * row[j] for y, n, q, row in zip(yes, total, p, design))
                for j in range(3)]
        hess = [[sum(n * q * (1 - q) * row[i] * row[j] for n, q, row in zip(total, p, design))
                 for j in range(3)] for i in range(3)]
        step = solve(hess, grad)
        beta = [b + s for b, s in zip(beta, step)]
        if max(map(abs, step)) < 1e-12:
            break
    else:
        raise ValueError("the additive fit did not converge")
    return tuple(1 / (1 + exp(-sum(b * x for b, x in zip(beta, row)))) for row in design)


def solve(a, b):
    """Gaussian elimination for a small symmetric system."""
    n = len(b)
    m = [row[:] + [value] for row, value in zip(a, b)]
    for i in range(n):
        pivot = max(range(i, n), key=lambda r: abs(m[r][i]))
        m[i], m[pivot] = m[pivot], m[i]
        for r in range(i + 1, n):
            factor = m[r][i] / m[i][i]
            m[r] = [x - factor * y for x, y in zip(m[r], m[i])]
    out = [0.0] * n
    for i in reversed(range(n)):
        out[i] = (m[i][n] - sum(m[i][j] * out[j] for j in range(i + 1, n))) / m[i][i]
    return out


def models(hits, sizes, prior=PRIOR):
    """Fitted approach probability per treatment under each model, with one smoothing for all."""
    cells = range(len(ORDER))

    def pooled(group):
        share = {g: (sum(hits[c] + prior for c in cells if group(c) == g)
                     / sum(sizes[c] + 2 * prior for c in cells if group(c) == g))
                 for g in {group(c) for c in cells}}
        return tuple(share[group(c)] for c in cells)

    if len(set(sizes)) != 1 or not sizes[0]:
        raise ValueError("the fit needs the same number of flocks in every treatment")
    null, order, speakers = (pooled(group) for group in (
        lambda c: 0, lambda c: CELLS[ORDER[c]][0], lambda c: CELLS[ORDER[c]][1]))
    # Least squares on the smoothed shares of a balanced design, kept inside the range
    # that the cell model can state.
    floor = prior / (sizes[0] + 2 * prior)
    shifts = tuple(min(1 - floor, max(floor, a + b - m)) for a, b, m in zip(order, speakers, null))
    return {
        "null": null, "order": order, "speakers": speakers,
        "sum": shifts,
        "logit": logit_additive(tuple(hits), tuple(sizes), prior),
        "cell": pooled(lambda c: c),
    }


def held_out(sets, skip=None, prior=PRIOR):
    """Brier score of each model on each set, fitted without that set.

    sets: {label: {treatment: 0 or 1}}.
    skip: {label: labels that also stay out of the training rows for that label}.
    """
    scores = {}
    for label, own in sets.items():
        drop = {label, *(skip or {}).get(label, ())}
        train = [rows for other, rows in sets.items() if other not in drop]
        if not train:
            raise ValueError(f"nothing is left to fit when set {label} is withheld")
        hits = [sum(rows.get(cell, 0) for rows in train) for cell in ORDER]
        sizes = [sum(cell in rows for rows in train) for cell in ORDER]
        fitted = models(hits, sizes, prior)
        scores[label] = {name: fmean((own[cell] - p[ORDER.index(cell)]) ** 2 for cell in own)
                         for name, p in fitted.items()}
    return scores


def gains(scores, rival=PRIMARY_RIVAL):
    """Per set: Brier of the rival model minus Brier of the cell model."""
    return {label: s[rival] - s["cell"] for label, s in scores.items()}


def mean_gain(sets, rival=PRIMARY_RIVAL, skip=None, prior=PRIOR):
    return fmean(gains(held_out(sets, skip, prior), rival).values())


def drop_one(sets, rival=PRIMARY_RIVAL):
    """The mean gain when one set is removed from the data altogether."""
    return {label: mean_gain({k: v for k, v in sets.items() if k != label}, rival)
            for label in sets}


def reading(gain, without, control=None):
    """The descriptive reading frozen in PLAN.md. It is not the outcome of a significance test."""
    if control is not None and control >= THRESHOLD:
        return "void"
    if gain <= 0:
        return "against"
    if gain >= THRESHOLD and min(without.values()) > 0:
        return "consistent"
    return "unresolved"


def shuffled(sets, rng, shuffles):
    """Mean gain after the treatment labels are permuted within each set."""
    out = []
    for _ in range(shuffles):
        mixed = {}
        for label, rows in sets.items():
            values = list(rows.values())
            rng.shuffle(values)
            mixed[label] = dict(zip(rows, values))
        out.append(mean_gain(mixed))
    return out


def interval(values, rng, resamples):
    """Percentile interval of the mean over resampled sets. Used by --power only."""
    n = len(values)
    means = sorted(fmean(rng.choices(values, k=n)) for _ in range(resamples))
    return means[int(0.025 * resamples)], means[int(0.975 * resamples) - 1]


def contrast(sets, scores, rival, control=None, show_sets=False):
    per_set = gains(scores, rival)
    gain = fmean(per_set.values())
    without = drop_one(sets, rival)
    # Labelled values determine every outcome of a set, so they are printed on request only.
    labelled = {
        "gain_per_set": {label: round(g, 6) for label, g in per_set.items()},
        "gain_without_each_set": {label: round(g, 6) for label, g in without.items()},
    } if show_sets else {}
    return {
        "rival": rival,
        "gain": round(gain, 6),
        "sets_with_gain": signs(per_set),
        **labelled,
        "gain_without_each_set_range": [round(min(without.values()), 6),
                                        round(max(without.values()), 6)],
        "gain_by_prior": {str(prior): round(mean_gain(sets, rival, prior=prior), 6)
                          for prior in OTHER_PRIORS},
        "reading": reading(gain, without, control),
    }


def analyse(sets, shuffles=SHUFFLES, seed=SEED, show_sets=False):
    scores = held_out(sets)
    null = shuffled(sets, random.Random(seed), shuffles)
    control = fmean(null)
    gain = fmean(gains(scores).values())
    return {
        "sets": len(sets), "rows": sum(map(len, sets.values())),
        "brier": {name: round(fmean(s[name] for s in scores.values()), 6) for name in MODELS},
        "primary": contrast(sets, scores, PRIMARY_RIVAL, control, show_sets),
        "strict": contrast(sets, scores, STRICT_RIVAL, control, show_sets),
        "shuffled_labels": {"shuffles": shuffles, "mean_gain": round(control, 6),
                            "share_at_or_above_observed": round(
                                sum(g >= gain for g in null) / shuffles, 4)},
    }


def signs(per_set):
    return {"positive": sum(g > 1e-12 for g in per_set.values()),
            "zero": sum(abs(g) <= 1e-12 for g in per_set.values()),
            "negative": sum(g < -1e-12 for g in per_set.values())}


def read(folder):
    """Rows of both tables after checking the pinned checksums."""
    tables = []
    for name, digest in SHA256.items():
        data = (Path(folder) / name).read_bytes()
        if hashlib.sha256(data).hexdigest() != digest:
            raise ValueError(f"{name} is not the pinned S06 version")
        lines = [line.split("\t") for line in data.decode("utf-8").splitlines() if line.strip()]
        tables.append([dict(zip(lines[0], (cell.strip() for cell in row))) for row in lines[1:]])
    return tables


def by_set(rows, outcome):
    """{set: {treatment: 0 or 1}}. Stops unless the design is 16 sets by four treatments."""
    sets = {}
    for row in rows:
        if row[outcome] not in ("0", "1"):
            raise ValueError(f"{outcome} holds {row[outcome]!r}, expected 0 or 1")
        if row[TREATMENT] not in CELLS or row[TREATMENT] in sets.setdefault(row[KEY], {}):
            raise ValueError(f"set {row[KEY]} has an unknown or repeated treatment")
        sets[row[KEY]][row[TREATMENT]] = int(row[outcome])
    if len(rows) != ROWS or len(sets) != SETS or any(len(s) != len(CELLS) for s in sets.values()):
        raise ValueError("expected 16 sets with four treatments each")
    return dict(sorted(sets.items(), key=lambda item: (len(item[0]), item[0])))


def shared_days(rows):
    """Per set, the other sets that have a trial on one of its dates."""
    days = {}
    for row in rows:
        days.setdefault(row[KEY], set()).add(row[DAY])
    return {a: sorted((b for b in days if b != a and days[a] & days[b]),
                      key=lambda label: (len(label), label)) for a in days}


def same_trials(binary, counts):
    """Rows in which the 0/1 table and the count table agree on both outcomes."""
    if len(binary) != len(counts):
        raise ValueError("the two tables differ in length")
    agree = 0
    for a, b in zip(binary, counts):
        if any(a[column] != b[column] for column in (KEY, TREATMENT, DAY, BIRDS)):
            raise ValueError("the two tables list different trials in one row")
        agree += all((a[y] == "1") == (float(b[y]) > 0) for y in (PRIMARY, SECONDARY))
    return agree


def run(folder, show_sets=False):
    binary, counts = read(folder)
    report = {"source": "S06", "record": "figshare:18007046", "version": 1,
              "prior": PRIOR, "threshold": THRESHOLD, "seed": SEED,
              "rows_where_the_two_tables_agree": same_trials(binary, counts),
              "outcomes": {}}
    source = {row[KEY]: row[BIRDS] for row in binary}
    linked = shared_days(binary)
    report["sets_that_share_a_date_with_another"] = sum(bool(v) for v in linked.values())
    checked = {outcome: by_set(binary, outcome) for outcome in (PRIMARY, SECONDARY)}
    for role, outcome in (("primary", PRIMARY), ("secondary", SECONDARY)):
        sets = checked[outcome]
        result = analyse(sets, show_sets=show_sets)
        result["flocks_responding_by_treatment"] = {
            cell: sum(rows[cell] for rows in sets.values()) for cell in ORDER}
        if show_sets:  # which sets are solo or mix is public, and a cell can be all or nothing
            result["flocks_responding_by_call_source"] = {
                kind: {cell: sum(rows[cell] for label, rows in sets.items() if source[label] == kind)
                       for cell in ORDER} for kind in sorted(set(source.values()))}
        scores, blocked = held_out(sets), held_out(sets, linked)
        left = [len(sets) - 1 - len(linked[label]) for label in sets]
        result["date_blocked"] = {"training_sets_range": [min(left), max(left)], "brier": {
            name: round(fmean(s[name] for s in blocked.values()), 6) for name in MODELS}}
        for name, rival in (("primary", PRIMARY_RIVAL), ("strict", STRICT_RIVAL)):
            if show_sets:  # the means alone give the counts above back
                result[name]["mean_gain_by_call_source"] = {
                    kind: round(fmean(g for label, g in gains(scores, rival).items()
                                      if source[label] == kind), 6)
                    for kind in sorted(set(source.values()))}
            result["date_blocked"][name] = {
                "gain": round(fmean(gains(blocked, rival).values()), 6),
                "sets_with_gain": signs(gains(blocked, rival))}
        report["outcomes"][outcome] = {"role": role, **result}
    return report


def simulate(cell_p, spread, rng):
    """One invented study: 16 sets, each with its own random shift of the logit."""
    sets = {}
    for label in range(SETS):
        shift = rng.gauss(0, spread)
        sets[str(label)] = {cell: int(rng.random() < 1 / (1 + exp(-(log(p / (1 - p)) + shift))))
                            for cell, p in zip(ORDER, cell_p)}
    return sets


SCENARIOS = {  # invented response probabilities for 1A-R, 2A-R, 1R-A, 2R-A
    "no effect": (0.3, 0.3, 0.3, 0.3),
    "two separate shifts": (0.7, 0.4, 0.4, 0.1),
    "two independent requirements": (0.64, 0.16, 0.16, 0.04),
    "one cell, moderate": (0.6, 0.25, 0.25, 0.25),
    "one cell, strong": (0.8, 0.15, 0.15, 0.15),
    "one cell, very strong": (0.9, 0.1, 0.1, 0.1),
}


def power(replicates=1000, resamples=500, seed=SEED, spreads=(0.0, 0.5, 1.0)):
    """How both contrasts and their readings behave on invented studies of this size.

    Reads no data. interval_above_zero is the share of studies in which a 95% bootstrap
    interval over sets would exclude zero. It is the reason no interval is computed on real rows.
    """
    out = {}
    for name, cell_p in SCENARIOS.items():
        for spread in spreads:
            rng = random.Random(f"{seed}/{name}/{spread}")
            row = {}
            tallies = {rival: Counter() for rival in (PRIMARY_RIVAL, STRICT_RIVAL)}
            for _ in range(replicates):
                sets = simulate(cell_p, spread, rng)
                scores = held_out(sets)
                for rival, tally in tallies.items():
                    per_set = list(gains(scores, rival).values())
                    gain = fmean(per_set)
                    tally["gain"] += gain
                    tally["interval_above_zero"] += interval(per_set, rng, resamples)[0] > 0
                    tally[reading(gain, drop_one(sets, rival) if gain >= THRESHOLD
                                  else {"": 0.0})] += 1
            for (label, rival) in (("primary", PRIMARY_RIVAL), ("strict", STRICT_RIVAL)):
                tally = tallies[rival]
                row[label] = {
                    "mean_gain": round(tally["gain"] / replicates, 4),
                    **{k: round(tally[k] / replicates, 3)
                       for k in ("consistent", "unresolved", "against", "interval_above_zero")}}
            out[f"{name}, spread {spread}"] = row
    return {"replicates": replicates, "resamples": resamples, "seed": seed, "sets": SETS,
            "prior": PRIOR, "threshold": THRESHOLD, "scenarios": out}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", nargs="?", type=Path, help="folder with the S06 tables")
    parser.add_argument("--power", action="store_true",
                        help="simulate the reading on invented probabilities; reads no data")
    parser.add_argument("--per-set", action="store_true",
                        help="also print values that identify sets; do not commit that output")
    args = parser.parse_args()
    if args.power == bool(args.folder):
        parser.error("give a folder or --power")
    if args.power and args.per_set:
        parser.error("--per-set needs a folder")
    try:
        report = power() if args.power else run(args.folder, args.per_set)
    except (OSError, ValueError) as error:
        parser.exit(1, f"ERROR  {error}\n")
    print(json.dumps(report, indent=1, sort_keys=True))
