"""Convert S08 DatasetMABI Raven tables to the H05 audit CSV. Refuses other parks."""

import argparse
from collections import Counter
import csv
from decimal import Decimal, InvalidOperation
import io
import re
import sys
import zipfile

FIELDS = "park,site,day,file_id,duration_s,species,start_s,end_s,low_hz,high_hz"
HEADER = ["Selection", "View", "Channel", "Begin Time (s)", "End Time (s)",
          "Low Freq (Hz)", "High Freq (Hz)", "Begin File", "Species", "Background"]
# DatasetMABI/<item>.<minute>.01x.<site>_<YYYYMMDD>_<HHMMSS>.txt
MEMBER = re.compile(r"DatasetMABI/((\d+)\.\d+\.\w+\.(MABI\d+)_(\d{8})_\d{6})\.txt")
DURATION, JOIN = Decimal(600), Decimal(2)
# Why a row excludes its whole recording. One row can carry several causes.
CAUSES = ("wrong_field_count", "missing_or_non_numeric_bounds", "negative_or_non_finite_bounds",
          "empty_label", "end_not_after_start", "high_not_above_low", "start_at_or_after_600s")
# Reported as zero when nothing was affected.
STEPS = ("other_view", "clipped", "duplicate", "background_noted", "label_trimmed")


def read_recordings(stream):
    """Keep DatasetMABI rows. Rows of other datasets are discarded, not counted or stored."""
    kept = {}
    for row in csv.DictReader(stream):
        if row["Dataset_ID"].strip() != "DatasetMABI":
            continue
        if row["ParkID"].strip() != "MABI" or not row["SiteID"].startswith("MABI"):
            raise ValueError("a DatasetMABI row names another park")
        if kept.setdefault(row["Annotation_FileName"], row) is not row:
            raise ValueError("recording listed twice")
    return kept


def read_species(stream):
    """Codes annotated in DatasetMABI as {code: (is_bird, boxes)}. Nothing else is kept."""
    codes = {}
    for row in csv.DictReader(stream):
        count = row["N_DatasetMABI"].strip()
        if count.isdigit() and int(count):
            codes[row["AOU_Code"].strip().upper()] = row["IsBird"].strip() == "Yes", int(count)
    return codes


def parse(text, stem):
    """Return (boxes, counts, labels) for one selection table. Boxes are None to exclude it."""
    rows = list(csv.reader(io.StringIO(text, newline=""), delimiter="\t"))
    if not rows or rows[0] != HEADER:
        raise ValueError("unexpected selection table header")
    counts = Counter({"rows": len(rows) - 1, **dict.fromkeys(STEPS, 0),
                      **{"excluding_rows_" + cause: 0 for cause in CAUSES}})
    labels, boxes = Counter(), set()
    for row in rows[1:]:
        if len(row) != len(HEADER):
            counts["excluding_rows_wrong_field_count"] += 1
            continue
        _, view, _, start, end, low, high, source, label, background = row
        if source != stem + ".flac":
            raise ValueError("a row names a recording other than its own MABI file")
        if not view.startswith("Spectrogram"):
            counts["other_view"] += 1
            continue
        counts["background_noted"] += bool(background.strip())
        counts["label_trimmed"] += label != label.strip().upper()
        label = label.strip().upper()
        labels[label] += 1
        try:
            start, end, low, high = (Decimal(v.strip()) for v in (start, end, low, high))
        except InvalidOperation:
            causes = {"missing_or_non_numeric_bounds"}
        else:
            if all(v.is_finite() and v >= 0 for v in (start, end, low, high)):
                found = {"end_not_after_start": end <= start, "high_not_above_low": high <= low,
                         "start_at_or_after_600s": start >= DURATION}
            else:  # NaN cannot be ordered, so the bounds are not compared
                found = {"negative_or_non_finite_bounds": True}
            causes = {cause for cause, hit in found.items() if hit}
        if not label:
            causes.add("empty_label")
        if causes:
            counts.update("excluding_rows_" + cause for cause in causes)
            continue
        if end > DURATION:
            counts["clipped"] += 1
            end = DURATION
        box = label, start, end, low, high
        counts["duplicate"] += box in boxes
        boxes.add(box)
    usable = not any(counts["excluding_rows_" + cause] for cause in CAUSES)
    ordered = sorted(boxes, key=lambda b: (b[1], b[2], b[0], b[3], b[4]))
    return (ordered if usable else None), counts, labels


def table_index(bundle, listed):
    """Check all MABI table names and recording identities before reading any content."""
    tables = {}
    for name in sorted(i.filename for i in bundle.infolist() if not i.is_dir()):
        match = MEMBER.fullmatch(name)
        if not match:
            raise ValueError("archive holds a member that is not a DatasetMABI table")
        if name in tables:
            raise ValueError("duplicate annotation table in DatasetMABI archive")
        stem, item, site, day = match.groups()
        row = listed.get(stem + ".txt")
        if row is None:
            raise ValueError("archive holds a table that DatasetMABI does not list")
        if (row["ItemID"], row["SiteID"], row["Date"], row["Recording_FileName"]) != (
                item, site, day, stem + ".flac"):
            raise ValueError("file name and recording metadata disagree")
        tables[name] = stem, site, day
    if not tables:
        raise ValueError("archive holds no DatasetMABI tables")
    return tables


def load(archive, listed):
    """Read every MABI selection table. `listed` comes from read_recordings."""
    with zipfile.ZipFile(archive) as bundle:
        tables = table_index(bundle, listed)
        files, labels = {}, Counter()
        attrition = Counter(listed=len(listed), tables=len(tables),
                            missing_tables=len(listed) - len(tables), no_third_round=0,
                            malformed_recordings=0, rows_in_malformed_recordings=0,
                            empty_recordings=0)
        for name, (stem, site, day) in tables.items():
            row = listed[stem + ".txt"]
            boxes, counts, found = parse(bundle.read(name).decode("utf-8-sig"), stem)
            attrition.update(counts)
            labels.update(found)
            if not row["Round3_Annotator"].strip():
                attrition["no_third_round"] += 1
            elif boxes is None:
                attrition["malformed_recordings"] += 1
                attrition["rows_in_malformed_recordings"] += counts["rows"]
            elif not boxes:
                attrition["empty_recordings"] += 1
            else:
                files[stem] = site, day, boxes
        attrition["kept_recordings"] = len(files)
        attrition["kept_boxes"] = sum(len(boxes) for _, _, boxes in files.values())
    return files, dict(sorted(attrition.items())), labels


def merge(boxes, a):
    """Join A boxes that overlap or start under 2 s after the bout's latest end."""
    bouts, rest = [], []
    for box in sorted(boxes, key=lambda b: b[1:3]):
        if box[0] != a:
            rest.append(box)
        elif bouts and box[1] - bouts[-1][2] < JOIN:
            _, start, end, low, high = bouts[-1]
            bouts[-1] = a, start, max(end, box[2]), min(low, box[3]), max(high, box[4])
        else:
            bouts.append(box)
    return sorted(bouts + rest, key=lambda b: (b[1], b[2], b[0], b[3], b[4]))


def normalized(files, a, change=None):
    """Audit CSV text with merged A bouts. `change` may rewrite one recording's boxes."""
    lines = [FIELDS]
    for stem, (site, day, boxes) in sorted(files.items()):
        if not site.startswith("MABI"):
            raise ValueError("refusing a site outside MABI")
        for box in (change or (lambda b: b))(merge(boxes, a)):
            lines.append(",".join(["MABI", site, day, stem, str(DURATION), *map(str, box)]))
    return "\n".join(lines) + "\n"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", help="DatasetMABI_Annotations.zip")
    parser.add_argument("recordings", help="recording_metadata.csv")
    parser.add_argument("--a", required=True, help="species whose boxes become bouts")
    args = parser.parse_args()
    try:
        with open(args.recordings, encoding="utf-8-sig", newline="") as stream:
            listed = read_recordings(stream)
        files = load(args.archive, listed)[0]
    except (OSError, ValueError, KeyError, csv.Error, zipfile.BadZipFile) as error:
        parser.error(str(error))
    sys.stdout.write(normalized(files, args.a.strip().upper()))


if __name__ == "__main__":
    main()
