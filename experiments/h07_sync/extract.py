# /// script
# requires-python = ">=3.11"
# dependencies = ["pyarrow>=17", "numpy>=2", "huggingface_hub>=0.25"]
# ///
"""Pull per-event facts for audit A05 from the pinned S10 releases.

Reads a few columns of each Parquet shard over HTTP, so audio bytes are never
transferred. Rows of the sealed group are dropped as each table is read. Pose
coordinates are reduced to one validity letter per frame and slot. Writes JSON
lines to OUT_DIR, which must stay outside Git. audit.py reads them.

    uv run experiments/h07_sync/extract.py OUT_DIR --sample-dir SAMPLE_DIR
"""

import argparse
import hashlib
import io
import json
from pathlib import Path
import struct

SEALED = "juvExpBP02"  # test group of H07, never read
RELEASES = {
    "v33da": ("songbirdini/v33da", "d8c4d256864474d1d58810c25ac9c9c4b01d8db2",
              "v33da-*.parquet"),
    "overlap": ("songbirdini/v33da_pp", "bfbd233f0e83a1dbb7159f0b830f2e3bda16c3d7",
                "overlap/v33da_pp_overlap-*.parquet"),
    "padded": ("songbirdini/v33da_pp", "bfbd233f0e83a1dbb7159f0b830f2e3bda16c3d7",
               "padded/v33da_pp_padded-*.parquet"),
    "overlap_padded": ("songbirdini/v33da_pp", "bfbd233f0e83a1dbb7159f0b830f2e3bda16c3d7",
                       "overlap_padded/v33da_pp_overlap_padded-*.parquet"),
}
# v33da_sample.parquet at commit 119b59088cba9b4b873a081152d7bb8bacb21f65 of marisbasha/v33da
SAMPLE_SHA256 = "03a76b19abae68dc4d17b7c1da73ea067ce908ca2681aa5c5b9dc750caab08f3"
COLUMNS = ("id", "experiment", "date", "video_stem", "bird_name", "bird_color",
           "vocalizer_idx", "n_frames", "keypoints_3d", "audio_path", "video_path",
           "event_onset_sec", "event_offset_sec", "event_onset_frame", "event_offset_frame",
           "context_pad_sec", "overlap_callers", "overlap_count",
           "overlap_caller_bird_names", "overlap_caller_bird_colors",
           "overlap_caller_onset_sec", "overlap_caller_offset_sec",
           "overlap_caller_onset_frame", "overlap_caller_offset_frame", "overlap_voc_count")


def validity(blob):
    """Shape and one letter per frame for each slot: v valid, z all zero, n not finite.

    A capital letter marks a frame equal to the one before it. No coordinate is kept.
    """
    import numpy as np
    a = np.load(io.BytesIO(blob), allow_pickle=False)
    if a.ndim != 4:
        return list(a.shape), None
    finite = np.isfinite(a).all(axis=(2, 3))
    zero = (a == 0).all(axis=(2, 3))
    same = np.zeros_like(finite)
    same[1:] = (a[1:] == a[:-1]).all(axis=(2, 3))
    letters = np.where(~finite, "n", np.where(zero, "z", "v"))
    letters = np.where(same, np.char.upper(letters), letters)
    return list(a.shape), ["".join(letters[:, slot]) for slot in range(a.shape[1])]


def records(table):
    """One dict per row that is not in the sealed group."""
    names = table.column_names
    for row in table.to_pylist():
        if row["experiment"] == SEALED:
            continue
        shape, slots = validity(row.pop("keypoints_3d"))
        yield {**{k: row[k] for k in names if k != "keypoints_3d"},
               "pose_shape": shape, "pose": slots}


def shards(out):
    import pyarrow.compute as pc
    import pyarrow.parquet as pq
    from huggingface_hub import HfFileSystem
    fs = HfFileSystem(token=False)
    summary = {}
    for bucket, (repo, revision, pattern) in RELEASES.items():
        paths = sorted(fs.glob(f"datasets/{repo}@{revision}/{pattern}"))
        kept = rows = 0
        with open(out / f"events_{bucket}.jsonl", "w", encoding="utf-8") as sink:
            for path in paths:
                with fs.open(path, "rb") as handle:
                    file = pq.ParquetFile(handle)
                    rows += file.metadata.num_rows
                    table = file.read(columns=[c for c in COLUMNS if c in file.schema_arrow.names])
                table = table.filter(pc.not_equal(table["experiment"], SEALED))
                for record in records(table):
                    sink.write(json.dumps(record) + "\n")
                    kept += 1
        summary[bucket] = {"repository": repo, "revision": revision, "shards": len(paths),
                           "rows_in_shards": rows, "rows_kept": kept}
        print(bucket, summary[bucket], flush=True)
    return summary


def stems(out):
    """Clip paths of the unsealed groups, as names only: experiment, stem, mid frame."""
    from huggingface_hub import HfApi
    repo, revision, _ = RELEASES["v33da"]
    listing = {}
    for path in HfApi(token=False).list_repo_files(repo, repo_type="dataset", revision=revision):
        parts = path.split("/")
        if parts[0] == "clips" and len(parts) == 4 and parts[1] != SEALED:
            listing.setdefault(parts[1], {}).setdefault(parts[2], []).append(parts[3])
    (out / "clips.json").write_text(json.dumps(listing), encoding="utf-8")
    return {group: len(files) for group, files in listing.items()}


def wav_header(data):
    """Channels, sample rate and frames of a RIFF file, without decoding samples."""
    if data[:4] != b"RIFF" or data[8:12] != b"WAVE":
        raise ValueError("not a RIFF WAVE file")
    at, fmt, frames = 12, None, None
    while at + 8 <= len(data):
        tag, size = data[at:at + 4], struct.unpack("<I", data[at + 4:at + 8])[0]
        if tag == b"fmt ":
            code, channels, rate, _, align, bits = struct.unpack("<HHIIHH", data[at + 8:at + 24])
            fmt = {"format": code, "channels": channels, "rate": rate, "bits": bits, "align": align}
        elif tag == b"data":
            frames = size // fmt["align"]
            break
        at += 8 + size + size % 2
    return {**fmt, "frames": frames}


def boxes(data, start=0, end=None):
    end = len(data) if end is None else end
    while start + 8 <= end:
        size, tag = struct.unpack(">I4s", data[start:start + 8])
        head = 8
        if size == 1:
            size, head = struct.unpack(">Q", data[start + 8:start + 16])[0], 16
        elif size == 0:
            size = end - start
        if size < head:
            return
        yield tag, start + head, start + size
        start += size


def find(data, path, start=0, end=None):
    """Every box at a path such as moov/trak/mdia, as (start, end) of its payload."""
    if not path:
        yield start, end
        return
    for tag, lo, hi in boxes(data, start, end):
        if tag == path[0]:
            yield from find(data, path[1:], lo, hi)


def mp4_video(data):
    """Frame count, timescale and frame durations of the video track. No image is decoded."""
    for lo, hi in find(data, (b"moov", b"trak")):
        handler = next(find(data, (b"mdia", b"hdlr"), lo, hi), None)
        if handler is None or data[handler[0] + 8:handler[0] + 12] != b"vide":
            continue
        mdhd = next(find(data, (b"mdia", b"mdhd"), lo, hi))
        version = data[mdhd[0]]
        timescale = struct.unpack(">I", data[mdhd[0] + (20 if version else 12):][:4])[0]
        stts = next(find(data, (b"mdia", b"minf", b"stbl", b"stts"), lo, hi))
        count = struct.unpack(">I", data[stts[0] + 4:stts[0] + 8])[0]
        runs = [struct.unpack(">II", data[stts[0] + 8 + 8 * i:stts[0] + 16 + 8 * i])
                for i in range(count)]
        return {"timescale": timescale, "frames": sum(n for n, _ in runs),
                "ticks": sum(n * d for n, d in runs), "runs": [list(r) for r in runs]}
    return None


def sample(folder, out):
    """The 100-event sample of the code repository, with media containers where present."""
    path = folder / "v33da_sample.parquet"
    if hashlib.sha256(path.read_bytes()).hexdigest() != SAMPLE_SHA256:
        raise ValueError(f"{path} is not the pinned version")
    import pyarrow.compute as pc
    import pyarrow.parquet as pq
    file = pq.ParquetFile(path)
    table = file.read(columns=[c for c in COLUMNS if c in file.schema_arrow.names])
    total = table.num_rows
    table = table.filter(pc.not_equal(table["experiment"], SEALED))
    kept = 0
    with open(out / "events_sample.jsonl", "w", encoding="utf-8") as sink:
        for record in records(table):
            for key, reader in (("audio_path", wav_header), ("video_path", mp4_video)):
                media = folder / (record[key] or "missing")
                record[key.replace("_path", "_container")] = (
                    reader(media.read_bytes()) if media.is_file() else None)
            sink.write(json.dumps(record) + "\n")
            kept += 1
    return {"rows": total, "rows_kept": kept}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("out", type=Path)
    parser.add_argument("--sample-dir", type=Path, required=True,
                        help="data/v33da_sample of the code repository at the pinned commit. "
                             "audit.py cannot run without it")
    parser.add_argument("--sample-only", action="store_true")
    args = parser.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)
    report = {"sealed": SEALED, "sample": sample(args.sample_dir, args.out)}
    if not args.sample_only:
        report["clip_folders"] = stems(args.out)
        report["buckets"] = shards(args.out)
    (args.out / "extract.json").write_text(json.dumps(report, indent=1), encoding="utf-8")
    print(json.dumps(report, indent=1))
