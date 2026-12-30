"""Build the Gate 2 R2 ChatGPT review ZIP from the R2 review folder."""
from __future__ import annotations

import zipfile
from pathlib import Path

ROOT = Path(r"C:\Users\LJ Chirombo\Development\RELENT Senior Showcase")
REVIEW = ROOT / r"film\production\08-batch02\review\gate2_motion_r2"
ZIP_PATH = ROOT / "RELENT_Batch02_Gate2_R2_ChatGPT_Review.zip"

INCLUDE_DIRS = ("assets", "previews", "builders")
INCLUDE_FILES = (
    "GATE2_R2_REPORT.md",
    "RELENT_Batch02_Gate2_R2_preview.aep",
    "_locked_hashes_before.txt",
    "_locked_hashes_after.txt",
    "_locked_hash_compare.txt",
)


def main() -> None:
    if ZIP_PATH.exists():
        ZIP_PATH.unlink()
    count = 0
    with zipfile.ZipFile(ZIP_PATH, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        for name in INCLUDE_FILES:
            path = REVIEW / name
            if not path.exists():
                raise SystemExit(f"missing {path}")
            zf.write(path, f"gate2_motion_r2/{name}")
            count += 1
        for folder in INCLUDE_DIRS:
            root = REVIEW / folder
            for path in sorted(root.rglob("*")):
                if path.is_file():
                    rel = path.relative_to(REVIEW).as_posix()
                    zf.write(path, f"gate2_motion_r2/{rel}")
                    count += 1
    print(f"wrote {ZIP_PATH}")
    print(f"files {count}")
    print(f"bytes {ZIP_PATH.stat().st_size}")


if __name__ == "__main__":
    main()
