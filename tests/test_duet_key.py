"""Tests for the A08 S17 workbook audit using invented workbooks built in memory."""

import contextlib
import hashlib
import io
import json
from pathlib import Path
import tempfile
import unittest
from unittest import mock
from xml.sax.saxutils import escape
from zipfile import ZipFile

from experiments.h04_duet_key import inventory

HEADER = [
    "pair_code",
    "trial_date",
    "park",
    "timing_treatment",
    "lag_variant",
    "lead_sex",
    "lead_motif",
    "exemplar_source",
    "speaker_distance_m",
    "male_initiations",
    "female_initiations",
    "pair_duets",
]

RAW_TREATMENTS = (
    ("control", "regular_normal", None),
    ("slow", "regular_slow", None),
    ("offset", "regular_offset", ("closer_start", "further_start")),
    ("one_irreg", "single_irregular", ("initiator_reg", "responder_reg")),
    ("both_irreg", "both_irregular", ("no_lag", "with_lag")),
    ("overlap", "fully_irregular", None),
)

TREATMENT_MAP = {raw: canon for raw, canon, _ in RAW_TREATMENTS}
VARIANT_MAP = {
    "regular_offset": {"closer_start": "closer_initiated", "further_start": "further_initiated"},
    "single_irregular": {"initiator_reg": "initiator_regular", "responder_reg": "responder_regular"},
    "both_irregular": {"no_lag": "without_lag", "with_lag": "with_lag"},
}

SENTINEL_NUM = 987654321
SENTINEL_TEXT = "SECRET_OUTCOME_SENTINEL_XYZ"


def _col_ref(col_idx, row_num):
    return f"{inventory._index_to_col_letters(col_idx)}{row_num}"


def build_xlsx(
    sheets,
    *,
    use_shared_strings=True,
    inline_string_cols=(),
    extra_members=None,
    sheet_doctype=None,
    workbook_doctype=False,
    date1904=False,
    external_sheet_rel=False,
):
    """Build a minimal valid .xlsx workbook in memory.

    sheets is a list of (sheet_name, rows), where rows is a list of (row_num, cells_dict)
    or a plain list of sequences. Each cell value may be:
      - None (omitted / sparse)
      - bool (boolean cell t="b")
      - int or float (numeric cell t="n")
      - tuple ("error", "#N/A") or ("formula_num", "SUM(A1:A2)", 12) or ("date_iso", "2019-10-15")
      - str (shared string or inlineStr)
    """
    shared_strings = []
    shared_index = {}

    def intern(text):
        if text not in shared_index:
            shared_index[text] = len(shared_strings)
            shared_strings.append(text)
        return shared_index[text]

    sheet_xmls = []
    for s_idx, (s_name, raw_rows) in enumerate(sheets, 1):
        row_parts = []
        for r_pos, row in enumerate(raw_rows, 1):
            if isinstance(row, tuple) and len(row) == 2 and isinstance(row[0], int) and isinstance(row[1], dict):
                r_num, cell_map = row
            else:
                r_num = r_pos
                cell_map = {c_idx: val for c_idx, val in enumerate(row)}
            c_parts = []
            for c_idx in sorted(cell_map):
                val = cell_map[c_idx]
                if val is None:
                    continue
                ref = _col_ref(c_idx, r_num)
                if isinstance(val, tuple):
                    tag = val[0]
                    if tag == "error":
                        c_parts.append(f'<c r="{ref}" t="e"><v>{escape(val[1])}</v></c>')
                    elif tag == "formula_num":
                        c_parts.append(f'<c r="{ref}"><f>{escape(val[1])}</f><v>{val[2]}</v></c>')
                    elif tag == "date_iso":
                        c_parts.append(f'<c r="{ref}" t="d"><v>{escape(val[1])}</v></c>')
                    elif tag == "empty_styled":
                        c_parts.append(f'<c r="{ref}" s="1"/>')
                    else:
                        raise ValueError(f"unknown cell spec {val!r}")
                elif isinstance(val, bool):
                    c_parts.append(f'<c r="{ref}" t="b"><v>{1 if val else 0}</v></c>')
                elif isinstance(val, (int, float)):
                    c_parts.append(f'<c r="{ref}"><v>{val}</v></c>')
                elif isinstance(val, str):
                    if not use_shared_strings or c_idx in inline_string_cols:
                        c_parts.append(
                            f'<c r="{ref}" t="inlineStr"><is><t>{escape(val)}</t></is></c>'
                        )
                    else:
                        idx = intern(val)
                        c_parts.append(f'<c r="{ref}" t="s"><v>{idx}</v></c>')
                else:
                    raise TypeError(f"unsupported test cell {val!r}")
            row_parts.append(f'<row r="{r_num}">' + "".join(c_parts) + "</row>")

        doctype = (
            '<!DOCTYPE worksheet [<!ENTITY xxe "bad">]>\n'
            if sheet_doctype == s_idx
            else ""
        )
        xml = (
            '<?xml version="1.0" encoding="UTF-8"?>\n'
            + doctype
            + '<worksheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main">'
            + "<sheetData>"
            + "".join(row_parts)
            + "</sheetData></worksheet>"
        )
        sheet_xmls.append((s_name, f"xl/worksheets/sheet{s_idx}.xml", xml.encode("utf-8")))

    wb_doctype = '<!DOCTYPE workbook [<!ENTITY e "bad">]>\n' if workbook_doctype else ""
    wb_pr = '<workbookPr date1904="1"/>' if date1904 else ""
    wb_sheets = "".join(
        f'<sheet name="{escape(s_name)}" sheetId="{i}" r:id="rId{i}"/>'
        for i, (s_name, _, _) in enumerate(sheet_xmls, 1)
    )
    wb_xml = (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        + wb_doctype
        + '<workbook xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main" '
        + 'xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships">'
        + wb_pr
        + f"<sheets>{wb_sheets}</sheets></workbook>"
    ).encode("utf-8")

    rel_items = []
    for i, (_, member, _) in enumerate(sheet_xmls, 1):
        rel_target = member[len("xl/"):]
        if external_sheet_rel and i == 1:
            rel_items.append(
                f'<Relationship Id="rId{i}" '
                'Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/worksheet" '
                'Target="https://example.invalid/sheet1.xml" TargetMode="External"/>'
            )
        else:
            rel_items.append(
                f'<Relationship Id="rId{i}" '
                'Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/worksheet" '
                f'Target="{rel_target}"/>'
            )
    if shared_strings:
        rel_items.append(
            f'<Relationship Id="rId{len(sheet_xmls) + 1}" '
            'Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/sharedStrings" '
            'Target="sharedStrings.xml"/>'
        )
    rels_xml = (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
        + "".join(rel_items)
        + "</Relationships>"
    ).encode("utf-8")

    content_types = (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">'
        '<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>'
        '<Default Extension="xml" ContentType="application/xml"/>'
        "</Types>"
    ).encode("utf-8")

    buf = io.BytesIO()
    with ZipFile(buf, "w") as zf:
        zf.writestr("[Content_Types].xml", content_types)
        zf.writestr("xl/workbook.xml", wb_xml)
        zf.writestr("xl/_rels/workbook.xml.rels", rels_xml)
        for _, member, xml_bytes in sheet_xmls:
            zf.writestr(member, xml_bytes)
        if shared_strings:
            ss_items = "".join(f"<si><t>{escape(s)}</t></si>" for s in shared_strings)
            ss_xml = (
                '<?xml version="1.0" encoding="UTF-8"?>\n'
                '<sst xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main">'
                + ss_items
                + "</sst>"
            ).encode("utf-8")
            zf.writestr("xl/sharedStrings.xml", ss_xml)
        for name, data in (extra_members or {}).items():
            zf.writestr(name, data)
    return buf.getvalue()


def make_clean_rows(outcome_value=SENTINEL_NUM, covariate_value=SENTINEL_NUM):
    """Build 144 invented trials matching every Methods constraint."""
    parks = ("ParkNorth", "ParkSouth", "ParkEast", "ParkWest")
    rows = []
    idx = 0
    for t_idx, (raw_trt, _, variants) in enumerate(RAW_TREATMENTS):
        for j in range(24):
            idx += 1
            park = parks[(idx - 1) % len(parks)]
            pair_code = f"{park}_{t_idx + 1}_{j + 1:02d}"
            day_offset = (idx - 1) % 30 + 1
            month = 10 if idx <= 72 else 11
            trial_date = f"2019-{month:02d}-{day_offset:02d}"
            variant = variants[j % 2] if variants else None
            lead_sex = "M" if j < 12 else "F"
            lead_motif = "M1" if (j % 2 == 0) else "M3"
            source_id = f"SRC_{idx:03d}"
            rows.append({
                "pair_code": pair_code,
                "trial_date": trial_date,
                "park": park,
                "timing_treatment": raw_trt,
                "lag_variant": variant,
                "lead_sex": lead_sex,
                "lead_motif": lead_motif,
                "exemplar_source": source_id,
                "speaker_distance_m": covariate_value,
                "male_initiations": outcome_value,
                "female_initiations": outcome_value,
                "pair_duets": outcome_value,
            })
    return rows


def rows_to_sheet(rows, header=HEADER):
    return [list(header)] + [[row.get(col) for col in header] for row in rows]


def make_config(raw_bytes, *, trial_sheet="Trials", columns=None, roles=None,
                treatment_map=TREATMENT_MAP, variant_map=VARIANT_MAP):
    default_cols = {
        "pair_code": "design",
        "trial_date": "design",
        "park": "design",
        "timing_treatment": "design",
        "lag_variant": "design",
        "lead_sex": "design",
        "lead_motif": "design",
        "exemplar_source": "design",
        "speaker_distance_m": "observed covariate",
        "male_initiations": "outcome",
        "female_initiations": "outcome",
        "pair_duets": "outcome",
    }
    default_roles = {
        "unit_key": "pair_code",
        "treatment": "timing_treatment",
        "variant": "lag_variant",
        "source_ids": ["exemplar_source"],
        "starting_sex": "lead_sex",
        "starting_note": "lead_motif",
        "date": "trial_date",
        "site": "park",
        "territory": None,
    }
    return {
        "file": {
            "name": "invented.xlsx",
            "bytes": len(raw_bytes),
            "sha256": hashlib.sha256(raw_bytes).hexdigest(),
        },
        "trial_sheet": trial_sheet,
        "columns": default_cols if columns is None else columns,
        "roles": default_roles if roles is None else roles,
        "treatment_map": treatment_map,
        "variant_map": variant_map,
    }


class CleanAndStructureTests(unittest.TestCase):
    def test_clean_144_row_design_returns_go(self):
        rows = make_clean_rows()
        doc_sheet = [
            ["Field", "Meaning"],
            ["timing_treatment", "Six acoustic timing treatments of mated pairs"],
        ]
        raw = build_xlsx(
            [("Notes", doc_sheet), ("Trials", rows_to_sheet(rows))],
            inline_string_cols=(0, 3),
        )
        hdr = inventory.run_headers(raw, "invented.xlsx")
        self.assertEqual(hdr["candidate_trial_sheets"], ["Trials"])
        self.assertEqual(hdr["documentation_sheets"], ["Notes"])
        self.assertEqual(hdr["sheets"][0]["documentation_rows"], doc_sheet)
        self.assertTrue(hdr["sheets"][1]["header_identifiable"])
        self.assertEqual(hdr["sheets"][1]["header"], HEADER)
        self.assertEqual(hdr["sheets"][1]["rows"], 145)
        self.assertEqual(hdr["sheets"][1]["columns"], len(HEADER))

        report = inventory.run_audit(raw, "invented.xlsx", make_config(raw))
        self.assertTrue(report["verdict"]["go"])
        self.assertEqual(report["verdict"]["verdict"], "go")
        self.assertEqual(report["verdict"]["holdout_unit"], "pair")
        self.assertFalse(report["verdict"]["requires_grouped_holdout"])
        self.assertEqual(report["verdict"]["failed"], [])
        self.assertTrue(all(report["checks"].values()))
        self.assertEqual(report["design_counts"]["rows"], 144)
        self.assertEqual(report["design_counts"]["source_sharing"]["independent_groups"], 144)
        self.assertIs(report["design_counts"]["source_sharing"]["matches_methods_unique_exemplar"], True)

    def test_sparse_rows_booleans_and_cached_formulas(self):
        rows = make_clean_rows()
        # Use sparse row numbering (leaving gaps), boolean design column, and cached formula outcome.
        header = HEADER + ["extra_flag"]
        sheet_rows = [(2, {c: name for c, name in enumerate(header)})]
        for idx, row in enumerate(rows):
            r_num = 5 + idx * 2
            cell_map = {c: row.get(name) for c, name in enumerate(HEADER)}
            cell_map[len(HEADER)] = (idx % 2 == 0)  # boolean cell
            cell_map[HEADER.index("pair_duets")] = ("formula_num", "SUM(J5:K5)", SENTINEL_NUM)
            if idx == 0:
                cell_map[HEADER.index("male_initiations")] = ("error", "#N/A")
            sheet_rows.append((r_num, cell_map))
        # Add a trailing styled-empty row that must be ignored.
        sheet_rows.append((500, {0: ("empty_styled",)}))

        raw = build_xlsx([("Trials", sheet_rows)])
        cfg = make_config(raw)
        cfg["columns"]["extra_flag"] = "design"
        report = inventory.run_audit(raw, "invented.xlsx", cfg)
        self.assertTrue(report["verdict"]["go"])
        self.assertEqual(report["design_counts"]["rows"], 144)
        male_col = next(c for c in report["columns"] if c["name"] == "male_initiations")
        self.assertEqual(male_col["empty"], 1)
        self.assertEqual(report["design_counts"]["other_design_columns"]["extra_flag"]["values"],
                         {"FALSE": 72, "TRUE": 72})

    def test_combined_nine_level_treatment_variant_column(self):
        rows = make_clean_rows()
        for row in rows:
            if row["lag_variant"]:
                row["timing_treatment"] = f"{row['timing_treatment']}_{row['lag_variant']}"
        header = [c for c in HEADER if c != "lag_variant"]
        raw = build_xlsx([("Trials", rows_to_sheet(rows, header))])
        tmap = {
            "control": "regular_normal",
            "slow": "regular_slow",
            "offset_closer_start": "regular_offset",
            "offset_further_start": "regular_offset",
            "one_irreg_initiator_reg": "single_irregular",
            "one_irreg_responder_reg": "single_irregular",
            "both_irreg_no_lag": "both_irregular",
            "both_irreg_with_lag": "both_irregular",
            "overlap": "fully_irregular",
        }
        vmap = {
            "regular_offset": {
                "offset_closer_start": "closer_initiated",
                "offset_further_start": "further_initiated",
            },
            "single_irregular": {
                "one_irreg_initiator_reg": "initiator_regular",
                "one_irreg_responder_reg": "responder_regular",
            },
            "both_irregular": {
                "both_irreg_no_lag": "without_lag",
                "both_irreg_with_lag": "with_lag",
            },
        }
        cfg = make_config(raw, treatment_map=tmap, variant_map=vmap)
        del cfg["columns"]["lag_variant"]
        cfg["roles"]["variant"] = "timing_treatment"
        report = inventory.run_audit(raw, "invented.xlsx", cfg)
        self.assertTrue(report["verdict"]["go"])
        self.assertEqual(report["design_counts"]["variants"]["status"], "identifiable")
        self.assertTrue(report["design_counts"]["treatments"]["combined_with_variant"])

    def test_null_treatment_map_and_missing_variant_and_source_columns(self):
        rows = make_clean_rows()
        header = [c for c in HEADER if c not in ("lag_variant", "exemplar_source")]
        raw = build_xlsx([("Trials", rows_to_sheet(rows, header))])
        cfg = make_config(raw, treatment_map=None, variant_map=None)
        del cfg["columns"]["lag_variant"]
        del cfg["columns"]["exemplar_source"]
        cfg["roles"]["variant"] = None
        cfg["roles"]["source_ids"] = []
        report = inventory.run_audit(raw, "invented.xlsx", cfg)
        self.assertTrue(report["verdict"]["go"])
        self.assertEqual(report["design_counts"]["variants"]["status"], "not_identifiable")
        self.assertEqual(report["design_counts"]["source_sharing"]["status"], "not_checkable")
        self.assertEqual(
            report["design_counts"]["treatments"]["mapping_status"],
            "unmapped_verify_against_article",
        )


class ConditionFailureTests(unittest.TestCase):
    def test_missing_treatment_level_is_no_go(self):
        rows = make_clean_rows()
        for row in rows:
            if row["timing_treatment"] == "overlap":
                row["timing_treatment"] = "control"
        raw = build_xlsx([("Trials", rows_to_sheet(rows))])
        report = inventory.run_audit(raw, "invented.xlsx", make_config(raw))
        self.assertFalse(report["verdict"]["go"])
        self.assertEqual(report["verdict"]["verdict"], "no_go")
        self.assertFalse(report["checks"]["treatments"])

    def test_unbalanced_treatments_is_no_go(self):
        rows = make_clean_rows()
        # Move one row from 'slow' to 'control' (25 and 23).
        for row in rows:
            if row["timing_treatment"] == "slow":
                row["timing_treatment"] = "control"
                break
        raw = build_xlsx([("Trials", rows_to_sheet(rows))])
        report = inventory.run_audit(raw, "invented.xlsx", make_config(raw))
        self.assertFalse(report["verdict"]["go"])
        self.assertFalse(report["checks"]["treatments"])
        self.assertEqual(report["design_counts"]["treatments"]["rows_per_raw_value"]["control"], 25)
        self.assertEqual(report["design_counts"]["treatments"]["rows_per_raw_value"]["slow"], 23)

    def test_unbalanced_variant_is_no_go(self):
        rows = make_clean_rows()
        for row in rows:
            if row["timing_treatment"] == "offset" and row["lag_variant"] == "further_start":
                row["lag_variant"] = "closer_start"
                break
        raw = build_xlsx([("Trials", rows_to_sheet(rows))])
        report = inventory.run_audit(raw, "invented.xlsx", make_config(raw))
        self.assertFalse(report["verdict"]["go"])
        self.assertTrue(report["checks"]["treatments"])
        self.assertFalse(report["checks"]["split_treatment_variants"])

    def test_repeated_pair_is_no_go(self):
        rows = make_clean_rows()
        rows[10]["pair_code"] = rows[0]["pair_code"]
        raw = build_xlsx([("Trials", rows_to_sheet(rows))])
        report = inventory.run_audit(raw, "invented.xlsx", make_config(raw))
        self.assertFalse(report["verdict"]["go"])
        self.assertFalse(report["checks"]["unit_key"])
        self.assertEqual(report["design_counts"]["unit_key"]["status"], "repeated_unit_keys")
        self.assertEqual(report["design_counts"]["unit_key"]["repeated_keys"], [rows[0]["pair_code"]])

    def test_running_number_only_key_is_no_go(self):
        for label_fn in (lambda i: i, lambda i: f"Pair_{i:03d}"):
            rows = make_clean_rows()
            for i, row in enumerate(rows, 1):
                row["pair_code"] = label_fn(i)
            raw = build_xlsx([("Trials", rows_to_sheet(rows))])
            report = inventory.run_audit(raw, "invented.xlsx", make_config(raw))
            self.assertFalse(report["verdict"]["go"])
            self.assertFalse(report["checks"]["unit_key"])
            self.assertTrue(report["design_counts"]["unit_key"]["is_running_number"])
            self.assertEqual(report["design_counts"]["unit_key"]["status"], "running_number_only")

    def test_absent_unit_key_is_no_go(self):
        rows = make_clean_rows()
        header = [c for c in HEADER if c != "pair_code"]
        raw = build_xlsx([("Trials", rows_to_sheet(rows, header))])
        cfg = make_config(raw)
        del cfg["columns"]["pair_code"]
        cfg["roles"]["unit_key"] = None
        report = inventory.run_audit(raw, "invented.xlsx", cfg)
        self.assertFalse(report["verdict"]["go"])
        self.assertFalse(report["checks"]["unit_key"])
        self.assertEqual(report["design_counts"]["unit_key"]["status"], "no_unit_key_column")

    def test_143_rows_is_no_go(self):
        rows = make_clean_rows()[:-1]
        raw = build_xlsx([("Trials", rows_to_sheet(rows))])
        report = inventory.run_audit(raw, "invented.xlsx", make_config(raw))
        self.assertFalse(report["verdict"]["go"])
        self.assertFalse(report["checks"]["row_count"])
        self.assertEqual(report["design_counts"]["rows"], 143)

    def test_numeric_first_row_header_not_identifiable(self):
        rows = make_clean_rows()
        # First non-empty row has numbers instead of text headers.
        sheet_data = [[1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12]] + [
            [row.get(col) for col in HEADER] for row in rows
        ]
        raw = build_xlsx([("Trials", sheet_data)])
        hdr = inventory.run_headers(raw, "invented.xlsx")
        sheet_info = hdr["sheets"][0]
        self.assertFalse(sheet_info["header_identifiable"])
        self.assertEqual(sheet_info["flag"], "header not identifiable")
        self.assertIsNone(sheet_info["header"])
        self.assertTrue(all(c["header"] is None for c in sheet_info["column_types"]))

        report = inventory.run_audit(raw, "invented.xlsx", make_config(raw))
        self.assertFalse(report["verdict"]["go"])
        self.assertEqual(report["verdict"]["verdict"], "no_go")
        self.assertFalse(report["checks"]["trial_sheet_and_header"])
        self.assertIsNone(report["design_counts"])

    def test_two_candidate_trial_sheets_is_no_go(self):
        rows = make_clean_rows()
        other_sheet = [["id", "val"], ["a", 1], ["b", 2]]
        raw = build_xlsx([("Trials", rows_to_sheet(rows)), ("ExtraData", other_sheet)])
        hdr = inventory.run_headers(raw, "invented.xlsx")
        self.assertEqual(hdr["candidate_trial_sheets"], ["Trials", "ExtraData"])

        report = inventory.run_audit(raw, "invented.xlsx", make_config(raw))
        self.assertFalse(report["verdict"]["go"])
        self.assertEqual(report["verdict"]["verdict"], "no_go")
        self.assertFalse(report["checks"]["trial_sheet_and_header"])

    def test_shared_source_id_produces_held_out_groups_not_silent_go(self):
        rows = make_clean_rows()
        # Two rows in different treatments share one source ID.
        rows[24]["exemplar_source"] = rows[0]["exemplar_source"]
        raw = build_xlsx([("Trials", rows_to_sheet(rows))])
        report = inventory.run_audit(raw, "invented.xlsx", make_config(raw))
        self.assertNotEqual(report["verdict"]["verdict"], "go")
        self.assertEqual(report["verdict"]["verdict"], "go_with_grouped_holdout")
        self.assertTrue(report["verdict"]["go"])
        self.assertTrue(report["verdict"]["requires_grouped_holdout"])
        self.assertEqual(report["verdict"]["holdout_unit"], "source_linked_groups")
        ss = report["design_counts"]["source_sharing"]
        self.assertEqual(ss["status"], "shared_sources")
        self.assertIs(ss["matches_methods_unique_exemplar"], False)
        self.assertEqual(ss["independent_groups"], 143)
        self.assertEqual(len(ss["multi_row_groups"]), 1)
        self.assertEqual(
            ss["multi_row_groups"][0]["units"],
            [rows[0]["pair_code"], rows[24]["pair_code"]],
        )
        self.assertEqual(
            ss["multi_row_groups"][0]["treatments"],
            ["regular_normal", "regular_slow"],
        )

    def test_shared_source_transitive_closure_and_collapse_to_no_go(self):
        # Transitive closure across two source columns links 3 rows into one group of size 3.
        rows = make_clean_rows()
        header = HEADER + ["female_source"]
        for i, row in enumerate(rows, 1):
            row["female_source"] = f"FSRC_{i:03d}"
        rows[1]["exemplar_source"] = rows[0]["exemplar_source"]  # row 0 -- row 1
        rows[2]["female_source"] = rows[1]["female_source"]      # row 1 -- row 2
        raw = build_xlsx([("Trials", rows_to_sheet(rows, header))])
        cfg = make_config(raw)
        cfg["columns"]["female_source"] = "design"
        cfg["roles"]["source_ids"] = ["exemplar_source", "female_source"]
        report = inventory.run_audit(raw, "invented.xlsx", cfg)
        ss = report["design_counts"]["source_sharing"]
        self.assertEqual(ss["independent_groups"], 142)
        self.assertEqual(len(ss["multi_row_groups"]), 1)
        self.assertEqual(ss["multi_row_groups"][0]["size"], 3)

        # Collapsing an entire treatment into one source group returns no-go.
        rows2 = make_clean_rows()
        for row in rows2:
            if row["timing_treatment"] == "control":
                row["exemplar_source"] = "ONE_SHARED_SOURCE"
        raw2 = build_xlsx([("Trials", rows_to_sheet(rows2))])
        report2 = inventory.run_audit(raw2, "invented.xlsx", make_config(raw2))
        self.assertFalse(report2["verdict"]["go"])
        self.assertEqual(report2["verdict"]["verdict"], "no_go")
        self.assertFalse(report2["checks"]["source_recordings"])
        self.assertEqual(
            report2["design_counts"]["source_sharing"]["status"],
            "shared_sources_collapse_groups",
        )
        self.assertEqual(len(report2["design_counts"]["source_sharing"]["multi_row_groups"]), 1)

    def test_blank_source_id_is_no_go(self):
        # A row without a source must not count as an independent unit.
        header = HEADER + ["female_source"]
        for blank_col in ("exemplar_source", "female_source"):
            with self.subTest(blank=blank_col):
                rows = make_clean_rows()
                for i, row in enumerate(rows, 1):
                    row["female_source"] = f"FSRC_{i:03d}"
                rows[0][blank_col] = None
                raw = build_xlsx([("Trials", rows_to_sheet(rows, header))])
                cfg = make_config(raw)
                cfg["columns"]["female_source"] = "design"
                cfg["roles"]["source_ids"] = ["exemplar_source", "female_source"]
                report = inventory.run_audit(raw, "invented.xlsx", cfg)
                self.assertEqual(report["verdict"]["verdict"], "no_go")
                self.assertFalse(report["verdict"]["go"])
                self.assertFalse(report["checks"]["source_recordings"])
                self.assertEqual(report["design_counts"]["source_sharing"]["status"], "missing_source_ids")

    def test_methods_consistency_catches_sex_note_and_date_contradictions(self):
        # Unbalanced starting sex inside one treatment.
        rows = make_clean_rows()
        rows[0]["lead_sex"] = "F"
        raw = build_xlsx([("Trials", rows_to_sheet(rows))])
        report = inventory.run_audit(raw, "invented.xlsx", make_config(raw))
        self.assertFalse(report["verdict"]["go"])
        self.assertFalse(report["checks"]["methods_consistency"])

        # Unbalanced starting note inside one treatment.
        rows_note = make_clean_rows()
        rows_note[0]["lead_motif"] = "M3"
        raw_note = build_xlsx([("Trials", rows_to_sheet(rows_note))])
        report_note = inventory.run_audit(raw_note, "invented.xlsx", make_config(raw_note))
        self.assertFalse(report_note["verdict"]["go"])
        self.assertFalse(report_note["checks"]["methods_consistency"])

        # Date outside Oct-Nov 2019 (Excel serial for 2020-05-01 = 43952).
        rows_date = make_clean_rows()
        rows_date[0]["trial_date"] = 43952
        raw_date = build_xlsx([("Trials", rows_to_sheet(rows_date))])
        report_date = inventory.run_audit(raw_date, "invented.xlsx", make_config(raw_date))
        self.assertFalse(report_date["verdict"]["go"])
        self.assertFalse(report_date["checks"]["methods_consistency"])
        self.assertEqual(report_date["design_counts"]["date"]["outside_oct_nov_2019"], ["2020-05-01"])


class SentinelAndSecurityTests(unittest.TestCase):
    def test_outcome_and_covariate_sentinels_never_appear_in_either_pass(self):
        # Test both numeric and text sentinels planted in every outcome and observed covariate cell.
        for label, cov_val, out_val in (
            ("numeric_sentinel", SENTINEL_NUM, SENTINEL_NUM),
            ("text_sentinel", SENTINEL_TEXT, SENTINEL_TEXT),
        ):
            with self.subTest(label):
                rows = make_clean_rows(outcome_value=out_val, covariate_value=cov_val)
                # Ensure sheet still has a numeric design value when sentinels are text
                # (for instance an Excel serial date for 2019-10-15 = 43753).
                if isinstance(out_val, str):
                    rows[0]["trial_date"] = 43753
                raw = build_xlsx([("Trials", rows_to_sheet(rows))])
                cfg = make_config(raw)

                hdr_json = inventory.dump(inventory.run_headers(raw, "invented.xlsx"))
                aud_json = inventory.dump(inventory.run_audit(raw, "invented.xlsx", cfg))
                needle = str(out_val)
                self.assertNotIn(needle, hdr_json)
                self.assertNotIn(needle, aud_json)

                # Also check end-to-end CLI stdout and stderr.
                with tempfile.TemporaryDirectory() as tmp:
                    wb_path = Path(tmp, "book.xlsx")
                    cfg_path = Path(tmp, "columns.json")
                    wb_path.write_bytes(raw)
                    cfg_path.write_text(json.dumps(cfg), encoding="utf-8")

                    for argv in (
                        ["headers", str(wb_path)],
                        ["audit", str(wb_path), "--columns", str(cfg_path)],
                    ):
                        out, err = io.StringIO(), io.StringIO()
                        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
                            inventory.main(argv)
                        self.assertEqual(err.getvalue(), "")
                        self.assertNotIn(needle, out.getvalue())

    def test_doctype_in_sheet_or_workbook_is_refused(self):
        rows = make_clean_rows()
        raw_sheet = build_xlsx([("Trials", rows_to_sheet(rows))], sheet_doctype=1)
        with self.assertRaisesRegex(ValueError, "DOCTYPE|ENTITY"):
            inventory.run_headers(raw_sheet, "evil.xlsx")
        with self.assertRaisesRegex(ValueError, "DOCTYPE|ENTITY"):
            inventory.run_audit(raw_sheet, "evil.xlsx", make_config(raw_sheet))

        raw_wb = build_xlsx([("Trials", rows_to_sheet(rows))], workbook_doctype=True)
        with self.assertRaisesRegex(ValueError, "DOCTYPE|ENTITY"):
            inventory.run_headers(raw_wb, "evil_wb.xlsx")

    def test_size_or_sha256_mismatch_is_refused(self):
        raw = build_xlsx([("Trials", rows_to_sheet(make_clean_rows()))])
        bad_size = make_config(raw)
        bad_size["file"]["bytes"] += 1
        with self.assertRaisesRegex(ValueError, "file mismatch"):
            inventory.run_audit(raw, "invented.xlsx", bad_size)

        bad_sha = make_config(raw)
        bad_sha["file"]["sha256"] = "0" * 64
        with self.assertRaisesRegex(ValueError, "file mismatch"):
            inventory.run_audit(raw, "invented.xlsx", bad_sha)

    def test_unclassified_unknown_and_misroled_columns_are_refused(self):
        raw = build_xlsx([("Trials", rows_to_sheet(make_clean_rows()))])

        missing_col = make_config(raw)
        del missing_col["columns"]["pair_duets"]
        with self.assertRaisesRegex(ValueError, "unclassified columns"):
            inventory.run_audit(raw, "invented.xlsx", missing_col)

        extra_col = make_config(raw)
        extra_col["columns"]["nonexistent_col"] = "outcome"
        with self.assertRaisesRegex(ValueError, "columns not in"):
            inventory.run_audit(raw, "invented.xlsx", extra_col)

        outcome_in_role = make_config(raw)
        outcome_in_role["roles"]["unit_key"] = "pair_duets"
        with self.assertRaisesRegex(ValueError, "must reference a 'design' column"):
            inventory.run_audit(raw, "invented.xlsx", outcome_in_role)

    def test_untrusted_zip_checks(self):
        with self.assertRaisesRegex(ValueError, "valid xlsx zip"):
            inventory.run_headers(b"not a zip file", "bad.xlsx")

        # Valid zip missing xl/workbook.xml.
        buf = io.BytesIO()
        with ZipFile(buf, "w") as zf:
            zf.writestr("hello.txt", "world")
        with self.assertRaisesRegex(ValueError, "not a plain xlsx"):
            inventory.run_headers(buf.getvalue(), "plain.zip")

        # Macro container refused.
        rows = make_clean_rows()
        macro = build_xlsx(
            [("Trials", rows_to_sheet(rows))],
            extra_members={"xl/vbaProject.bin": b"fake"},
        )
        with self.assertRaisesRegex(ValueError, "macro-enabled"):
            inventory.run_headers(macro, "macro.xlsm")

        # Path traversal refused.
        traversal = build_xlsx(
            [("Trials", rows_to_sheet(rows))],
            extra_members={"../escape.txt": b"nope"},
        )
        with self.assertRaisesRegex(ValueError, "unsafe zip member"):
            inventory.run_headers(traversal, "trav.xlsx")

        # External worksheet target refused.
        ext = build_xlsx([("Trials", rows_to_sheet(rows))], external_sheet_rel=True)
        with self.assertRaisesRegex(ValueError, "external sheet target"):
            inventory.run_headers(ext, "ext.xlsx")

        # Member size cap enforced.
        raw = build_xlsx([("Trials", rows_to_sheet(rows))])
        with mock.patch.object(inventory, "MAX_MEMBER_BYTES", 100):
            with self.assertRaisesRegex(ValueError, "exceeds 100 byte cap"):
                inventory.run_headers(raw, "big.xlsx")

    def test_example_columns_json_is_valid(self):
        example_path = Path(inventory.__file__).with_name("columns.example.json")
        cfg = json.loads(example_path.read_text(encoding="utf-8"))
        validated = inventory.validate_columns_config(cfg)
        self.assertEqual(validated["trial_sheet"], "Trials")
        self.assertEqual(validated["roles"]["unit_key"], "pair_code")

    def test_leading_blank_column_is_handled_cleanly(self):
        rows = make_clean_rows()
        # Start the table at column B (index 1), leaving column A completely empty.
        shifted = [(2, {c + 1: name for c, name in enumerate(HEADER)})]
        for idx, row in enumerate(rows, 3):
            shifted.append((idx, {c + 1: row.get(name) for c, name in enumerate(HEADER)}))
        raw = build_xlsx([("Trials", shifted)])
        hdr = inventory.run_headers(raw, "shifted.xlsx")
        self.assertTrue(hdr["sheets"][0]["header_identifiable"])
        self.assertEqual(hdr["sheets"][0]["column_types"][0]["column"], "B")
        report = inventory.run_audit(raw, "shifted.xlsx", make_config(raw))
        self.assertTrue(report["verdict"]["go"])
        self.assertEqual(report["design_counts"]["rows"], 144)


class ReviewerAddedTests(unittest.TestCase):
    """Added in review before the freeze, after two deliberate breaks of the script went unnoticed."""

    def test_outcome_and_covariate_values_are_never_stored(self):
        from unittest import mock
        raw = build_xlsx([("Trials", rows_to_sheet(make_clean_rows()))])
        cfg = make_config(raw)
        kept = {name for name, kind in cfg["columns"].items() if kind == "design"}
        with mock.patch.object(inventory, "_read_design_rows", wraps=inventory._read_design_rows) as spy:
            inventory.run_audit(raw, "invented.xlsx", cfg)
        # Call the reader again with the arguments the audit gave it and look at what it keeps.
        rows, _ = inventory._read_design_rows(*spy.call_args.args, **spy.call_args.kwargs)
        self.assertEqual(len(rows), 144)
        for row in rows:
            self.assertEqual(set(row), kept)
            self.assertNotIn(str(SENTINEL_NUM), repr(row))

    def test_fewer_than_twelve_source_groups_is_no_go(self):
        for groups, expected in ((11, "no_go"), (12, "go_with_grouped_holdout")):
            with self.subTest(groups=groups):
                rows = make_clean_rows()
                for i, row in enumerate(rows):
                    row["exemplar_source"] = f"SHARED_{i % groups:02d}"
                raw = build_xlsx([("Trials", rows_to_sheet(rows))])
                report = inventory.run_audit(raw, "invented.xlsx", make_config(raw))
                self.assertEqual(report["design_counts"]["source_sharing"]["independent_groups"], groups)
                self.assertEqual(report["verdict"]["verdict"], expected)


class PostHocTwoRowsPerPairTests(unittest.TestCase):
    """Tests for experiments/h04_duet_key/post_hoc.py on invented two-rows-per-pair workbooks."""

    def _build_two_row_workbook(
        self,
        *,
        layout="repeated_blocks",
        pair_label_fn=lambda i: i,
        outcome_val=SENTINEL_NUM,
        inconsistent_pair=None,
    ):
        header = ["treatment", "pair", "sex", "duet/pair", "song/individual"]
        raw_labels = [raw for raw, _, _ in RAW_TREATMENTS]
        pairs = []
        idx = 0
        for trt in raw_labels:
            for _ in range(24):
                idx += 1
                pairs.append((trt, pair_label_fn(idx)))

        sheet_rows = [header]
        if layout == "repeated_blocks":
            for sex in ("male", "female"):
                for p_idx, (trt, pid) in enumerate(pairs, 1):
                    row_trt = "other_trt" if (inconsistent_pair == p_idx and sex == "female") else trt
                    duet_cell = outcome_val if sex == "male" else None
                    sheet_rows.append([row_trt, pid, sex, duet_cell, outcome_val])
        elif layout == "contiguous":
            for p_idx, (trt, pid) in enumerate(pairs, 1):
                sheet_rows.append([trt, pid, "male", outcome_val, outcome_val])
                row_trt = "other_trt" if inconsistent_pair == p_idx else trt
                sheet_rows.append([row_trt, pid, "female", None, outcome_val])
        else:
            raise ValueError(layout)

        raw = build_xlsx([("DatasetS1", sheet_rows)])
        cfg = {
            "file": {
                "name": "invented_two_rows.xlsx",
                "bytes": len(raw),
                "sha256": hashlib.sha256(raw).hexdigest(),
            },
            "trial_sheet": "DatasetS1",
            "columns": {
                "treatment": "design",
                "pair": "design",
                "sex": "design",
                "duet/pair": "outcome",
                "song/individual": "outcome",
            },
            "roles": {
                "unit_key": "pair",
                "treatment": "treatment",
                "variant": None,
                "source_ids": [],
                "starting_sex": None,
                "starting_note": None,
                "date": None,
                "site": None,
                "territory": None,
            },
            "treatment_map": None,
            "variant_map": None,
        }
        return raw, cfg

    def test_post_hoc_two_rows_per_pair_and_sentinel_exclusion(self):
        from experiments.h04_duet_key import post_hoc

        for label, sentinel in (("numeric", SENTINEL_NUM), ("text", SENTINEL_TEXT)):
            with self.subTest(label):
                raw, cfg = self._build_two_row_workbook(
                    layout="repeated_blocks",
                    outcome_val=sentinel,
                )
                with mock.patch.object(
                    inventory, "_read_design_rows", wraps=inventory._read_design_rows
                ) as spy:
                    report = post_hoc.run_post_hoc(raw, "invented_two_rows.xlsx", cfg)
                self.assertEqual(spy.call_count, 1)

                self.assertTrue(report["post_hoc"])
                self.assertTrue(report["added_after_verdict"])
                self.assertEqual(report["frozen_verdict"], "no_go")
                self.assertEqual(report["rows"], 288)

                ps = report["pair_summary"]
                self.assertEqual(ps["distinct_pairs"], 144)
                self.assertEqual(ps["rows_per_pair"]["distribution"], {"2": 144})
                self.assertTrue(ps["rows_per_pair"]["all_pairs_have_two_rows"])
                self.assertEqual(ps["sex_values_per_pair"]["sex_set_counts"], {"female,male": 144})
                self.assertTrue(ps["treatment_constant_within_pair"])
                self.assertTrue(ps["pair_identifiers"]["exact_integers_1_to_N"])
                self.assertTrue(ps["pair_identifiers"]["first_appearance_order_is_1_to_N"])
                self.assertTrue(ps["pair_identifiers"]["first_appearance_is_running_number"])
                self.assertTrue(ps["pair_identifiers"]["repeated_1_to_N_blocks"])
                self.assertFalse(ps["pair_identifiers"]["contiguous_1_to_N"])
                self.assertEqual(ps["pair_identifiers"]["row_order_pattern"], "repeated_1_to_N_blocks")
                self.assertEqual(len(ps["pairs_per_raw_treatment"]), 6)
                self.assertTrue(all(v == 24 for v in ps["pairs_per_raw_treatment"].values()))
                for counts in ps["rows_per_treatment_by_sex"].values():
                    self.assertEqual(counts, {"female": 24, "male": 24})

                conds = report["pair_unit_conditions_3_to_7"]
                self.assertTrue(conds["descriptive_only"])
                self.assertTrue(conds["condition_3_treatments"]["matches_six_of_24_pairs"])
                self.assertEqual(conds["condition_4_split_treatment_variants"]["status"], "not_identifiable")
                self.assertEqual(conds["condition_5_unit_key"]["status"], "running_number_only")
                self.assertEqual(conds["condition_6_source_recordings"]["status"], "not_checkable")

                dumped = inventory.dump(report)
                self.assertNotIn(str(sentinel), dumped)

                with tempfile.TemporaryDirectory() as tmp:
                    wb_path = Path(tmp, "book.xlsx")
                    cfg_path = Path(tmp, "columns.json")
                    wb_path.write_bytes(raw)
                    cfg_path.write_text(json.dumps(cfg), encoding="utf-8")
                    out, err = io.StringIO(), io.StringIO()
                    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
                        post_hoc.main([str(wb_path), "--columns", str(cfg_path)])
                    self.assertEqual(err.getvalue(), "")
                    self.assertNotIn(str(sentinel), out.getvalue())

    def test_post_hoc_contiguous_non_running_and_inconsistent_treatment(self):
        from experiments.h04_duet_key import post_hoc

        raw, cfg = self._build_two_row_workbook(
            layout="contiguous",
            pair_label_fn=lambda i: f"TERR_{(i * 7) % 997:03d}_{i:03d}",
            inconsistent_pair=5,
        )
        report = post_hoc.run_post_hoc(raw, "invented_two_rows.xlsx", cfg)
        ps = report["pair_summary"]
        self.assertFalse(ps["treatment_constant_within_pair"])
        self.assertEqual(len(ps["pairs_with_inconsistent_treatment"]), 1)
        self.assertFalse(ps["pair_identifiers"]["exact_integers_1_to_N"])
        self.assertFalse(ps["pair_identifiers"]["first_appearance_is_running_number"])
        self.assertEqual(
            report["pair_unit_conditions_3_to_7"]["condition_5_unit_key"]["status"],
            "non_running_pair_keys",
        )

    def test_post_hoc_refuses_file_mismatch(self):
        from experiments.h04_duet_key import post_hoc

        raw, cfg = self._build_two_row_workbook()
        cfg["file"]["sha256"] = "0" * 64
        with self.assertRaisesRegex(ValueError, "file mismatch"):
            post_hoc.run_post_hoc(raw, "invented_two_rows.xlsx", cfg)


if __name__ == "__main__":
    unittest.main()
