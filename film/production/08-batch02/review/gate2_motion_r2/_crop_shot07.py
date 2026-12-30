from pathlib import Path
from PIL import Image

ROOT = Path(r"C:\Users\LJ Chirombo\Development\RELENT Senior Showcase")
SRC = ROOT / r"film\production\08-batch02\assets\layered_repaired_chatgpt\RELENT_Batch02_Repaired_Review\02_articulation_candidates\shot07"
BG = ROOT / r"film\production\08-batch02\assets\layered_approved\shot07-bg.png"
OUT = ROOT / r"film\production\08-batch02\review\gate2_motion_r2\_qa_shot07"
OUT.mkdir(parents=True, exist_ok=True)
bg = Image.open(BG).convert("RGBA")
for name in ("shot07-contact-shadow.png", "shot07-leg-far.png", "shot07-leg-crossing.png", "shot07-torso.png"):
    bg.alpha_composite(Image.open(SRC / name).convert("RGBA"))
bg.convert("RGB").save(OUT / "shot07_rest.png")
bg.crop((700, 760, 860, 1020)).resize((480, 780), Image.NEAREST).save(OUT / "shot07_rest_zoom.png")
print("ok")
