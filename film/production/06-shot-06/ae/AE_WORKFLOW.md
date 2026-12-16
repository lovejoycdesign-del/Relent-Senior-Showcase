# After Effects workflow — Shot 06

## What was verified on this machine

- Adobe After Effects **2026** and **2027** are installed:
  - `C:\Program Files\Adobe\Adobe After Effects 2026\Support Files\AfterFX.exe`
  - `C:\Program Files\Adobe\Adobe After Effects 2027\Support Files\AfterFX.exe`
- Script executed (headless `-noui -r`): `Build_Shot06_Animated_Comp.jsx`
- Project file written: `RELENT_Shot06_CorktreeRd.aep` (created by that run)

## What you should verify manually in AE

Open `RELENT_Shot06_CorktreeRd.aep` in After Effects and confirm:

1. Comp `RELENT_Shot06_CorktreeRd_Animated` — 1920×1080 · 24 fps · 6s
2. Env layer drift keyframes
3. Character layer parenting (hips → thighs → shins → feet; shoulder → arm → hand; head)
4. Rotation keyframes + `loopOut('cycle')` on limbs
5. Torso position travel across the 6 seconds
6. Visual quality of the walk (adjust keys as needed)

The HTML preview is for review only. Final film animation/compositing should live in this AE project (then Premiere).

## Re-run the builder

```
"C:\Program Files\Adobe\Adobe After Effects 2026\Support Files\AfterFX.exe" -r "C:\Users\LJ Chirombo\Development\RELENT Senior Showcase\film\production\06-shot-06\ae\Build_Shot06_Animated_Comp.jsx"
```

Or: File → Scripts → Run Script File… → `Build_Shot06_Animated_Comp.jsx`
