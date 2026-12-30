from pathlib import Path
import numpy as np
from PIL import Image
from scipy import ndimage

OUT = Path(r"C:\Users\LJ Chirombo\Development\RELENT Senior Showcase\film\production\08-batch02\review\gate1_articulation_r2")
body = np.array(Image.open(OUT / "corrected_layers/shot08/shot08-body.png").convert("RGBA"))
arm = np.array(Image.open(OUT / "corrected_layers/shot08/shot08-raised-arm.png").convert("RGBA"))
ar = np.array(Image.fromarray(arm).rotate(-6, resample=Image.BICUBIC, center=(1002, 292), expand=False))
bc = (body[..., 3] > 40) & (body[..., :3].astype(np.int16).min(axis=2) > 140)
ac = (ar[..., 3] > 40) & (ar[..., :3].astype(np.int16).min(axis=2) > 140)
exposed = bc & ndimage.binary_dilation(ac, iterations=4) & (ar[..., 3] < 40)
yy, xx = np.where(exposed)
print("n", len(xx))
if len(xx):
    print("bbox", int(xx.min()), int(yy.min()), int(xx.max()), int(yy.max()))
    for y, x in zip(yy, xx):
        print(int(x), int(y), body[y, x].tolist(), "arm_a", int(ar[y, x, 3]))

# pinholes 10
body10 = np.array(Image.open(OUT / "corrected_layers/shot10/shot10-body.png").convert("RGBA"))
arm10 = np.array(Image.open(OUT / "corrected_layers/shot10/shot10-scan-arm.png").convert("RGBA"))
for ang in (0, 5):
    ar = arm10 if ang == 0 else np.array(Image.fromarray(arm10).rotate(ang, resample=Image.BICUBIC, center=(568, 448), expand=False))
    canvas = Image.new("RGBA", (1920, 1080), (0, 0, 0, 0))
    canvas = Image.alpha_composite(canvas, Image.fromarray(body10))
    canvas = Image.alpha_composite(canvas, Image.fromarray(ar))
    comp = np.array(canvas)
    for x, y in ((530, 414), (541, 417)):
        print("10", ang, x, y, "comp", comp[y, x].tolist(), "body", body10[y, x].tolist(), "arm", ar[y, x].tolist())
        print("  neighborhood body", body10[y-1:y+2, x-1:x+2, 3].tolist())
