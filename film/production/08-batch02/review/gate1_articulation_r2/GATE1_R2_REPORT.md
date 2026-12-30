# Gate 1 revision report — Shots 08, 10, 11, 12

Submitted Tuesday, Dec 29, 2026, 2:05 AM ET.

Gate 1 revision is submitted and waiting for Lovejoy's explicit approval. Batch 2 remains paused at Gate 1. Gate 2 and Gate 3 were not started. After Effects previews, animation, Premiere, and Batch 3 were not started. Shots 07 and 09 were not redone.

## Scope

Working copies only. The first Gate 1 package in `film/production/08-batch02/review/gate1_articulation/` was left intact.

BEFORE layers are the layers Gate 1 tested:

- Shot 08: Gate 1 corrected working copies for body and forearm; ZIP articulation candidates for the other Shot 08 parts
- Shots 10, 11, and 12: ZIP articulation candidates

AFTER layers are the r2 working copies in `corrected_layers/`.

Canvas is 1920×1080 RGBA, plate coordinates. Approved backgrounds were composited unchanged.

## Results

| Shot | Result | Defect reviewed | What changed |
| --- | --- | --- | --- |
| 08 | PASS | Duplicated shoulder and sleeve highlights during ±6° rotation | Overlap cream on the body and upper arm was returned to black joint backing. The moving arm keeps the one authoritative cream highlight. Carton grip and arm/carton separation hold. |
| 10 | PASS | Magenta shoulder gap, and duplicated cream outlines | Body underlap closes the shoulder join on magenta at rest, +5°, and −5°. Body duplicate cream was returned to black. The scanning arm, carton, and grip-scanner are unchanged. Grip-scanner stays a wrist alternative only. |
| 11 | PASS | Shoulder and hair overlap during head movement; duplicated cuff and collar outlines | Body duplicate collar and cuff cream was returned to black. A small black underlap keeps the head-support group connected through the existing ±3° neck turn. The head-support group is unchanged. Clock, door, and table stay on the approved background. |
| 12 | PASS | Warehouse texture on trousers, wrist, and shoe edges | Warehouse-colored pixels were removed from those character edges only. Red hair, cream soles, walker, backpack, shoes, and contact shadow remain. Hip and step tests still hold. |

## Shot notes

### Shot 08 — PASS

The Gate 1 rotation test showed a second cream shoulder and sleeve highlight because the body and the raised arm both carried the same cream stroke. The moving arm now owns that highlight. Shoulder rotation at −6° and +6° shows one continuous cream highlight. The elbow alternative still shows one forearm highlight. The carton stays gripped.

### Shot 10 — PASS

The +5° shoulder test opened a magenta wedge between the collar and the scanning arm. That wedge is closed. The −5° test no longer shows a second cream sleeve outline. The scanning arm stays attached to the body on magenta. The carton stays static while the arm moves.

The wrist-alternative gap on the grip-scanner test was already present in the BEFORE layers and is unchanged. That alternative was not double-stacked with the full scanning arm.

### Shot 11 — PASS

The head-movement test showed a doubled collar and cuff outline and a break at the hair and shoulder join. Head turns of +3° and −3° now keep a single collar outline, and the hair stays connected to the shoulder. A thin cream stroke that is already visible at rest remains as the designed jacket edge. The head-support pixels were not redrawn.

### Shot 12 — PASS

Trouser, wrist, and shoe edge comparisons show the warehouse fringe removed. Magenta reassembly shows a solid character silhouette. Far-leg and crossing-leg hip tests stay connected. The step test keeps the shoes and contact shadow. The approved warehouse background was not edited. Red hair pixel count remains 1430 of 1430.

## Locks

SHA-256 hashes were taken before edits at 1:38 AM ET and after edits at 2:04 AM ET. All 278 locked entries match. Unchanged:

- Approved backgrounds `shot07-bg.png` through `shot12-bg.png`
- `assets/backgrounds_approved_review` copies
- Locked plates `shot07-plate.png` through `shot12-plate.png`
- Original draft layers in `layered_approved`
- Checkpoints `layered_v2`, `_rebuild`, `_prev_polish`, `layered_v51`
- `film/production/08-batch02/ae/RELENT_Batch02.aep` (`7C9FC585F6D2632C6870515F064069858CDEBF32BF22105B0794CA2C2D752F86`)
- ChatGPT ZIP and extract under `film/production/08-batch02/assets/layered_repaired_chatgpt/` (ZIP `4AAC1D726F3C6AC4821727C833EF4E99D704FACE836EAC3C7E2017EE4B685631`)
- Gate 1 Shot 07 and Shot 09 review outputs
- Gate 1 `corrected_layers`

## Evidence

Contact sheet of the four AFTER rest poses:

- `GATE1_R2_after_rest_contact_sheet.jpg`

Shot 08:

- `shot08/compare_rest_on_bg.jpg`
- `shot08/compare_magenta.jpg`
- `shot08/before_joint_shoulder_strip.jpg`
- `shot08/joint_shoulder_strip.jpg`
- `shot08/before_joint_shoulder_magenta.jpg`
- `shot08/joint_shoulder_magenta.jpg`
- `shot08/joint_elbow_alt_strip.jpg`
- `shot08/joint_elbow_alt_magenta.jpg`

Shot 10:

- `shot10/compare_rest_on_bg.jpg`
- `shot10/compare_magenta.jpg`
- `shot10/before_joint_shoulder_strip.jpg`
- `shot10/joint_shoulder_strip.jpg`
- `shot10/before_joint_shoulder_magenta.jpg`
- `shot10/joint_shoulder_magenta.jpg`
- `shot10/joint_prop_scan_strip.jpg`

Shot 11:

- `shot11/compare_rest_on_bg.jpg`
- `shot11/compare_magenta.jpg`
- `shot11/before_joint_head_strip.jpg`
- `shot11/joint_head_strip.jpg`
- `shot11/before_joint_head_magenta.jpg`
- `shot11/joint_head_magenta.jpg`

Shot 12:

- `shot12/compare_rest_on_bg.jpg`
- `shot12/compare_magenta.jpg`
- `shot12/compare_trouser_edges.jpg`
- `shot12/compare_wrist_edges.jpg`
- `shot12/compare_shoe_edges.jpg`
- `shot12/before_joint_legs_strip.jpg`
- `shot12/joint_legs_strip.jpg`
- `shot12/before_joint_legs_magenta.jpg`
- `shot12/joint_legs_magenta.jpg`
- `shot12/joint_feet_shadow_strip.jpg`

Waiting for explicit approval before Gate 2.
