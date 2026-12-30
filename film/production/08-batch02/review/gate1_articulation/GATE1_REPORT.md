# Gate 1 — Articulation verification, Shots 07–12

Submitted Tuesday, Dec 29, 2026, 12:46 AM ET.

Lovejoy visually approved the repaired character separation. This pass verifies that package. Gate 2 movement previews and Gate 3 full animation have not started. Waiting for Lovejoy's explicit approval.

## Package and locks

- Source ZIP copy: `film/production/08-batch02/assets/layered_repaired_chatgpt/RELENT_Batch02_Repaired_Review.zip`
- SHA256 `4aac1d726f3c6ac4821727c833ef4e99d704face836eac3c7e2017ee4b685631`, 1,645,742 bytes. Byte-identical to `Downloads\RELENT_Batch02_Repaired_Review.zip` and to the attached `(1)` package.
- Extract: `film/production/08-batch02/assets/layered_repaired_chatgpt/RELENT_Batch02_Repaired_Review/`. All 88 files still match the ZIP. Extract originals were not rewritten.
- Working copies with Gate 1 corrections: `corrected_layers/`. The ZIP extract is unchanged.
- Approved backgrounds, locked plates, and `film/production/08-batch02/ae/RELENT_Batch02.aep` match `_locked_hashes_before.txt`. Recheck record: `_locked_hashes_after.txt`.
- `layered_approved/` background copies still match `backgrounds_approved_review/`. Draft character layers in `layered_approved/` still have their Dec 27, 2026 mtimes and were not overwritten.
- `RELENT_Batch02.aep` was not opened for writing. No new After Effects project was required. Joint tests are Python frame strips.

Black QA hides black artwork. Magenta and white checks are the authoritative layer reads.

Overview: `GATE1_rest_contact_sheet.jpg`.

## Result

| Shot | Gate 1 | Rest pose | Joint tests |
| --- | --- | --- | --- |
| 07 | PASS | Assembled on the approved background. Trucks stay on the background. | Legs stay on the hips. Step test lifts the crossing shoe off the static shadow. |
| 08 | PASS | Assembled. Raised arm holds the carton. | Shoulder, elbow alternative, and wrist stay closed. Arm and carton nudge together. |
| 09 | PASS | Assembled. Hand grips the carton. | Grip, hips, and 14 px carton lift stay connected. |
| 10 | PASS | Assembled. Static carton sits on the approved pallet. | Shoulder and wrist stay closed. Scanner stays in the hand. |
| 11 | PASS | Assembled. Head rests on the supporting hand. | Head-support group stays connected through ±3°. |
| 12 | PASS | Assembled. Shoes sit on the contact shadow. | Hips stay closed. Step test moves the shoes while the shadow holds. |

PASS means the rest composite and the small joint tests look clean for Lovejoy's review. It is not approval to start Gate 2.

## Shot 07

Checked the isolated layers on magenta, white, and black, then the rest stack over `shot07-bg.png`. Stack: contact shadow, far leg, crossing leg, torso.

Pivots: hip far `(794, 916)`, hip cross `(768, 916)`.

Evidence:
- Rest: `shot07/rest_on_bg.png`, `shot07/rest_on_bg_crop.jpg`, `shot07/rest_reassemble_magenta.jpg`
- Layers: `shot07/layers_qa_magenta.jpg`, `shot07/layers_qa_white.jpg`, `shot07/layers_qa_black.jpg`
- Pivots: `shot07/pivot_map.jpg`
- Joints: `shot07/joint_legs_strip.jpg`, `shot07/joint_legs_magenta.jpg`, `shot07/joint_feet_shadow_strip.jpg`

Notes:
- Rest holes count of 64 is the designed gap between the shoes, not a missing foot.
- The rest stack includes the contact shadow. The clean character does not, so the shadow is expected extra coverage under the shoes.
- Cross `+5` lifts the crossing shoe. The shoe stays on the leg. Magenta under that shoe is the step, not a detached foot.
- No correction was applied.

## Shot 08

Checked layers, then rest over `shot08-bg.png`. Official stack uses the full raised arm: shadow, body, carton, raised arm. The upper-arm plus forearm-hand stack was tested as the alternative and was not double-stacked with the full arm.

Pivots: shoulder `(1002, 292)`, elbow alternative `(1052, 250)`, wrist `(1122, 188)`.

Evidence:
- Rest: `shot08/rest_on_bg.png`, `shot08/rest_on_bg_crop.jpg`, `shot08/rest_reassemble_magenta.jpg`
- Layers: `shot08/layers_qa_magenta.jpg`, `shot08/layers_qa_white.jpg`, `shot08/layers_qa_black.jpg`
- Pivots: `shot08/pivot_map.jpg`
- Joints: `shot08/joint_shoulder_strip.jpg`, `shot08/joint_shoulder_magenta.jpg`, `shot08/joint_elbow_alt_strip.jpg`, `shot08/joint_elbow_alt_magenta.jpg`, `shot08/joint_wrist_strip.jpg`, `shot08/joint_wrist_magenta.jpg`, `shot08/joint_prop_reach_strip.jpg`

Corrections on the working body and forearm only:
- Jacket-back slit filled from the clean character, 266 px.
- Detached raised-arm outline fragments cleared from the body, 827 px.
- Shoulder-root overlap copied from the clean pose, 5177 px. The raised arm is not baked into the body.
- Chest seam filled from the clean character, 355 px.
- Forearm overlap extended across the upper-arm cut, 1843 px. The alternative rest pose stays the same.

Notes:
- The large body hole count is the missing raised-arm cavity, not a jacket hole.
- Shoulder `±6`, elbow `±8`, and wrist `±8` stay connected. Magenta between the fingers and the carton is the designed finger gap.
- Rest-vs-clean edge marks are package reconstruction. They were not redrawn back to the plate.

## Shot 09

Checked layers, then rest over `shot09-bg.png`. Stack: contact shadow, legs, torso, carton, gripping arm.

Pivots: hip L `(728, 628)`, hip R `(902, 652)`, grip shoulder `(905, 275)`.

Evidence:
- Rest: `shot09/rest_on_bg.png`, `shot09/rest_on_bg_crop.jpg`, `shot09/rest_reassemble_magenta.jpg`
- Layers: `shot09/layers_qa_magenta.jpg`, `shot09/layers_qa_white.jpg`, `shot09/layers_qa_black.jpg`
- Pivots: `shot09/pivot_map.jpg`
- Joints: `shot09/joint_movement_strip.jpg`, `shot09/joint_movement_magenta.jpg`, `shot09/joint_hips_closeup.jpg`, `shot09/joint_prop_lift_strip.jpg`, `shot09/joint_carton_join_closeup.jpg`, `shot09/joint_carton_join_left_magenta.jpg`, `shot09/joint_carton_join_right_magenta.jpg`, `shot09/joint_carton_lift_magenta.jpg`, `shot09/joint_feet_shadow_strip.jpg`

Corrections on working copies only:
- Enclosed torso cavities filled with opaque black, 4812 px. The original torso had an open magenta gap between the torso and the hanging far arm.
- Bounded jacket-side gaps filled from the clean character, 1914 px.
- Detached torso specks cleared, 376 px.
- Semi-transparent jacket hem sealed to opaque black, 154 px.
- Black jacket hem extended down to the unchanged carton top, 225 px. An earlier carton-cream raise left visible tabs and was reverted.
- Rectangular hip stub removed from the screen-left leg, 1700 px.
- Weak carton-edge pixels sealed without raising the carton silhouette, 168 px.

Notes:
- The gripping hand is on the gripping-arm layer. The torso does not contain that hand. Shoulder overlap is covered by the arm at rest.
- The reconstructed thigh backing hangs below the jacket hem on the torso layer. Legs and carton cover it at rest. Hip `±4` stayed attached.
- Left jacket-carton join is closed. The 14 px lift keeps a smooth carton top and the jacket hem.
- The right-corner cream tick at about `(1248, 543)` matches the repaired clean character. It is opaque artwork, not a magenta hole. The locked plate is darker there. That plate difference was left as approved package artwork.
- Rest-vs-pose counts mix reconstruction with the corrections above. They are not an automatic fail.

## Shot 10

Checked layers, then rest over `shot10-bg.png`. The approved background has the pallet and no carton, so the rest pose includes the static carton. Stack: body, scanning arm. The separate grip-scanner is the wrist alternative and was not stacked as an extra copy.

Pivots: shoulder `(568, 448)`, wrist `(948, 618)`.

Evidence:
- Rest: `shot10/rest_on_bg.png`, `shot10/rest_on_bg_crop.jpg`, `shot10/rest_reassemble_magenta.jpg`
- Layers: `shot10/layers_qa_magenta.jpg`, `shot10/layers_qa_white.jpg`, `shot10/layers_qa_black.jpg`
- Pivots: `shot10/pivot_map.jpg`
- Joints: `shot10/joint_shoulder_strip.jpg`, `shot10/joint_shoulder_magenta.jpg`, `shot10/joint_wrist_alt_strip.jpg`, `shot10/joint_prop_scan_strip.jpg`

Notes:
- Body is separated from the scanning arm. Rest puts the arm, scanner, and gripping hand back together.
- Shoulder `±5` and wrist `±6` stay connected. The scan `+5` test moves the scanner with the arm and leaves the carton still.
- The small cream point at the carton bottom sits on the approved pallet. It is carton-to-pallet contact, not a loose warehouse fragment.
- No correction was applied.

## Shot 11

Checked layers, then rest over `shot11-bg.png`. Stack: body, head-support group. Head and supporting hand move together.

Pivot: neck `(848, 642)`.

Evidence:
- Rest: `shot11/rest_on_bg.png`, `shot11/rest_on_bg_crop.jpg`, `shot11/rest_reassemble_magenta.jpg`
- Layers: `shot11/layers_qa_magenta.jpg`, `shot11/layers_qa_white.jpg`, `shot11/layers_qa_black.jpg`
- Pivots: `shot11/pivot_map.jpg`
- Joints: `shot11/joint_head_strip.jpg`, `shot11/joint_head_magenta.jpg`

Notes:
- Alpha of the rest stack matches the clean character. The head-support layer carries the head, hand, and forearm as one group.
- `±3` keeps the head on the hand and the group on the shoulders.
- No correction was applied.

## Shot 12

Checked layers, then rest over `shot12-bg.png`. Stack: contact shadow, far leg, crossing leg, torso.

Pivots: hip far `(652, 582)`, hip cross `(548, 582)`.

Evidence:
- Rest: `shot12/rest_on_bg.png`, `shot12/rest_on_bg_crop.jpg`, `shot12/rest_reassemble_magenta.jpg`
- Layers: `shot12/layers_qa_magenta.jpg`, `shot12/layers_qa_white.jpg`, `shot12/layers_qa_black.jpg`
- Pivots: `shot12/pivot_map.jpg`
- Joints: `shot12/joint_legs_strip.jpg`, `shot12/joint_legs_magenta.jpg`, `shot12/joint_feet_shadow_strip.jpg`

Notes:
- Rest holes count of 14488 is the contact shadow closing the gap between the legs. Magenta rest shows the shoes attached and the shadow under them.
- Hip `±4` stays attached. The step test moves the shoes and leaves the shadow in place.
- No correction was applied.

## What still needs Lovejoy

Review the rest poses and joint strips in this folder. Gate 2 stays stopped until that approval is explicit.

No further Gate 1 correction is queued. The recorded Shot 08 and Shot 09 working-copy corrections are the only layer edits.

## Stop

Gate 2 and Gate 3 are not started. Batch 3, Shot 06, Concept B / `animation_hero`, magazine, website, posters, and flyers stay paused. Approved backgrounds, original plates, `layered_approved/` drafts, and `RELENT_Batch02.aep` were preserved.
