"""Check which birds, recordings and sites each run has used, or summarize them."""

import argparse
import csv
from collections import defaultdict
from datetime import date
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1]
REGISTER = ROOT / "tools/recording-register.csv"
FIELDS = ("date,run,source,source_version,unit_type,unit_id,within,role,flag,"
          "alias_group,units,note").split(",")
UNIT_TYPES = ("individual", "group", "stimulus_set", "event", "recording", "session",
              "site", "park", "dataset", "aggregate")
CONTAINERS = {"group", "site", "park", "dataset"}
OUTER = {"park", "dataset"}  # where a source declares these, its sites and groups sit within them
HOMES = ({"park"}, OUTER)  # and where it declares a park, its datasets sit within a park too
DECLARED = {"sealed", "reserved", "development", "unassigned"}  # rows without a run
INSPECTED = {"development", "exploratory", "held-out", "confirmation"}  # real outcomes seen
TESTS = {"held-out", "confirmation"}
FLAG = "non-independent"
RUN_CELL = re.compile(r"\[?(\w[\w-]*)(?:[\s\]]|$)")  # an ID, alone or before a space or "]"


def read(stream):
    reader = csv.reader(stream, strict=True)  # an unclosed quote must not swallow later rows
    if next(reader, None) != FIELDS:
        raise ValueError("expected header " + ",".join(FIELDS))
    rows = []
    for cells in reader:
        if len(cells) != len(FIELDS) or any(cell != cell.strip() for cell in cells):
            raise ValueError(f"line {reader.line_num}: expected {len(FIELDS)} trimmed fields")
        row = dict(zip(FIELDS, cells), line=reader.line_num)
        row["unit"] = row["source"], row["unit_type"], row["unit_id"]
        rows.append(row)
    return rows


def known_ids(root=ROOT):
    """Source IDs from SOURCES.md and run IDs from the LOG.md tables headed Run."""
    ledger = (root / "SOURCES.md").read_text(encoding="utf-8")
    runs, head = [], None
    log = (root / "LOG.md").read_text(encoding="utf-8").splitlines()
    for number, line in enumerate(log, 1):
        cell = line.strip().split("|")[1].strip() if line.lstrip().startswith("|") else None
        if cell is None:
            head = None
        elif head is None:
            head = cell.strip("*_").lower()
        elif head == "run" and not re.fullmatch(":?-+:?", cell):  # every row but the separator
            found = RUN_CELL.match(cell)
            if not found:
                raise ValueError(f"LOG.md line {number}: no run ID can be read from {cell!r}. "
                                 "Write ID or ID · description, plain or as a link")
            runs.append(found[1])
    return set(re.findall(r"^\| (S\d+) \|", ledger, re.M)), list(dict.fromkeys(runs))


def name(unit):
    return " ".join(unit)


def faults(row, sources, runs):
    run, role, within = row["run"], row["role"], row["within"].partition(":")
    try:
        if date.fromisoformat(row["date"]).isoformat() != row["date"]:
            raise ValueError
    except ValueError:
        yield "date must be YYYY-MM-DD"
    if run and run not in runs:
        yield f"run {run} is not in LOG.md"
    if role not in (INSPECTED | {"synthetic"} if run else DECLARED):
        yield f"role {role or '(empty)'} is not allowed {'with' if run else 'without'} a run"
    if (row["source"] == "synthetic") != (role == "synthetic"):
        yield "source synthetic and role synthetic go together"
    elif role != "synthetic" and row["source"] not in sources:
        yield f"source {row['source'] or '(empty)'} is not in SOURCES.md"
    if row["unit_type"] not in UNIT_TYPES or not row["unit_id"] or not row["source_version"]:
        yield "needs source_version, unit_id and a unit_type from the vocabulary"
    if row["within"] and (within[0] not in UNIT_TYPES or not within[2]):
        yield "within must be unit_type:unit_id"
    if row["flag"] and (row["flag"] != FLAG or role != "held-out"):
        yield f"flag can only be {FLAG}, on a held-out row"
    if not re.fullmatch("[1-9][0-9]*", row["units"]):
        yield "units must be a positive whole number"
    if role == "confirmation" and not row["note"]:
        yield "a confirmation row cites its frozen plan in note"


def link(rows):
    """Resolve each unit's identity (alias group or own key) and chain of containers."""
    errors, parent, alias = [], {}, {}
    for row in rows:
        unit, where = row["unit"], f"line {row['line']}: {name(row['unit'])} "
        if row["within"]:
            kind, _, label = row["within"].partition(":")
            if parent.setdefault(unit, (unit[0], kind, label)) != (unit[0], kind, label):
                errors.append(where + "is placed within two different units")
        group = row["alias_group"]
        if group and alias.setdefault(unit, group) != group:
            errors.append(where + "is in two alias groups")
    units = {row["unit"] for row in rows}
    chains = {}
    for unit in sorted(units):
        chains[unit] = [unit]
        while chains[unit][-1] in parent:
            up = parent[chains[unit][-1]]
            if up not in units or up in chains[unit]:
                errors.append(f"{name(unit)}: container {name(up)} has no row or is circular")
                break
            chains[unit].append(up)
    members = defaultdict(set)
    for unit, group in alias.items():
        members[group].add(unit)
    errors += [f"alias group {group} links fewer than two units"
               for group in sorted(members) if len(members[group]) < 2]
    return chains, {unit: alias.get(unit, unit) for unit in units}, errors


def admits(rule):
    """Roles in which a run may use a unit that overlaps this declaration."""
    if rule["role"] == "sealed":
        return {"confirmation"} if rule["unit_type"] == "park" else TESTS
    return set() if rule["role"] == "reserved" else INSPECTED


def check(rows, sources, runs):
    """List every problem. An empty list means the registered uses are consistent."""
    errors = [f"line {row['line']}: {fault}"
              for row in rows for fault in faults(row, sources, runs)]
    first, order = {}, {}
    for position, row in enumerate(rows):
        earlier = first.setdefault((row["run"], row["unit"]), row)
        if earlier is not row:
            errors.append(f"line {row['line']}: repeats line {earlier['line']}")
        if row["run"] and order.setdefault(row["run"], (row["date"], position))[0] != row["date"]:
            errors.append(f"line {row['line']}: run {row['run']} has two dates")
    errors += [f"run {run} is in LOG.md but has no row" for run in runs if run not in order]
    chains, same, problems = link(rows)
    if errors or problems:
        return errors + problems  # the rules below need a well-formed register

    members = defaultdict(set)
    for unit, who in same.items():
        members[who].add(unit)

    def holders(unit):
        """The containers of a unit, of its aliases and of those containers, by identity."""
        found, todo = defaultdict(set), [unit]
        while todo:
            for twin in members[same[todo.pop()]]:
                for up in chains[twin][1:2]:  # the container of this label, if it has one
                    if up not in found[same[up]]:
                        found[same[up]].add(up)
                        todo.append(up)
        return dict(found)

    held = {unit: holders(unit) for unit in chains}
    parts = defaultdict(set)  # every registered unit inside an identity, at any depth
    for unit, ups in held.items():
        for who in ups:
            parts[who].add(unit)

    def touch(a, b):
        """One unit or aliases, container and content, or parts of two aliased containers."""
        if same[a] == same[b] or same[a] in held[b] or same[b] in held[a]:
            return True
        # Parts of one identity are distinct only where one of its labels holds them both.
        return any(held[a][who].isdisjoint(held[b][who]) for who in held[a].keys() & held[b].keys())

    def overlap(a, b):
        """Two units overlap when they touch, or when registered parts of them do.

        A container cannot hide what is registered inside it.
        """
        a, b = a["unit"], b["unit"]
        return any(touch(one, other) for one in {a} | parts[same[a]]
                   for other in {b} | parts[same[b]])

    def say(row, text):
        errors.append(f"line {row['line']}: {name(row['unit'])} is {row['role']} in run "
                      f"{row['run']}, but {text}")

    declared = [row for row in rows if not row["run"]]
    used = [row for row in rows if row["run"] and row["role"] in INSPECTED]
    for row in declared + used:
        home = {rule["unit"] for rule in declared
                if rule["source"] == row["source"] and rule["unit_type"] in CONTAINERS}
        for kinds in HOMES:
            home = {unit for unit in home if unit[1] in kinds} or home
        if home and not home.intersection(chains[row["unit"]]):
            kinds = sorted({unit[1] for unit in home})
            # Declaring places a unit only when its own type is one of the accepted homes.
            also = " or declare it as well" if row["unit_type"] in kinds else ""
            errors.append(f"line {row['line']}: {name(row['unit'])} is outside every declared "
                          f"{' or '.join(kinds)} of {row['source']}. Place it within one{also}")
    for row in used:
        for rule in declared:
            if row["role"] not in admits(rule) and overlap(rule, row):
                roles = " or ".join(sorted(admits(rule)))
                say(row, f"{name(rule['unit'])} is {rule['role']} (line {rule['line']}), "
                    + (f"open only to {roles}" if roles else "closed to every run"))
        for prior in used if row["role"] in TESTS else ():
            if prior is row or not overlap(prior, row):
                continue
            if prior["run"] == row["run"]:
                if prior["role"] not in TESTS:
                    say(row, f"line {prior['line']} uses it as {prior['role']} in the same run")
            elif order[prior["run"]] < order[row["run"]] and not row["flag"]:
                say(row, f"run {prior['run']} already inspected it (line {prior['line']}). "
                    + (f"Flag it {FLAG}" if row["role"] == "held-out" else "It confirms nothing"))
    return errors


def summary(rows):
    same = link(rows)[1]
    lines = ["Units per run after merging aliases. Registered counts, not proof of independence."]
    for run in dict.fromkeys(row["run"] for row in rows if row["run"]):
        mine = [row for row in rows if row["run"] == run]
        lines.append(f"{run}  {mine[0]['date']}  {', '.join(sorted({r['source'] for r in mine}))}")
        tally, count = defaultdict(dict), defaultdict(int)
        for row in mine:
            key = f"{row['role']} {row['flag']}".strip(), row["unit_type"]
            who = same[row["unit"]]
            tally[key][who] = max(tally[key].get(who, 0), int(row["units"]))
            count[key] += 1
        for (role, kind), cell in tally.items():
            lines.append(f"  {role:<26}{kind:<14}units {sum(cell.values()):<5}"
                         f"rows {count[role, kind]}")
    lines.append("Declared without a run")
    for row in rows:
        if not row["run"]:
            group = f"  alias {row['alias_group']}" if row["alias_group"] else ""
            lines.append(f"  {row['role']:<26}{name(row['unit'])}{group}")
    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="validate without the summary")
    args = parser.parse_args()
    try:
        with REGISTER.open(encoding="utf-8", newline="") as stream:
            rows = read(stream)
        errors = check(rows, *known_ids())
    except (OSError, ValueError, csv.Error) as error:
        errors = [str(error)]
    if errors:
        parser.exit(1, "".join(f"ERROR  {error}\n" for error in errors))
    print(f"PASS  {len(rows)} register rows are consistent" if args.check else summary(rows))


if __name__ == "__main__":
    main()
