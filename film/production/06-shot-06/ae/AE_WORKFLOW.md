# RELENT Shot 06 — After Effects workflow

## Project
- `RELENT_Shot06_CorktreeRd.aep` — rebuilt by `Build_Shot06_Animated_Comp.jsx` (Rig v4)

## Rig v4 (critical)
Previous builds exploded the character because child `Position` was overwritten with joint deltas after parenting. In AE, parenting already converts to parent space while keeping world transform.

v4 does this instead:
1. Import side cutouts into `CHAR_side_rig` (180×690) at 100% scale, identical stack transform.
2. Set each layer’s anchor to its joint **before** parenting, preserving visuals.
3. Parent leaf→root and **do not** rewrite `Position`.
4. Scale/place the precomp in the shot comp (and in `CHAR_rig_PROOF`).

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
