#!/usr/bin/env python3
"""Hand the finished front page to the make.fun kit.

The artwork for this entry is the pre-rendered ``entry.png`` that
sits in this same directory — the full-day v2 front page for Friday
27 November 2026 (34 dated stories, 8 regions, 13 fields, 12 vector
scenes, UTC timeline & date-check audit), superseding the v1
partial-day entry.  This program does no rendering of its own: it
copies that committed image into the folder named by the
``MAKEFUN_OUTPUT_DIR`` environment variable, which is where the kit
looks for the entry output.

Before copying, the program confirms the file really is a PNG (by
its 8-byte magic header) and that its sha256 matches the hash of
the committed ``entry.png`` pinned in ``EXPECTED_SHA256``; after
copying, it confirms the copy's sha256 matches that same pinned
hash and prints it.  A bad source, a changed image, or a damaged
copy stops the program with a non-zero exit code instead of
handing the kit a broken or unexpected file.
"""

import hashlib
import os
import shutil
import sys
from pathlib import Path

MAGIC = b"\x89PNG\r\n\x1a\n"

# sha256 of the committed entry.png (v2 full-day entry).  The program
# refuses to hand the kit any other bytes: if the image in the repo
# ever changes, this constant must be updated to match, or the run
# fails loudly instead of silently shipping a different picture.
EXPECTED_SHA256 = "0720712e08d47af095474138d395c7c003f8a6a3b937d7687dff35ce0930eb97"


def digest(path):
    """Return the hex sha256 of the file at *path*."""
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 16), b""):
            h.update(chunk)
    return h.hexdigest()


def run():
    here = Path(__file__).resolve().parent
    source = here / "entry.png"

    if not source.exists():
        print(f"error: {source} is missing", file=sys.stderr)
        return 1

    with open(source, "rb") as fh:
        head = fh.read(len(MAGIC))
    if head != MAGIC:
        print(f"error: {source} is not a PNG file "
              f"(magic header {head!r})", file=sys.stderr)
        return 1

    source_digest = digest(source)
    if source_digest != EXPECTED_SHA256:
        print(f"error: {source} sha256 {source_digest} does not match "
              f"the committed entry.png hash {EXPECTED_SHA256}",
              file=sys.stderr)
        return 1
    print(f"source verified: {source} sha256 {source_digest} "
          f"(v2 full-day entry, 34 stories)")

    dest_dir = os.environ.get("MAKEFUN_OUTPUT_DIR")
    if not dest_dir:
        print("error: MAKEFUN_OUTPUT_DIR is not set; run as "
              "MAKEFUN_OUTPUT_DIR=<dir> python3 main.py", file=sys.stderr)
        return 1

    target_dir = Path(dest_dir)
    target_dir.mkdir(parents=True, exist_ok=True)
    target = target_dir / source.name
    shutil.copyfile(source, target)

    if target.stat().st_size == 0:
        print(f"error: copied file is empty: {target}", file=sys.stderr)
        return 1

    target_digest = digest(target)
    if target_digest != EXPECTED_SHA256:
        print(f"error: copied file sha256 {target_digest} does not "
              f"match expected {EXPECTED_SHA256}", file=sys.stderr)
        return 1

    print(f"{target} ({target.stat().st_size} bytes, "
          f"sha256 {target_digest})")
    return 0


if __name__ == "__main__":
    raise SystemExit(run())
