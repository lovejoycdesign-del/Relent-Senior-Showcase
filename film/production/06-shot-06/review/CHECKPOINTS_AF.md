# Shot 06 — Mandatory checkpoints A–F (awaiting Lovejoy approval)

**Status:** STOPPED. No new six-second MP4 exported.

## A — Character-free Corktree Rd
- `CHECKPOINT_A_env_no_character.jpg` / `.png`
- `CHECKPOINT_A_comparison.jpg` (approved static vs env-only)
- Production plate: `layers/environment/00-env-clean.png`

Rebuilt as a finished env illustration (no character). Not a cream-corridor character hole fill.

## B — Extended plate (camera overscan)
- `CHECKPOINT_B_env_extended_3200.jpg` / `.png` (3200×1080)
- Crops: `CHECKPOINT_B_crop_{left,center,right}.jpg`
- Production plate: `layers/environment/00-env-wide.png`

## C — AE neutral assembled pose
- `CHECKPOINT_C_neutral_alone.jpg`
- `CHECKPOINT_C_neutral_assembled.jpg`
- `CHECKPOINT_C_source_stack_reference.jpg` (PIL stack of cutouts)
- AE render: `ae-poses/proof_C_NEUTRAL.png` from comp `CHAR_rig_PROOF`

## D — Four walk poses in AE
- `CHECKPOINT_D_four_poses_sheet.jpg`
- Individual: `CHECKPOINT_D_{CONTACT,DOWN,PASSING,UP}_ae_proof.jpg`
- Markers at 0.5 / 1.0 / 1.5 / 2.0s in `CHAR_rig_PROOF`

## E — Connection evidence
- `CHECKPOINT_E_connection_evidence.jpg`
- Pixel continuity check on AE proofs: **0 waist-gap rows** across neutral + four poses; blood-red accents present on all five.

## F — Editable After Effects project
- `ae/RELENT_Shot06_CorktreeRd.aep` (Rig **v4**)
- Builder: `ae/Build_Shot06_Animated_Comp.jsx`
- Workflow: `ae/AE_WORKFLOW.md`

### Rig v4 root cause (AE explosion)
v1–v3 overwrote child `Position` with joint deltas after parenting. AE parenting already keeps world transform; those writes exploded the hierarchy. v4 parents with keep-world and does not rewrite Position.

---

**Do not integrate into a full 6s export until Lovejoy approves A–F.**
