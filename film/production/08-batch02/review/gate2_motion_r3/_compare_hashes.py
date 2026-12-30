"""Compare locked hashes before and after Gate 2 R3."""
from __future__ import annotations

from pathlib import Path

OUT = Path(r"C:\Users\LJ Chirombo\Development\RELENT Senior Showcase") / (
    r"film\production\08-batch02\review\gate2_motion_r3"
)


def body(path: Path) -> list[str]:
    lines = path.read_text(encoding="utf-8").splitlines()
    return [line for line in lines if line and not line.startswith("checked ") and not line.startswith("Gate 2 R3")]


def main() -> None:
    before = body(OUT / "_locked_hashes_before.txt")
    after = body(OUT / "_locked_hashes_after.txt")
    changed = []
    if len(before) != len(after):
        changed.append(f"line count before {len(before)} after {len(after)}")
    for i, (b, a) in enumerate(zip(before, after), start=1):
        if b != a:
            changed.append(f"line {i}")
            changed.append("BEFORE " + b)
            changed.append("AFTER  " + a)
    status = "UNCHANGED" if not changed else "CHANGED"
    text = "\n".join(
        [
            f"before lines {len(before)}",
            f"after lines {len(after)}",
            f"differing lines {0 if not changed else sum(1 for c in changed if c.startswith('line '))}",
            status,
        ]
        + changed[:80]
    ) + "\n"
    (OUT / "_locked_hash_compare.txt").write_text(text, encoding="utf-8")
    print(text)


if __name__ == "__main__":
    main()
