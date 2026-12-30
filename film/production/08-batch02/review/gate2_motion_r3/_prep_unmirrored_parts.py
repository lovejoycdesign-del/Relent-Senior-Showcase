"""Copy unmirrored Gate 2 R2 walk parts into the R3 working folder.

Reads R2 articulated banks. Does not write into gate2_motion_r2.
Only bank A is copied: those cuts keep the approved shoe directions.
"""
from __future__ import annotations

import json
import shutil
from pathlib import Path

ROOT = Path(r"C:\Users\LJ Chirombo\Development\RELENT Senior Showcase")
R2 = ROOT / r"film\production\08-batch02\review\gate2_motion_r2\assets"
R3 = ROOT / r"film\production\08-batch02\review\gate2_motion_r3\assets"


def copy_named(src_dir: Path, dest_dir: Path, names: list[str]) -> None:
    dest_dir.mkdir(parents=True, exist_ok=True)
    for name in names:
        src = src_dir / name
        if not src.exists():
            raise SystemExit(f"missing {src}")
        shutil.copy2(src, dest_dir / name)


def main() -> None:
    s12 = R2 / "shot12_articulated"
    d12 = R3 / "shot12_articulated"
    copy_named(
        s12,
        d12,
        [
            "shot12-a-right-thigh.png",
            "shot12-a-right-shin.png",
            "shot12-a-right-foot.png",
            "shot12-a-left-thigh.png",
            "shot12-a-left-shin.png",
            "shot12-a-left-foot.png",
            "shot12-a-underlap.png",
            "shot12-torso-body.png",
            "shot12-backpack.png",
            "shot12-shadow.png",
            "shot12_walk_banks.json",
        ],
    )
    banks = json.loads((s12 / "shot12_walk_banks.json").read_text(encoding="utf-8"))
    (d12 / "shot12_walk.json").write_text(
        json.dumps({"joints": banks["joints_a"], "source": "R2 bank A, unmirrored"}, indent=2),
        encoding="utf-8",
    )

    s07 = R2 / "shot07_articulated"
    d07 = R3 / "shot07_articulated"
    copy_named(
        s07,
        d07,
        [
            "shot07-a-right-thigh.png",
            "shot07-a-right-shin.png",
            "shot07-a-right-foot.png",
            "shot07-a-left-thigh.png",
            "shot07-a-left-shin.png",
            "shot07-a-left-foot.png",
            "shot07-torso.png",
            "shot07-shadow.png",
            "shot07_walk_banks.json",
        ],
    )
    banks07 = json.loads((s07 / "shot07_walk_banks.json").read_text(encoding="utf-8"))
    (d07 / "shot07_walk.json").write_text(
        json.dumps({"joints": banks07["joints_a"], "source": "R2 bank A, unmirrored"}, indent=2),
        encoding="utf-8",
    )

    s08 = R2 / "shot08_articulated"
    d08 = R3 / "shot08_articulated"
    copy_named(
        s08,
        d08,
        [
            "shot08-contact-shadow.png",
            "shot08-legs.png",
            "shot08-torso.png",
            "shot08-upper-arm.png",
            "shot08-forearm-hand.png",
            "shot08-carton.png",
            "shot08-raised-arm.png",
            "shot08-body.png",
        ],
    )
    print("copied unmirrored working parts into", R3)


if __name__ == "__main__":
    main()
