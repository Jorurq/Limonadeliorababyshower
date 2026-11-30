"""Copia el nuevo puesto de limonada a public/img, recorta margenes transparentes
y lo optimiza para web (max 640px de ancho, conserva alfa)."""
from PIL import Image
import numpy as np
import os

SRC = "/home/z/my-project/upload/puesto_limonada_sin_fondo.png"
DST = "/home/z/my-project/public/img/puesto-limonada.png"

img = Image.open(SRC)
print("modo:", img.mode, "| tamano original:", img.size)

if img.mode != "RGBA":
    img = img.convert("RGBA")

a = np.array(img)
alpha = a[:, :, 3]
print("proporcion de pixeles opacos (alfa>10): %.3f" % (alpha > 10).mean())
print("proporcion totalmente transparente (alfa=0): %.3f" % (alpha == 0).mean())

bbox = img.split()[-1].getbbox()
print("bbox alfa:", bbox)

trimmed = img.crop(bbox) if bbox else img
print("tamano recortado:", trimmed.size)

MAX_W = 640
if trimmed.width > MAX_W:
    ratio = MAX_W / trimmed.width
    trimmed = trimmed.resize((MAX_W, round(trimmed.height * ratio)), Image.LANCZOS)
print("tamano final:", trimmed.size)

trimmed.save(DST, optimize=True)
print("guardado:", DST, "|", os.path.getsize(DST), "bytes")
