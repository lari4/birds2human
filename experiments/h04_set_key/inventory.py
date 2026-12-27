"""Inventory the S06 record and look for a sound-set key. Design columns only.

Outcome and flock-size cells are tested for emptiness and then dropped. The
two R scripts of the record are read as text and never run.
"""

import argparse
from collections import Counter
from datetime import date
import hashlib
import json
from pathlib import Path
import re

RECORD = {"source": "S06", "record": "figshare:18007046", "version": 1}
# name: (bytes, MD5 as Figshare lists it, SHA-256 of the download)
INPUTS = {
    "merge_binary.txt": (2058, "0836e50688ef120cbfda07b3bfd1c839",
                         "102565780d1d48ed9c7e2060f7c0c9bc118e05312c312b0009002cb953896979"),
    "merge_proportion.txt": (2058, "9166f5fe7f7f2b07ec9f86bd2ba8abe0",
                             "bafc9d74b5e636e86b1eb4c3e8c56eb52ca6d5e53eae4850a9df7aeeb10235c2"),
    "merge_binary.R": (1382, "8f68296f905ec2edf11d1751f92d4869",
                       "ca570e68a9c4e4bc7a91598fbfa0b7700f3d0bbaf504d9e29a11509af68fdebe"),
    "merge_proportion.R": (1566, "faa26e9876bf1dee7839ed7108b80885",
                           "24447591963ad717dec76273b584c389a331148593a13ba240764b4b12c7799a"),
}
TABLES = {"merge_binary.txt": "merge_binary.R", "merge_proportion.txt": "merge_proportion.R"}

# Sorted from the column names and the R scripts before any value was read.
OUTCOME = ("2m", "wing")
COVARIATE = ("flock_size",)
DAY, KEY, TREATMENT, SPECIMEN, BIRDS = "date", "caller_ID", "trt", "shrike", "call_source"
DESIGN = (DAY, KEY, TREATMENT, SPECIMEN, BIRDS)
KINDS = {**dict.fromkeys(OUTCOME, "outcome"), **dict.fromkeys(COVARIATE, "observed covariate"),
         **dict.fromkeys(DESIGN, "design")}

# The article's abbreviations: speakers, then the order of alert (A) and recruitment (R) calls.
TREATMENTS = {"1A-R": ("alert-recruitment", 1), "2A-R": ("alert-recruitment", 2),
              "1R-A": ("recruitment-alert", 1), "2R-A": ("recruitment-alert", 2)}
SOURCE_BIRDS = {"solo": 1, "mix": 2}
ROWS, SETS = 64, 16
MISSING = {"", "NA"}  # R reads both as a missing value
CONDITIONS = ("key_column", "rows_and_sets", "treatments", "one_row_per_cell",
              "source_birds", "shared_callers")


def read_table(text):
    """Header, design rows and empty cells per column. No other value leaves this function."""
    lines = [line for line in text.splitlines() if line.strip()]
    if not lines:
        raise ValueError("empty table")
    header = lines[0].split("\t")
    if len(set(header)) != len(header):
        raise ValueError("a column name repeats")
    unsorted = [name for name in header if name not in KINDS]
    if unsorted:
        raise ValueError(f"columns the plan did not sort: {unsorted}")
    rows, empty = [], Counter()
    for number, line in enumerate(lines[1:], 2):
        cells = [cell.strip() for cell in line.split("\t")]
        if len(cells) != len(header):
            raise ValueError(f"line {number} has {len(cells)} fields, not {len(header)}")
        empty.update(name for name, cell in zip(header, cells) if cell in MISSING)
        rows.append({name: cell for name, cell in zip(header, cells) if name in DESIGN})
    return header, rows, empty


def day(text):
    """Dates are written year/month/day without leading zeros."""
    match = re.fullmatch(r"(\d{4})/(\d{1,2})/(\d{1,2})", text)
    if not match:
        raise ValueError(f"unreadable date {text!r}")
    return date(*map(int, match.groups())).isoformat()


def order(labels):
    return sorted(labels, key=lambda v: (not v.isdigit(), int(v) if v.isdigit() else 0, v))


def audit(header, rows, empty=None):
    """Counts over design columns and the six conditions that one table must meet."""
    empty = empty or Counter()
    sets = {}
    for row in rows:
        label = row.get(KEY, "")
        if label not in MISSING:
            sets.setdefault(label, []).append(row)
    cells = {label: Counter(row.get(TREATMENT, "") for row in members)
             for label, members in sets.items()}
    treatments = Counter(row.get(TREATMENT, "") for row in rows)
    report = {
        "rows": len(rows),
        "columns": [{"name": name, "kind": KINDS[name], "empty": empty[name],
                     **({"distinct": len({row[name] for row in rows})}
                        if name in DESIGN else {})} for name in header],
        "sets": len(sets),
        "rows_without_set": len(rows) - sum(map(len, sets.values())),
        "rows_per_set": dict(Counter(str(len(members)) for members in sets.values())),
        "rows_per_treatment": dict(treatments),
        "set_by_treatment": {"treatments": list(TREATMENTS), "counts": [
            {"set": label, "rows": [cells[label][t] for t in TREATMENTS],
             **{column: sorted({row[column] for row in sets[label]})
                for column in (BIRDS, SPECIMEN) if column in header},
             **({"dates": len({day(row[DAY]) for row in sets[label]})} if DAY in header else {})}
            for label in order(sets)]},
        "cells_missing": [[label, t] for label in order(sets) for t in TREATMENTS
                          if not cells[label][t]],
        "cells_repeated": [[label, t] for label in order(sets) for t in sorted(cells[label])
                           if cells[label][t] > 1],
        "cells_with_other_treatment": [[label, t] for label in order(sets)
                                       for t in sorted(cells[label]) if t not in TREATMENTS],
    }
    for column in (SPECIMEN, BIRDS):
        if column in header:
            per_set = {label: {row[column] for row in members} for label, members in sets.items()}
            report[column] = {
                "rows": dict(Counter(row[column] for row in rows)),
                "sets": dict(Counter(next(iter(v)) for v in per_set.values() if len(v) == 1)),
                "sets_with_several_values": order(k for k, v in per_set.items() if len(v) > 1)}
    if DAY in header:
        days = [day(row[DAY]) for row in rows]
        per_set = {label: {day(row[DAY]) for row in members} for label, members in sets.items()}
        per_day = Counter(d for found in per_set.values() for d in found)
        report[DAY] = {
            "distinct": len(set(days)), "first": min(days), "last": max(days),
            "rows_per_date": dict(sorted(Counter(days).items())),
            "sets_by_number_of_dates": dict(Counter(str(len(v)) for v in per_set.values())),
            "dates_with_several_sets": sum(count > 1 for count in per_day.values())}

    birds = report.get(BIRDS)
    one_or_two = birds is None or (
        not birds["sets_with_several_values"] and set(birds["rows"]) <= set(SOURCE_BIRDS)
        and all(birds["sets"].get(v) == SETS // 2 for v in SOURCE_BIRDS))
    # Supplementary Table 3: blocks 1 to 16, odd from one bird and even from two, no bird twice.
    parity = None
    if birds and set(sets) == {str(i) for i in range(1, SETS + 1)}:
        parity = all({("solo", "mix")[int(label) % 2 == 0]} == {row[BIRDS] for row in members}
                     for label, members in sets.items())
    report["blocks_match_supplementary_table_3"] = parity
    report["checks"] = {
        "key_column": KEY in header,
        "rows_and_sets": (len(rows) == ROWS and report["rows_without_set"] == 0
                          and len(sets) == SETS),
        "treatments": set(treatments) == set(TREATMENTS),
        "one_row_per_cell": bool(sets) and all(
            cells[label] == Counter(list(TREATMENTS)) for label in sets),
        "source_birds": one_or_two,
        "shared_callers": one_or_two and parity is not False,
    }
    assert tuple(report["checks"]) == CONDITIONS
    return report


def r_name(column):
    """read.table puts an X before a name that starts with a digit."""
    return "X" + column if column[0].isdigit() else column


def read_script(text):
    """Model formulas of an R script, taken from its text. Nothing is evaluated.

    A model or table call in a form the patterns do not know stops the run.
    """
    text = text.replace(" ", "")
    models = re.findall(r"glmer\((.+?)~(.+?),family=(\w+)\(\"(\w+)\"\),data=d\)", text)
    reads = re.findall(r"read\.table\(\"([^\"]+)\"", text)
    for call, pattern, found in (("mixed-model", r"lmer[\w.]*\(", models),
                                 ("read.table", r"read\.table\(", reads)):
        written = len(re.findall(pattern, text))
        if written != len(found):
            raise ValueError(f"a script has {written} {call} calls and {len(found)} were read")

    def words(part):
        return set(re.findall(r"[A-Za-z_.][\w.]*", part)) - {"cbind"}

    groups = [set(re.findall(r"\(1\|(\w+)\)", right)) for _, right, *_ in models]
    return {
        "reads": sorted(set(reads)),
        "models": len(models),
        "responses": sorted({left for left, *_ in models}),
        "response_variables": sorted(set().union(*(words(left) for left, *_ in models))),
        "fixed_terms": sorted(set().union(*(
            words(re.sub(r"\(1\|\w+\)", "", right)) for _, right, *_ in models))),
        "random_terms": sorted(set().union(*groups)),
        "random_terms_in_every_model": sorted(set.intersection(*groups)) if groups else [],
        "family": sorted({f"{family} {link}" for *_, family, link in models}),
    }


def script_names_key(script, table, header):
    """The script reads this table, knows every variable and groups rows by the key."""
    known = {r_name(name) for name in header}
    used = set(script["response_variables"] + script["fixed_terms"] + script["random_terms"])
    stray = set(script["response_variables"]) - {r_name(n) for n in OUTCOME + COVARIATE}
    if stray:
        raise ValueError(f"a script uses {sorted(stray)} as a response. Sort the columns again")
    return (script["reads"] == [table] and bool(script["models"]) and used <= known
            and r_name(KEY) in script["random_terms_in_every_model"])


def matched_rows_agree(first, second):
    """No trial that both tables hold has another set or treatment in one of them.

    Rows are matched on the design columns that condition 7 does not test. Where the
    tables hold different numbers of rows for one match, those rows cannot be matched.
    """
    def by_trial(rows):
        found = {}
        for row in rows:
            trial = tuple(row.get(name) for name in (DAY, SPECIMEN, BIRDS))
            found.setdefault(trial, Counter())[row.get(KEY), row.get(TREATMENT)] += 1
        return found

    one, other = by_trial(first), by_trial(second)
    return all(one[trial] == other[trial] for trial in one.keys() & other.keys()
               if sum(one[trial].values()) == sum(other[trial].values()))


def verdict(tables, scripts_name_key, designs):
    """Go only if every condition of the plan holds in both tables."""
    failed = [f"{name}: {condition}" for name, report in sorted(tables.items())
              for condition in CONDITIONS if not report["checks"][condition]]
    failed += [f"{name}: no script uses the key as the term for call set"
               for name, found in sorted(scripts_name_key.items()) if not found]
    first, second = designs
    same_rows = first == second
    same_cells = Counter((row.get(KEY), row.get(TREATMENT)) for row in first) == \
        Counter((row.get(KEY), row.get(TREATMENT)) for row in second)
    if not same_cells:
        failed.append("the two tables assign sets and treatments differently")
    same_trials = matched_rows_agree(first, second)
    if not same_trials:
        failed.append("the two tables give one trial different sets or treatments")
    return {"go": not failed, "failed": failed,
            "tables_agree": {"row_by_row_on_design_columns": same_rows,
                             "matched_rows": same_trials,
                             "set_by_treatment": same_cells},
            "never": "a random split of the 64 rows, sets guessed from row order, "
                     "sets inferred from outcomes or flock size"}


def run(contents):
    """contents maps each of the four file names to its bytes."""
    tables, designs, names_key, scripts = {}, [], {}, {}
    for table, script_name in TABLES.items():
        header, rows, empty = read_table(contents[table].decode("ascii"))
        script = read_script(contents[script_name].decode("ascii"))
        tables[table] = audit(header, rows, empty)
        scripts[script_name] = script
        names_key[table] = KEY in header and script_names_key(script, table, header)
        designs.append(rows)
    return {"tables": tables, "scripts": scripts,
            "treatment_labels": {k: {"order": v[0], "speakers": v[1]}
                                 for k, v in TREATMENTS.items()},
            "verdict": verdict(tables, names_key, designs)}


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
    parser.add_argument("folder", type=Path, help="directory holding the four S06 files")
    args = parser.parse_args()
    try:
        contents, files = {}, []
        for name, (size, md5, sha256) in INPUTS.items():
            data = (args.folder / name).read_bytes()
            found = (len(data), hashlib.md5(data, usedforsecurity=False).hexdigest(),
                     hashlib.sha256(data).hexdigest())
            if found != (size, md5, sha256):
                raise ValueError(f"{name} is not the pinned S06 version")
            contents[name] = data
            files.append({"name": name, "bytes": size, "md5": md5, "sha256": sha256})
        report = {**RECORD, "files": files, **run(contents)}
    except (OSError, ValueError) as error:
        parser.exit(1, f"ERROR  {error}\n")
    print(dump(report))


if __name__ == "__main__":
    main()
