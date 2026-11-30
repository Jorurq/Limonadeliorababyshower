#!/usr/bin/env python3
"""Inspecciona limon_girando.gif: frames, duraciones y si es rotación pura."""
import numpy as np
from PIL import Image

GIF = "/home/z/my-project/upload/limon_girando.gif"
gif = Image.open(GIF)
n = getattr(gif, "n_frames", 1)
print(f"Tamaño: {gif.size}, frames: {n}")

frames = []
durs = []
for i in range(n):
    gif.seek(i)
    frames.append(np.asarray(gif.convert("RGB")).astype(np.int32))
    durs.append(gif.info.get("duration", 0))
print(f"Duraciones (ms): {durs[:10]}{'...' if n > 10 else ''}")

if n > 1:
    f0 = frames[0]
    # Correlación de rotación: comparar frame0 vs frame medio y final
    for idx in [n // 2, n - 1]:
        diff = np.abs(frames[idx] - f0).mean()
        print(f"diff medio frame0 vs frame{idx}: {diff:.1f}")
    # ¿Los frames son iguales desplazados? (rotación pura => se parecen al rotar)
    # Prueba simple: rotar frame0 por el ángulo esperado y comparar
    from scipy import ndimage
    step = 360.0 / n
    f0f = frames[0].astype(np.float32)
    for idx in [n // 4, n // 2, n - 1]:
        angle = step * idx
        rot = ndimage.rotate(f0f, angle, axes=(0, 1), reshape=False, order=1, mode="reflect")
        diff = np.abs(rot - frames[idx]).mean()
        print(f"rotación pura frame{idx} (áng {angle:.0f}°): diff {diff:.1f}")
