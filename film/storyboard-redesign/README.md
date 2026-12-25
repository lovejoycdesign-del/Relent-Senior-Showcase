# RELENT — Storyboard Redesign

Complete 30-panel animated short film **storyboard image** redesign.

This folder is isolated from film production / animation builds. It does not modify magazine, clothing, poster, flyer, website, exhibition, or animation-production materials.

## Deliverable

- `output/RELENT_STORYBOARD_REDESIGN.png` — full-resolution storyboard
- `output/RELENT_STORYBOARD_REDESIGN.jpg` — high-quality JPEG
- `output/RELENT_STORYBOARD_REDESIGN_preview.jpg` — review-scale preview

## References

- `refs/animation_hero.png` — definitive character / art direction lock
- `refs/RELENT_ANIMATION_STORYBOARD_previous.jpg` — narrative / layout reference only

## Rebuild

```bash
python film/storyboard-redesign/compose_storyboard.py
```

Panels live in `panels/`. Character design is locked to `animation_hero`.
