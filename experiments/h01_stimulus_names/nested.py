#!/usr/bin/env python3
"""A10, post hoc · List the members of the tars nested in the S02 playback archive.

The frozen listing found six nested tars and a short text file, and no audio
member at the top level. This script goes one level down, which the frozen
plan did not provide for. It holds each nested tar in memory, reads its
headers and prints path, byte size and type. It also prints the text of
members ending in `.txt` up to 2,000 bytes. No audio member is extracted,
decoded or played.

    python3 -I experiments/h01_stimulus_names/nested.py PATH_TO_FOLDER
"""

import argparse
import collections
import io
import json
import sys
import tarfile
from pathlib import Path, PurePosixPath

sys.path.insert(0, str(Path(__file__).resolve().parent))
import names  # noqa: E402

MAX_TEXT = 2000


def nested(directory, name=names.NAME, pin=None):
    top = names.listing(directory, name=name, pin=pin)
    result = {"run": names.RUN, "post_hoc": "headers of nested tars and text of small .txt members", "archives": {}, "text": {}}
    with tarfile.open(Path(directory) / name, mode="r:") as tar:
        for info in tar.getmembers():
            if not info.isfile():
                continue
            suffix = PurePosixPath(info.name).suffix.lower()
            if suffix == ".txt" and info.size <= MAX_TEXT:
                result["text"][info.name] = tar.extractfile(info).read().decode("utf-8", "replace")
            if suffix != ".tar":
                continue
            try:
                with tarfile.open(fileobj=io.BytesIO(tar.extractfile(info).read()), mode="r:") as inner:
                    infos = inner.getmembers()
            except tarfile.TarError as exc:
                raise names.Stop(f"{info.name}: not a plain tar archive ({type(exc).__name__})")
            if len(infos) > names.MAX_MEMBERS:
                raise names.Stop(f"{info.name}: more members than the cap")
            members = sorted(({"path": m.name, "bytes": m.size, "type": names.kind(m)} for m in infos), key=lambda m: m["path"])
            files = [m for m in members if m["type"] == "file"]
            result["archives"][info.name] = {
                "members": members,
                "files": len(files),
                "other": sum(m["type"] == "other" for m in members),
                "by_extension": dict(sorted(collections.Counter(
                    PurePosixPath(m["path"]).suffix.lower() or "(none)" for m in files).items())),
            }
    result["file"] = top["file"]
    return result


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("directory", type=Path)
    args = parser.parse_args(argv)
    try:
        result = nested(args.directory)
    except names.Stop as exc:
        print(f"STOP: {exc}", file=sys.stderr)
        return 2
    sys.stdout.write(json.dumps(result, ensure_ascii=False, indent=2, sort_keys=True) + "\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
