"""Estimate approach probabilities on Japanese tits and score them on coal tits."""

import csv
import json
from collections import defaultdict
from math import exp
from pathlib import Path


def load():
    with Path(__file__).with_name("counts.csv").open(newline="", encoding="utf-8") as f:
        rows = list(csv.reader(f))[1:]
    training, test = {}, {}
    for motion, call, a, n, b, m in rows:
        key = (motion, call)
        if key in training or not (0 <= int(a) <= int(n) and 0 <= int(b) <= int(m)):
            raise ValueError(f"Check cell {key}")
        training[key] = int(a), int(n)
        test[key] = int(b), int(m)
    return training, test


def pooled(training, features, prior):
    """Add prior successes and failures per *original* cell before pooling."""
    groups = defaultdict(lambda: [0, 0])

    def group(key):
        return tuple(key[i] for i in features)

    for key, (hits, n) in training.items():
        cell = groups[group(key)]
        cell[0] += hits + prior
        cell[1] += n + 2 * prior
    return {key: groups[group(key)][0] / groups[group(key)][1] for key in training}


def additive(training):
    """Fit smoothed binomial main effects with one-coordinate Newton updates."""
    # Reference levels: trunk and snake. No response data from the second species.
    design = {(m, c): (1, m == "ground", m == "shrub", c == "general", c == "recruitment")
              for m, c in training}
    beta = [0.0] * 5

    def prob(key):
        return 1 / (1 + exp(-sum(b * x for b, x in zip(beta, design[key]))))

    for _ in range(5000):
        largest = 0.0
        for j in range(len(beta)):
            grad = info = 0.0
            for key, (hits, n) in training.items():
                if design[key][j]:
                    p = prob(key)
                    grad += hits + 0.5 - (n + 1) * p
                    info += (n + 1) * p * (1 - p)
            delta = grad / info
            beta[j] += delta
            largest = max(abs(delta), largest)
        if largest < 1e-12:
            return {key: prob(key) for key in training}
    raise ArithmeticError("Additive model failed to converge")


def brier(predictions, test):
    if predictions.keys() != test.keys():
        raise ValueError("Both species must have the same observed conditions")
    loss = 0
    for key, (hits, n) in test.items():
        p = predictions[key]
        loss += hits * (1 - p) ** 2 + (n - hits) * p ** 2
    return round(loss / sum(n for _, n in test.values()), 8)


def report():
    training, test = load()
    models = {"constant": (), "motion": (0,), "sound": (1,), "combination": (0, 1)}
    scores = {}
    for label, prior in [("raw", 0), ("smoothed", 0.5)]:
        scores[label] = {k: brier(pooled(training, features, prior), test)
                         for k, features in models.items()}
    scores["smoothed"]["additive"] = brier(additive(training), test)
    return {"japanese_trials": sum(n for _, n in training.values()),
            "coal_trials": sum(n for _, n in test.values()),
            "conditions": len(training), "brier": scores}


if __name__ == "__main__":
    print(json.dumps(report(), indent=2, sort_keys=True))
