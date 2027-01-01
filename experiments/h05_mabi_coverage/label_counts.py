"""Recount S08 DatasetMABI sites, species labels and BCCH boxes under candidate rules.

Safe on both the original Zenodo metadata tables and MABI-filtered copies: streams
recording_metadata.csv and species_metadata.csv, keeps only DatasetMABI / MABI rows
and positive N_DatasetMABI entries, and discards all other rows and columns unread.
Prints aggregate counts only, never individual annotation rows.
"""

import argparse
from collections import Counter, defaultdict
import csv
from decimal import Decimal, InvalidOperation
import hashlib
import io
from pathlib import Path
import sys
import zipfile

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))  # the repository, never the data directory

from experiments.h05_mabi_coverage import convert, coverage  # noqa: E402

ZIP_NAME = "DatasetMABI_Annotations.zip"
ZIP_SHA256 = coverage.INPUTS[ZIP_NAME]
NYQUIST = coverage.NYQUIST
LONG_BOX_S = Decimal(30)


def read_species_table(stream):
    """Keep codes with positive N_DatasetMABI as {code: (is_bird_raw, boxes)}."""
    codes = {}
    for row in csv.DictReader(stream):
        count = row["N_DatasetMABI"].strip()
        if count.isdigit() and int(count) > 0:
            code = row["AOU_Code"].strip().upper()
            if code in codes:
                raise ValueError("species listed twice in DatasetMABI")
            codes[code] = row["IsBird"].strip(), int(count)
    return codes


def _rule_summary(counts, species, target="BCCH"):
    """Compare a label-count mapping against species_metadata.csv N_DatasetMABI."""
    expected_other = {code: n for code, (_, n) in species.items() if code != target}
    matching = sum(counts.get(code, 0) == n for code, n in expected_other.items())
    unlisted = sum(1 for code, n in counts.items() if n > 0 and code not in species)
    bcch = counts.get(target, 0)
    target_expected = species[target][1] if target in species else None
    return {
        "bcch_boxes": bcch,
        "bcch_diff": None if target_expected is None else bcch - target_expected,
        "other_labels_matching": matching,
        "other_labels_mismatched": len(expected_other) - matching,
        "unlisted_labels": unlisted,
        "total_boxes": sum(counts.values()),
    }


def _check_bounds(start_s, end_s, low_s, high_s, label):
    """Return (parsed_bounds_or_None, set_of_causes) matching convert.parse."""
    try:
        start, end, low, high = (Decimal(v.strip()) for v in (start_s, end_s, low_s, high_s))
    except InvalidOperation:
        causes = {"missing_or_non_numeric_bounds"}
        bounds = None
    else:
        bounds = (start, end, low, high)
        if all(v.is_finite() and v >= 0 for v in bounds):
            found = {
                "end_not_after_start": end <= start,
                "high_not_above_low": high <= low,
                "start_at_or_after_600s": start >= convert.DURATION,
            }
        else:
            found = {"negative_or_non_finite_bounds": True}
        causes = {cause for cause, hit in found.items() if hit}
    if not label:
        causes.add("empty_label")
    return bounds, causes


def count_all(archive, listed, species):
    """Compute site, species and BCCH rule counts from DatasetMABI inputs."""
    rec_sites = Counter(row["SiteID"].strip() for row in listed.values())
    rec_dates = sorted({row["Date"].strip() for row in listed.values()})
    rec_years = sorted({row["Year"].strip() for row in listed.values()})

    with zipfile.ZipFile(archive) as bundle:
        names = sorted(info.filename for info in bundle.infolist() if not info.is_dir())
        matches = [convert.MEMBER.fullmatch(name) for name in names]
        if not names or None in matches:
            raise ValueError("archive holds a member that is not a DatasetMABI table")
        tables = {name.split("/")[1] for name in names}
        if not tables <= set(listed):
            raise ValueError("archive holds a table that DatasetMABI does not list")
        missing_tables = len(set(listed) - tables)
        no_third_round = sum(not row["Round3_Annotator"].strip() for row in listed.values())

        zip_sites = Counter()
        views, channels = Counter(), Counter()
        trimmed_raw = Counter()
        invalid_by_label = defaultdict(Counter)
        dup_counts = Counter({
            "exact_box_within_file": 0,
            "label_time_within_file": 0,
            "bounds_any_label_within_file": 0,
            "exact_box_across_files": 0,
            "selection_id_within_file": 0,
        })
        seen_global = set()

        rules = {name: Counter() for name in (
            "all_rows_trimmed_upper",
            "all_rows_raw_exact",
            "spectrogram_view_only",
            "channel_1_only",
            "dedup_exact_box",
            "dedup_label_time",
            "drop_invalid_bound_rows",
            "exclude_malformed_recordings",
            "drop_clipped_or_above_nyquist",
            "drop_nonempty_background",
            "drop_start_zero",
            "drop_end_600",
            "drop_low_zero",
            "drop_duration_over_30s",
            "dedup_rounded_1s_time",
        )}

        malformed_recordings = 0
        rows_in_malformed = 0
        bcch_in_malformed = 0
        malformed_labels = Counter()
        bcch_recordings = 0
        bcch_background_values = Counter()
        non_bcch_background_mentions_bcch = 0
        kept_non_bird_boxes = 0

        for name, match in zip(names, matches):
            stem, item, site, day = match.groups()
            row_meta = listed[stem + ".txt"]
            if (row_meta["ItemID"], row_meta["SiteID"], row_meta["Date"]) != (item, site, day):
                raise ValueError("file name and recording metadata disagree")
            zip_sites[site] += 1

            text = bundle.read(name).decode("utf-8-sig")
            rows = list(csv.reader(io.StringIO(text, newline=""), delimiter="\t"))
            if not rows or rows[0] != convert.HEADER:
                raise ValueError("unexpected selection table header")

            seen_box, seen_lt, seen_bounds = set(), set(), set()
            seen_sel, seen_r1 = set(), set()
            file_counts = Counter()
            file_malformed = False
            file_has_bcch = False

            for row in rows[1:]:
                if len(row) != len(convert.HEADER):
                    invalid_by_label["<wrong_field_count>"]["wrong_field_count"] += 1
                    file_malformed = True
                    continue
                sel, view, channel, start_s, end_s, low_s, high_s, source, raw_label, bg = row
                if source != stem + ".flac":
                    raise ValueError("a row names a recording other than its own MABI file")

                label = raw_label.strip().upper()
                views[view] += 1
                channels[channel] += 1
                if raw_label != label:
                    trimmed_raw[raw_label] += 1

                rules["all_rows_trimmed_upper"][label] += 1
                rules["all_rows_raw_exact"][raw_label] += 1
                file_counts[label] += 1
                if label == "BCCH":
                    file_has_bcch = True

                if view.startswith("Spectrogram"):
                    rules["spectrogram_view_only"][label] += 1
                if channel.strip() == "1":
                    rules["channel_1_only"][label] += 1

                if sel in seen_sel:
                    dup_counts["selection_id_within_file"] += 1
                seen_sel.add(sel)

                bg_clean = bg.strip()
                if not bg_clean:
                    rules["drop_nonempty_background"][label] += 1
                elif label == "BCCH":
                    bcch_background_values[bg_clean] += 1
                elif "BCCH" in bg_clean.upper():
                    non_bcch_background_mentions_bcch += 1

                bounds, causes = _check_bounds(start_s, end_s, low_s, high_s, label)
                if causes:
                    file_malformed = True
                    for cause in causes:
                        invalid_by_label[label or "<empty>"][cause] += 1
                else:
                    rules["drop_invalid_bound_rows"][label] += 1

                if bounds is not None:
                    start, end, low, high = bounds
                    box_key = (label, start, end, low, high)
                    if box_key in seen_box:
                        dup_counts["exact_box_within_file"] += 1
                    else:
                        seen_box.add(box_key)
                        rules["dedup_exact_box"][label] += 1

                    lt_key = (label, start, end)
                    if lt_key in seen_lt:
                        dup_counts["label_time_within_file"] += 1
                    else:
                        seen_lt.add(lt_key)
                        rules["dedup_label_time"][label] += 1

                    b_key = (start, end, low, high)
                    if b_key in seen_bounds:
                        dup_counts["bounds_any_label_within_file"] += 1
                    seen_bounds.add(b_key)

                    if box_key in seen_global:
                        dup_counts["exact_box_across_files"] += 1
                    seen_global.add(box_key)

                    if end <= convert.DURATION and high <= NYQUIST:
                        rules["drop_clipped_or_above_nyquist"][label] += 1
                    if start != 0:
                        rules["drop_start_zero"][label] += 1
                    if end != convert.DURATION:
                        rules["drop_end_600"][label] += 1
                    if low != 0:
                        rules["drop_low_zero"][label] += 1
                    if end - start <= LONG_BOX_S:
                        rules["drop_duration_over_30s"][label] += 1

                    r1_key = (label, round(start, 0), round(end, 0))
                    if r1_key not in seen_r1:
                        seen_r1.add(r1_key)
                        rules["dedup_rounded_1s_time"][label] += 1

            if file_has_bcch:
                bcch_recordings += 1
            if file_malformed:
                malformed_recordings += 1
                rows_in_malformed += len(rows) - 1
                bcch_in_malformed += file_counts["BCCH"]
                malformed_labels.update(file_counts)
            else:
                rules["exclude_malformed_recordings"].update(file_counts)
                kept_non_bird_boxes += sum(
                    n for code, n in file_counts.items()
                    if species.get(code, ("", 0))[0] != "Yes"
                )

    all_labels = rules["all_rows_trimmed_upper"]
    is_bird_counts = Counter(flag for flag, _ in species.values())
    non_bird_codes = {
        code: {
            "is_bird": flag,
            "metadata_boxes": meta_n,
            "table_boxes": all_labels.get(code, 0),
        }
        for code, (flag, meta_n) in sorted(species.items())
        if flag != "Yes"
    }
    meta_total = sum(n for _, n in species.values())
    meta_bird_boxes = sum(n for flag, n in species.values() if flag == "Yes")
    table_bird_boxes = sum(
        n for code, n in all_labels.items() if species.get(code, ("", 0))[0] == "Yes"
    )
    table_non_bird_boxes = sum(
        n for code, n in all_labels.items() if species.get(code, ("", 0))[0] != "Yes"
    )

    return {
        "source": "S08 Zenodo 20038954 DatasetMABI",
        "sites": {
            "recording_metadata_rows": len(listed),
            "recording_metadata_sites": len(rec_sites),
            "annotation_tables": len(names),
            "annotation_table_sites": len(zip_sites),
            "site_counts_match": zip_sites == rec_sites,
            "site_ids": sorted(rec_sites),
            "years": rec_years,
            "dates": len(rec_dates),
            "date_range": [rec_dates[0], rec_dates[-1]] if rec_dates else [],
        },
        "species": {
            "metadata_positive_codes": len(species),
            "metadata_is_bird_counts": dict(sorted(is_bird_counts.items())),
            "metadata_total_boxes": meta_total,
            "metadata_bird_boxes": meta_bird_boxes,
            "metadata_non_bird_boxes": meta_total - meta_bird_boxes,
            "table_trimmed_upper_codes": len(all_labels),
            "table_raw_codes": len(rules["all_rows_raw_exact"]),
            "table_total_boxes": sum(all_labels.values()),
            "table_bird_boxes": table_bird_boxes,
            "table_non_bird_boxes_all_files": table_non_bird_boxes,
            "table_non_bird_boxes_kept_files": kept_non_bird_boxes,
            "codes_missing_from_metadata": sorted(set(all_labels) - set(species)),
            "codes_missing_from_tables": sorted(set(species) - set(all_labels)),
            "non_bird_codes": non_bird_codes,
        },
        "table_checks": {
            "views": dict(sorted(views.items())),
            "channels": dict(sorted(channels.items())),
            "missing_tables": missing_tables,
            "no_third_round": no_third_round,
            "trimmed_label_rows": sum(trimmed_raw.values()),
            "trimmed_raw_labels": dict(sorted(trimmed_raw.items())),
            "duplicates": dict(sorted(dup_counts.items())),
            "malformed_recordings": malformed_recordings,
            "rows_in_malformed_recordings": rows_in_malformed,
            "bcch_rows_in_malformed_recordings": bcch_in_malformed,
            "labels_in_malformed_recordings": len(malformed_labels),
            "invalid_bound_rows_by_label": {
                label: dict(sorted(causes.items()))
                for label, causes in sorted(invalid_by_label.items())
            },
        },
        "bcch": {
            "metadata_boxes": species["BCCH"][1] if "BCCH" in species else None,
            "table_boxes": all_labels.get("BCCH", 0),
            "recordings_with_bcch": bcch_recordings,
            "nonempty_background_boxes": sum(bcch_background_values.values()),
            "nonempty_background_values": dict(sorted(bcch_background_values.items())),
            "non_bcch_rows_mentioning_bcch_in_background": non_bcch_background_mentions_bcch,
            "rules": {
                name: _rule_summary(counts, species)
                for name, counts in rules.items()
            },
        },
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path, help="directory holding the three S08 MABI files")
    args = parser.parse_args()
    try:
        zip_path = args.folder / ZIP_NAME
        if hashlib.sha256(zip_path.read_bytes()).hexdigest() != ZIP_SHA256:
            raise ValueError(f"{ZIP_NAME} is not the pinned S08 version")
        with open(args.folder / "recording_metadata.csv", encoding="utf-8-sig", newline="") as f:
            listed = convert.read_recordings(f)
        with open(args.folder / "species_metadata.csv", encoding="utf-8-sig", newline="") as f:
            species = read_species_table(f)
        report = count_all(zip_path, listed, species)
    except (OSError, ValueError, KeyError, csv.Error, zipfile.BadZipFile) as error:
        parser.exit(1, f"ERROR  {error}\n")
    print(coverage.dump(report))


if __name__ == "__main__":
    main()
