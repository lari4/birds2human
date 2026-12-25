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


def read_recordings(stream):
    """Keep DatasetMABI rows. Rows of other datasets are dropped unread and uncounted."""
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
    counts, labels, boxes, usable = Counter(rows=len(rows) - 1), Counter(), set(), True
    for row in rows[1:]:
        if len(row) != len(HEADER):
            usable = False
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
            usable = False
            continue
        finite = all(v.is_finite() and v >= 0 for v in (start, end, low, high))
        if not (label and finite and start < end and low < high) or start >= DURATION:
            usable = False
            continue
        if end > DURATION:
            counts["clipped"] += 1
            end = DURATION
        box = label, start, end, low, high
        counts["duplicate"] += box in boxes
        boxes.add(box)
    ordered = sorted(boxes, key=lambda b: (b[1], b[2], b[0], b[3], b[4]))
    return (ordered if usable else None), counts, labels


def load(archive, listed):
    """Read every MABI selection table. `listed` comes from read_recordings."""
    with zipfile.ZipFile(archive) as bundle:
        names = sorted(i.filename for i in bundle.infolist() if not i.is_dir())
        matches = [MEMBER.fullmatch(name) for name in names]
        # Check every name before any content is read.
        if not names or None in matches:
            raise ValueError("archive holds a member that is not a DatasetMABI table")
        tables = {name.split("/")[1] for name in names}
        if not tables <= set(listed):
            raise ValueError("archive holds a table that DatasetMABI does not list")
        files, labels = {}, Counter()
        attrition = Counter(listed=len(listed), tables=len(names),
                            missing_tables=len(set(listed) - tables))
        for name, match in zip(names, matches):
            stem, item, site, day = match.groups()
            row = listed[stem + ".txt"]
            if (row["ItemID"], row["SiteID"], row["Date"]) != (item, site, day):
                raise ValueError("file name and recording metadata disagree")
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
