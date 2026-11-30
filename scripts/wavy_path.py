"""Genera paths SVG de marco ondulado (como la tarjeta de referencia)."""
import math

W, H = 800, 1000


def taper(d, radius):
    if d >= radius:
        return 1.0
    t = d / radius
    return t * t * (3 - 2 * t)


def edge(p0, p1, nx, ny, amp, wave, radius):
    ax, ay = p0
    bx, by = p1
    L = math.hypot(bx - ax, by - ay)
    n = max(2, int(L // 9))
    pts = []
    for i in range(1, n):
        t = i / n
        d = min(L * t, L * (1 - t))
        a = amp * math.sin(L * t / wave * 2 * math.pi) * taper(d, radius)
        pts.append((ax + (bx - ax) * t + nx * a, ay + (by - ay) * t + ny * a))
    return pts


def frame(inset, amp, wave, r):
    x0, y0, x1, y1 = inset, inset, W - inset, H - inset
    cmd = []

    def emit(pts):
        cmd.extend(f"L {x:.1f} {y:.1f}" for x, y in pts)

    cmd.append(f"M {x0 + r} {y0}")
    emit(edge((x0 + r, y0), (x1 - r, y0), 0, -1, amp, wave, r))
    cmd.append(f"Q {x1} {y0} {x1} {y0 + r}")
    emit(edge((x1, y0 + r), (x1, y1 - r), 1, 0, amp, wave, r))
    cmd.append(f"Q {x1} {y1} {x1 - r} {y1}")
    emit(edge((x1 - r, y1), (x0 + r, y1), 0, 1, amp, wave, r))
    cmd.append(f"Q {x0} {y1} {x0} {y1 - r}")
    emit(edge((x0, y1 - r), (x0, y0 + r), -1, 0, amp, wave, r))
    cmd.append(f"Q {x0} {y0} {x0 + r} {y0}")
    cmd.append("Z")
    return " ".join(cmd)


outer = frame(7, 13, 95, 60)
inner = frame(28, 9, 82, 46)
with open("/home/z/my-project/scripts/wavy_paths.txt", "w") as f:
    f.write(f"OUTER\n{outer}\n\nINNER\n{inner}\n")
print("outer chars:", len(outer), "| inner chars:", len(inner))
