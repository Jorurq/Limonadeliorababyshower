"""Recorte final del puesto de limonada: umbral estricto + dilatacion + feather."""
from PIL import Image, ImageFilter
import numpy as np
from scipy import ndimage

SRC = "/home/z/my-project/upload/1795900327807.jpg"
OUT = "/home/z/my-project/public/img/stand-scene.png"
CHECK = "/home/z/my-project/scripts/shots/stand-cut-check.jpg"

src = Image.open(SRC).convert("RGB")
a = np.asarray(src).astype(np.int16)
h, w, _ = a.shape
mn = a.min(axis=2)
mx = a.max(axis=2)

# Papel blanco PURO (el vidrio tintado y las costuras AA quedan fuera)
W = (mn > 245) & ((mx - mn) < 6)
lab, _ = ndimage.label(W)
border_labels = set(np.unique(np.concatenate([
    lab[0, :], lab[-1, :], lab[:, 0], lab[:, -1]
]))) - {0}
bg = np.isin(lab, list(border_labels))

for fy, fx, tag in ((0.50, 0.55, "interior alto"),
                    (0.42, 0.50, "interior medio"),
                    (0.56, 0.30, "jarra zona")):
    y, x = int(h * fy), int(w * fx)
    print(f"  {tag}: bg={bool(bg[y, x])}")

# Dilata 2px para comer el fringe gris de la acuarela + feather suave
bg_d = ndimage.binary_dilation(bg, iterations=2)
alpha = np.where(bg_d, 0, 255).astype(np.uint8)
alpha = np.asarray(Image.fromarray(alpha).filter(ImageFilter.GaussianBlur(1.0)))

rgba = np.dstack([np.asarray(src), alpha])
out = Image.fromarray(rgba)
bbox = out.getbbox()
out = out.crop(bbox)
out.save(OUT)
ow, oh = out.size
print("guardado:", OUT, ow, "x", oh, " ratio w/h =", round(ow / oh, 3))

# Composite de verificacion sobre cuadros rosados/amarillos tipo mantel
bgw, bgh = ow + 120, oh + 120
bgim = Image.new("RGB", (bgw, bgh), (247, 205, 216))
arr = np.asarray(bgim).copy()
for yy in range(0, bgh, 26):
    for xx in range(0, bgw, 26):
        if (xx // 26 + yy // 26) % 2 == 0:
            arr[yy:yy + 26, xx:xx + 26] = (250, 236, 170)
bgim = Image.fromarray(arr)
bgim.paste(out, (60, 60), out)
bgim.save(CHECK)
print("check:", CHECK)
