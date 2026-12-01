"""Prepara el logo de Invita Oriente para la esquina inferior izquierda.

1. Recorta el espacio sobrante alrededor del logo (bbox del contenido).
2. Vuelve transparente el fondo crema conectado al borde (flood fill),
   para que no quede un bloque visible sobre el mantel a cuadros.
3. Guarda en public/img/logo-invitaoriente.png.
"""
from PIL import Image
from collections import deque

SRC = "/home/z/my-project/upload/1794253288768.jpg"
DST = "/home/z/my-project/public/img/logo-invitaoriente.png"

im = Image.open(SRC).convert("RGB")
w, h = im.size
px = im.load()

# Color de fondo: promedio de las 4 esquinas
corners = [px[0, 0], px[w - 1, 0], px[0, h - 1], px[w - 1, h - 1]]
bg = tuple(sum(c[i] for c in corners) // 4 for i in range(3))
print("fondo:", bg)

def es_fondo(p, tol=28):
    return all(abs(p[i] - bg[i]) <= tol for i in range(3))

# 1) Recorte: bbox de píxeles claramente distintos del fondo
mask = Image.new("L", (w, h), 0)
mp = mask.load()
for y in range(h):
    for x in range(w):
        if not es_fondo(px[x, y], tol=34):
            mp[x, y] = 255
bbox = mask.getbbox()
print("bbox contenido:", bbox)
pad = 8
l = max(0, bbox[0] - pad)
t = max(0, bbox[1] - pad)
r = min(w, bbox[2] + pad)
b = min(h, bbox[3] + pad)
im = im.crop((l, t, r, b))
w, h = im.size
px = im.load()
print("recortado:", im.size)

# 2) Flood fill desde los bordes: todo lo "tipo fondo" conectado al borde
#    se vuelve transparente (evita agujeros dentro del emblema).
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

# 3) Suavizar bordes: píxeles casi-fondo que quedaron opacos (halo crema)
#    reciben alfa proporcional a qué tan lejos están del fondo.
for y in range(h):
    for x in range(w):
        p = op[x, y]
        if p[3] == 255 and not visited[y * w + x]:
            diff = max(abs(p[i] - bg[i]) for i in range(3))
            if diff < 60:
                op[x, y] = (p[0], p[1], p[2], int(255 * (diff - 28) / 32))

out.save(DST)
print("guardado:", DST, out.size)
