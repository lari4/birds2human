"""Audit the S17 workbook structure and unit key without reading outcomes.

Standard library only (zipfile and xml.etree.ElementTree). Treats the input
workbook as untrusted: checks zip integrity, size caps, safe member paths,
absence of macro containers, and absence of XML DOCTYPE or ENTITY declarations;
never extracts to disk, never evaluates formulas, and never follows external
links.

Two subcommands support the two-pass workflow of PLAN.md without edits between
passes:

  1. headers FILE
     Prints file size, SHA-256, sheet dimensions, per-column cell-type counts,
     and the first non-empty row as header only when every non-empty cell in
     that row is text not parsing as a finite number (and headers are non-empty
     and unique across active columns). Sheets with zero numeric cells are
     treated as documentation and printed up to a fixed cap. No other cell text
     is printed.

  2. audit FILE --columns PATH
     Verifies file size and SHA-256 against columns.json, checks that every
     column of trial_sheet is classified and no unknown column is listed, loads
     values for design columns only, counts empty cells in outcome and observed
     covariate columns while discarding their values immediately, and evaluates
     the seven numbered conditions of PLAN.md.

Format of columns.json:
  {
    "file": {"name": str, "bytes": int, "sha256": "<64 lowercase hex>"},
    "trial_sheet": str,
    "columns": {"<header>": "design" | "observed covariate" | "outcome", ...},
    "roles": {
      "unit_key": str | null,
      "treatment": str | null,
      "variant": str | null,        # may equal treatment for a 9-level column
      "source_ids": [str, ...],     # zero or more design column names
      "starting_sex": str | null,
      "starting_note": str | null,
      "date": str | null,
      "site": str | null,
      "territory": str | null
    },
    "treatment_map": {raw: canonical, ...} | null,
    "variant_map": {split_canonical: {raw: canonical_variant, ...}, ...} | null
  }
"""

import argparse
from collections import Counter, defaultdict
from datetime import date, timedelta
import hashlib
import io
import json
import math
from pathlib import Path, PurePosixPath
import re
from xml.etree import ElementTree as ET
from zipfile import BadZipFile, ZipFile

RECORD = {
    "source": "S17",
    "doi": "10.1038/s41598-023-43508-w",
}

CANONICAL_TREATMENTS = (
    "regular_normal",
    "regular_slow",
    "regular_offset",
    "single_irregular",
    "both_irregular",
    "fully_irregular",
)
SPLIT_TREATMENTS = ("regular_offset", "single_irregular", "both_irregular")
UNSPLIT_TREATMENTS = ("regular_normal", "regular_slow", "fully_irregular")
VALID_KINDS = ("design", "observed covariate", "outcome")
ROLE_SINGLE_KEYS = (
    "unit_key",
    "treatment",
    "variant",
    "starting_sex",
    "starting_note",
    "date",
    "site",
    "territory",
)
ROLE_KEYS = set(ROLE_SINGLE_KEYS) | {"source_ids"}

EXPECTED_ROWS = 144
EXPECTED_PER_TREATMENT = 24
EXPECTED_PER_VARIANT = 12
MIN_INDEPENDENT_GROUPS = 12
METHODS_DATE_START = date(2019, 10, 1)
METHODS_DATE_END = date(2019, 11, 30)

MISSING = {"", "NA", "#N/A"}

MAX_FILE_BYTES = 10 * 1024 * 1024
MAX_MEMBER_BYTES = 10 * 1024 * 1024
MAX_TOTAL_UNCOMPRESSED_BYTES = 25 * 1024 * 1024
MAX_MEMBERS = 500
MAX_ROWS = 50_000
MAX_COLS = 1_000
DOC_MAX_ROWS = 200
DOC_MAX_CHARS = 20_000

CONDITIONS = (
    "trial_sheet_and_header",
    "row_count",
    "treatments",
    "split_treatment_variants",
    "unit_key",
    "source_recordings",
    "methods_consistency",
)

NS_REL = "http://schemas.openxmlformats.org/officeDocument/2006/relationships"
CELL_REF_RE = re.compile(r"^([A-Za-z]+)(\d+)$")
FORBIDDEN_XML_BYTES_RE = re.compile(rb"<!\s*(?:DOCTYPE|ENTITY)\b", re.IGNORECASE)
FORBIDDEN_XML_TEXT_RE = re.compile(r"<!\s*(?:DOCTYPE|ENTITY)\b", re.IGNORECASE)
PREFIX_NUM_SUFFIX_RE = re.compile(r"^([^\d]*)(\d+)([^\d]*)$")
INT_RE = re.compile(r"^[+-]?\d+$")

MONTH_NAMES = {
    "jan": 1, "january": 1, "feb": 2, "february": 2, "mar": 3, "march": 3,
    "apr": 4, "april": 4, "may": 5, "jun": 6, "june": 6, "jul": 7, "july": 7,
    "aug": 8, "august": 8, "sep": 9, "sept": 9, "september": 9,
    "oct": 10, "october": 10, "nov": 11, "november": 11, "dec": 12, "december": 12,
}


def _local(tag):
    return tag.rsplit("}", 1)[-1] if "}" in tag else tag


def _col_letters_to_index(letters):
    idx = 0
    for ch in letters.upper():
        idx = idx * 26 + (ord(ch) - ord("A") + 1)
    return idx - 1


def _index_to_col_letters(idx):
    n = idx + 1
    parts = []
    while n > 0:
        n, rem = divmod(n - 1, 26)
        parts.append(chr(ord("A") + rem))
    return "".join(reversed(parts))


def _parses_as_finite_number(text):
    try:
        return math.isfinite(float(text))
    except ValueError:
        return False


def _canonical_number_text(raw_text):
    text = raw_text.strip()
    if INT_RE.fullmatch(text):
        return str(int(text))
    try:
        val = float(text)
    except ValueError:
        return text
    if not math.isfinite(val):
        return text
    if val.is_integer() and abs(val) < 1e15:
        return str(int(val))
    return repr(val)


def _extract_rich_text(element):
    """Extract text from an <si> or <is> element, skipping phonetic <rPh> runs."""
    parts = []
    for child in element:
        tag = _local(child.tag)
        if tag == "t":
            parts.append(child.text or "")
        elif tag == "r":
            for sub in child:
                if _local(sub.tag) == "t":
                    parts.append(sub.text or "")
    return "".join(parts)


def _decode_xml_text(raw, member_name):
    if raw.startswith(b"\xff\xfe") or raw.startswith(b"\xfe\xff"):
        try:
            return raw.decode("utf-16")
        except UnicodeDecodeError as exc:
            raise ValueError(f"unreadable UTF-16 XML in {member_name}") from exc
    if raw.startswith(b"\xef\xbb\xbf"):
        raw = raw[3:]
    try:
        return raw.decode("utf-8")
    except UnicodeDecodeError as exc:
        raise ValueError(f"unreadable UTF-8 XML in {member_name}") from exc


def _parse_xml_safe(raw, member_name):
    if FORBIDDEN_XML_BYTES_RE.search(raw):
        raise ValueError(f"XML in {member_name} contains forbidden DOCTYPE or ENTITY declaration")
    text = _decode_xml_text(raw, member_name)
    if FORBIDDEN_XML_TEXT_RE.search(text):
        raise ValueError(f"XML in {member_name} contains forbidden DOCTYPE or ENTITY declaration")
    try:
        return ET.fromstring(raw)
    except ET.ParseError as exc:
        raise ValueError(f"malformed XML in {member_name}: {exc}") from exc


def _safe_zip_path(name):
    if not name or name.startswith("/") or "\\" in name:
        return False
    parts = PurePosixPath(name).parts
    return ".." not in parts and "." not in parts


def _resolve_rel_target(base_dir, target):
    if not target or "\\" in target:
        raise ValueError(f"unsafe relationship target {target!r}")
    if target.startswith("/"):
        joined = target.lstrip("/")
    else:
        joined = f"{base_dir}/{target}" if base_dir else target
    parts = []
    for part in joined.split("/"):
        if not part or part == ".":
            continue
        if part == "..":
            if not parts:
                raise ValueError(f"relationship target escapes archive: {target!r}")
            parts.pop()
        else:
            parts.append(part)
    resolved = "/".join(parts)
    if not _safe_zip_path(resolved):
        raise ValueError(f"unsafe resolved target {resolved!r}")
    return resolved


def _read_member_bounded(zf, name):
    try:
        info = zf.getinfo(name)
    except KeyError as exc:
        raise ValueError(f"missing required xlsx member {name!r}") from exc
    if info.file_size > MAX_MEMBER_BYTES:
        raise ValueError(f"zip member {name!r} exceeds {MAX_MEMBER_BYTES} byte cap")
    with zf.open(info, "r") as handle:
        data = handle.read(MAX_MEMBER_BYTES + 1)
    if len(data) > MAX_MEMBER_BYTES:
        raise ValueError(f"zip member {name!r} decompressed past {MAX_MEMBER_BYTES} byte cap")
    return data


def open_xlsx(raw):
    """Validate an untrusted .xlsx byte buffer and return parsed workbook structure.

    Returns a dict with file metadata, date1904 flag, shared_strings, and
    ordered sheet tuples (name, xml_bytes).
    """
    if len(raw) > MAX_FILE_BYTES:
        raise ValueError(f"file size {len(raw)} exceeds {MAX_FILE_BYTES} byte cap")
    sha256 = hashlib.sha256(raw).hexdigest()
    try:
        zf = ZipFile(io.BytesIO(raw))
    except BadZipFile as exc:
        raise ValueError("input is not a valid xlsx zip archive") from exc

    with zf:
        infos = zf.infolist()
        if len(infos) > MAX_MEMBERS:
            raise ValueError(f"archive has {len(infos)} members, above cap {MAX_MEMBERS}")
        seen_names = set()
        total_uncompressed = 0
        for info in infos:
            if not _safe_zip_path(info.filename):
                raise ValueError(f"unsafe zip member path {info.filename!r}")
            if info.filename in seen_names:
                raise ValueError(f"duplicate zip member {info.filename!r}")
            seen_names.add(info.filename)
            if info.flag_bits & 0x1:
                raise ValueError(f"encrypted zip member {info.filename!r} is not allowed")
            lower = info.filename.lower()
            if lower.endswith("vbaproject.bin") or "/macrosheets/" in lower or lower.startswith("xl/macrosheets/"):
                raise ValueError(f"macro-enabled workbook member {info.filename!r} is not allowed")
            if info.file_size > MAX_MEMBER_BYTES:
                raise ValueError(f"zip member {info.filename!r} exceeds {MAX_MEMBER_BYTES} byte cap")
            total_uncompressed += info.file_size
            if total_uncompressed > MAX_TOTAL_UNCOMPRESSED_BYTES:
                raise ValueError(
                    f"total uncompressed size exceeds {MAX_TOTAL_UNCOMPRESSED_BYTES} byte cap"
                )

        required = ("[Content_Types].xml", "xl/workbook.xml", "xl/_rels/workbook.xml.rels")
        for req in required:
            if req not in seen_names:
                raise ValueError(f"not a plain xlsx workbook: missing {req}")

        _parse_xml_safe(_read_member_bounded(zf, "[Content_Types].xml"), "[Content_Types].xml")
        wb_root = _parse_xml_safe(_read_member_bounded(zf, "xl/workbook.xml"), "xl/workbook.xml")
        rels_root = _parse_xml_safe(
            _read_member_bounded(zf, "xl/_rels/workbook.xml.rels"),
            "xl/_rels/workbook.xml.rels",
        )

        date1904 = False
        for el in wb_root:
            if _local(el.tag) == "workbookPr":
                date1904 = el.get("date1904") in ("1", "true", "True")

        rels = {}
        for rel in rels_root:
            if _local(rel.tag) != "Relationship":
                continue
            rid = rel.get("Id")
            target = rel.get("Target", "")
            rel_type = rel.get("Type", "")
            target_mode = rel.get("TargetMode", "")
            if rid:
                rels[rid] = (target, rel_type, target_mode)

        shared_strings = []
        if "xl/sharedStrings.xml" in seen_names:
            ss_root = _parse_xml_safe(
                _read_member_bounded(zf, "xl/sharedStrings.xml"),
                "xl/sharedStrings.xml",
            )
            for child in ss_root:
                if _local(child.tag) == "si":
                    shared_strings.append(_extract_rich_text(child))

        sheets = []
        sheets_el = next((el for el in wb_root if _local(el.tag) == "sheets"), None)
        if sheets_el is None:
            raise ValueError("workbook.xml has no sheets element")
        for sheet_el in sheets_el:
            if _local(sheet_el.tag) != "sheet":
                continue
            name = sheet_el.get("name")
            rid = sheet_el.get(f"{{{NS_REL}}}id")
            if not name or not rid or rid not in rels:
                raise ValueError(f"sheet entry {name!r} has missing relationship")
            target, rel_type, target_mode = rels[rid]
            if target_mode.lower() == "external":
                raise ValueError(f"external sheet target for {name!r} is not allowed")
            if not rel_type.endswith("/worksheet"):
                raise ValueError(f"sheet {name!r} is not a worksheet ({rel_type})")
            member = _resolve_rel_target("xl", target)
            sheet_bytes = _read_member_bounded(zf, member)
            # Validate XML safety now (DOCTYPE/ENTITY check).
            _parse_xml_safe(sheet_bytes, member)
            sheets.append((name, member, sheet_bytes))

    return {
        "bytes": len(raw),
        "sha256": sha256,
        "date1904": date1904,
        "shared_strings": shared_strings,
        "sheets": sheets,
    }


def _iter_sheet_rows(sheet_bytes, member_name, shared_strings):
    """Yield (row_num, cells_by_col) for non-empty rows.

    Each entry in cells_by_col maps 0-based col_idx to (kind, value, numeric_like),
    where kind is one of 'numeric', 'text', 'boolean', 'error'.
    Empty cells are omitted.
    """
    root = _parse_xml_safe(sheet_bytes, member_name)
    sheet_data = next((el for el in root if _local(el.tag) == "sheetData"), None)
    if sheet_data is None:
        return
    prev_row = 0
    row_count = 0
    for row_el in sheet_data:
        if _local(row_el.tag) != "row":
            continue
        r_attr = row_el.get("r")
        if r_attr is not None:
            try:
                row_num = int(r_attr)
            except ValueError as exc:
                raise ValueError(f"invalid row index {r_attr!r} in {member_name}") from exc
        else:
            row_num = prev_row + 1
        prev_row = row_num
        cells = {}
        prev_col = -1
        for cell_el in row_el:
            if _local(cell_el.tag) != "c":
                continue
            ref = cell_el.get("r")
            if ref:
                match = CELL_REF_RE.fullmatch(ref)
                if not match:
                    raise ValueError(f"invalid cell reference {ref!r} in {member_name}")
                col_idx = _col_letters_to_index(match.group(1))
            else:
                col_idx = prev_col + 1
            if col_idx >= MAX_COLS:
                raise ValueError(f"column index {col_idx + 1} exceeds cap {MAX_COLS}")
            prev_col = col_idx

            cell_type = cell_el.get("t", "n")
            if cell_type == "inlineStr":
                is_el = next((c for c in cell_el if _local(c.tag) == "is"), None)
                text = _extract_rich_text(is_el) if is_el is not None else ""
                if text.strip() == "":
                    continue
                stripped = text.strip()
                cells[col_idx] = ("text", stripped, _parses_as_finite_number(stripped))
                continue

            v_el = next((c for c in cell_el if _local(c.tag) == "v"), None)
            if v_el is None or v_el.text is None:
                continue
            raw_val = v_el.text

            if cell_type == "s":
                try:
                    idx = int(raw_val.strip())
                    text = shared_strings[idx]
                except (ValueError, IndexError) as exc:
                    raise ValueError(f"invalid shared string index {raw_val!r} in {member_name}") from exc
                if text.strip() == "":
                    continue
                stripped = text.strip()
                cells[col_idx] = ("text", stripped, _parses_as_finite_number(stripped))
            elif cell_type in ("str", "d"):
                if raw_val.strip() == "":
                    continue
                stripped = raw_val.strip()
                cells[col_idx] = ("text", stripped, _parses_as_finite_number(stripped))
            elif cell_type == "b":
                val = raw_val.strip()
                if val in ("1", "true", "TRUE"):
                    cells[col_idx] = ("boolean", "TRUE", False)
                elif val in ("0", "false", "FALSE"):
                    cells[col_idx] = ("boolean", "FALSE", False)
                else:
                    raise ValueError(f"invalid boolean cell value {raw_val!r} in {member_name}")
            elif cell_type == "e":
                stripped = raw_val.strip()
                if stripped:
                    cells[col_idx] = ("error", stripped, False)
            elif cell_type in ("n", ""):
                stripped = raw_val.strip()
                if stripped == "":
                    continue
                cells[col_idx] = ("numeric", _canonical_number_text(stripped), True)
            else:
                raise ValueError(f"unsupported cell type {cell_type!r} in {member_name}")

        if cells:
            row_count += 1
            if row_count > MAX_ROWS:
                raise ValueError(f"row count exceeds cap {MAX_ROWS} in {member_name}")
            yield row_num, cells


def inspect_sheet_headers(name, member_name, sheet_bytes, shared_strings):
    """Inspect one sheet without exposing non-header cells of any data sheet."""
    total_rows = 0
    max_col = -1
    col_counts = defaultdict(lambda: Counter({"numeric": 0, "text": 0, "boolean": 0, "error": 0}))
    first_row = None
    has_numeric_anywhere = False
    doc_rows = []
    doc_chars = 0
    doc_truncated = False

    for _, cells in _iter_sheet_rows(sheet_bytes, member_name, shared_strings):
        total_rows += 1
        row_max = max(cells)
        if row_max > max_col:
            max_col = row_max
        if first_row is None:
            first_row = dict(cells)

        for col_idx, (kind, val, numeric_like) in cells.items():
            col_counts[col_idx][kind] += 1
            if numeric_like:
                has_numeric_anywhere = True
                doc_rows = None

        if not has_numeric_anywhere and doc_rows is not None:
            if len(doc_rows) >= DOC_MAX_ROWS:
                doc_truncated = True
            else:
                row_vals = [cells[c][1] if c in cells else "" for c in range(row_max + 1)]
                row_chars = sum(len(s) for s in row_vals)
                if doc_chars + row_chars > DOC_MAX_CHARS:
                    doc_truncated = True
                else:
                    doc_rows.append(row_vals)
                    doc_chars += row_chars

    active_cols = sorted(col_counts)
    col_count = len(active_cols)
    is_documentation = total_rows > 0 and not has_numeric_anywhere

    header = None
    header_identifiable = False
    header_reason = None
    if total_rows == 0 or first_row is None:
        header_reason = "empty sheet"
    else:
        bad = None
        names = []
        for c in active_cols:
            if c not in first_row:
                bad = "first non-empty row has a blank header cell in an active column"
                break
            kind, val, numeric_like = first_row[c]
            if kind != "text" or numeric_like:
                bad = "first non-empty row contains a numeric or non-text cell"
                break
            names.append(val)
        if bad is not None:
            header_reason = bad
        elif len(set(names)) != len(names):
            header_reason = "first non-empty row has duplicate header names"
        else:
            header = names
            header_identifiable = True

    column_types = []
    for pos, c in enumerate(active_cols):
        counts = col_counts[c]
        non_empty = counts["numeric"] + counts["text"] + counts["boolean"] + counts["error"]
        entry = {
            "index": pos + 1,
            "column": _index_to_col_letters(c),
            "header": header[pos] if header_identifiable else None,
            "numeric": counts["numeric"],
            "text": counts["text"],
            "boolean": counts["boolean"],
            "error": counts["error"],
            "empty": total_rows - non_empty,
        }
        column_types.append(entry)

    result = {
        "name": name,
        "rows": total_rows,
        "columns": col_count,
        "is_documentation": is_documentation,
        "header_identifiable": header_identifiable,
        "flag": None if header_identifiable else "header not identifiable",
        "header_reason": header_reason,
        "header": header,
        "column_types": column_types,
    }
    if is_documentation:
        result["documentation_rows"] = doc_rows or []
        result["documentation_truncated"] = doc_truncated
    return result, active_cols


def run_headers(raw, file_name):
    """Run the headers pass on raw workbook bytes."""
    wb = open_xlsx(raw)
    sheets = [
        inspect_sheet_headers(name, member, data, wb["shared_strings"])[0]
        for name, member, data in wb["sheets"]
    ]
    candidate_trial_sheets = [
        s["name"] for s in sheets if s["rows"] > 0 and not s["is_documentation"]
    ]
    documentation_sheets = [s["name"] for s in sheets if s["is_documentation"]]
    return {
        **RECORD,
        "pass": "headers",
        "file": {"name": file_name, "bytes": wb["bytes"], "sha256": wb["sha256"]},
        "sheet_count": len(sheets),
        "candidate_trial_sheets": candidate_trial_sheets,
        "documentation_sheets": documentation_sheets,
        "sheets": sheets,
    }


def validate_columns_config(config):
    """Validate structure and schema of columns.json before reading any workbook data."""
    if not isinstance(config, dict):
        raise ValueError("columns.json must be a JSON object")
    file_cfg = config.get("file")
    if not isinstance(file_cfg, dict):
        raise ValueError("columns.json must contain a 'file' object")
    expected_bytes = file_cfg.get("bytes")
    expected_sha = file_cfg.get("sha256")
    if not isinstance(expected_bytes, int) or isinstance(expected_bytes, bool) or expected_bytes < 0:
        raise ValueError("columns.json file.bytes must be a non-negative integer")
    if not isinstance(expected_sha, str) or not re.fullmatch(r"[0-9a-f]{64}", expected_sha):
        raise ValueError("columns.json file.sha256 must be 64 lowercase hex characters")

    trial_sheet = config.get("trial_sheet")
    if not isinstance(trial_sheet, str) or not trial_sheet:
        raise ValueError("columns.json trial_sheet must be a non-empty string")

    columns = config.get("columns")
    if not isinstance(columns, dict) or not columns:
        raise ValueError("columns.json columns must be a non-empty object")
    for col_name, kind in columns.items():
        if not isinstance(col_name, str) or not col_name:
            raise ValueError("columns.json column names must be non-empty strings")
        if kind not in VALID_KINDS:
            raise ValueError(f"column {col_name!r} has invalid kind {kind!r}")

    roles = config.get("roles")
    if not isinstance(roles, dict):
        raise ValueError("columns.json must contain a 'roles' object")
    unknown_roles = sorted(set(roles) - ROLE_KEYS)
    if unknown_roles:
        raise ValueError(f"unknown keys in columns.json roles: {unknown_roles}")

    design_cols = {name for name, kind in columns.items() if kind == "design"}
    norm_roles = {}
    for key in ROLE_SINGLE_KEYS:
        val = roles.get(key)
        if val is not None:
            if not isinstance(val, str) or val not in columns:
                raise ValueError(f"role {key!r} references unknown column {val!r}")
            if val not in design_cols:
                raise ValueError(f"role {key!r} must reference a 'design' column, not {columns[val]!r}")
        norm_roles[key] = val

    source_ids = roles.get("source_ids", [])
    if source_ids is None:
        source_ids = []
    if not isinstance(source_ids, list) or not all(isinstance(c, str) for c in source_ids):
        raise ValueError("roles.source_ids must be a list of column names")
    for col in source_ids:
        if col not in columns:
            raise ValueError(f"roles.source_ids references unknown column {col!r}")
        if col not in design_cols:
            raise ValueError(f"roles.source_ids column {col!r} must be 'design', not {columns[col]!r}")
    if len(set(source_ids)) != len(source_ids):
        raise ValueError("roles.source_ids contains duplicate column names")
    norm_roles["source_ids"] = list(source_ids)

    treatment_map = config.get("treatment_map")
    if treatment_map is not None:
        if not isinstance(treatment_map, dict) or not treatment_map:
            raise ValueError("treatment_map must be a non-empty object or null")
        for raw_label, canonical in treatment_map.items():
            if not isinstance(raw_label, str) or canonical not in CANONICAL_TREATMENTS:
                raise ValueError(
                    f"treatment_map entry {raw_label!r}: {canonical!r} is not a canonical treatment"
                )

    variant_map = config.get("variant_map")
    if variant_map is not None:
        if not isinstance(variant_map, dict) or set(variant_map) != set(SPLIT_TREATMENTS):
            raise ValueError("variant_map must map all three split treatments or be null")
        for trt, submap in variant_map.items():
            if not isinstance(submap, dict) or len(submap) != 2:
                raise ValueError(f"variant_map[{trt!r}] must map exactly two variant labels")
            if not all(isinstance(k, str) and isinstance(v, str) and v for k, v in submap.items()):
                raise ValueError(f"variant_map[{trt!r}] keys and values must be non-empty strings")

    return {
        "file_bytes": expected_bytes,
        "file_sha256": expected_sha,
        "trial_sheet": trial_sheet,
        "columns": dict(columns),
        "roles": norm_roles,
        "treatment_map": dict(treatment_map) if treatment_map is not None else None,
        "variant_map": {k: dict(v) for k, v in variant_map.items()} if variant_map is not None else None,
    }


def _read_design_rows(sheet_bytes, member_name, shared_strings, header, active_cols, column_kinds):
    """Read design column values only. Outcome and covariate values are never stored."""
    col_pairs = list(zip(active_cols, header))
    design_by_idx = {
        col_idx: name for col_idx, name in col_pairs if column_kinds[name] == "design"
    }
    empty_counts = Counter()
    rows = []
    first_seen = False

    for _, cells in _iter_sheet_rows(sheet_bytes, member_name, shared_strings):
        if not first_seen:
            first_seen = True
            continue  # skip header row
        design_row = {}
        for col_idx, col_name in col_pairs:
            cell = cells.get(col_idx)
            if col_idx not in design_by_idx:
                # Outcome or observed covariate: test emptiness only and discard value.
                if cell is None or cell[1] in MISSING:
                    empty_counts[col_name] += 1
                continue
            if cell is None:
                val = ""
                cell_kind = "empty"
            else:
                cell_kind, val, _ = cell
            if val in MISSING:
                empty_counts[col_name] += 1
                design_row[col_name] = ("empty", "")
            else:
                design_row[col_name] = (cell_kind, val)
        rows.append(design_row)

    return rows, empty_counts


def _is_running_row_number(values):
    """True when values are strictly consecutive integers in row order (+/-1), with optional fixed prefix/suffix."""
    if len(values) < 2:
        return False
    parsed = []
    prefix_suffix = None
    for val in values:
        if INT_RE.fullmatch(val):
            ps = ("", "")
            num = int(val)
        else:
            match = PREFIX_NUM_SUFFIX_RE.fullmatch(val)
            if not match:
                return False
            ps = (match.group(1), match.group(3))
            num = int(match.group(2))
        if prefix_suffix is None:
            prefix_suffix = ps
        elif ps != prefix_suffix:
            return False
        parsed.append(num)
    step = parsed[1] - parsed[0]
    if step not in (1, -1):
        return False
    return all(parsed[i] - parsed[i - 1] == step for i in range(1, len(parsed)))


def _parse_date_cell(cell_kind, val, date1904):
    """Parse a date cell into a datetime.date if unambiguous, else None."""
    if cell_kind == "numeric":
        try:
            serial = float(val)
        except ValueError:
            return None
        if not math.isfinite(serial) or serial < 1 or serial > 100000:
            return None
        origin = date(1904, 1, 1) if date1904 else date(1899, 12, 30)
        return origin + timedelta(days=int(math.floor(serial)))

    text = val.strip()
    # ISO YYYY-MM-DD or YYYY/MM/DD (optionally followed by time)
    m = re.match(r"^(\d{4})[-/](\d{1,2})[-/](\d{1,2})(?:[T\s].*)?$", text)
    if m:
        try:
            return date(int(m.group(1)), int(m.group(2)), int(m.group(3)))
        except ValueError:
            return None

    # DD/MM/YYYY or DD-MM-YYYY (or MM/DD/YYYY when second field > 12)
    m = re.fullmatch(r"(\d{1,2})[-/](\d{1,2})[-/](\d{4})", text)
    if m:
        a, b, yr = int(m.group(1)), int(m.group(2)), int(m.group(3))
        if a > 12 and 1 <= b <= 12:
            day_n, mon_n = a, b
        elif b > 12 and 1 <= a <= 12:
            mon_n, day_n = a, b
        elif 1 <= a <= 12 and 1 <= b <= 12:
            # Prefer Australian DD/MM/YYYY (study site is Canberra, Australia)
            day_n, mon_n = a, b
        else:
            return None
        try:
            return date(yr, mon_n, day_n)
        except ValueError:
            return None

    # DD Mon YYYY or DD-Mon-YY
    m = re.fullmatch(r"(\d{1,2})[\s-]+([A-Za-z]+)[\s-]+(\d{2,4})", text)
    if m and m.group(2).lower() in MONTH_NAMES:
        yr = int(m.group(3))
        if yr < 100:
            yr += 2000
        try:
            return date(yr, MONTH_NAMES[m.group(2).lower()], int(m.group(1)))
        except ValueError:
            return None

    # Mon DD, YYYY
    m = re.fullmatch(r"([A-Za-z]+)[\s-]+(\d{1,2}),?[\s-]+(\d{2,4})", text)
    if m and m.group(1).lower() in MONTH_NAMES:
        yr = int(m.group(3))
        if yr < 100:
            yr += 2000
        try:
            return date(yr, MONTH_NAMES[m.group(1).lower()], int(m.group(2)))
        except ValueError:
            return None

    return None


def _build_source_groups(rows, source_cols, unit_key_col, row_treatments):
    """Compute connected components of rows sharing any source ID within a source column."""
    n = len(rows)
    parent = list(range(n))

    def find(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    def union(a, b):
        ra, rb = find(a), find(b)
        if ra != rb:
            if ra < rb:
                parent[rb] = ra
            else:
                parent[ra] = rb

    by_source = defaultdict(list)
    empty_total = 0
    for i, row in enumerate(rows):
        for col in source_cols:
            _, val = row[col]
            if not val:
                empty_total += 1
            else:
                by_source[(col, val)].append(i)

    shared_sources = []
    for (col, val), indices in sorted(by_source.items()):
        if len(indices) > 1:
            for other in indices[1:]:
                union(indices[0], other)
            labels = [
                rows[i][unit_key_col][1] if unit_key_col and rows[i][unit_key_col][1] else f"row:{i + 1}"
                for i in indices
            ]
            shared_sources.append({"column": col, "value": val, "count": len(indices), "units": labels})

    components = defaultdict(list)
    for i in range(n):
        components[find(i)].append(i)

    multi_row_groups = []
    group_id = 0
    for root in sorted(components):
        members = components[root]
        if len(members) > 1:
            group_id += 1
            member_set = set(members)
            linked_vals = [
                {"column": s["column"], "value": s["value"]}
                for s in shared_sources
                if any(idx in member_set for idx in by_source[(s["column"], s["value"])])
            ]
            unit_labels = [
                rows[i][unit_key_col][1] if unit_key_col and rows[i][unit_key_col][1] else f"row:{i + 1}"
                for i in members
            ]
            trts = sorted({row_treatments[i] for i in members if row_treatments[i]})
            multi_row_groups.append({
                "group": f"G{group_id:03d}",
                "size": len(members),
                "units": unit_labels,
                "shared_sources": linked_vals,
                "treatments": trts,
            })

    # For each treatment, count how many distinct held-out groups contain it.
    groups_per_treatment = defaultdict(set)
    for i, trt in enumerate(row_treatments):
        if trt:
            groups_per_treatment[trt].add(find(i))

    return {
        "empty": empty_total,
        "distinct_sources": len(by_source),
        "shared_sources": shared_sources,
        "independent_groups": len(components),
        "multi_row_groups": multi_row_groups,
        "groups_per_treatment": {t: len(g) for t, g in sorted(groups_per_treatment.items())},
    }


def _evaluate_treatments_and_variants(rows, roles, treatment_map, variant_map):
    trt_col = roles["treatment"]
    var_col = roles["variant"]
    combined = trt_col is not None and var_col == trt_col

    if trt_col is None:
        return (
            {
                "column": None,
                "combined_with_variant": False,
                "empty": len(rows),
                "distinct_raw": 0,
                "rows_per_raw_value": {},
                "mapped": False,
                "rows_per_canonical": {},
                "unmapped_values": [],
            },
            {
                "status": "not_identifiable" if var_col is None else "no_treatment_column",
                "column": var_col,
                "combined_with_treatment": False,
                "rows_per_treatment_and_variant": {},
            },
            [""] * len(rows),
            False,
            var_col is None,
        )

    raw_trts = [row[trt_col][1] for row in rows]
    empty_trt = sum(1 for v in raw_trts if not v)
    raw_counts = Counter(v for v in raw_trts if v)

    unmapped = []
    if treatment_map is not None:
        canonical_trts = []
        for v in raw_trts:
            if not v:
                canonical_trts.append("")
            elif v in treatment_map:
                canonical_trts.append(treatment_map[v])
            else:
                canonical_trts.append("")
                if v not in unmapped:
                    unmapped.append(v)
        unmapped.sort()
        canon_counts = Counter(c for c in canonical_trts if c)
    else:
        canonical_trts = list(raw_trts)
        canon_counts = {}

    if not combined:
        if treatment_map is not None:
            trt_ok = (
                empty_trt == 0
                and not unmapped
                and len(raw_counts) == len(CANONICAL_TREATMENTS)
                and set(canon_counts) == set(CANONICAL_TREATMENTS)
                and all(canon_counts[t] == EXPECTED_PER_TREATMENT for t in CANONICAL_TREATMENTS)
            )
            mapping_status = "mapped"
        else:
            trt_ok = (
                empty_trt == 0
                and len(raw_counts) == len(CANONICAL_TREATMENTS)
                and all(count == EXPECTED_PER_TREATMENT for count in raw_counts.values())
            )
            mapping_status = "unmapped_verify_against_article"
    else:
        # Combined 9-level column: 3 unsplit treatments of 24 rows + 3 split treatments x 2 variants of 12 rows.
        if treatment_map is not None:
            raw_by_canon = defaultdict(Counter)
            for v in raw_trts:
                if v in treatment_map:
                    raw_by_canon[treatment_map[v]][v] += 1
            unsplit_ok = all(
                len(raw_by_canon[t]) == 1 and sum(raw_by_canon[t].values()) == EXPECTED_PER_TREATMENT
                for t in UNSPLIT_TREATMENTS
            )
            split_ok = all(
                len(raw_by_canon[t]) == 2
                and all(c == EXPECTED_PER_VARIANT for c in raw_by_canon[t].values())
                for t in SPLIT_TREATMENTS
            )
            trt_ok = (
                empty_trt == 0
                and not unmapped
                and len(raw_counts) == 9
                and unsplit_ok
                and split_ok
            )
            mapping_status = "mapped"
        else:
            counts_sorted = sorted(raw_counts.values())
            trt_ok = (
                empty_trt == 0
                and len(raw_counts) == 9
                and counts_sorted == [EXPECTED_PER_VARIANT] * 6 + [EXPECTED_PER_TREATMENT] * 3
            )
            mapping_status = "unmapped_verify_against_article"

    trt_report = {
        "column": trt_col,
        "combined_with_variant": combined,
        "empty": empty_trt,
        "distinct_raw": len(raw_counts),
        "rows_per_raw_value": dict(sorted(raw_counts.items())),
        "mapping_status": mapping_status,
        "rows_per_canonical": dict(sorted(canon_counts.items())) if treatment_map is not None else None,
        "unmapped_values": unmapped,
    }

    # Evaluate condition 4 (split_treatment_variants).
    if var_col is None:
        var_report = {
            "status": "not_identifiable",
            "column": None,
            "combined_with_treatment": False,
            "rows_per_treatment_and_variant": {},
        }
        return trt_report, var_report, canonical_trts, trt_ok, True

    if combined:
        by_trt_var = defaultdict(Counter)
        for raw_v, canon_t in zip(raw_trts, canonical_trts):
            if canon_t:
                by_trt_var[canon_t][raw_v] += 1
        var_ok = trt_ok
        if var_ok and treatment_map is not None and variant_map is not None:
            for t in SPLIT_TREATMENTS:
                if t not in variant_map or set(by_trt_var[t]) != set(variant_map[t]):
                    var_ok = False
        var_report = {
            "status": "identifiable" if var_ok else "contradicts_methods",
            "column": var_col,
            "combined_with_treatment": True,
            "rows_per_treatment_and_variant": {
                t: dict(sorted(c.items())) for t, c in sorted(by_trt_var.items())
            },
        }
        return trt_report, var_report, canonical_trts, trt_ok, var_ok

    # Separate variant column.
    by_trt_var = defaultdict(Counter)
    empty_in_trt = Counter()
    for row, trt_label in zip(rows, canonical_trts):
        if not trt_label:
            continue
        _, v_val = row[var_col]
        if not v_val:
            empty_in_trt[trt_label] += 1
        else:
            by_trt_var[trt_label][v_val] += 1

    def _unsplit_consistent(t, total_in_t):
        return (len(by_trt_var[t]) == 0 and empty_in_trt[t] == total_in_t) or (
            len(by_trt_var[t]) == 1 and empty_in_trt[t] == 0
        )

    if treatment_map is not None:
        split_ok = all(
            empty_in_trt[t] == 0
            and len(by_trt_var[t]) == 2
            and all(c == EXPECTED_PER_VARIANT for c in by_trt_var[t].values())
            for t in SPLIT_TREATMENTS
        )
        if split_ok and variant_map is not None:
            for t in SPLIT_TREATMENTS:
                if t not in variant_map or set(by_trt_var[t]) != set(variant_map[t]):
                    split_ok = False
        unsplit_ok = all(_unsplit_consistent(t, canon_counts[t]) for t in UNSPLIT_TREATMENTS)
        var_ok = trt_ok and split_ok and unsplit_ok
    else:
        # Without treatment_map, require exactly 3 treatments split 12/12 (0 empty) and 3 unsplit.
        split_like = [
            t for t in raw_counts
            if empty_in_trt[t] == 0
            and len(by_trt_var[t]) == 2
            and all(c == EXPECTED_PER_VARIANT for c in by_trt_var[t].values())
        ]
        unsplit_like = [t for t in raw_counts if _unsplit_consistent(t, raw_counts[t])]
        var_ok = trt_ok and len(split_like) == 3 and len(unsplit_like) == 3 and set(split_like).isdisjoint(unsplit_like)

    var_report = {
        "status": "identifiable" if var_ok else "contradicts_methods",
        "column": var_col,
        "combined_with_treatment": False,
        "empty_per_treatment": dict(sorted(empty_in_trt.items())),
        "rows_per_treatment_and_variant": {
            t: dict(sorted(c.items())) for t, c in sorted(by_trt_var.items())
        },
    }
    return trt_report, var_report, canonical_trts, trt_ok, var_ok


def _evaluate_balanced_two_level(rows, col_name, row_treatments, expected_treatments):
    """Check a two-level stimulus balance column (starting sex or starting note): 12 and 12 per treatment."""
    vals = [row[col_name][1] for row in rows]
    empty = sum(1 for v in vals if not v)
    overall = Counter(v for v in vals if v)
    by_trt = defaultdict(Counter)
    for v, trt in zip(vals, row_treatments):
        if trt and v:
            by_trt[trt][v] += 1
    ok = (
        empty == 0
        and len(overall) == 2
        and len(expected_treatments) == len(CANONICAL_TREATMENTS)
        and all(
            len(by_trt[t]) == 2 and all(c == EXPECTED_PER_VARIANT for c in by_trt[t].values())
            for t in expected_treatments
        )
    )
    return {
        "column": col_name,
        "empty": empty,
        "overall": dict(sorted(overall.items())),
        "by_treatment": {t: dict(sorted(c.items())) for t, c in sorted(by_trt.items())},
        "balanced_12_12_per_treatment": ok,
    }, ok


def _evaluate_dates(rows, col_name, date1904):
    raw_vals = [row[col_name] for row in rows]
    empty = sum(1 for _, v in raw_vals if not v)
    parsed = []
    unparsed = []
    outside_window = []
    for kind, v in raw_vals:
        if not v:
            continue
        dt = _parse_date_cell(kind, v, date1904)
        if dt is None:
            unparsed.append(v)
        else:
            iso = dt.isoformat()
            parsed.append(iso)
            if not (METHODS_DATE_START <= dt <= METHODS_DATE_END):
                outside_window.append(iso)
    counts = Counter(parsed)
    return {
        "column": col_name,
        "empty": empty,
        "distinct_raw": len({v for _, v in raw_vals if v}),
        "distinct_parsed": len(counts),
        "first": min(counts) if counts else None,
        "last": max(counts) if counts else None,
        "rows_per_date": dict(sorted(counts.items())),
        "dates_with_multiple_pairs": sum(c > 1 for c in counts.values()),
        "unparsed_count": len(unparsed),
        "outside_oct_nov_2019": sorted(set(outside_window)),
    }, len(outside_window) == 0


def run_audit(raw, file_name, config):
    """Run the audit pass on raw workbook bytes using validated columns.json config."""
    cfg = validate_columns_config(config)
    wb = open_xlsx(raw)

    if wb["bytes"] != cfg["file_bytes"] or wb["sha256"] != cfg["file_sha256"]:
        raise ValueError(
            f"file mismatch: got {wb['bytes']} bytes / {wb['sha256']}, "
            f"expected {cfg['file_bytes']} bytes / {cfg['file_sha256']}"
        )

    inspected = [
        (name, *inspect_sheet_headers(name, member, data, wb["shared_strings"]))
        for name, member, data in wb["sheets"]
    ]
    sheet_meta = [meta for _, meta, _ in inspected]
    active_cols_by_name = {name: cols for name, _, cols in inspected}
    sheet_by_name = {name: (member, data) for name, member, data in wb["sheets"]}
    meta_by_name = {m["name"]: m for m in sheet_meta}

    trial_name = cfg["trial_sheet"]
    if trial_name not in sheet_by_name:
        raise ValueError(f"trial_sheet {trial_name!r} not found in workbook")

    candidate_trial_sheets = [
        m["name"] for m in sheet_meta if m["rows"] > 0 and not m["is_documentation"]
    ]
    documentation_sheets = [m["name"] for m in sheet_meta if m["is_documentation"]]
    trial_meta = meta_by_name[trial_name]

    inventory_block = {
        "sheet_count": len(sheet_meta),
        "sheets": [m["name"] for m in sheet_meta],
        "candidate_trial_sheets": candidate_trial_sheets,
        "documentation_sheets": documentation_sheets,
        "trial_sheet": trial_name,
        "header_identifiable": trial_meta["header_identifiable"],
        "header_reason": trial_meta["header_reason"],
    }

    # If the trial sheet header is not identifiable, stop before reading any data cells.
    if not trial_meta["header_identifiable"]:
        checks = {c: False for c in CONDITIONS}
        return {
            **RECORD,
            "pass": "audit",
            "file": {"name": file_name, "bytes": wb["bytes"], "sha256": wb["sha256"]},
            "inventory": inventory_block,
            "columns": [],
            "design_counts": None,
            "checks": checks,
            "verdict": {
                "go": False,
                "verdict": "no_go",
                "holdout_unit": None,
                "requires_grouped_holdout": False,
                "failed": ["trial_sheet_and_header: header not identifiable"],
                "notes": [],
                "never": (
                    "a split by row order, groups inferred from outcomes or observed covariates, "
                    "reading an outcome to decide a condition"
                ),
            },
        }

    header = trial_meta["header"]
    header_set = set(header)
    cfg_cols = cfg["columns"]
    unclassified = [col for col in header if col not in cfg_cols]
    if unclassified:
        raise ValueError(f"unclassified columns in {trial_name!r}: {unclassified}")
    extra = [col for col in cfg_cols if col not in header_set]
    if extra:
        raise ValueError(f"columns.json names columns not in {trial_name!r}: {extra}")

    member_name, sheet_bytes = sheet_by_name[trial_name]
    design_rows, empty_counts = _read_design_rows(
        sheet_bytes,
        member_name,
        wb["shared_strings"],
        header,
        active_cols_by_name[trial_name],
        cfg_cols,
    )

    # Condition 1: exactly one candidate trial sheet, matching trial_sheet, with identifiable header.
    cond_1 = (
        len(candidate_trial_sheets) == 1
        and candidate_trial_sheets[0] == trial_name
        and trial_meta["header_identifiable"]
    )

    # Condition 2: exactly 144 data rows.
    cond_2 = len(design_rows) == EXPECTED_ROWS

    # Conditions 3 & 4: treatments and split-treatment variants.
    roles = cfg["roles"]
    trt_report, var_report, row_treatments, cond_3, cond_4 = _evaluate_treatments_and_variants(
        design_rows, roles, cfg["treatment_map"], cfg["variant_map"]
    )

    # Condition 5: unit key.
    unit_col = roles["unit_key"]
    if unit_col is None:
        unit_report = {
            "status": "no_unit_key_column",
            "column": None,
            "empty": len(design_rows),
            "distinct": 0,
            "repeated_keys": [],
            "is_running_number": False,
        }
        cond_5 = False
    else:
        u_vals = [row[unit_col][1] for row in design_rows]
        u_empty = sum(1 for v in u_vals if not v)
        u_counts = Counter(v for v in u_vals if v)
        repeated = sorted(k for k, c in u_counts.items() if c > 1)
        running = u_empty == 0 and not repeated and _is_running_row_number(u_vals)
        if u_empty > 0:
            u_status = "missing_unit_keys"
        elif repeated:
            u_status = "repeated_unit_keys"
        elif running:
            u_status = "running_number_only"
        else:
            u_status = "ok"
        cond_5 = u_status == "ok" and len(u_counts) == len(design_rows) and len(design_rows) > 0
        unit_report = {
            "status": u_status,
            "column": unit_col,
            "empty": u_empty,
            "distinct": len(u_counts),
            "repeated_keys": repeated,
            "is_running_number": running,
        }

    # Condition 6: source recordings.
    source_cols = roles["source_ids"]
    if not source_cols:
        source_report = {
            "status": "not_checkable",
            "columns": [],
            "empty": 0,
            "distinct_sources": None,
            "shared_sources": [],
            "independent_groups": len(design_rows),
            "multi_row_groups": [],
            "groups_per_treatment": None,
            "matches_methods_unique_exemplar": None,
        }
        cond_6 = True
        has_shared_sources = False
    else:
        sg = _build_source_groups(design_rows, source_cols, unit_col, row_treatments)
        has_shared_sources = len(sg["shared_sources"]) > 0
        if sg["empty"] > 0:
            s_status = "missing_source_ids"
            cond_6 = False
        elif not has_shared_sources:
            s_status = "unique_sources"
            cond_6 = True
        else:
            groups_ok = (
                sg["independent_groups"] >= MIN_INDEPENDENT_GROUPS
                and bool(sg["groups_per_treatment"])
                and all(cnt >= 2 for cnt in sg["groups_per_treatment"].values())
            )
            s_status = "shared_sources" if groups_ok else "shared_sources_collapse_groups"
            cond_6 = groups_ok
        source_report = {
            "status": s_status,
            "columns": source_cols,
            "matches_methods_unique_exemplar": not has_shared_sources and sg["empty"] == 0,
            **sg,
        }

    # Condition 7: consistency with the Methods.
    distinct_trts = sorted({t for t in row_treatments if t})
    sex_report, sex_ok = (None, True)
    if roles["starting_sex"] is not None:
        sex_report, sex_ok = _evaluate_balanced_two_level(
            design_rows, roles["starting_sex"], row_treatments, distinct_trts
        )

    note_report, note_ok = (None, True)
    if roles["starting_note"] is not None:
        note_report, note_ok = _evaluate_balanced_two_level(
            design_rows, roles["starting_note"], row_treatments, distinct_trts
        )

    date_report, date_ok = (None, True)
    if roles["date"] is not None:
        date_report, date_ok = _evaluate_dates(design_rows, roles["date"], wb["date1904"])

    site_report = None
    if roles["site"] is not None:
        s_vals = [row[roles["site"]][1] for row in design_rows]
        s_counts = Counter(v for v in s_vals if v)
        site_report = {
            "column": roles["site"],
            "empty": sum(1 for v in s_vals if not v),
            "distinct": len(s_counts),
            "sites_with_multiple_pairs": sum(c > 1 for c in s_counts.values()),
            "rows_per_site": dict(sorted(s_counts.items())),
        }

    territory_report = None
    if roles["territory"] is not None:
        t_vals = [row[roles["territory"]][1] for row in design_rows]
        t_counts = Counter(v for v in t_vals if v)
        territory_report = {
            "column": roles["territory"],
            "empty": sum(1 for v in t_vals if not v),
            "distinct": len(t_counts),
            "repeated_territories": sorted(k for k, c in t_counts.items() if c > 1),
        }

    cond_7 = cond_2 and cond_3 and cond_4 and cond_5 and sex_ok and note_ok and date_ok

    checks = {
        "trial_sheet_and_header": cond_1,
        "row_count": cond_2,
        "treatments": cond_3,
        "split_treatment_variants": cond_4,
        "unit_key": cond_5,
        "source_recordings": cond_6,
        "methods_consistency": cond_7,
    }
    assert tuple(checks) == CONDITIONS

    failed = []
    if not cond_1:
        failed.append(
            f"trial_sheet_and_header: found {len(candidate_trial_sheets)} candidate trial sheet(s) "
            f"{candidate_trial_sheets}"
        )
    if not cond_2:
        failed.append(f"row_count: found {len(design_rows)} data rows, expected {EXPECTED_ROWS}")
    if not cond_3:
        failed.append("treatments: treatment column does not match six treatments of 24 rows")
    if not cond_4:
        failed.append(f"split_treatment_variants: {var_report['status']}")
    if not cond_5:
        failed.append(f"unit_key: {unit_report['status']}")
    if not cond_6:
        failed.append(f"source_recordings: {source_report['status']}")
    if not cond_7:
        reasons = []
        if not sex_ok:
            reasons.append("starting_sex not 12/12 per treatment")
        if not note_ok:
            reasons.append("starting_note not 12/12 per treatment")
        if not date_ok:
            reasons.append("date outside October-November 2019")
        if not reasons:
            reasons.append("failed design condition(s) above")
        failed.append("methods_consistency: " + "; ".join(reasons))

    notes = []
    if var_report["status"] == "not_identifiable":
        notes.append("split-treatment variants are not identifiable in the workbook")
    if source_report["status"] == "not_checkable":
        notes.append("no source-recording column; unique exemplars rest on the Methods")
    if trt_report["mapping_status"] == "unmapped_verify_against_article":
        notes.append("treatment_map was null; verify raw treatment labels against the article or file")
    if has_shared_sources:
        notes.append(
            f"shared source recordings link rows into {source_report['independent_groups']} "
            f"independent held-out groups (contradicts the Methods unique-exemplar statement)"
        )

    all_passed = not failed
    if not all_passed:
        verdict_label = "no_go"
        holdout_unit = None
        requires_grouped = has_shared_sources
    elif has_shared_sources:
        verdict_label = "go_with_grouped_holdout"
        holdout_unit = "source_linked_groups"
        requires_grouped = True
    else:
        verdict_label = "go"
        holdout_unit = "pair"
        requires_grouped = False

    # Column list: empty count for every column; distinct count for design columns only.
    design_distinct = {}
    column_list = []
    for name in header:
        kind = cfg_cols[name]
        entry = {"name": name, "kind": kind, "empty": empty_counts[name]}
        if kind == "design":
            d_count = len({row[name][1] for row in design_rows if row[name][1]})
            entry["distinct"] = d_count
            design_distinct[name] = d_count
        column_list.append(entry)

    assigned_cols = {v for k, v in roles.items() if k != "source_ids" and v is not None} | set(source_cols)
    other_design = {}
    for name in header:
        if cfg_cols[name] == "design" and name not in assigned_cols:
            counts = Counter(row[name][1] for row in design_rows if row[name][1])
            other_design[name] = {
                "empty": empty_counts[name],
                "distinct": len(counts),
                "values": dict(sorted(counts.items())) if len(counts) <= 24 else None,
            }

    return {
        **RECORD,
        "pass": "audit",
        "file": {"name": file_name, "bytes": wb["bytes"], "sha256": wb["sha256"]},
        "inventory": inventory_block,
        "columns": column_list,
        "design_counts": {
            "rows": len(design_rows),
            "distinct_per_design_column": design_distinct,
            "treatments": trt_report,
            "variants": var_report,
            "unit_key": unit_report,
            "source_sharing": source_report,
            "starting_sex": sex_report,
            "starting_note": note_report,
            "date": date_report,
            "site": site_report,
            "territory": territory_report,
            "other_design_columns": other_design,
        },
        "checks": checks,
        "verdict": {
            "go": all_passed,
            "verdict": verdict_label,
            "holdout_unit": holdout_unit,
            "requires_grouped_holdout": requires_grouped,
            "failed": failed,
            "notes": notes,
            "never": (
                "a split by row order, groups inferred from outcomes or observed covariates, "
                "reading an outcome to decide a condition"
            ),
        },
    }


def dump(value):
    return json.dumps(value, indent=2, sort_keys=True)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)

    p_headers = sub.add_parser("headers", help="inspect sheet names, column types and headers")
    p_headers.add_argument("workbook", type=Path, help="path to the .xlsx workbook")

    p_audit = sub.add_parser("audit", help="audit design columns using a frozen columns.json")
    p_audit.add_argument("workbook", type=Path, help="path to the .xlsx workbook")
    p_audit.add_argument("--columns", required=True, type=Path, help="path to columns.json")

    args = parser.parse_args(argv)
    try:
        raw = args.workbook.read_bytes()
        if args.command == "headers":
            report = run_headers(raw, args.workbook.name)
        else:
            config = json.loads(args.columns.read_text(encoding="utf-8"))
            report = run_audit(raw, args.workbook.name, config)
    except (OSError, ValueError, json.JSONDecodeError) as error:
        parser.exit(1, f"ERROR  {error}\n")
    print(dump(report))


if __name__ == "__main__":
    main()
