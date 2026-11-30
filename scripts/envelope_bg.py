#!/usr/bin/env python3
"""
Recorta los dos sobres nuevos (cerrado y abierto) quitando el fondo blanco
y las sombras grises claras, generando PNGs transparentes con bordes suaves.

Entradas:
  upload/1795700645948.jpg                    -> sobre cerrado
  upload/31e9c3c5049c0200be521da2d702cf06 (1).jpg -> sobre abierto (forro de limones)

Salidas:
  public/img/envelope-closed.png
  public/img/envelope-open.png
  scripts/shots/envelope-cut-check.jpg  (montaje de verificación sobre el mantel)
"""
import numpy as np
from PIL import Image
from scipy import ndimage

BASE = "/home/z/my-project"
JOBS = [
    (f"{BASE}/upload/1795700645948.jpg", f"{BASE}/public/img/envelope-closed.png", "cerrado"),
    (f"{BASE}/upload/31e9c3c5049c0200be521da2d702cf06 (1).jpg", f"{BASE}/public/img/envelope-open.png", "abierto"),
]

def cutout(path_in: str, path_out: str, name: str) -> None:
    img = Image.open(path_in).convert("RGB")
    arr = np.asarray(img).astype(np.int32)
    h, w, _ = arr.shape
    mn = arr.min(axis=2)
    mx = arr.max(axis=2)
    sat = mx - mn

    # Casi blanco (fondo) o gris claro (sombra suave del producto)
    mask_bg = (mn >= 218)
    mask_shadow = (mn >= 185) & (sat <= 30)
    candidates = mask_bg | mask_shadow

    # Solo las componentes conectadas al borde (no tocar el forro blanco interior)
    labels, n = ndimage.label(candidates)
    border_labels = set(np.unique(np.concatenate([
        labels[0, :], labels[-1, :], labels[:, 0], labels[:, -1]
    ])))
    border_labels.discard(0)
    remove = np.isin(labels, list(border_labels)) if border_labels else np.zeros_like(candidates)

    # Segunda pasada: absorber restos de sombra pegados al recorte
    for _ in range(4):
        grow = (mn >= 165) & (sat <= 36)
        neigh = ndimage.binary_dilation(remove, iterations=2)
        extra = grow & neigh & ~remove
        if not extra.any():
            break
        remove |= extra

    alpha = np.where(remove, 0, 255).astype(np.float32)
    # Borde suave: erosión leve + desenfoque del alfa
    alpha = ndimage.grey_erosion(alpha, size=(3, 3))
    alpha = ndimage.gaussian_filter(alpha, sigma=1.1)
    alpha = np.clip(alpha, 0, 255).astype(np.uint8)

    # Recorte al contenido
    ys, xs = np.where(alpha > 10)
    y0, y1, x0, x1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1
    pad = 6
    y0, x0 = max(0, y0 - pad), max(0, x0 - pad)
    y1, x1 = min(h, y1 + pad), min(w, x1 + pad)

    rgba = np.dstack([arr.astype(np.uint8), alpha])[y0:y1, x0:x1]
    out = Image.fromarray(rgba, "RGBA")
    out.save(path_out)
    print(f"[{name}] {w}x{h} -> recorte {out.width}x{out.height} "
          f"(alpha>10: {int((alpha > 10).sum()) / (h * w):.0%}) -> {path_out}")
    return out

def main() -> None:
    results = {}
    for src, dst, name in JOBS:
        results[name] = cutout(src, dst, name)

    # Montaje de verificación sobre el mantel
    plaid = Image.open(f"{BASE}/public/img/bg-plaid.jpg").convert("RGB")
    tile = 280
    mw, mh = 900, 520
    montage = Image.new("RGB", (mw, mh))
    for yy in range(0, mh, tile):
        for xx in range(0, mw, tile):
            montage.paste(plaid.crop((0, 0, min(tile, plaid.width), min(tile, plaid.height))), (xx, yy))

    for i, name in enumerate(["cerrado", "abierto"]):
        cut = results[name]
        scale = 440 / cut.height if cut.height >= cut.width else 440 / cut.width
        scaled = cut.resize((max(1, int(cut.width * scale)), max(1, int(cut.height * scale))), Image.LANCZOS)
        x = 30 + i * 450 + (440 - scaled.width) // 2
        y = (mh - scaled.height) // 2
        montage.paste(scaled, (x, y), scaled)
    montage.save(f"{BASE}/scripts/shots/envelope-cut-check.jpg", quality=88)
    print("Montaje -> scripts/shots/envelope-cut-check.jpg")

if __name__ == "__main__":
    main()
