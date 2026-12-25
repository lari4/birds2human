"""Choose the familiar female from playback response latencies (Fig. 1d–f)."""

import argparse
import hashlib
import io
import json
from collections import defaultdict
from itertools import chain, permutations, product
from pathlib import Path
from statistics import mean, median
from xml.etree import ElementTree as ET
from zipfile import ZipFile

BLOB = "03878d38ebf108960084cdcbcdca0ef6c3d3a0f7"


def read_rows(path):
    """Read just the six cells per row of the first sheet of one pinned book."""
    raw = path.read_bytes()
    blob = hashlib.sha1(f"blob {len(raw)}\0".encode() + raw, usedforsecurity=False)
    if blob.hexdigest() != BLOB:
        raise ValueError(f"Unexpected workbook. Expected Git blob {BLOB}.")
    with ZipFile(io.BytesIO(raw)) as z:
        strings = ["".join(el.itertext()) for el in ET.fromstring(z.read("xl/sharedStrings.xml"))]
        sheet = ET.fromstring(z.read("xl/worksheets/sheet1.xml"))
    for row in sheet.findall(".//{*}row")[1:]:
        cells = []
        for c in row.findall("{*}c"):
            v = c.findtext("{*}v")
            cells.append(strings[int(v)] if c.get("t") == "s" else float(v))
        yield cells


def panels(rows):
    x = defaultdict(dict)
    known = {}
    for bird, voice, _, latency, _, label in rows:
        if not voice.startswith("StF"):
            continue
        if voice in x[bird] or label not in {"fam", "unfam"}:
            raise ValueError("Duplicate playback or unsupported label")
        x[bird][voice] = 1000 * latency
        if label == "fam":
            if bird in known:
                raise ValueError("Multiple familiar voices in a panel")
            known[bird] = voice
    if not x or x.keys() != known.keys() or any(len(row) < 2 for row in x.values()):
        raise ValueError("Each panel needs one familiar voice and at least one other female")
    return dict(x), known


def male(panel):
    """M324_2 is a second panel of male M324."""
    return panel.split("_")[0]


def latencies(x, omit=(), adjust=False):
    """Group listeners by the set of voices offered. Optionally adjust for voice."""
    groups = defaultdict(list)
    for bird, voices in x.items():
        if bird not in omit:
            groups[tuple(sorted(voices))].append(bird)
    y = {}
    for voices, birds in groups.items():
        for i in birds:
            if not adjust:
                y[i] = x[i]
                continue
            if len(birds) < 2:
                raise ValueError("Adjustment needs another listener with the same voices")
            # Remove individual tempos and estimate each voice's effect on other listeners.
            y[i] = {
                s: x[i][s] - mean(x[i].values())
                - mean(x[j][s] - mean(x[j].values()) for j in birds if i != j)
                for s in voices
            }
    return y, groups


def advantage(lags, label):
    """Whether one panel's fastest reply went to the labelled voice, and by how much."""
    diffs = [lag - lags[label] for s, lag in lags.items() if s != label]
    return min(diffs) > 0, mean(diffs)  # ties do not earn a hit


def evaluate(x, known, omit=(), adjust=False):
    """Permute labels only between listeners offered the same set of voices."""
    y, groups = latencies(x, omit, adjust)

    def score(labels):
        hits, gaps = zip(*(advantage(y[i], label) for i, label in zip(y, labels)))
        return sum(hits), mean(gaps), median(gaps)

    hits, gap, med = score(known[i] for i in y)
    sets = [set(permutations(known[i] for i in birds)) for birds in groups.values()]
    null = [score(chain.from_iterable(p)) for p in product(*sets)]
    return {
        "omitted": list(omit), "adjusted": adjust, "panels": len(y), "hits": hits,
        "mean_gap_ms": round(gap, 6), "median_gap_ms": round(med, 6),
        "allocations": len(null), "as_many_hits": sum(h >= hits for h, _, _ in null),
    }


def leave_one_male_out(x, known):
    """Drop every panel of one male at a time. Sensitivity on rows already seen."""
    return [{"male": m, **evaluate(x, known, tuple(i for i in sorted(x) if male(i) == m), adj)}
            for adj in (False, True) for m in sorted(set(map(male, x)))]


def panel_gaps(x, known):
    """Each panel's own hit and gap under both rules, with all panels kept."""
    plain, adjusted = (latencies(x, adjust=adj)[0] for adj in (False, True))
    out = []
    for i in sorted(x):
        (hit, ms), (adj_hit, adj_ms) = (advantage(y[i], known[i]) for y in (plain, adjusted))
        out.append({"panel": i, "male": male(i), "voices": len(x[i]),
                    "hit": hit, "gap_ms": round(ms, 6),
                    "adjusted_hit": adj_hit, "adjusted_gap_ms": round(adj_ms, 6)})
    return out


def audit(rows):
    x, known = panels(rows)
    omissions = [(), *product(("M324", "M324_2"), ("M325", "M325_2"))]
    return {"git_blob": BLOB, "female_rows": sum(map(len, x.values())),
            "analyses": [evaluate(x, known, drop, adj)
                         for adj in (False, True) for drop in omissions],
            "leave_one_male_out": leave_one_male_out(x, known),
            "panel_gaps": panel_gaps(x, known)}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("workbook", type=Path)
    try:
        report = audit(read_rows(parser.parse_args().workbook))
    except (ValueError, OSError) as exc:
        parser.error(str(exc))
    print(json.dumps(report, indent=2, sort_keys=True))
