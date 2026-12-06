"""Convierte la ilustracion del pin de limonada (JPG fondo blanco) en PNG
transparente para el boton de ubicacion. Rellena el fondo exterior y el
agujero central del pin via flood-fill desde bordes y centro, luego recorta.
Genera una vista previa sobre crema #FFFAF2 (el fondo de la tarjeta)."""
from PIL import Image, ImageDraw

SRC = "/home/z/my-project/upload/1796579497137.jpg"
OUT = "/home/z/my-project/public/img/ubicacion.png"
PREVIEW = "/home/z/my-project/scripts/shots/ubicacion_preview.png"

img = Image.open(SRC).convert("RGB")
w, h = img.size
print("size:", w, h)

for name, xy in [
    ("esquina", (3, 3)),
    ("pajita", (770, 120)),
    ("centro", (w // 2, h // 2)),
]:
    print(name, xy, img.getpixel(xy))

MAGENTA = (255, 0, 255)
THRESH = 14

# 1) fondo exterior desde 8 semillas de borde
seeds = [
    (2, 2), (w - 3, 2), (2, h - 3), (w - 3, h - 3),
    (w // 2, 2), (w // 2, h - 3), (2, h // 2), (w - 3, h // 2),
]
for s in seeds:
    if img.getpixel(s) != MAGENTA:
        ImageDraw.floodfill(img, s, MAGENTA, thresh=THRESH)

# 2) agujero central del pin (donut) — semilla en el centro visual del hueco
hole = (int(w * 0.50), int(h * 0.44))
print("hole seed:", hole, img.getpixel(hole))
if img.getpixel(hole) != MAGENTA:
    ImageDraw.floodfill(img, hole, MAGENTA, thresh=THRESH)

# 3) magenta -> transparente
rgba = img.convert("RGBA")
px = rgba.load()
cnt = 0
for y in range(h):
    for x in range(w):
        r, g, b, a = px[x, y]
        if (r, g, b) == MAGENTA:
            px[x, y] = (0, 0, 0, 0)
            cnt += 1
print("transparent px:", cnt, f"{100 * cnt / (w * h):.1f}%")

bbox = rgba.getbbox()
print("bbox:", bbox)
rgba = rgba.crop(bbox)
rgba.save(OUT)
print("saved", OUT, rgba.size)

# 4) vista previa sobre crema (fondo real de la tarjeta)
pad = 40
bg = Image.new("RGBA", (rgba.width + pad * 2, rgba.height + pad * 2), (255, 250, 242, 255))
bg.alpha_composite(rgba, (pad, pad))
bg.convert("RGB").save(PREVIEW)
print("preview", PREVIEW)
