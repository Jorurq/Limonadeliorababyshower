"""Analiza el puesto de limonada: mapa de opacidad por celdas (10x10) para
encontrar el area vacia del centro, y genera una imagen con cuadricula de
referencia sobre el mantel."""
from PIL import Image, ImageDraw
import numpy as np

IMG = "/home/z/my-project/public/img/puesto-limonada.png"
PLAID = "/home/z/my-project/public/img/bg-plaid.jpg"
OUT = "/home/z/my-project/scripts/shots/puesto_grid.jpg"

img = Image.open(IMG).convert("RGBA")
w, h = img.size
print("tamano:", w, h)

a = np.array(img)[:, :, 3]
H, W = a.shape
print("mapa de opacidad (% pixeles visibles por celda, filas 0-90% arriba->abajo):")
for r in range(10):
    row = []
    for c in range(10):
        cell = a[r * H // 10:(r + 1) * H // 10, c * W // 10:(c + 1) * W // 10]
        row.append(int((cell > 10).mean() * 100))
    print("  " + " ".join(f"{v:3d}" for v in row))

canvas = Image.new("RGBA", (w, h))
canvas.alpha_composite(Image.open(PLAID).convert("RGBA").resize((w, h)))
canvas.alpha_composite(img)
d = ImageDraw.Draw(canvas)
for i in range(1, 10):
    x = w * i // 10
    y = h * i // 10
    d.line([(x, 0), (x, h)], fill=(255, 0, 0, 255), width=2)
    d.text((x + 3, 3), str(i * 10), fill=(200, 0, 0, 255))
    d.line([(0, y), (w, y)], fill=(0, 0, 255, 255), width=2)
    d.text((3, y + 3), str(i * 10), fill=(0, 0, 200, 255))
canvas.convert("RGB").save(OUT, quality=88)
print("grid guardado:", OUT)
