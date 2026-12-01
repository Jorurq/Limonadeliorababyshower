#!/usr/bin/env python3
"""Quita el fondo blanco del letrero de madera "Abonos" (subido por la usuaria).

Flood-fill desde los bordes: solo el blanco CONECTADO al borde se hace
transparente. Asi se conserva la pulpa clara de las rodajas de limon
(interior) y el brillo de los limones. Bordes suavizados con banda de
alfa gradual de 2 px.
"""
from pathlib import Path

import numpy as np
from PIL import Image

SRC = Path("upload/1796077470801.jpg")
DST = Path("public/img/letrero-abonos.png")

MAX_W = 800  # se muestra a ~95-112 px (hasta 3x DPR = ~340 px)

im = Image.open(SRC).convert("RGB")
a = np.array(im).astype(np.float32)

# Distancia euclidea al blanco (float32 para no desbordar)
dist = np.sqrt(((255.0 - a) ** 2).sum(axis=2))

# Candidatos a fondo: casi blancos
whiteish = dist < 60

# Flood-fill desde los bordes dentro de whiteish (scipy si hay, si no numpy)
try:
    from scipy.ndimage import binary_dilation, binary_propagation

    seed = np.zeros_like(whiteish)
    seed[0, :] = seed[-1, :] = seed[:, 0] = seed[:, -1] = True
    seed &= whiteish
    bg = binary_propagation(seed, mask=whiteish)
    band = binary_dilation(bg, iterations=2) & ~bg
except ImportError:
    bg = np.zeros_like(whiteish)
    bg[0, :] = whiteish[0, :]
    bg[-1, :] = whiteish[-1, :]
    bg[:, 0] = whiteish[:, 0]
    bg[:, -1] = whiteish[:, -1]
    prev_sum = -1
    while prev_sum != bg.sum():
        prev_sum = bg.sum()
        grown = bg | np.roll(bg, 1, 0) | np.roll(bg, -1, 0)
        grown |= np.roll(bg, 1, 1) | np.roll(bg, -1, 1)
        bg = grown & whiteish
    band = np.zeros_like(bg)
    for _ in range(2):
        band |= np.roll(bg, 1, 0) | np.roll(bg, -1, 0)
        band |= np.roll(bg, 1, 1) | np.roll(bg, -1, 1)
    band &= ~bg

# Alfa: 0 en el fondo, gradual en la banda del borde, opaco en el interior
alpha = np.full(dist.shape, 255.0)
alpha[bg] = 0.0
alpha[band] = np.clip((dist[band] - 15.0) * (255.0 / 45.0), 0.0, 255.0)

# Recorte al contenido visible y cambio de tamano
ys, xs = np.where(alpha > 8)
y0, y1 = ys.min(), ys.max() + 1
x0, x1 = xs.min(), xs.max() + 1
print(f"bbox: x {x0}-{x1}, y {y0}-{y1} de {im.size}")

out = np.dstack([np.array(im), alpha.astype(np.uint8)])[y0:y1, x0:x1]
res = Image.fromarray(out)
if res.width > MAX_W:
    h = round(res.height * MAX_W / res.width)
    res = res.resize((MAX_W, h), Image.LANCZOS)
res.save(DST)

opaque = (np.array(res)[:, :, 3] > 200).mean()
print(f"guardado {DST} tamano={res.size} opacos={opaque:.1%}")
