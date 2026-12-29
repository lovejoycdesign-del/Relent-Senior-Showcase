"""Hash locked production files for Gate 1 r2. Read-only."""
from __future__ import annotations

import datetime
import hashlib
from pathlib import Path

ROOT = Path(r"C:\Users\LJ Chirombo\Development\RELENT Senior Showcase")
BATCH = ROOT / "film" / "production" / "08-batch02"
OUT = BATCH / "review" / "gate1_articulation_r2"


def sha(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest().upper()


def mtime(path: Path) -> str:
    return datetime.datetime.fromtimestamp(path.stat().st_mtime).strftime("%Y-%m-%d %H:%M:%S")


def main() -> None:
    import sys

    tag = sys.argv[1] if len(sys.argv) > 1 else "before"
    lines: list[str] = []
    now = datetime.datetime.now().strftime("%A, %b %d, %Y, %I:%M %p ET")
    lines.append(f"checked {now}")
    lines.append(f"Gate 1 r2 locked hashes {tag.upper()} edits")

    files: list[Path] = []
    for shot in range(7, 13):
        files.append(BATCH / "assets" / "layered_approved" / f"shot{shot:02d}-bg.png")
        files.append(BATCH / "assets" / f"shot{shot:02d}-plate.png")
    files.append(BATCH / "ae" / "RELENT_Batch02.aep")
    for p in files:
        st = p.stat()
        lines.append(f"{p.relative_to(BATCH)}\t{sha(p)}\t{st.st_size}\t{mtime(p)}")

    zipf = BATCH / "assets" / "layered_repaired_chatgpt" / "RELENT_Batch02_Repaired_Review.zip"
    if zipf.exists():
        lines.append(f"zip\t{sha(zipf)}\t{zipf.stat().st_size}\t{mtime(zipf)}")

    extract = BATCH / "assets" / "layered_repaired_chatgpt" / "RELENT_Batch02_Repaired_Review"
    n = 0
    for p in sorted(extract.rglob("*")):
        if p.is_file():
            n += 1
            lines.append(f"extract\t{p.relative_to(extract)}\t{sha(p)}\t{p.stat().st_size}")
    lines.append(f"extract file count\t{n}")

    bg_review = BATCH / "assets" / "backgrounds_approved_review"
    for p in sorted(bg_review.rglob("*.png")):
        lines.append(f"bg_review\t{p.relative_to(BATCH)}\t{sha(p)}\t{p.stat().st_size}")

    layered = BATCH / "assets" / "layered_approved"
    for p in sorted(layered.glob("*.png")):
        st = p.stat()
        lines.append(f"layered_approved\t{p.name}\t{sha(p)}\t{st.st_size}\t{mtime(p)}")

    checkpoints = [
        BATCH / "assets" / "layered_v2",
        BATCH / "assets" / "_rebuild",
        BATCH / "assets" / "_prev_polish",
        BATCH / "assets" / "layered_v51",
    ]
    for ck in checkpoints:
        if not ck.exists():
            lines.append(f"checkpoint missing\t{ck.relative_to(BATCH)}")
            continue
        for p in sorted(ck.rglob("*")):
            if p.is_file():
                lines.append(f"checkpoint\t{p.relative_to(BATCH)}\t{sha(p)}\t{p.stat().st_size}")

    g1 = BATCH / "review" / "gate1_articulation"
    for shot in ("shot07", "shot09"):
        d = g1 / shot
        if d.exists():
            for p in sorted(d.rglob("*")):
                if p.is_file():
                    lines.append(f"gate1_{shot}\t{p.relative_to(g1)}\t{sha(p)}\t{p.stat().st_size}")
    for p in sorted((g1 / "corrected_layers").rglob("*")):
        if p.is_file():
            lines.append(f"gate1_corrected\t{p.relative_to(g1)}\t{sha(p)}\t{p.stat().st_size}")

    out = OUT / f"_locked_hashes_{tag}.txt"
    out.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"wrote {out} lines {len(lines)}")


if __name__ == "__main__":
    main()
