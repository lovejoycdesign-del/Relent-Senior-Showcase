# Shot 06 — Corktree Rd (animated pass)

## Approval gates

- **Artistic benchmark (approved static):** `../05-stills/shot-06/approved/shot-06-corktree-static-APPROVED.jpg` (+ `.png`)
- **Animated Shot 06:** pending Lovejoy review — do not start shots 01–05 or 07–30 until approved
- Magazine 2.0 / storyboard redesign: parked

## Character consistency

- **Primary lock:** `animation_hero` / Concept B
- **Rig:** existing side cutouts in `../../01-character/layers/side/` (also mirrored under `layers/character/`)
  - head · torso · arm-upper · arm-lower · hand · thigh/shin/foot near+far · `joints.json`
- Same facial profile, dreadlocks with red accents, hoodie, footwear, proportions — not a redesign
- Walk is **hands-in-pockets**: legs cycle with weight; arms stay tucked with small shoulder/elbow breath

## Layer stack (back → front)

| Asset | Role |
|-------|------|
| `layers/environment/00-env-clean.png` | Character-removed plate (street corridor fill) |
| `layers/environment/00-env-wide.png` | Padded plate for seam-free camera drift |
| `layers/environment/01-sky-far.png` | Wires / far accents (slow parallax) |
| `layers/environment/02-mid-architecture.png` | Side architecture accents |
| `layers/environment/04-ground.png` | Curb / sidewalk / road suggestion |
| `layers/environment/05-ink-texture.png` | Distressed ink / screen-print speckles |
| Character hinged parts | Independent limb motion |
| `layers/environment/03-foreground.png` | Corktree Rd sign + pole (near-locked for readability) |

## Animation technique

- **HTML review:** `preview/index.html` — 6.0 s · 1920×1080 · 24 fps feel · Space pause · ← → frame step
- Character walks via hinged side rig (`pocketWalk`) — not a sliding flat still
- Environment: subtle multi-speed parallax on wide plate / wires / ground; sign nearly locked
- Secondary: head sway, lean, bob, pocketed-arm breath, dreadlock head hinge

## Review export (MP4)

- `RELENT_Shot_06_Corktree_Rd_Review.mp4` — 1920×1080 · 24 fps · 6.0 s · H.264 · no UI/labels
- Captured from the current HTML preview (character walk + parallax); intermediate frames in `export/frames/`

## After Effects / Premiere

- Import: `ae/Import_Shot06_Layers.jsx` → comp `RELENT_Shot06_CorktreeRd` (6s / 24fps / 1920×1080)
- **Status:** script prepared for future use only — not yet executed or tested inside Adobe After Effects
- Parent limbs with `layers/character/joints.json` (same as movement demo)
- Final edit / audio in Premiere; HTML is review only

## Specs

3:00 film · 24 fps · 1920×1080 · 16:9 · 30 shots · Storyboard 2.0 · Corktree Rd primary
