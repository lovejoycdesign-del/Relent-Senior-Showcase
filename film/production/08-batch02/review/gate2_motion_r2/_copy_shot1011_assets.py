"""Copy Shot 10 and 11 working layers. Locked sources stay read-only."""
from __future__ import annotations

import shutil
from pathlib import Path

ROOT = Path(r"C:\Users\LJ Chirombo\Development\RELENT Senior Showcase")
BATCH = ROOT / r"film\production\08-batch02"
R3 = BATCH / r"review\gate1_articulation_r3\corrected_layers"
OUT = BATCH / r"review\gate2_motion_r2\assets"

COPIES = [
    (R3 / "shot10" / "shot10-body.png", OUT / "shot10_preserved" / "shot10-body.png"),
    (R3 / "shot10" / "shot10-carton.png", OUT / "shot10_preserved" / "shot10-carton.png"),
    (R3 / "shot10" / "shot10-scan-arm.png", OUT / "shot10_preserved" / "shot10-scan-arm.png"),
    (R3 / "shot11" / "shot11-body.png", OUT / "shot11_preserved" / "shot11-body.png"),
    (R3 / "shot11" / "shot11-head-support.png", OUT / "shot11_preserved" / "shot11-head-support.png"),
]


def main() -> None:
    for src, dest in COPIES:
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(src, dest)
        print(dest.name, dest.stat().st_size)


if __name__ == "__main__":
    main()
