"""Localiza postes y bordes del marco del puesto (barreras anti-fuga)."""
from PIL import Image
import numpy as np

src = Image.open("/home/z/my-project/upload/1795900327807.jpg").convert("RGB")
a = np.asarray(src).astype(np.int16)
mn = a.min(axis=2)
mx = a.max(axis=2)
W = (mn > 245) & ((mx - mn) < 6)      # papel blanco puro
w2 = (mn > 232) & ((mx - mn) < 10)    # blanco holgado

def runs_row(y, x0, x1):
    print(f"-- fila y={y}  x{x0}..{x1}")
    out = []
    cur = None
    for x in range(x0, x1):
        c = "P" if W[y, x] else ("w" if w2[y, x] else "O")
        if cur and cur[0] == c:
            cur[2] = x
        else:
            if cur:
                out.append(cur)
            cur = [c, x, x]
    out.append(cur)
    print("   " + "  ".join(f"{c}:{a_}-{b_}" for c, a_, b_ in out))

def runs_col(x, y0, y1):
    print(f"-- columna x={x}  y{y0}..{y1}")
    out = []
    cur = None
    for y in range(y0, y1):
        c = "P" if W[y, x] else ("w" if w2[y, x] else "O")
        if cur and cur[0] == c:
            cur[2] = y
        else:
            if cur:
                out.append(cur)
            cur = [c, y, y]
    out.append(cur)
    print("   " + "  ".join(f"{c}:{a_}-{b_}" for c, a_, b_ in out))

runs_col(440, 280, 820)     # centro: borde inferior toldo + borde superior mostrador
runs_col(200, 300, 820)     # zona poste izquierdo
runs_row(440, 40, 830)      # mitad interior: postes izq y der
runs_row(700, 40, 830)      # fila por la jarra
