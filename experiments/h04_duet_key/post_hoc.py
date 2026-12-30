"""Post hoc design-column summary for A08, added after the frozen no-go verdict.

Reads design columns only through the frozen `inventory._read_design_rows`
reader, after verifying the workbook against `columns.json`. Outcome cells are
never kept, printed, counted by treatment, or summarized.

Descriptive only: the frozen verdict in reference.json stays unchanged.
"""

import argparse
from collections import Counter, defaultdict
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from experiments.h04_duet_key import inventory  # noqa: E402


def run_post_hoc(raw, file_name, config):
    """Inspect pair-level structure using design columns only via inventory._read_design_rows."""
    cfg = inventory.validate_columns_config(config)
    wb = inventory.open_xlsx(raw)

    if wb["bytes"] != cfg["file_bytes"] or wb["sha256"] != cfg["file_sha256"]:
        raise ValueError(
            f"file mismatch: got {wb['bytes']} bytes / {wb['sha256']}, "
            f"expected {cfg['file_bytes']} bytes / {cfg['file_sha256']}"
        )

    inspected = [
        (name, *inventory.inspect_sheet_headers(name, member, data, wb["shared_strings"]))
        for name, member, data in wb["sheets"]
    ]
    sheet_meta = [meta for _, meta, _ in inspected]
    active_cols_by_name = {name: cols for name, _, cols in inspected}
    sheet_by_name = {name: (member, data) for name, member, data in wb["sheets"]}
    meta_by_name = {m["name"]: m for m in sheet_meta}

    trial_name = cfg["trial_sheet"]
    if trial_name not in sheet_by_name:
        raise ValueError(f"trial_sheet {trial_name!r} not found in workbook")

    trial_meta = meta_by_name[trial_name]
    if not trial_meta["header_identifiable"]:
        raise ValueError(f"header not identifiable in {trial_name!r}")

    header = trial_meta["header"]
    header_set = set(header)
    cfg_cols = cfg["columns"]
    unclassified = [col for col in header if col not in cfg_cols]
    if unclassified:
        raise ValueError(f"unclassified columns in {trial_name!r}: {unclassified}")
    extra = [col for col in cfg_cols if col not in header_set]
    if extra:
        raise ValueError(f"columns.json names columns not in {trial_name!r}: {extra}")

    roles = cfg["roles"]
    pair_col = roles["unit_key"]
    trt_col = roles["treatment"]
    if pair_col is None or trt_col is None:
        raise ValueError("columns.json must assign design roles for unit_key and treatment")
    if "sex" not in cfg_cols or cfg_cols["sex"] != "design":
        raise ValueError("post_hoc requires a design column named 'sex'")

    member_name, sheet_bytes = sheet_by_name[trial_name]
    design_rows, _ = inventory._read_design_rows(
        sheet_bytes,
        member_name,
        wb["shared_strings"],
        header,
        active_cols_by_name[trial_name],
        cfg_cols,
    )

    pair_order = []
    pair_seen = set()
    pair_row_counts = Counter()
    pair_sexes = defaultdict(list)
    pair_treatments = defaultdict(set)
    rows_per_trt_by_sex = defaultdict(Counter)
    raw_pair_sequence = []
    pair_sequence_by_sex = defaultdict(list)
    empty_pair_rows = 0
    empty_trt_rows = 0
    empty_sex_rows = 0

    for row in design_rows:
        p_val = row[pair_col][1]
        t_val = row[trt_col][1]
        s_val = row["sex"][1]
        if not p_val:
            empty_pair_rows += 1
        else:
            raw_pair_sequence.append(p_val)
            if p_val not in pair_seen:
                pair_seen.add(p_val)
                pair_order.append(p_val)
            pair_row_counts[p_val] += 1
            if s_val:
                pair_sexes[p_val].append(s_val)
                pair_sequence_by_sex[s_val].append(p_val)
            if t_val:
                pair_treatments[p_val].add(t_val)
        if not t_val:
            empty_trt_rows += 1
        if not s_val:
            empty_sex_rows += 1
        if t_val and s_val:
            rows_per_trt_by_sex[t_val][s_val] += 1

    n_pairs = len(pair_order)
    rows_per_pair_dist = Counter(pair_row_counts.values())
    sex_set_dist = Counter(
        tuple(sorted(set(pair_sexes[p]))) for p in pair_order
    )
    sex_multiset_dist = Counter(
        tuple(sorted(pair_sexes[p])) for p in pair_order
    )

    inconsistent_trt_pairs = sorted(
        p for p in pair_order if len(pair_treatments[p]) != 1
    )
    treatment_constant_within_pair = len(inconsistent_trt_pairs) == 0 and empty_trt_rows == 0

    pairs_per_raw_treatment = Counter()
    for p in pair_order:
        if len(pair_treatments[p]) == 1:
            pairs_per_raw_treatment[next(iter(pair_treatments[p]))] += 1

    expected_1_to_n = [str(i) for i in range(1, n_pairs + 1)]
    exact_integers_1_to_n = n_pairs > 0 and set(pair_order) == set(expected_1_to_n)
    first_appearance_is_1_to_n = n_pairs > 0 and pair_order == expected_1_to_n
    first_appearance_is_running_number = inventory._is_running_row_number(pair_order)

    # Check exact row-order patterns for pair identifiers across the sheet.
    contiguous_1_to_n = (
        exact_integers_1_to_n
        and empty_pair_rows == 0
        and raw_pair_sequence
        == [p for p in expected_1_to_n for _ in range(pair_row_counts[p])]
    )
    repeated_1_to_n_blocks = (
        exact_integers_1_to_n
        and empty_pair_rows == 0
        and len(rows_per_pair_dist) == 1
        and raw_pair_sequence == expected_1_to_n * next(iter(rows_per_pair_dist))
    )
    sex_blocks_1_to_n = {
        sex: (seq == expected_1_to_n)
        for sex, seq in sorted(pair_sequence_by_sex.items())
    }
    if contiguous_1_to_n:
        row_order_pattern = "contiguous_1_to_N"
    elif repeated_1_to_n_blocks:
        row_order_pattern = "repeated_1_to_N_blocks"
    elif first_appearance_is_1_to_n:
        row_order_pattern = "first_appearance_1_to_N_noncontiguous"
    else:
        row_order_pattern = "not_in_1_to_N_row_order"

    # Descriptive assessment of plan conditions 3 to 7 with the pair as the unit.
    trt_counts_list = sorted(pairs_per_raw_treatment.values())
    cond3_six_of_24 = (
        treatment_constant_within_pair
        and empty_pair_rows == 0
        and len(pairs_per_raw_treatment) == len(inventory.CANONICAL_TREATMENTS)
        and all(c == inventory.EXPECTED_PER_TREATMENT for c in trt_counts_list)
    )
    cond3_nine_split = (
        treatment_constant_within_pair
        and empty_pair_rows == 0
        and len(pairs_per_raw_treatment) == 9
        and trt_counts_list
        == [inventory.EXPECTED_PER_VARIANT] * 6 + [inventory.EXPECTED_PER_TREATMENT] * 3
    )
    if cond3_six_of_24:
        cond3_summary = (
            f"{len(pairs_per_raw_treatment)} raw labels of "
            f"{inventory.EXPECTED_PER_TREATMENT} pairs each, constant within pair; "
            "mapping to the six Methods treatments still rests on label names and the article"
        )
    elif cond3_nine_split:
        cond3_summary = (
            "9 raw labels matching 3x24 and 6x12 pairs, constant within pair; "
            "mapping to the Methods treatments and variants rests on the article"
        )
    else:
        cond3_summary = (
            f"{len(pairs_per_raw_treatment)} raw labels with pair counts "
            f"{dict(sorted(pairs_per_raw_treatment.items()))}; does not match 6x24 or 3x24+6x12"
        )

    has_variant_col = roles["variant"] is not None
    cond4_summary = (
        "variant column present; inspect pair-level variant balance separately"
        if has_variant_col
        else "no variant column (not_identifiable; does not fail condition 4 under the plan)"
    )

    if empty_pair_rows > 0:
        cond5_status = "missing_unit_keys"
        cond5_summary = f"{empty_pair_rows} rows have an empty pair identifier"
    elif n_pairs != inventory.EXPECTED_ROWS:
        cond5_status = "unexpected_pair_count"
        cond5_summary = f"{n_pairs} distinct pairs, expected {inventory.EXPECTED_ROWS}"
    elif first_appearance_is_running_number:
        cond5_status = "running_number_only"
        if exact_integers_1_to_n:
            cond5_summary = (
                f"pair identifiers are 1..{n_pairs} in row order ({row_order_pattern}); "
                "running number only, which fails condition 5 under the plan"
            )
        else:
            cond5_summary = (
                "pair identifiers form a running sequence in row order; "
                "running number only, which fails condition 5 under the plan"
            )
    else:
        cond5_status = "non_running_pair_keys"
        cond5_summary = f"{n_pairs} distinct non-running pair identifiers"

    has_source_cols = bool(roles["source_ids"])
    cond6_summary = (
        f"source columns present: {roles['source_ids']}"
        if has_source_cols
        else "no source-recording column (not_checkable; unique exemplars rest on the Methods)"
    )

    extra_methods_cols = [
        role for role in ("starting_sex", "starting_note", "date") if roles[role] is not None
    ]
    cond7_notes = []
    if not (cond3_six_of_24 or cond3_nine_split):
        cond7_notes.append("pair-level treatments do not match 6x24 or 3x24+6x12")
    if cond5_status != "non_running_pair_keys":
        cond7_notes.append(f"condition 5 at pair level is {cond5_status}")
    if not extra_methods_cols:
        cond7_notes.append(
            "no starting_sex, starting_note or date column in the workbook to check against the Methods"
        )
    else:
        cond7_notes.append(f"additional Methods columns present: {extra_methods_cols}")

    return {
        **inventory.RECORD,
        "post_hoc": True,
        "added_after_verdict": True,
        "frozen_verdict": "no_go",
        "note": (
            "Post hoc summary of design columns only, added after the frozen no_go verdict. "
            "Descriptive only; the frozen verdict stays."
        ),
        "file": {"name": file_name, "bytes": wb["bytes"], "sha256": wb["sha256"]},
        "trial_sheet": trial_name,
        "rows": len(design_rows),
        "pair_summary": {
            "distinct_pairs": n_pairs,
            "empty_pair_rows": empty_pair_rows,
            "rows_per_pair": {
                "min": min(pair_row_counts.values()) if pair_row_counts else 0,
                "max": max(pair_row_counts.values()) if pair_row_counts else 0,
                "distribution": {
                    str(k): v for k, v in sorted(rows_per_pair_dist.items())
                },
                "all_pairs_have_two_rows": (
                    n_pairs > 0 and set(rows_per_pair_dist) == {2}
                ),
            },
            "sex_values_per_pair": {
                "empty_sex_rows": empty_sex_rows,
                "distinct_sex_sets": [list(s) for s in sorted(sex_set_dist)],
                "sex_set_counts": {
                    ",".join(s): v for s, v in sorted(sex_set_dist.items())
                },
                "sex_multiset_counts": {
                    ",".join(s): v for s, v in sorted(sex_multiset_dist.items())
                },
            },
            "treatment_constant_within_pair": treatment_constant_within_pair,
            "pairs_with_inconsistent_treatment": inconsistent_trt_pairs,
            "pair_identifiers": {
                "exact_integers_1_to_N": exact_integers_1_to_n,
                "first_appearance_order_is_1_to_N": first_appearance_is_1_to_n,
                "first_appearance_is_running_number": first_appearance_is_running_number,
                "contiguous_1_to_N": contiguous_1_to_n,
                "repeated_1_to_N_blocks": repeated_1_to_n_blocks,
                "in_1_to_N_order_within_sex": sex_blocks_1_to_n,
                "row_order_pattern": row_order_pattern,
            },
            "pairs_per_raw_treatment": dict(sorted(pairs_per_raw_treatment.items())),
            "rows_per_treatment_by_sex": {
                trt: dict(sorted(counts.items()))
                for trt, counts in sorted(rows_per_trt_by_sex.items())
            },
        },
        "pair_unit_conditions_3_to_7": {
            "descriptive_only": True,
            "condition_3_treatments": {
                "distinct_raw_labels": len(pairs_per_raw_treatment),
                "pairs_per_raw_label": dict(sorted(pairs_per_raw_treatment.items())),
                "matches_six_of_24_pairs": cond3_six_of_24,
                "matches_nine_split_layout": cond3_nine_split,
                "summary": cond3_summary,
            },
            "condition_4_split_treatment_variants": {
                "status": "present" if has_variant_col else "not_identifiable",
                "summary": cond4_summary,
            },
            "condition_5_unit_key": {
                "status": cond5_status,
                "summary": cond5_summary,
            },
            "condition_6_source_recordings": {
                "status": "present" if has_source_cols else "not_checkable",
                "summary": cond6_summary,
            },
            "condition_7_methods_consistency": {
                "starting_sex_column": roles["starting_sex"],
                "starting_note_column": roles["starting_note"],
                "date_column": roles["date"],
                "site_column": roles["site"],
                "territory_column": roles["territory"],
                "summary": "; ".join(cond7_notes),
            },
        },
    }


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("workbook", type=Path, help="path to the .xlsx workbook")
    parser.add_argument(
        "--columns",
        type=Path,
        default=Path(__file__).with_name("columns.json"),
        help="path to frozen columns.json",
    )
    args = parser.parse_args(argv)
    try:
        raw = args.workbook.read_bytes()
        config = json.loads(args.columns.read_text(encoding="utf-8"))
        report = run_post_hoc(raw, args.workbook.name, config)
    except (OSError, ValueError, json.JSONDecodeError) as error:
        parser.exit(1, f"ERROR  {error}\n")
    print(inventory.dump(report))


if __name__ == "__main__":
    main()
