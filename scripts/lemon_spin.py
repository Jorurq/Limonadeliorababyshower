#!/usr/bin/env python3
"""
Convierte limon_girando.gif (48 frames, fondo blanco) en un WebP animado
transparente: /public/img/lemon-spin.webp

- Fondo blanco conectado al borde -> transparente (el anillo blanco interior
  de la rodaja queda intacto porque no toca el borde).
- Borde suave por frame (erosión leve + desenfoque del alfa).
- Verificación: montaje con los frames 0, 12 y 24 sobre el mantel.
"""
import numpy as np
from PIL import Image
from scipy import ndimage

GIF = "/home/z/my-project/upload/limon_girando.gif"
OUT = "/home/z/my-project/public/img/lemon-spin.webp"
CHECK = "/home/z/my-project/scripts/shots/lemon-spin-check.jpg"


def frame_alpha(arr: np.ndarray) -> np.ndarray:
    """arr: HxWx3 uint8/float -> alpha uint8 con borde suave."""
    a = arr.astype(np.int32)
    mn = a.min(axis=2)
    mx = a.max(axis=2)
    sat = mx - mn

    candidates = mn >= 216  # fondo blanco (y restos claros)
    labels, _ = ndimage.label(candidates)
    border = set(np.unique(np.concatenate([
        labels[0, :], labels[-1, :], labels[:, 0], labels[:, -1]
    ])))
    border.discard(0)
    remove = np.isin(labels, list(border)) if border else np.zeros_like(candidates)

    alpha = np.where(remove, 0, 255).astype(np.float32)
    alpha = ndimage.grey_erosion(alpha, size=(3, 3))
    alpha = ndimage.gaussian_filter(alpha, sigma=0.9)
    return np.clip(alpha, 0, 255).astype(np.uint8)


def main() -> None:
    gif = Image.open(GIF)
    n = gif.n_frames
    frames_rgba = []
    for i in range(n):
        gif.seek(i)
        rgb = np.asarray(gif.convert("RGB"))
        alpha = frame_alpha(rgb)
        frames_rgba.append(Image.fromarray(np.dstack([rgb, alpha])))

    coverage = (np.asarray(frames_rgba[0])[:, :, 3] > 10).mean()
    print(f"Frames procesados: {n}, cobertura frame0: {coverage:.0%}")

    frames_rgba[0].save(
        OUT, format="WEBP", save_all=True, append_images=frames_rgba[1:],
        duration=50, loop=0, quality=88, method=4,
    )
    import os
    print(f"Guardado {OUT} ({os.path.getsize(OUT) / 1024:.0f} KB)")

    # Frame único para rotación CSS (mucho más liviano que el WebP animado)
    PNG_OUT = "/home/z/my-project/public/img/lemon-spin.png"
    frames_rgba[0].save(PNG_OUT, format="PNG", optimize=True)
    print(f"Guardado {PNG_OUT} ({os.path.getsize(PNG_OUT) / 1024:.0f} KB)")

    # Montaje de verificación sobre el mantel
    plaid = Image.open("/home/z/my-project/public/img/bg-plaid.jpg").convert("RGB")
    mw, mh = 900, 340
    montage = Image.new("RGB", (mw, mh))
    tile = 280
    for yy in range(0, mh, tile):
        for xx in range(0, mw, tile):
            montage.paste(plaid.crop((0, 0, tile, tile)), (xx, yy))
    for i, idx in enumerate([0, 12, 24]):
        f = frames_rgba[idx].resize((300, 300), Image.LANCZOS)
        montage.paste(f, (20 + i * 300, 20), f)
    montage.save(CHECK, quality=88)
    print(f"Montaje -> {CHECK}")


if __name__ == "__main__":
    main()
