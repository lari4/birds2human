"""Verify the bundled studies offline. Downloads and local S02, S06, S08, S09, S10, S15 and S17 files are opt-in."""

import argparse
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import urllib.request

ROOT = Path(__file__).resolve().parents[1]
UPSTREAM = {
    "Manucript_Data.xlsx": (
        "https://raw.githubusercontent.com/vallentinlab/SocialContext_calls_HVC/"
        "302813b411c1b21c70683baf10226caf873730c0/Manucript_Data.xlsx",
        "9e727f72c6542047ca7254c8af812f5acab9e7d588b7028e9dc62e86ac30ccbd",
    ),
    "TrialData.csv": (
        "https://raw.githubusercontent.com/theunissenlab/zebra-finch-memory/"
        "68a52c100898ca7f932064d59a1c3b75a0fcc023/TrialData.csv",
        "622f62a4ef60dacc0d41c4a3a7cfa3af756280529fb8b246a41725efdb44fb92",
    ),
}


def inputs(folder, download):
    paths = []
    for name, (url, digest) in UPSTREAM.items():
        path = folder / name
        if not path.exists():
            if not download:
                raise ValueError(f"{name} missing in {folder}. See SOURCES.md.")
            print(f"Downloading {name} from the research team's repository", flush=True)
            with urllib.request.urlopen(url, timeout=60) as response:
                data = response.read(25_000_000)
            if hashlib.sha256(data).hexdigest() != digest:
                raise ValueError(f"Unexpected download for {name}. Nothing saved.")
            folder.mkdir(parents=True, exist_ok=True)
            with path.open("xb") as f:
                f.write(data)
        if hashlib.sha256(path.read_bytes()).hexdigest() != digest:
            raise ValueError(f"Check the version of {path}. Existing file left alone.")
        paths.append(path)
    return paths


def verify(name, script="run.py", args=(), flags=(), reference="reference.json"):
    folder = ROOT / "experiments" / name
    actual = json.loads(subprocess.check_output([sys.executable, *flags, folder / script, *args]))
    expected = json.loads((folder / reference).read_text(encoding="utf-8"))
    if actual != expected:
        raise ValueError(f"{name} differs from {reference}. Inspect the direct run.")
    print(f"PASS  {name} matches {reference}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data-dir", type=Path, help="Also run both zebra finch studies")
    parser.add_argument("--download", action="store_true",
                        help="Fetch missing inputs into --data-dir or ignored data/")
    parser.add_argument("--s08-dir", type=Path,
                        help="Also recount H05 coverage from local S08 MABI files. Never downloads")
    parser.add_argument("--s09-file", type=Path,
                        help="Also recheck the H06 playback clock from a local S09 dataset.csv. "
                             "Never downloads")
    parser.add_argument("--s15-dir", type=Path,
                        help="Also recount H05 coverage from local S15 Western Ghats files. Never downloads")
    parser.add_argument("--s06-dir", type=Path,
                        help="Also rescore the H04 held-out sets from local S06 tables. Never downloads")
    parser.add_argument("--s17-file", type=Path,
                        help="Also rerun the A08 S17 unit-key audit on a local workbook. "
                             "Keep its original file name, which the report records. Never downloads")
    parser.add_argument("--s02-wav-dir", type=Path,
                        help="Also relist the A10 member names from a local copy of the S02 playback "
                             "archive. Reads tar headers, including those of the nested tars, "
                             "and the text of help.txt. Decodes no audio. Never downloads")
    parser.add_argument("--s02-dir", type=Path,
                        help="Also rerun the A09 table audit and the B05 test on a folder with the four "
                             "S02 table archives. Never downloads")
    parser.add_argument("--s10-extract", type=Path,
                        help="Also rerun the H07 audit on a folder written by "
                             "experiments/h07_sync/extract.py. Never downloads")
    args = parser.parse_args()
    try:
        verify("h03_alarm")
        sample = ROOT / "experiments/h05_chorus/example.csv"
        verify("h05_chorus", "audit.py", [sample, "--a", "A", "--b", "B", "--band", "2000", "3000"])
        # A10's cross-listener table needs no archive: it is rebuilt from two committed files.
        verify("h01_stimulus_names", "cross.py", flags=["-I"], reference="cross.json")
        if args.s08_dir:
            # Isolated mode keeps Python from importing anything beside the data.
            verify("h05_mabi_coverage", "coverage.py", [args.s08_dir], flags=["-I"])
        else:
            print("Optional H05 MABI coverage requires --s08-dir PATH. See SOURCES.md.")
        if args.s09_file:
            verify("h06_timing", "timing.py", [args.s09_file], flags=["-I"])
        else:
            print("Optional H06 clock audit requires --s09-file PATH. See SOURCES.md.")
        if args.s15_dir:
            verify("h05_ghats_coverage", "coverage.py", [args.s15_dir], flags=["-I"])
        else:
            print("Optional H05 Western Ghats coverage requires --s15-dir PATH. See SOURCES.md.")
        if args.s06_dir:
            verify("h04_transfer", args=[args.s06_dir], flags=["-I"])
        else:
            print("Optional H04 held-out sets require --s06-dir PATH. "
                  "See experiments/h04_transfer/README.md.")
        if args.s17_file:
            verify(
                "h04_duet_key",
                "inventory.py",
                ["audit", args.s17_file, "--columns", ROOT / "experiments/h04_duet_key/columns.json"],
                flags=["-I"],
            )
        else:
            print("Optional H04 S17 unit-key audit requires --s17-file PATH. "
                  "See experiments/h04_duet_key/README.md.")
        if args.s02_dir:
            verify(
                "h01_mate_audit",
                "inventory.py",
                ["audit", args.s02_dir, "--columns", ROOT / "experiments/h01_mate_audit/columns.json"],
                flags=["-I"],
            )
            verify(
                "h01_mate_audit",
                "post_hoc.py",
                [args.s02_dir, "--columns", ROOT / "experiments/h01_mate_audit/columns.json"],
                flags=["-I"],
                reference="post_hoc.json",
            )
            verify("h01_mate_audit", "silence.py", [args.s02_dir], flags=["-I"], reference="silence.json")
            verify("h01_mate_test", args=[args.s02_dir], flags=["-I"])
        else:
            print("Optional H01 S02 table audit and test require --s02-dir PATH. "
                  "See experiments/h01_mate_audit/README.md.")
        if args.s02_wav_dir:
            verify("h01_stimulus_names", "names.py", [args.s02_wav_dir], flags=["-I"])
            verify("h01_stimulus_names", "nested.py", [args.s02_wav_dir], flags=["-I"], reference="nested.json")
        else:
            print("Optional H01 S02 playback name listing requires --s02-wav-dir PATH. "
                  "See experiments/h01_stimulus_names/README.md.")
        if args.s10_extract:
            verify("h07_sync", "audit.py", [args.s10_extract], flags=["-I"])
        else:
            print("Optional H07 audit requires --s10-extract PATH. See experiments/h07_sync.")
        if args.data_dir or args.download:
            book, trials = inputs(args.data_dir or ROOT / "data", args.download)
            verify("h01_familiarity", args=[book])
            verify("h02_memory", args=[trials])
        else:
            print("Optional H01 and H02 require --data-dir PATH or --download.")
    except (OSError, ValueError, subprocess.CalledProcessError) as err:
        parser.exit(1, f"ERROR  {err}\n")


if __name__ == "__main__":
    main()
