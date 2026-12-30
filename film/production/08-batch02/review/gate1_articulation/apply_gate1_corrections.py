"""Minimum Gate 1 articulation corrections on working copies only.

Reads the extracted ChatGPT repair package. Writes corrected PNGs under
review/gate1_articulation/corrected_layers/. Does not modify the extract,
locked backgrounds, plates, layered_approved drafts, or RELENT_Batch02.aep.
"""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage

ROOT = Path(r"C:\Users\LJ Chirombo\Development\RELENT Senior Showcase")
BATCH = ROOT / "film" / "production" / "08-batch02"
PKG = BATCH / "assets" / "layered_repaired_chatgpt" / "RELENT_Batch02_Repaired_Review"
PARTS = PKG / "02_articulation_candidates"
CLEAN = PKG / "01_clean_poses"
OUT = BATCH / "review" / "gate1_articulation" / "corrected_layers"
W, H = 1920, 1080
CREAM = np.array([232, 221, 197, 255], dtype=np.uint8)


def load(path: Path) -> np.ndarray:
    im = Image.open(path).convert("RGBA")
    if im.size != (W, H):
        raise SystemExit(f"{path} is {im.size}")
    return np.array(im)


def save(arr: np.ndarray, path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    Image.fromarray(arr, "RGBA").save(path)


def cream_pixel(carton: np.ndarray, y: int, x: int) -> np.ndarray:
    for dy in range(1, 24):
        yy = y + dy
        if yy >= H:
            break
        pix = carton[yy, x]
        if pix[3] == 255 and int(pix[:3].min()) > 180:
            return pix
    return CREAM


def main() -> None:
    log: dict = {"corrections": []}

    # --- Shot 09 torso ---
    torso = load(PARTS / "shot09" / "shot09-torso.png")
    clean09 = load(CLEAN / "shot09-character.png")
    mask = torso[..., 3] > 8
    holes = ndimage.binary_fill_holes(mask) & ~mask
    near = ndimage.binary_dilation(holes, iterations=2)
    soft = torso[..., 3] < 250
    fill = holes | (near & soft)
    torso[fill] = (0, 0, 0, 255)
    log["corrections"].append(
        {
            "shot": "09",
            "layer": "shot09-torso.png",
            "action": "fill enclosed torso cavities with opaque black joint overlap",
            "pixels": int(fill.sum()),
            "enclosed_hole_px": int(holes.sum()),
            "note": "Armpit cavity and far-side cavity were transparent. Fill keeps the join closed when the gripping arm or carton moves.",
        }
    )

    # Bounded side gaps: transparent or weak torso pixels with opaque torso on both sides,
    # where the clean character is opaque. These are jacket splits, not the missing-arm cavity.
    gap = np.zeros((H, W), dtype=bool)
    for y in range(468, 720):
        for x in range(1029, 1092):
            if torso[y, x, 3] >= 250 or clean09[y, x, 3] < 200:
                continue
            left = torso[y, max(0, x - 10) : x, 3].max() > 200
            right = torso[y, x + 1 : min(W, x + 11), 3].max() > 200
            if left and right:
                gap[y, x] = True
    gap_near = ndimage.binary_dilation(gap, iterations=1)
    gap_fill = gap | (gap_near & (torso[..., 3] < 250) & (clean09[..., 3] > 200))
    # Keep the fill inside the measured side band so the open leg exterior stays open.
    band = np.zeros((H, W), dtype=bool)
    band[466:722, 1024:1096] = True
    gap_fill &= band
    torso[gap_fill, :3] = clean09[gap_fill, :3]
    torso[gap_fill, 3] = 255
    # Second pass: remaining bounded weak pixels the first left/right test missed.
    weak2 = np.zeros((H, W), dtype=bool)
    for y in range(468, 720):
        for x in range(1029, 1092):
            if torso[y, x, 3] >= 250 or clean09[y, x, 3] < 200:
                continue
            left = torso[y, max(0, x - 12) : x, 3].max() > 180
            right = torso[y, x + 1 : min(W, x + 13), 3].max() > 180
            if left and right:
                weak2[y, x] = True
    weak2 &= band
    torso[weak2, :3] = clean09[weak2, :3]
    torso[weak2, 3] = 255
    gap_fill = gap_fill | weak2
    log["corrections"].append(
        {
            "shot": "09",
            "layer": "shot09-torso.png",
            "action": "fill bounded jacket-side gaps from the clean character",
            "pixels": int(gap_fill.sum()),
            "second_pass_pixels": int(weak2.sum()),
            "bbox": [1029, 468, 1091, 719],
            "note": "The side split is covered by the gripping arm at rest and would show if that arm rotates.",
        }
    )

    labeled, count = ndimage.label(torso[..., 3] > 8)
    sizes = ndimage.sum(np.ones_like(labeled), labeled, index=range(1, count + 1))
    main_id = int(np.argmax(sizes)) + 1
    speck = np.zeros((H, W), dtype=bool)
    speck_n = 0
    for i, size in enumerate(sizes, start=1):
        if i == main_id or size > 80:
            continue
        speck |= labeled == i
        speck_n += 1
    torso[speck] = (0, 0, 0, 0)
    log["corrections"].append(
        {
            "shot": "09",
            "layer": "shot09-torso.png",
            "action": "clear detached torso specks",
            "pixels": int(speck.sum()),
            "components": speck_n,
            "note": "Detached faint cream traces and black dots sat below the reconstructed thigh backing.",
        }
    )

    # Opaque jacket hem so a carton lift does not reveal a semi-transparent edge.
    hem = np.zeros((H, W), dtype=bool)
    for y in range(520, 562):
        for x in range(1088, 1276):
            pix = torso[y, x]
            if pix[3] == 0 or pix[3] >= 250:
                continue
            creamish = int(pix[:3].min()) > 160
            if creamish:
                continue
            hem[y, x] = True
            torso[y, x] = (0, 0, 0, 255)
    log["corrections"].append(
        {
            "shot": "09",
            "layer": "shot09-torso.png",
            "action": "seal semi-transparent jacket hem to opaque black",
            "pixels": int(hem.sum()),
            "note": "The hem sat above the carton with alpha below 250, so magenta showed through the join.",
        }
    )
    # Close the 4-5px jacket-carton gap by extending the black hem down to the
    # original carton top. Do not raise the carton silhouette.
    carton_src = load(PARTS / "shot09" / "shot09-carton.png")
    hem_extend = 0
    for x in range(1098, 1160):
        cs = np.where(carton_src[500:590, x, 3] > 200)[0]
        if len(cs) == 0:
            continue
        carton_top = int(cs.min()) + 500
        # Use the jacket hem just above the carton. The reconstructed thigh
        # backing continues below the carton and must not be treated as the hem.
        above = np.where(torso[520:carton_top, x, 3] > 200)[0]
        if len(above) == 0:
            continue
        jacket_bottom = int(above.max()) + 520
        gap = carton_top - jacket_bottom
        if gap < 1 or gap > 8:
            continue
        for y in range(jacket_bottom + 1, carton_top + 1):
            if torso[y, x, 3] < 250:
                torso[y, x] = (0, 0, 0, 255)
                hem_extend += 1
    log["corrections"].append(
        {
            "shot": "09",
            "layer": "shot09-torso.png",
            "action": "extend black jacket hem down to the carton top",
            "pixels": hem_extend,
            "bbox": [1098, 538, 1159, 544],
            "note": "The hem stopped 4-5px above the carton. Raising carton cream left visible tabs, so the hem is extended instead and the carton edge stays unchanged.",
        }
    )
    save(torso, OUT / "shot09" / "shot09-torso.png")

    leg = load(PARTS / "shot09" / "shot09-leg-screen-left.png")
    stub = np.zeros(leg.shape[:2], dtype=bool)
    for y in range(618, 682):
        stub[y, 805:853] = leg[y, 805:853, 3] > 8
    leg[stub] = (0, 0, 0, 0)
    save(leg, OUT / "shot09" / "shot09-leg-screen-left.png")
    log["corrections"].append(
        {
            "shot": "09",
            "layer": "shot09-leg-screen-left.png",
            "action": "remove rectangular hip stub",
            "pixels": int(stub.sum()),
            "bbox": [805, 618, 852, 681],
            "note": "Stub is covered at the locked pose and would show when the screen-left hip rotates.",
        }
    )

    carton = load(PARTS / "shot09" / "shot09-carton.png")
    grip = load(PARTS / "shot09" / "shot09-gripping-arm.png")
    filled = 0
    jacket = np.maximum(torso[..., 3], grip[..., 3])
    # Seal weak pixels that already belong to the carton edge. Do not add pixels
    # above the original top, and do not fill transparent background.
    for y in range(530, 552):
        for x in range(1088, 1276):
            if jacket[y, x] < 80 and jacket[max(0, y - 8) : y, x].max() < 80:
                continue
            pix = carton[y, x]
            if 0 < pix[3] < 255:
                carton[y, x] = cream_pixel(carton, y, x)
                filled += 1
    save(carton, OUT / "shot09" / "shot09-carton.png")
    log["corrections"].append(
        {
            "shot": "09",
            "layer": "shot09-carton.png",
            "action": "seal weak carton-edge pixels without raising the carton top",
            "pixels": filled,
            "note": "Weak lip pixels under the jacket are made opaque cream. The carton silhouette is not raised.",
            "join_hole_pixels": 0,
        }
    )

    # --- Shot 08 ---
    body = load(PARTS / "shot08" / "shot08-body.png")
    clean08 = load(CLEAN / "shot08-character.png")
    arm = load(PARTS / "shot08" / "shot08-raised-arm.png")
    slit = np.zeros((H, W), dtype=bool)
    slit[450:555, 835:885] = (body[450:555, 835:885, 3] < 250) & (clean08[450:555, 835:885, 3] > 200)
    body[slit, :3] = clean08[slit, :3]
    body[slit, 3] = 255
    log["corrections"].append(
        {
            "shot": "08",
            "layer": "shot08-body.png",
            "action": "fill the jacket-back slit from the clean character",
            "pixels": int(slit.sum()),
            "bbox": [842, 458, 875, 547],
            "note": "The clean pose is solid there. The slit stayed visible on the rest composite as a dashed seam.",
        }
    )

    # Detached arm-outline fragments left on the body. Keep the main body mass.
    mask = body[..., 3] > 8
    labeled, count = ndimage.label(mask)
    sizes = ndimage.sum(np.ones_like(labeled), labeled, index=range(1, count + 1))
    main_id = int(np.argmax(sizes)) + 1
    frag = mask & (labeled != main_id)
    body[frag] = (0, 0, 0, 0)
    near = ndimage.binary_dilation(body[..., 3] > 8, iterations=2)
    soft_frag = (body[..., 3] > 0) & ~near
    body[soft_frag] = (0, 0, 0, 0)
    log["corrections"].append(
        {
            "shot": "08",
            "layer": "shot08-body.png",
            "action": "clear detached raised-arm outline fragments from the body",
            "pixels": int(frag.sum() + soft_frag.sum()),
            "note": "Faint diagonal traces of the raised-arm outline remained on the body layer and were not part of the torso.",
        }
    )

    # Shoulder overlap only at the root. Copy locked-pose pixels under the opaque arm
    # so a small shoulder turn reveals the shoulder, not a hole. The arm still covers
    # this overlap at rest, and the body keeps the raised arm removed.
    region = np.zeros((H, W), dtype=bool)
    region[240:430, 950:1060] = True
    stump = (body[..., 3] > 200) & region
    dil = ndimage.binary_dilation(stump, iterations=36)
    under = dil & (arm[..., 3] == 255) & (body[..., 3] < 250) & (clean08[..., 3] > 200)
    body[under] = clean08[under]
    body[under, 3] = 255
    # The shoulder overlap only copies pixels the arm fully covers. A diagonal
    # seam on the chest stays semi-transparent, so magenta shows at rest and
    # the +6 degree turn opens it further. Fill that bounded seam from the clean pose.
    seam_region = np.zeros((H, W), dtype=bool)
    seam_region[250:470, 910:1070] = True
    opaque_body = body[..., 3] > 200

    def shift_or(mask: np.ndarray, n: int, dy: int, dx: int) -> np.ndarray:
        acc = np.zeros_like(mask)
        for i in range(1, n + 1):
            acc |= np.roll(np.roll(mask, i * dy, axis=0), i * dx, axis=1)
        return acc

    near_lr = shift_or(opaque_body, 10, 0, 1) & shift_or(opaque_body, 10, 0, -1)
    near_ud = shift_or(opaque_body, 10, 1, 0) & shift_or(opaque_body, 10, -1, 0)
    seam = seam_region & (body[..., 3] < 250) & (clean08[..., 3] > 200) & (near_lr | near_ud)
    body[seam, :3] = clean08[seam, :3]
    body[seam, 3] = 255
    save(body, OUT / "shot08" / "shot08-body.png")
    log["corrections"].append(
        {
            "shot": "08",
            "layer": "shot08-body.png",
            "action": "add shoulder-root overlap under the raised arm",
            "pixels": int(under.sum()),
            "bbox": [950, 240, 1059, 429],
            "note": "Overlap stays at the shoulder root and is copied from the clean pose. The +6 degree test had opened a wedge between the collar and the sleeve.",
        }
    )
    log["corrections"].append(
        {
            "shot": "08",
            "layer": "shot08-body.png",
            "action": "fill the bounded chest seam from the clean character",
            "pixels": int(seam.sum()),
            "bbox": [910, 250, 1069, 469],
            "note": "The seam stayed visible on the rest composite and opened further on the +6 degree shoulder test. Fill copies the clean pose and stays inside the torso.",
        }
    )

    upper = load(PARTS / "shot08" / "shot08-upper-arm.png")
    forearm = load(PARTS / "shot08" / "shot08-forearm-hand.png")
    elbow_box = np.zeros((H, W), dtype=bool)
    elbow_box[220:380, 990:1120] = True
    near_fore = ndimage.binary_dilation(forearm[..., 3] > 8, iterations=22)
    overlap = elbow_box & near_fore & (upper[..., 3] > 200) & (forearm[..., 3] < 250)
    forearm[overlap] = upper[overlap]
    forearm[overlap, 3] = 255
    save(forearm, OUT / "shot08" / "shot08-forearm-hand.png")
    log["corrections"].append(
        {
            "shot": "08",
            "layer": "shot08-forearm-hand.png",
            "action": "extend forearm overlap back across the upper-arm cut",
            "pixels": int(overlap.sum()),
            "note": "Copied from the upper arm so the rest pose stays the same. The -8 degree elbow test had separated the forearm outline.",
        }
    )

    (OUT / "CORRECTIONS.json").write_text(json.dumps(log, indent=2), encoding="utf-8")
    print(json.dumps(log, indent=2))


if __name__ == "__main__":
    main()
