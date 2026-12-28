# I28–I30 method and validation

These materials are ready for visual approval. A successful script or render is not treated as a pass. The live FK comps and the corrected review comps are reported separately.

Full-body rebuild, J, K, L, M, and the Shot 06 six-second animation were not started.

## What was preserved

- `ae/RELENT_Shot06_CorktreeRd.aep`
- `ae/I22_I24_interactive/RELENT_I22_I24_Articulation.aep`
- `ae/I25_I27_interactive/RELENT_I25_I27_Articulation.aep`
- `review/CHECKPOINT_I19_arm_construction.png`
- `review/CHECKPOINT_I20_leg_construction.png`
- Earlier AE backups and the failed headless Puppet script were left unused.

## I28 — Clean asset extraction

Cause of the I25 black rectangles: the I20 panel starts with a full-width `#080808` title bar. The I25 extractor sampled that bar as the plate color, treated pixels darker than luminance 14 as ink, and nearest-neighbor upscaled the result. The title bar and the painted caption stayed opaque. The foot segment inherited the bottom bar, which is why the earlier ankle close-up showed a black rectangle and a detached sole.

I28 correction:

- Crop the I19 and I20 title and label bands before keying.
- Sample the charcoal plate from the mid-field.
- Flood-key only the charcoal plate.
- Keep the dark keyline, cream outline, fingertips, and cream sole.
- Restore edge alpha from the source. No nearest-neighbor upscale.

Clean assets:

- `layers/character_I28_I30/arm_clean.png` — 214×550, limb bbox y 16–530
- `layers/character_I28_I30/leg_clean.png` — 259×568, limb bbox y 40–530

The flat black top of the leg is the I20 pant cut, not a retained plate. Equal display height on the I28 sheet is 500 px for both the source limb and the extract. Source scales: arm 0.973, leg 1.018.

The I28 sheet shows each extract on checker, black, charcoal, and cream. Close crops of the fingers and shoe on cream and black showed the cream outline and sole without a surrounding black plate.

## I29 — Joint construction

The FK hierarchy is unchanged: shoulder → elbow → wrist, and hip → knee → ankle.

Rest poses still use the original clean artwork. Bent review poses keep the sleeve, pant, hand, and shoe drawing, then repair only the broken hinge outline. No semi-transparent joint bands and no black padding were added.

Review close-ups are on `CHECKPOINT_I29_joint_closeups.png`:

- Elbow 45°, 75°, and 90°
- Wrist −24° and 28°, with the hand remaining on the sleeve
- Knee 45°, 75°, and 90°, with the shoe and cream sole still attached
- Ankle heel, toe, and lift

The live After Effects FK comps are the editable overlap rig. Rendered FK stills still show a sharp elbow corner and a visible knee seam. Those live FK bends are not claimed as visually approved. The I29 sheet and the I30 review comps use the corrected artwork.

## I30 — Motion and grounding

Interactive After Effects 2026 built `ae/I28_I30_interactive/RELENT_I28_I30_Articulation.aep`. The headless Puppet script was not run.

Project comps:

- `I28_ARM_TRANSPARENCY_GRID`, `I28_LEG_TRANSPARENCY_GRID`
- `I29_ARM_FK`, `I29_LEG_FK` — editable null hierarchy
- `I30_ARM_MOTION`, `I30_LEG_MOTION` — corrected review sequences at 24 fps

After Effects rotation is clockwise, so the FK keys were sign-checked against rendered stills and then inverted to match the review poses.

The review comps were rendered from After Effects:

- Arm: 120 frames, 5.000 s, 24 fps
- Leg: 144 frames, 6.000 s, 24 fps

The After Effects frames match the corrected review frames pixel for pixel.

Arm sequence: neutral, shoulder back and forward, elbow 45° / 75° / 90°, wrist articulation, return to neutral.

Leg sequence: flat plant, hip back and forward, knee bend, heel contact, return to flat, heel lift, toe contact, toe-off, return to flat.

Ground guide is the stationary cream bar at y 650–653. Planted soles sit at y 649, one pixel above the guide.

Frame scan of all 120 arm frames and all 144 leg frames:

- One connected limb in every frame
- No planted float and no penetration below the guide
- Planted gap is 1 px on every planted frame
- Unplanted toe-off gap reaches 16 px
- Planted cream sole stays at x 565–724 on the flat frames, heel contact stays at x 565, and toe contact stays at x 724
- The shoe returns to the same cream span after landing

GIF and MP4 previews were encoded from the After Effects renders at 24 fps.

## Approval

These checkpoints are submitted for visual review. They are not marked passed.
