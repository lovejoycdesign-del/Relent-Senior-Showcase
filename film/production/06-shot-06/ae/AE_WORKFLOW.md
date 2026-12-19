# RELENT Shot 06 — After Effects workflow

## Project
- `RELENT_Shot06_CorktreeRd.aep` — rebuilt by `Build_Shot06_Animated_Comp.jsx` (**Rig v5**)
- v4 backup: `ae/backup/RELENT_Shot06_CorktreeRd_RIG_v4.aep`

## Rig v5
Builds on v4 keep-world parenting (do **not** rewrite child Position after parent).

v5 changes:
1. Hi-res padded cutouts in `layers/character_v5/` (780×2310, 3× + padding).
2. Ground to **foot bottom** (not hip / not ankle) — v4 placed hip at groundY and clipped legs.
3. `CHAR_rig_PROOF` is 1080×1800 with ground reference line for full-body review.
4. Approved Checkpoint A env locked at `approved/shot-06-env-clean-APPROVED.png`.

## Comps
| Comp | Purpose |
|------|---------|
| `CHAR_side_rig` | Native cutout hierarchy + walk rotations |
| `CHAR_rig_PROOF` | Cream-bg assembly proof (Checkpoints C–E) |
| `RELENT_Shot06_CorktreeRd_Animated` | Env + scaled character |

Markers: `C_NEUTRAL` @0s · `D_CONTACT` @0.5s · `D_DOWN` @1.0s · `D_PASSING` @1.5s · `D_UP` @2.0s

## Rebuild
```
AfterFX.exe -noui -r "...\ae\Build_Shot06_Animated_Comp.jsx"
```

## Render proofs (no full 6s MP4 until Lovejoy approves A–F)
```
aerender -project RELENT_Shot06_CorktreeRd.aep -comp CHAR_rig_PROOF -s 0 -e 48 -OMtemplate Photoshop -output review\ae-poses\proof_[#####].psd
```

## Assets
- Env: `layers/environment/00-env-clean.png` (1920) · `00-env-wide.png` (3200)
- Character: `layers/character/*.png` + `joints.json`
