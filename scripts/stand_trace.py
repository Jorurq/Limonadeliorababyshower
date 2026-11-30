"""Traza el corredor de fuga con umbral estricto y lo visualiza."""
from PIL import Image
import numpy as np
from scipy import ndimage

src = Image.open("/home/z/my-project/upload/1795900327807.jpg").convert("RGB")
a = np.asarray(src).astype(np.int16)
h, w, _ = a.shape
mn = a.min(axis=2)
mx = a.max(axis=2)
W = (mn > 245) & ((mx - mn) < 6)

lab, n = ndimage.label(W)
border_labels = set(np.unique(np.concatenate([
    lab[0, :], lab[-1, :], lab[:, 0], lab[:, -1]
]))) - {0}
bg = np.isin(lab, list(border_labels))

seed = (550, 432)
leak = bool(bg[seed])
print("interior leaking con umbral estricto:", leak)

if leak:
    # R = parte de bg alcanzable desde el interior (corredor + interior)
    reach = ndimage.label(bg)[0]
    # BFS desde la semilla sobre bg usando propagacion
    m = np.zeros_like(bg)
    m[seed] = True
    R = ndimage.binary_propagation(m, mask=bg, structure=ndimage.generate_binary_structure(2, 2))
    ys, xs = np.where(R)
    print("bbox R: x", xs.min(), "-", xs.max(), " y", ys.min(), "-", ys.max())
    # columnas con pocas pixels de R = boca del corredor (fuera del interior mayor)
    counts = R.sum(axis=0)
    narrow = [(x, int(counts[x])) for x in range(w) if 0 < counts[x] < 60]
    if narrow:
        print("columnas estrechas de R (posible corredor):")
        print("  ", narrow[:40])

vis = np.where(bg, 255, 60).astype(np.uint8)
img = Image.fromarray(vis).convert("RGB")
px = img.load()
if leak:
    for y, x in zip(ys, xs):
        px[int(x), int(y)] = (255, 0, 0)
img.resize((w // 2, h // 2)).save("/home/z/my-project/scripts/shots/stand-leak-trace.jpg", quality=80)
print("diag:", "/home/z/my-project/scripts/shots/stand-leak-trace.jpg")
