# RELENT¿? — Batch 2 background reconstruction
Created by: Lovejoy Visuals

**Review package — not an approval or production replacement.**

Six independent 1920 × 1080 RGB PNGs, derived from the supplied locked plates. The prior v51 drafts and original plates remain untouched. The comparison sheet shows locked plate, supplied previous draft, and reconstructed background for each shot.

## Shot notes
- 07: Walker and contact shadow removed, dock/pavement edges connected.
- 08: Raised carton and figure removed; rack posts and beams restored and the stance void replaced with the continuous perspective floor.
- 09: Lifting figure and carton removed; exposed floor rebuilt with ink-cut horizontal strokes. Left and right visible cartons/shelves remain as drawn. The formerly obscured floor texture is interpreted, not recoverable from the still.
- 10: Figure, scanner and moving carton removed; missing right rack rail/uprights and pallet structure restored. The restored lower rail is inferred from adjacent shelf geometry.
- 11: Figure removed from dark wall; tabletop and supporting geometry reconstructed from its visible right-hand edge. Hidden table dimensions are interpreted. The original supplied plate was WEBP, decoded to RGB before comparison; the PNG is not a claim of byte equality with a different local PNG.
- 12: Walker and shadow removed; missing roof/wall/pavement reconstructed with a targeted image-edit patch, mapped to the original five ink values and composited locally over the original. Previously hidden texture is inferred and should receive a close visual check.

## Method and verification
Shots 07–11 use manually defined vector reconstruction geometry clipped to explicit hand-drawn edit holds over the locked plates. Shot 12 combines a locally composited image-edit patch with a feathered hold and source palette mapping. No full scene redesign or character reconstruction. Photoshop on Lovejoy's Windows machine was not accessed.

The binary QA masks included here define the actual regions permitted to change, including adjacent geometry needed to connect the repair. They were authored for this review, not supplied by the production rig. Each output was inspected as an independent background, and exact RGB difference against the supplied decoded plate outside its own mask was measured.

|Shot|Changed RGB pixels (whole frame)|Maximum RGB difference outside mask|
|---|---:|---:|
|07|5,343|0|
|08|99,365|0|
|09|285,784|0|
|10|223,890|0|
|11|398,325|0|
|12|212,186|0|

All outputs are opaque RGB 1920 × 1080. Exact rest-composite parity is **not yet tested**, because the separate articulated character and prop assets were not included. No animation, AEP, or later batch was started. The reconstructed hidden artwork requires Lovejoy's visual approval, especially floor texture in 09, the inferred table in 11 and textured wall/ground in 12.

## Handoff
Extract to a separate review folder, e.g. film/production/08-batch02/assets/backgrounds_chatgpt_review/. Preserve locked plates, layered_v2, layered_v51, backgrounds_geo drafts, and RELENT_Batch02.aep. Inspect the six PNGs independently at 100%. Do not overwrite production layers or start any character/animation work until Lovejoy explicitly approves the backgrounds.
