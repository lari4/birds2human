#!/usr/bin/env python3
"""A09, post hoc · The same audit with two trial labels added after the frozen verdict.

The frozen rule returned no-go because the tables name the trials `trial1`
and `trial2`, which the fixed label sets do not contain. This script reruns
the frozen audit with those two labels read as trial A and trial B. It
changes nothing else and does not replace the frozen verdict. That `trial1`
is the paper's trial A is an assumption: the record does not say so.

    python3 -I experiments/h01_mate_audit/post_hoc.py PATH --columns experiments/h01_mate_audit/columns.json
"""

import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import inventory  # noqa: E402

ADDED = {"A": "trial1", "B": "trial2"}


def run(directory, config, inputs=None):
    frozen = inventory.TRIAL
    inventory.TRIAL = {key: set(values) | {ADDED[key]} for key, values in frozen.items()}
    try:
        result = inventory.run_audit(directory, config, inputs=inputs)
    finally:
        inventory.TRIAL = frozen
    tables = {}
    for key, table in result.get("tables", {}).items():
        tables[key] = {name: table.get(name) for name in ("scope", "measure", "listener_sex", "data_rows", "row_unit", "cells", "stack_present", "stack")}
        tables[key]["unmapped"] = table.get("labels", {}).get("unmapped", {})
    return {
        "run": inventory.RUN,
        "post_hoc": "labels trial1 and trial2 read as trial A and trial B; everything else as frozen",
        "conditions_post_hoc": result["conditions"],
        "reading_post_hoc": result["verdict"],
        "decisive_tables": result.get("decisive_tables"),
        "count_tables": result.get("count_tables"),
        "silence_coding": result.get("silence_coding"),
        "latency_cells_absent_but_counted": result.get("latency_cells_absent_but_counted"),
        "males_complete_for_stack": result.get("males_complete_for_stack"),
        "tables": tables,
    }


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("directory", type=Path)
    parser.add_argument("--columns", type=Path, required=True)
    args = parser.parse_args(argv)
    try:
        result = run(args.directory, json.loads(args.columns.read_text(encoding="utf-8")))
    except inventory.AuditError as exc:
        print(f"STOP: {exc}", file=sys.stderr)
        return 2
    sys.stdout.write(inventory.dump(result))
    return 0


if __name__ == "__main__":
    sys.exit(main())
