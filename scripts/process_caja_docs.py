"""Procesa la caja de limones (enlace a documento): quita fondo blanco, recorta y guarda PNG con alfa."""
from PIL import Image
import numpy as np

OUT = "/home/z/my-project/public/img"

def process(src, out, max_w=700, soft=1.0):
    im = Image.open(src).convert("RGBA")
    a = np.array(im).astype(np.float32)
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    # distancia al blanco
    dist = np.sqrt((255 - r) ** 2 + (255 - g) ** 2 + (255 - b) ** 2)
    # alfa suave: 0 donde blanco puro, 255 donde contenido fuerte
    alpha = np.clip(dist * (255.0 / (60.0 / soft)), 0, 255).astype(np.uint8)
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
    print(out.split("/")[-1], im2.size, "transp:", round(100 * (alpha == 0).mean(), 1), "%")
    # mapa de opacidad 5x5 para ubicación
    g5 = np.array(im2.resize((5, 5), Image.BILINEAR))[..., 3]
    for row in g5:
        print("  " + " ".join(f"{v:3d}" for v in row))

process("/home/z/my-project/upload/1796059104527.jpg", f"{OUT}/caja-docs.png")
