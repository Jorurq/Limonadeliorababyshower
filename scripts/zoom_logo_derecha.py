"""Zoom de la esquina inferior derecha (badge dev) de las 4 capturas."""
from PIL import Image, ImageDraw

SHOTS = [
    ("escritorio cerrado", "scripts/shots/logo_cerrado.png"),
    ("escritorio abierto", "scripts/shots/logo_abierto.png"),
    ("movil cerrado", "scripts/shots/logo_movil_cerrado.png"),
    ("movil abierto", "scripts/shots/logo_movil_abierto.png"),
]
ZW, ZH, SCALE = 260, 60, 3

crops = []
for label, path in SHOTS:
    im = Image.open(path)
    W, H = im.size
    c = im.crop((W - ZW, H - ZH, W, H)).resize((ZW * SCALE, ZH * SCALE), Image.LANCZOS)
    d = ImageDraw.Draw(c)
    d.text((8, 6), label, fill=(110, 59, 71))
    crops.append(c)

out = Image.new("RGB", (ZW * SCALE, sum(c.height for c in crops) + 8 * (len(crops) - 1)), (255, 255, 255))
y = 0
for c in crops:
    out.paste(c, (0, y))
    y += c.height + 8
out.save("scripts/shots/logo_zooms_derecha.png")
print("ok", out.size)
