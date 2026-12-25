# Batch 2 After Effects project

**Editable source:** `Batch02_build_and_render.jsx`

On this worker, After Effects 2026/2027 GUI hung at ~165 MB during launch (Adobe NGL licensed from cache; process never completed startup). The JSX builds and saves `RELENT_Batch02.aep` when run interactively:

```text
AfterFX.exe -r "...\08-batch02\ae\Batch02_build_and_render.jsx"
```

Preview MP4 in `../review/` was composited from the same layered assets and keyframe intent via `../render_batch2_preview.py` so visual review is not blocked.
