#!/usr/bin/env python3
"""A10 · List the member names of the S02 playback archive. Headers only.

Reads the tar headers of `wav_files_playback.tar` and prints JSON with each
member's path, byte size and type. The archive is hashed to check the pin. No
member is extracted, and no audio is decoded or played. Standard library only.

    python3 -I experiments/h01_stimulus_names/names.py PATH_TO_FOLDER
"""

import argparse
import collections
import hashlib
import json
import sys
import tarfile
from pathlib import Path, PurePosixPath

RUN = "A10"
NAME = "wav_files_playback.tar"
PIN = {"bytes": 21430784, "md5": "b4b48f2ce97c7b6976094f124f6b812d"}
MAX_MEMBERS = 5000


class Stop(Exception):
    pass


def kind(info):
    if info.isfile():
        return "file"
    if info.isdir():
        return "directory"
    return "other"


def listing(directory, name=NAME, pin=None):
    pin = PIN if pin is None else pin
    path = Path(directory) / name
    if not path.is_file():
        raise Stop(f"missing input {name}")
    raw = path.read_bytes()
    md5 = hashlib.md5(raw).hexdigest()
    if len(raw) != pin["bytes"] or md5 != pin["md5"]:
        raise Stop(f"{name} differs from the pin")
    try:
        with tarfile.open(path, mode="r:") as tar:
            infos = tar.getmembers()
    except tarfile.TarError as exc:
        raise Stop(f"{name}: not a plain tar archive ({type(exc).__name__})")
    if len(infos) > MAX_MEMBERS:
        raise Stop(f"{name}: more members than the cap")
    members = [{"path": info.name, "bytes": info.size, "type": kind(info)} for info in infos]
    members.sort(key=lambda m: m["path"])
    files = [m for m in members if m["type"] == "file"]
    return {
        "run": RUN,
        "file": {"name": name, "bytes": len(raw), "md5": md5, "sha256": hashlib.sha256(raw).hexdigest()},
        "members": members,
        "counts": {
            "members": len(members),
            "files": len(files),
            "directories": sum(m["type"] == "directory" for m in members),
            "other": sum(m["type"] == "other" for m in members),
            "by_extension": dict(sorted(collections.Counter(
                PurePosixPath(m["path"]).suffix.lower() or "(none)" for m in files).items())),
            "by_folder": dict(sorted(collections.Counter(
                str(PurePosixPath(m["path"]).parent) for m in files).items())),
            "file_bytes": sum(m["bytes"] for m in files),
        },
    }


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("directory", type=Path)
    args = parser.parse_args(argv)
    try:
        result = listing(args.directory)
    except Stop as exc:
        print(f"STOP: {exc}", file=sys.stderr)
        return 2
    sys.stdout.write(json.dumps(result, ensure_ascii=False, indent=2, sort_keys=True) + "\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
