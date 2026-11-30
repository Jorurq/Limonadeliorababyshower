"""Quita el fondo blanco de una ilustracion acuarela (flood-fill desde bordes)."""
from PIL import Image
import numpy as np
from collections import deque
import sys

SRC = sys.argv[1] if len(sys.argv) > 1 else "upload/73e206480ca90c5239296a685cf994db(1).jpg"
DST = sys.argv[2] if len(sys.argv) > 2 else "public/img/lemon-bunch.png"
THRESH = int(sys.argv[3]) if len(sys.argv) > 3 else 242

im = Image.open(SRC).convert("RGB")
a = np.array(im).astype(np.int16)
h, w, _ = a.shape
mn = a.min(axis=2)
near_white = mn >= THRESH

# flood fill desde los 4 bordes solo por pixeles casi blancos
bg = np.zeros((h, w), dtype=bool)
dq = deque()
for x in range(w):
    for y in (0, h - 1):
        if near_white[y, x] and not bg[y, x]:
            bg[y, x] = True
            dq.append((y, x))
for y in range(h):
    for x in (0, w - 1):
        if near_white[y, x] and not bg[y, x]:
            bg[y, x] = True
            dq.append((y, x))
while dq:
    y, x = dq.popleft()
    for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        ny, nx = y + dy, x + dx
        if 0 <= ny < h and 0 <= nx < w and near_white[ny, nx] and not bg[ny, nx]:
            bg[ny, nx] = True
            dq.append((ny, nx))

alpha = np.where(bg, 0, 255).astype(np.uint8)

# suavizado: borde de 2px alrededor del fondo usa alfa segun "no blancura"
acc = bg.copy()
for _ in range(2):
    acc = acc | np.roll(acc, 1, 0) | np.roll(acc, -1, 0) | np.roll(acc, 1, 1) | np.roll(acc, -1, 1)
fringe = acc & ~bg
fringe_alpha = np.clip((255 - mn) * 2, 0, 255).astype(np.uint8)
alpha = np.where(fringe, fringe_alpha, alpha)

out = np.dstack([np.array(im), alpha]).astype(np.uint8)
Image.fromarray(out, "RGBA").save(DST)

res = Image.open(DST)
arr = np.array(res)[:, :, 3]
print("guardado:", DST, res.size, "modo:", res.mode)
print("bbox alfa:", res.getchannel("A").getbbox())
print("pixeles transparentes: %.1f%%" % (100 * (arr < 10).mean()))
print("pixeles semi (1..254): %.1f%%" % (100 * ((arr >= 10) & (arr < 255)).mean()))
