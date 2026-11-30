"""Procesa cesta de limones y tabla de madera: recorta bbox de contenido no-blanco y guarda PNG con alfa."""
from PIL import Image
import numpy as np

OUT = "/home/z/my-project/public/img"

def process(src, out, max_w=760, soft=1.0):
    im = Image.open(src).convert("RGBA")
    a = np.array(im).astype(np.int16)
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    # distancia al blanco
    dist = np.sqrt((255 - r) ** 2 + (255 - g) ** 2 + (255 - b) ** 2)
    # alfa suave: 0 donde blanco puro, 255 donde contenido fuerte
    alpha = np.clip(dist * (255.0 / (60.0 / soft)) , 0, 255).astype(np.uint8)
    # limpia ruido leve en zonas casi blancas
    alpha[dist < 12] = 0
    rgba = a.astype(np.uint8)
    rgba[..., 3] = alpha
    im2 = Image.fromarray(rgba, "RGBA")
    # recorta bbox
    ys, xs = np.where(alpha > 8)
    box = (xs.min(), ys.min(), xs.max() + 1, ys.max() + 1)
    im2 = im2.crop(box)
    if im2.width > max_w:
        im2 = im2.resize((max_w, round(im2.height * max_w / im2.width)), Image.LANCZOS)
    im2.save(out, optimize=True)
    # mapa de opacidad 6x6 para ubicar zona vacía
    g6 = np.array(im2.resize((6, 6), Image.BILINEAR))[..., 3]
    print(out.split("/")[-1], im2.size, "transp:", round(100 * (alpha == 0).mean(), 1), "%")
    for row in g6:
        print("  " + " ".join(f"{v:3d}" for v in row))

process("/home/z/my-project/upload/1795910437131.jpg", f"{OUT}/cesta-limones.png")
print("---")
process("/home/z/my-project/upload/c479be130ba5dc10cb420106c5a8d24b.jpg", f"{OUT}/tabla-limones.png", max_w=900)
