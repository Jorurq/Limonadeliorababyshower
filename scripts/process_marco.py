"""Marco de limones acuarela -> PNG transparente para la cuenta regresiva.

- alfa por distancia al blanco (misma técnica de process_cesta)
- disco central FORZADO opaco: interior + anillos azul marino + margen blanco
  (así el número siempre queda sobre blanco, y las flores blancas del
  interior no se comen)
- detecta centro y color del anillo azul para centrar el número en la página
"""
from PIL import Image
import numpy as np

SRC = "/home/z/my-project/upload/4bdfc88e7f0bc6c4b979ffc12d6c3f3b(1).jpg"
OUT = "/home/z/my-project/public/img/marco-cuenta.png"
MAX_W = 300

im = Image.open(SRC).convert("RGBA")
a8 = np.array(im)  # uint8, color original intacto
af = a8.astype(np.float32)
r, g, b = af[..., 0], af[..., 1], af[..., 2]
H, W = r.shape

# --- anillo azul marino: centro, radios y color ---
navy = (b > r + 25) & (b > g + 25) & (b > 90) & (r < 130)
ys, xs = np.where(navy)
cx, cy = xs.mean(), ys.mean()
d = np.sqrt((xs - cx) ** 2 + (ys - cy) ** 2)
r_inner, r_outer = d.min(), d.max()
navy_color = af[navy][:, :3].mean(axis=0).round().astype(int)
print(f"anillo azul: centro=({cx:.0f},{cy:.0f}) de {W}x{H} r_in={r_inner:.0f} r_out={r_outer:.0f} color={tuple(navy_color)}")

# --- alfa base por distancia al blanco ---
dist = np.sqrt((255 - r) ** 2 + (255 - g) ** 2 + (255 - b) ** 2)
alpha = np.clip(dist * (255.0 / 60.0), 0, 255)
alpha[dist < 12] = 0

# --- disco central opaco: interior + doble anillo + margen blanco ---
yy, xx = np.mgrid[0:H, 0:W]
rad = np.sqrt((xx - cx) ** 2 + (yy - cy) ** 2)
alpha[rad <= r_outer + 2] = 255
alpha = np.nan_to_num(alpha, nan=0.0).astype(np.uint8)

rgba = a8.copy()
rgba[..., 3] = alpha
im2 = Image.fromarray(rgba, "RGBA")

# --- recorte bbox y redimensionado ---
ys2, xs2 = np.where(alpha > 8)
box = (int(xs2.min()), int(ys2.min()), int(xs2.max()) + 1, int(ys2.max()) + 1)
im2 = im2.crop(box)
if im2.width > MAX_W:
    im2 = im2.resize((MAX_W, round(im2.height * MAX_W / im2.width)), Image.LANCZOS)
im2.save(OUT, optimize=True)

# centro del anillo relativo al recorte (para posicionar el número con CSS)
ncx = (cx - box[0]) / (box[2] - box[0]) * 100
ncy = (cy - box[1]) / (box[3] - box[1]) * 100
print(f"guardado {OUT} tam={im2.size} centro_numero=({ncx:.1f}%, {ncy:.1f}%) "
      f"hex=#{navy_color[0]:02X}{navy_color[1]:02X}{navy_color[2]:02X}")

# --- prueba visual sobre fondo rosa para inspección ---
bg = Image.new("RGBA", (im2.width + 80, im2.height + 80), (240, 162, 192, 255))
bg.alpha_composite(im2, (40, 40))
bg.convert("RGB").save("/home/z/my-project/scripts/shots/marco_test.png")
print("prueba visual: scripts/shots/marco_test.png")
