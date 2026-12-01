"""Prepara el banner de limones para 'Listas de regalo'.

1. Vuelve transparente el fondo gris claro conectado al borde (flood fill).
2. Recorta al contenido.
3. Guarda public/img/banner-lista.png y una vista previa con cuadrícula
   al 10% para medir dónde está la etiqueta vacía.
"""
from PIL import Image, ImageDraw
from collections import deque

SRC = "/home/z/my-project/upload/1796128751245.jpg"
DST = "/home/z/my-project/public/img/banner-lista.png"
PREV = "/home/z/my-project/scripts/shots/banner_grid.png"

im = Image.open(SRC).convert("RGB")
w, h = im.size
px = im.load()

def es_fondo(p):
    # gris claro: brillante y poco saturado
    mx, mn = max(p), min(p)
    return mn > 150 and (mx - mn) < 22

visited = bytearray(w * h)
q = deque()
for x in range(w):
    for y in (0, h - 1):
        if es_fondo(px[x, y]) and not visited[y * w + x]:
            visited[y * w + x] = 1
            q.append((x, y))
for y in range(h):
    for x in (0, w - 1):
        if es_fondo(px[x, y]) and not visited[y * w + x]:
            visited[y * w + x] = 1
            q.append((x, y))
n = 0
while q:
    x, y = q.popleft()
    n += 1
    for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        nx, ny = x + dx, y + dy
        if 0 <= nx < w and 0 <= ny < h and not visited[ny * w + nx]:
            if es_fondo(px[nx, ny]):
                visited[ny * w + nx] = 1
                q.append((nx, ny))
print("px fondo quitados:", n, "de", w * h)

out = im.convert("RGBA")
op = out.load()
for y in range(h):
    for x in range(w):
        if visited[y * w + x]:
            op[x, y] = (255, 255, 255, 0)

# Segunda pasada: la sombra tramada del arte original (cuadritos grises
# neutros, no conectados en 4 direcciones por el patrón de tablero) se
# elimina por color: gris medio y sin saturación.
n2 = 0
for y in range(h):
    for x in range(w):
        p = op[x, y]
        if p[3] > 0:
            mx, mn = max(p[:3]), min(p[:3])
            if 100 <= mn <= 165 and (mx - mn) <= 10:
                op[x, y] = (255, 255, 255, 0)
                n2 += 1
print("px sombra gris quitados:", n2)

# recorte al contenido
mask = Image.new("L", (w, h), 0)
mp = mask.load()
for y in range(h):
    for x in range(w):
        if op[x, y][3] > 0:
            mp[x, y] = 255
bbox = mask.getbbox()
pad = 4
l = max(0, bbox[0] - pad); t = max(0, bbox[1] - pad)
r = min(w, bbox[2] + pad); b = min(h, bbox[3] + pad)
out = out.crop((l, t, r, b))
print("recortado:", out.size, "aspecto:", round(out.size[0] / out.size[1], 3))
out.save(DST)

# vista previa con cuadrícula al 10% (fondo rosa para ver transparencia)
prev = Image.new("RGB", out.size, (244, 194, 214))
prev.paste(out, (0, 0), out)
prev = prev.resize((out.size[0] // 2, out.size[1] // 2), Image.LANCZOS)
d = ImageDraw.Draw(prev)
W, H = prev.size
for i in range(1, 10):
    x = W * i // 10
    y = H * i // 10
    d.line([(x, 0), (x, H)], fill=(180, 30, 90), width=1)
    d.line([(0, y), (W, y)], fill=(180, 30, 90), width=1)
    d.text((x + 2, 2), str(i * 10), fill=(150, 20, 70))
    d.text((2, y + 2), str(i * 10), fill=(150, 20, 70))
prev.save(PREV)
print("preview:", PREV, prev.size)
