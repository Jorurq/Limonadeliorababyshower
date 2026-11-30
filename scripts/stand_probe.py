"""Sondeo de colores: papel vs vidrio de la jarra vs poste."""
from PIL import Image
import numpy as np

src = Image.open("/home/z/my-project/upload/1795900327807.jpg").convert("RGB")
a = np.asarray(src).astype(np.int16)

def probe(tag, pts):
    print(tag)
    for x, y in pts:
        r, g, b = a[y, x]
        mn, mx = int(min(r, g, b)), int(max(r, g, b))
        print(f"  ({x:3d},{y:4d}) RGB=({r:3d},{g:3d},{b:3d}) mn={mn} spread={mx-mn}")

probe("papel exterior:", [(20, 600), (850, 200), (430, 20), (20, 1150)])
probe("vidrio jarra (y=700):", [(x, 700) for x in range(80, 245, 12)])
probe("vidrio jarra (y=650):", [(x, 650) for x in range(80, 245, 12)])
probe("poste izq (x=160):", [(160, y) for y in range(360, 560, 20)])
probe("poste der (x=745):", [(745, y) for y in range(400, 700, 30)])
