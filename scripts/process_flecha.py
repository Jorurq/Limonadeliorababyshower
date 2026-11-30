"""Procesa la flecha de madera (Abonos): quita fondo blanco, recorta y guarda PNG con alfa."""
from PIL import Image
import numpy as np

OUT = "/home/z/my-project/public/img"

def process(src, out, max_w=900, soft=1.0):
    im = Image.open(src).convert("RGBA")
    a = np.array(im).astype(np.float32)
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    dist = np.sqrt((255 - r) ** 2 + (255 - g) ** 2 + (255 - b) ** 2)
    alpha = np.clip(dist * (255.0 / (60.0 / soft)), 0, 255).astype(np.uint8)
    alpha[dist < 12] = 0
    rgba = a.astype(np.uint8)
    rgba[..., 3] = alpha
    im2 = Image.fromarray(rgba)
    ys, xs = np.where(alpha > 8)
    im2 = im2.crop((xs.min(), ys.min(), xs.max() + 1, ys.max() + 1))
    if im2.width > max_w:
        im2 = im2.resize((max_w, round(im2.height * max_w / im2.width)), Image.LANCZOS)
    im2.save(out, optimize=True)
    print(out.split("/")[-1], im2.size)

process("/home/z/my-project/upload/1796062229730.jpg", f"{OUT}/flecha-abonos.png")
