#!/usr/bin/env python3
"""Preview or copy numbered image files from one directory to another."""

import argparse
import os
from pathlib import Path
import re
import shutil
import sys

IMAGE_SUFFIXES = {
    ".jpg", ".jpeg", ".png", ".webp", ".heic", ".heif",
    ".gif", ".tiff", ".tif", ".avif",
}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--prefix", required=True)
    parser.add_argument("--apply", action="store_true", help="write copies (default: preview)")
    args = parser.parse_args()

    if not re.fullmatch(r"[A-Za-z0-9_-]+", args.prefix):
        parser.error("prefix must contain only ASCII letters, digits, underscores, or hyphens")

    try:
        source = args.source.resolve(strict=True)
        output = args.output.resolve()
        if not source.is_dir():
            raise ValueError(f"source is not a directory: {source}")
        if source == output:
            raise ValueError("output must differ from source")

        files = sorted(
            (p for p in source.iterdir()
             if not p.is_symlink() and p.is_file() and p.suffix.lower() in IMAGE_SUFFIXES),
            key=lambda p: (p.name.casefold(), p.name),
        )
        mappings = [
            (p, f"{args.prefix}-{i:03d}{p.suffix.lower()}")
            for i, p in enumerate(files, 1)
        ]

        if args.apply:
            if output.exists() and not output.is_dir():
                raise ValueError(f"output is not a directory: {output}")

            def check_targets():
                if output.is_dir():
                    existing = {p.name.casefold() for p in output.iterdir()}
                else:
                    existing = set()
                conflicts = [
                    name for _, name in mappings
                    if name.casefold() in existing
                    or os.path.lexists(output / name)
                ]
                if conflicts:
                    raise FileExistsError(
                        "output target already exists: " + ", ".join(conflicts)
                    )

            check_targets()
            made_dir = not output.exists()
            if made_dir:
                output.mkdir(parents=True)
            created = []
            try:
                check_targets()
                for source_file, name in mappings:
                    target = output / name
                    with target.open("xb") as dst:
                        st = os.fstat(dst.fileno())
                        created.append((target, st.st_dev, st.st_ino))
                        with source_file.open("rb") as src:
                            shutil.copyfileobj(src, dst)
            except Exception:
                for path, device, inode in reversed(created):
                    try:
                        st = path.lstat()
                        if (st.st_dev, st.st_ino) == (device, inode):
                            path.unlink()
                    except OSError:
                        pass
                if made_dir:
                    try:
                        output.rmdir()
                    except OSError:
                        pass
                raise

        for source_file, name in mappings:
            print(f"{source_file.name} -> {name}")

    except (OSError, ValueError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
