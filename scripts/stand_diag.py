"""Diagnostico: donde se fuga el fondo hacia el interior del puesto."""
from PIL import Image
import numpy as np
from scipy import ndimage

src = Image.open("/home/z/my-project/upload/1795900327807.jpg").convert("RGB")
a = np.asarray(src).astype(np.int16)
h, w, _ = a.shape
mn = a.min(axis=2)
mx = a.max(axis=2)
near_white = (mn > 225) & ((mx - mn) < 16)

lab, n = ndimage.label(near_white)
border_labels = set(np.unique(np.concatenate([
    lab[0, :], lab[-1, :], lab[:, 0], lab[:, -1]
]))) - {0}
bg = np.isin(lab, list(border_labels))

# Mascara: bg=blanco, resto=gris oscuro; marco la zona interior esperada
vis = np.where(bg, 255, 60).astype(np.uint8)
img = Image.fromarray(vis).convert("RGB")
px = img.load()
for y in range(0, h, 4):
    for x in range(0, w, 4):
        if not bg[y, x] and near_white[y, x]:
            px[x, y] = (255, 0, 0)  # blanco NO conectado al borde (protegido)
img.resize((w // 2, h // 2)).save("/home/z/my-project/scripts/shots/stand-mask-diag.jpg", quality=80)
print("diag guardado")
