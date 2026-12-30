"""Hash locked production files for Gate 2 R3. Read-only."""
from __future__ import annotations

import datetime
import hashlib
import sys
from pathlib import Path

ROOT = Path(r"C:\Users\LJ Chirombo\Development\RELENT Senior Showcase")
BATCH = ROOT / "film" / "production" / "08-batch02"
OUT = BATCH / "review" / "gate2_motion_r3"


def sha(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest().upper()


def mtime(path: Path) -> str:
    return datetime.datetime.fromtimestamp(path.stat().st_mtime).strftime("%Y-%m-%d %H:%M:%S")


def add_tree(lines: list[str], root: Path, tag: str, base: Path) -> int:
    n = 0
    if not root.exists():
        lines.append(f"{tag} missing\t{root}")
        return 0
    for p in sorted(root.rglob("*")):
        if p.is_file():
            n += 1
            lines.append(f"{tag}\t{p.relative_to(base)}\t{sha(p)}\t{p.stat().st_size}")
    return n


def main() -> None:
    tag = sys.argv[1] if len(sys.argv) > 1 else "before"
    OUT.mkdir(parents=True, exist_ok=True)
    lines: list[str] = []
    now = datetime.datetime.now().strftime("%A, %b %d, %Y, %I:%M %p ET")
    lines.append(f"checked {now}")
    lines.append(f"Gate 2 R3 locked hashes {tag.upper()} motion work")

    files: list[Path] = []
    for shot in range(7, 13):
        files.append(BATCH / "assets" / "layered_approved" / f"shot{shot:02d}-bg.png")
        files.append(BATCH / "assets" / f"shot{shot:02d}-plate.png")
    files.append(BATCH / "ae" / "RELENT_Batch02.aep")
    files.append(BATCH / "ae" / "RELENT_Batch02_Gate2_preview.aep")
    files.append(BATCH / "ae" / "RELENT_Batch02_Gate2_R2_preview.aep")
    files.append(
        ROOT
        / "film"
        / "production"
        / "06-shot-06"
        / "ae"
        / "FULLBODY_walk_interactive"
        / "RELENT_FULLBODY_Walk_Rig_v22_AE2027.aep"
    )
    v22 = (
        ROOT
        / "film"
        / "production"
        / "06-shot-06"
        / "ae"
        / "FULLBODY_walk_interactive"
        / "RELENT_FULLBODY_Walk_Rig_v22.aep"
    )
    if v22.exists():
        files.append(v22)
    for p in files:
        st = p.stat()
        rel = p.relative_to(ROOT)
        lines.append(f"{rel}\t{sha(p)}\t{st.st_size}\t{mtime(p)}")

    zipf = BATCH / "assets" / "layered_repaired_chatgpt" / "RELENT_Batch02_Repaired_Review.zip"
    if zipf.exists():
        lines.append(f"zip\t{sha(zipf)}\t{zipf.stat().st_size}\t{mtime(zipf)}")

    extract = BATCH / "assets" / "layered_repaired_chatgpt" / "RELENT_Batch02_Repaired_Review"
    n_extract = add_tree(lines, extract, "extract", extract)
    lines.append(f"extract file count\t{n_extract}")

    n_pkg = add_tree(lines, BATCH / "assets" / "layered_repaired_chatgpt", "chatgpt_pkg", BATCH)
    lines.append(f"chatgpt_pkg file count\t{n_pkg}")

    n_bg = add_tree(lines, BATCH / "assets" / "backgrounds_approved_review", "bg_review", BATCH)
    lines.append(f"bg_review file count\t{n_bg}")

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

    for folder, tag_name in (
        (BATCH / "review" / "gate1_articulation", "gate1"),
        (BATCH / "review" / "gate1_articulation_r2", "gate1_r2"),
        (BATCH / "review" / "gate1_articulation_r3", "gate1_r3"),
        (BATCH / "review" / "gate2_motion", "gate2"),
        (BATCH / "review" / "gate2_motion_r2", "gate2_r2"),
    ):
        n = add_tree(lines, folder, tag_name, folder)
        lines.append(f"{tag_name} file count\t{n}")

    for zip_name in (
        "RELENT_Batch02_Gate1_R2_ChatGPT_Review.zip",
        "RELENT_Batch02_Gate1_R3_ChatGPT_Review.zip",
        "RELENT_Batch02_Gate2_ChatGPT_Review.zip",
        "RELENT_Batch02_Gate1_ChatGPT_Review.zip",
        "RELENT_Batch02_Gate2_R2_ChatGPT_Review.zip",
    ):
        zp = ROOT / zip_name
        if zp.exists():
            lines.append(f"review_zip\t{zip_name}\t{sha(zp)}\t{zp.stat().st_size}\t{mtime(zp)}")
        else:
            lines.append(f"review_zip missing\t{zip_name}")

    out = OUT / f"_locked_hashes_{tag}.txt"
    out.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"wrote {out} lines {len(lines)}")


if __name__ == "__main__":
    main()
