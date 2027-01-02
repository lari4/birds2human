#!/usr/bin/env python3
"""A09 · What the S02 tables hold for a three-way test of H01.

Two commands, standard library only. Nothing is ranked, fitted or compared.

    inventory DIR                 member list, checksums, header names, type counts
    audit DIR --columns FILE      counts over design columns and the go/no-go verdict

The archives are read in memory and never extracted. No value of an outcome
or observed-covariate column is printed, tabulated by condition or counted by
distinct value. See PLAN.md for the frozen rule.
"""

import argparse
import csv
import hashlib
import io
import json
import math
import re
import sys
import tarfile
from pathlib import Path

RUN = "A09"
SOURCE = "S02, doi:10.5061/dryad.4g8b7, version 1"

# Byte sizes and MD5 from the Dryad file list and the Zenodo copy (record 4952970).
INPUTS = {
    "m_f_latencies_data.tar": {"bytes": 1838080, "md5": "1c21e46f28cfe70bc71069c7b37eac6c"},
    "m_f_n_calls_data.tar": {"bytes": 104448, "md5": "edee32c524c7347a12d390316cf160d6"},
    "types_of_answers_proportion_m_f.tar": {"bytes": 40960, "md5": "5586a6e56cd3e4ffd8674ea900cfcb29"},
    "stack_stack_baseline_data.tar": {"bytes": 2560, "md5": "23aee3b834dbb1a0c9fde3d71651119e"},
}

MAX_ARCHIVE_BYTES = 8 * 1024 * 1024
MAX_MEMBER_BYTES = 8 * 1024 * 1024
MAX_MEMBERS = 200
MAX_ROWS = 500_000
MAX_COLS = 200
DOC_MAX_CHARS = 20_000
PRINT_DISTINCT_MAX = 40
PRINT_VALUE_MAX_CHARS = 40

MISSING = {"", "NA", "NaN", "nan", "N/A", "#N/A", "NULL", "null"}
KINDS = ("design", "observed covariate", "outcome")
ROLES = ("listener", "sex", "familiarity", "call_type", "trial", "series", "order", "audience", "stimulus")
SCOPES = ("whole", "first30", "last30", "other")
MEASURES = ("latency", "n_answers", "answer_types", "baseline", "other")
LISTENER_SEX = ("male", "female", "column", "unknown")

# Frozen label sets, lower case after trimming. From the Methods: "mate" (m),
# "familiar" (f), "unfamiliar" (uf); trial A and trial B; call type "stack".
FAMILIARITY = {
    "mate": {"m", "mate", "partner"},
    "familiar": {"f", "fam", "familiar"},
    "unfamiliar": {"uf", "u", "unf", "unfam", "unfamiliar"},
}
TRIAL = {"A": {"a", "trial a", "triala", "trial_a", "1", "t1"}, "B": {"b", "trial b", "trialb", "trial_b", "2", "t2"}}
SEX = {"male": {"m", "male", "males"}, "female": {"f", "female", "females"}}
STACK = {"stack", "stack call", "stacks", "st", "stk"}

MAX_MALES = 6          # six pairs in the Methods
MIN_COMPLETE_MALES = 5  # see PLAN.md, condition 6

CONDITIONS = (
    "1_inputs_match_pins",
    "2_whole_series_latency_table_for_males",
    "3_key_columns_present",
    "4_listeners_link_trials",
    "5_silence_identifiable",
    "6_coverage",
)


class AuditError(Exception):
    """A stop that the plan names: the run ends without a verdict."""


def is_number(text):
    try:
        return math.isfinite(float(text))
    except ValueError:
        return False


def is_zero(text):
    try:
        return float(text) == 0.0
    except ValueError:
        return False


def norm(text):
    return re.sub(r"\s+", " ", text.strip().lower())


def read_archive(raw, name):
    """Return the regular members of a plain tar as dicts, read in memory."""
    if len(raw) > MAX_ARCHIVE_BYTES:
        raise AuditError(f"{name}: archive larger than the cap")
    try:
        tar = tarfile.open(fileobj=io.BytesIO(raw), mode="r:")
    except tarfile.TarError as exc:
        raise AuditError(f"{name}: not a plain tar archive ({type(exc).__name__})")
    members = []
    with tar:
        infos = tar.getmembers()
        if len(infos) > MAX_MEMBERS:
            raise AuditError(f"{name}: more members than the cap")
        for info in infos:
            path = info.name
            if path.startswith("/") or ".." in Path(path).parts:
                raise AuditError(f"{name}: unsafe member path")
            if info.isdir():
                continue
            if not info.isfile():
                raise AuditError(f"{name}: member that is not a regular file or directory")
            if info.size > MAX_MEMBER_BYTES:
                raise AuditError(f"{name}: member larger than the cap")
            data = tar.extractfile(info).read()
            members.append({"path": path, "bytes": len(data), "sha256": hashlib.sha256(data).hexdigest(), "data": data})
    return members


def sniff(member):
    """Classify a member without interpreting it."""
    base = Path(member["path"]).name
    data = member["data"]
    if base.startswith("._") or base == ".DS_Store":
        return "system file"
    if data[:4] == b"PK\x03\x04":
        return "zip container"
    if data[:2] == b"\x1f\x8b":
        return "gzip"
    if data[:4] == b"%PDF":
        return "pdf"
    if data[:3] in (b"RDX", b"RDA") or data[:5] == b"RDS\n":
        return "R data"
    if b"\x00" in data:
        return "binary"
    return "text"


def decode(data):
    for encoding in ("utf-8-sig", "latin-1"):
        try:
            return data.decode(encoding)
        except UnicodeDecodeError:
            continue
    raise AuditError("text member could not be decoded")


def _split(lines, delimiter):
    if delimiter == " ":
        return [row for row in csv.reader([line.strip() for line in lines], delimiter=" ", skipinitialspace=True)]
    return [row for row in csv.reader(lines, delimiter=delimiter)]


def parse_table(text):
    """Parse delimited text. Returns None if no delimiter gives a regular table."""
    lines = [line for line in text.splitlines() if line.strip()]
    if len(lines) < 2:
        return None
    if len(lines) - 1 > MAX_ROWS:
        raise AuditError("table has more rows than the cap")
    best = None
    for delimiter in ("\t", ",", ";", " "):
        rows = _split(lines, delimiter)
        width = len(rows[1])
        if width < 2 or any(len(row) != width for row in rows[1:]):
            continue
        if len(rows[0]) not in (width, width - 1):
            continue
        if best is None or width > len(best[1][1]):
            best = (delimiter, rows)
    if best is None:
        return None
    delimiter, rows = best
    width = len(rows[1])
    if width > MAX_COLS:
        raise AuditError("table has more columns than the cap")
    first = [cell.strip() for cell in rows[0]]
    flags = []
    row_names = len(first) == width - 1
    if row_names:
        first = ["(row names)"] + first
        flags.append("header is one field short: the first data column holds unnamed row names")
    elif first[0] == "" and all(first[1:]):
        row_names = True
        first[0] = "(row names)"
        flags.append("the first header cell is empty: the first column holds unnamed row names")
    header_ok = (
        all(cell and not is_number(cell) for cell in first)
        and len(set(first)) == len(first)
    )
    if not header_ok:
        flags.append("header not identifiable")
    body = [[cell.strip() for cell in row] for row in rows[1:]]
    return {
        "delimiter": {"\t": "tab", ",": "comma", ";": "semicolon", " ": "whitespace"}[delimiter],
        "header": first if header_ok else None,
        "rows": body,
        "width": width,
        "flags": flags,
        "row_names": row_names,
    }


def load(directory, inputs):
    """Read the pinned archives. Returns (files, problems, members by archive)."""
    files, problems, archives = {}, [], {}
    directory = Path(directory)
    for name in sorted(inputs):
        path = directory / name
        if not path.is_file():
            raise AuditError(f"missing input {name}")
        raw = path.read_bytes()
        md5 = hashlib.md5(raw).hexdigest()
        files[name] = {"bytes": len(raw), "md5": md5, "sha256": hashlib.sha256(raw).hexdigest()}
        if len(raw) != inputs[name]["bytes"] or md5 != inputs[name]["md5"]:
            problems.append(name)
            continue
        archives[name] = read_archive(raw, name)
    return files, problems, archives


def table_key(archive, member):
    return f"{archive}::{member['path']}"


def run_inventory(directory, inputs=None):
    inputs = INPUTS if inputs is None else inputs
    files, problems, archives = load(directory, inputs)
    if problems:
        raise AuditError("input does not match the pinned size and MD5: " + ", ".join(problems))
    out = {"run": RUN, "source": SOURCE, "command": "inventory", "files": files, "members": []}
    for name, members in archives.items():
        for member in members:
            kind = sniff(member)
            entry = {"table": table_key(name, member), "bytes": member["bytes"], "sha256": member["sha256"], "kind": kind}
            if kind == "text":
                text = decode(member["data"])
                table = parse_table(text)
                base = Path(member["path"]).name.lower()
                if table is None:
                    entry["kind"] = "text, not a regular table"
                    if ("readme" in base or base.endswith(".md")) and len(text) <= DOC_MAX_CHARS:
                        entry["documentation"] = text
                else:
                    entry["kind"] = "table"
                    entry["delimiter"] = table["delimiter"]
                    entry["data_rows"] = len(table["rows"])
                    entry["flags"] = table["flags"]
                    names = table["header"] or [f"(column {i + 1})" for i in range(table["width"])]
                    columns = []
                    for index, column in enumerate(names):
                        cells = [row[index] for row in table["rows"]]
                        missing = sum(cell in MISSING for cell in cells)
                        numeric = sum(cell not in MISSING and is_number(cell) for cell in cells)
                        columns.append({"name": column, "numeric": numeric, "text": len(cells) - missing - numeric, "missing": missing})
                    entry["columns"] = columns
            out["members"].append(entry)
    return out


def validate_config(config, files, tables):
    for name, pin in config.get("files", {}).items():
        seen = files.get(name)
        if seen is None or seen["bytes"] != pin.get("bytes") or seen["sha256"] != pin.get("sha256"):
            raise AuditError(f"{name}: size or SHA-256 differs from the columns file")
    if set(config.get("files", {})) != set(files):
        raise AuditError("the columns file does not pin every input archive")
    configured = config.get("tables", {})
    if set(configured) != set(tables):
        missing = sorted(set(tables) - set(configured))
        extra = sorted(set(configured) - set(tables))
        raise AuditError(f"tables not classified: {missing}; tables not in the archives: {extra}")
    for key, spec in configured.items():
        table = tables[key]
        if table["header"] is None:
            if spec.get("columns") is not None or spec.get("roles") is not None:
                raise AuditError(f"{key}: header not identifiable, so columns and roles must be null")
            continue
        if spec.get("scope") not in SCOPES or spec.get("measure") not in MEASURES or spec.get("listener_sex") not in LISTENER_SEX:
            raise AuditError(f"{key}: scope, measure or listener_sex is not one of the allowed values")
        columns = spec.get("columns", {})
        expected = set(table["header"])
        if table["row_names"]:
            expected.discard("(row names)")
        if set(columns) != expected:
            raise AuditError(f"{key}: the classified columns differ from the header")
        if any(kind not in KINDS for kind in columns.values()):
            raise AuditError(f"{key}: a column kind is not one of {KINDS}")
        roles = spec.get("roles", {})
        if set(roles) != set(ROLES):
            raise AuditError(f"{key}: roles must name exactly {ROLES}")
        for role, column in roles.items():
            if column is not None and columns.get(column) != "design":
                raise AuditError(f"{key}: role {role} names a column that is not a design column")
        if (spec["listener_sex"] == "column") != (roles["sex"] is not None):
            raise AuditError(f"{key}: listener_sex 'column' needs a sex role, and only then")


def canonical(value, sets):
    value = norm(value)
    for label, accepted in sets.items():
        if value in accepted:
            return label
    return None


def audit_table(key, table, spec):
    """Counts over design columns of one table. Outcomes: missing and zero counts only."""
    header, rows = table["header"], table["rows"]
    index = {name: i for i, name in enumerate(header)}
    report = {"scope": spec["scope"], "measure": spec["measure"], "listener_sex": spec["listener_sex"], "data_rows": len(rows), "columns": []}
    for name in header:
        if name == "(row names)":
            continue
        kind = spec["columns"][name]
        cells = [row[index[name]] for row in rows]
        entry = {"name": name, "kind": kind, "missing": sum(cell in MISSING for cell in cells)}
        if kind == "design":
            distinct = sorted({cell for cell in cells if cell not in MISSING})
            entry["distinct"] = len(distinct)
            if len(distinct) <= PRINT_DISTINCT_MAX and all(len(value) <= PRINT_VALUE_MAX_CHARS for value in distinct):
                entry["values"] = distinct
        else:
            entry["zeros"] = sum(cell not in MISSING and is_zero(cell) for cell in cells)
        report["columns"].append(entry)

    roles = spec["roles"]
    report["roles"] = roles
    needed = ("listener", "familiarity", "call_type", "trial")
    report["long_layout"] = all(roles[role] is not None for role in needed)
    report["labels"] = {}
    cells = None
    if report["long_layout"]:
        unmapped = {"familiarity": set(), "trial": set(), "sex": set()}
        cells = set()
        rows_per_cell = {}
        for row in rows:
            raw = {role: row[index[roles[role]]] for role in needed}
            if any(value in MISSING for value in raw.values()):
                continue
            familiarity = canonical(raw["familiarity"], FAMILIARITY)
            trial = canonical(raw["trial"], TRIAL)
            if familiarity is None:
                unmapped["familiarity"].add(raw["familiarity"])
            if trial is None:
                unmapped["trial"].add(raw["trial"])
            sex = spec["listener_sex"]
            if sex == "column":
                sex = canonical(row[index[roles["sex"]]], SEX)
                if sex is None:
                    unmapped["sex"].add(row[index[roles["sex"]]])
            if familiarity is None or trial is None or sex is None:
                continue
            call = "stack" if norm(raw["call_type"]) in STACK else "other:" + norm(raw["call_type"])
            cell = (sex, raw["listener"], trial, call, familiarity)
            cells.add(cell)
            rows_per_cell[cell] = rows_per_cell.get(cell, 0) + 1
        report["labels"]["unmapped"] = {role: sorted(values)[:PRINT_DISTINCT_MAX] for role, values in unmapped.items() if values}
        report["cells"] = len(cells)
        report["row_unit"] = (
            "no mapped cell" if not cells
            else "one row per listener, trial, call type and familiarity" if max(rows_per_cell.values()) == 1
            else "several rows per listener, trial, call type and familiarity"
        )
        report["stack_present"] = any(cell[3] == "stack" for cell in cells)
        report["stack"] = {sex: coverage(cells, sex) for sex in ("male", "female")}
    return report, cells


def coverage(cells, sex):
    """Listeners with all three familiarity categories for stack calls, by trial. Cell presence only."""
    listeners = sorted({cell[1] for cell in cells if cell[0] == sex})
    complete = {}
    for trial in ("A", "B"):
        complete[trial] = sorted(
            listener for listener in listeners
            if all((sex, listener, trial, "stack", level) in cells for level in FAMILIARITY)
        )
    in_trial = {trial: sorted({cell[1] for cell in cells if cell[0] == sex and cell[2] == trial}) for trial in ("A", "B")}
    return {
        "listeners": len(listeners),
        "listeners_in_trial_A": len(in_trial["A"]),
        "listeners_in_trial_B": len(in_trial["B"]),
        "listeners_in_both_trials": len(set(in_trial["A"]) & set(in_trial["B"])),
        "complete_trial_A": len(complete["A"]),
        "complete_trial_B": len(complete["B"]),
        "complete_both": len(set(complete["A"]) & set(complete["B"])),
    }


def run_audit(directory, config, inputs=None):
    inputs = INPUTS if inputs is None else inputs
    files, problems, archives = load(directory, inputs)
    status = {name: "not_checked" for name in CONDITIONS}
    out = {"run": RUN, "source": SOURCE, "command": "audit", "files": files}
    if problems:
        status["1_inputs_match_pins"] = "fail"
        out.update({"conditions": status, "verdict": "no-go", "reason": "input differs from the pinned size and MD5: " + ", ".join(problems)})
        return out
    status["1_inputs_match_pins"] = "pass"

    tables, other = {}, []
    for name, members in archives.items():
        for member in members:
            key = table_key(name, member)
            table = parse_table(decode(member["data"])) if sniff(member) == "text" else None
            if table is None:
                other.append({"table": key, "kind": sniff(member), "bytes": member["bytes"]})
            else:
                tables[key] = table
    validate_config(config, files, tables)
    out["members_not_tables"] = other

    reports, cellsets = {}, {}
    for key in sorted(tables):
        if tables[key]["header"] is None:
            reports[key] = {"not_read": "header not identifiable", "measure": "other", "scope": "other", "data_rows": len(tables[key]["rows"])}
            cellsets[key] = None
            continue
        reports[key], cellsets[key] = audit_table(key, tables[key], config["tables"][key])
    out["tables"] = reports

    def for_males(key):
        return config["tables"][key].get("listener_sex") in ("male", "column")

    def males(cellset):
        return {cell for cell in cellset if cell[0] == "male"}

    decisive = [k for k in reports if reports[k]["measure"] == "latency" and reports[k]["scope"] == "whole" and for_males(k)]
    counts = [k for k in reports if reports[k]["measure"] == "n_answers" and reports[k]["scope"] == "whole" and for_males(k)]
    out["decisive_tables"] = decisive
    out["count_tables"] = counts

    # 2. exactly one whole-series latency table for male listeners
    status["2_whole_series_latency_table_for_males"] = "pass" if len(decisive) == 1 else "fail"
    if len(decisive) == 1:
        key = decisive[0]
        report, cells = reports[key], cellsets[key]
        male = report.get("stack", {}).get("male")
        labels_ok = report["long_layout"] and not report["labels"].get("unmapped")
        # 3. listener, familiarity, call type and trial columns with documented labels and stack present
        status["3_key_columns_present"] = "pass" if labels_ok and report.get("stack_present") and male and male["listeners"] > 0 else "fail"
        if status["3_key_columns_present"] == "pass":
            # 4. the same males appear in both trials, and no more males than the Methods report
            linked = male["listeners_in_both_trials"] > 0 and male["listeners"] <= MAX_MALES
            status["4_listeners_link_trials"] = "pass" if linked else "fail"
            # 5. a missing latency cell can be told from a series that was not presented
            explicit = report["row_unit"].startswith("one row") and any(
                c["kind"] != "design" and c["missing"] > 0 for c in report["columns"]
            )
            by_counts = False
            if len(counts) == 1 and reports[counts[0]]["long_layout"] and not reports[counts[0]]["labels"].get("unmapped"):
                by_counts = males(cells) <= males(cellsets[counts[0]])
                out["latency_cells_absent_but_counted"] = len(males(cellsets[counts[0]]) - males(cells))
            status["5_silence_identifiable"] = "pass" if explicit or by_counts else "fail"
            out["silence_coding"] = (
                "explicit missing latency in a one-row-per-series table" if explicit
                else "latency cell absent while the answer-count table has the series" if by_counts
                else "not identifiable"
            )
            # 6. enough males with all three categories for stack calls in trial A
            status["6_coverage"] = "pass" if male["complete_trial_A"] >= MIN_COMPLETE_MALES else "fail"
            out["males_complete_for_stack"] = {k: male[k] for k in ("complete_trial_A", "complete_trial_B", "complete_both")}
    out["conditions"] = status
    out["verdict"] = "go" if all(value == "pass" for value in status.values()) else "no-go"
    return out


def dump(value):
    return json.dumps(value, ensure_ascii=False, indent=2, sort_keys=True) + "\n"


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = parser.add_subparsers(dest="command", required=True)
    one = sub.add_parser("inventory")
    one.add_argument("directory", type=Path)
    two = sub.add_parser("audit")
    two.add_argument("directory", type=Path)
    two.add_argument("--columns", type=Path, required=True)
    args = parser.parse_args(argv)
    try:
        if args.command == "inventory":
            result = run_inventory(args.directory)
        else:
            result = run_audit(args.directory, json.loads(args.columns.read_text(encoding="utf-8")))
    except AuditError as exc:
        print(f"STOP: {exc}", file=sys.stderr)
        return 2
    sys.stdout.write(dump(result))
    return 0


if __name__ == "__main__":
    sys.exit(main())
