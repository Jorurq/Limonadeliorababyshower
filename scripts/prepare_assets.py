"""Prepara los assets de la invitacion: copia fondos/cards y genera PNGs
con fondo transparente para las decoraciones (flood-fill desde los bordes)."""
import os, shutil
import numpy as np
from PIL import Image, ImageFilter
from scipy import ndimage

SRC = '/home/z/my-project/upload/limonada_zip/Limonada shoower'
OUT = '/home/z/my-project/public/img'
os.makedirs(OUT, exist_ok=True)

# ---------- Copias directas (mantienen su fondo, son tarjetas/sobre/fondos) ----------
COPIES = {
    'bg-plaid.jpg':    '9184944671362254732d0355cb0d7f06.jpg',   # cuadros acuarela suaves
    'mantel-pink.jpg': 'f3592afdb5e5143896c689bc711f6348.jpg',   # gingham rosa (mantel)
    'envelope.jpg':    '31e9c3c5049c0200be521da2d702cf06 (1).jpg',# sobre amarillo limones
    'letter.jpg':      '21b6f82035864db211de38299d1f8b5e.jpg',    # carta rayas + panel amarillo
    'stand.jpg':       '0b1df3740418cd3a170101444e4d07cc.jpg',    # puesto de limonada
    'menu-card.jpg':   '7f454f6f5f6bfb969faf57b5035b33bf.jpg',    # tarjeta menu/lista
    'label-arch.jpg':  '1548a74cb5508a08abbbd900576ef91f.jpg',    # etiqueta arco amarilla
    'card-bow.jpg':    '39d06b5f7d74967f0cc9cdffa957eba3.jpg',    # marco rosa con moño
}
for dst, src in COPIES.items():
    shutil.copyfile(os.path.join(SRC, src), os.path.join(OUT, dst))
print('Copiados:', len(COPIES))

# ---------- Decoraciones -> PNG transparente ----------
# tol: tolerancia de color; largest: conservar solo el componente mayor; gray: fondos grises
DECOS = {
    'lemon-bow.png':      ('089d55690338b1dae60028471d0402b3.jpg', dict(tol=30)),
    'lemon-sticker.png':  ('31a34937dce0e3e010af7929c700766d.jpg', dict(tol=26, largest=True)),
    'lemon-slice.png':    ('6b6a3fd805100b1e5224579fe3d66609.jpg', dict(tol=30)),
    'lemon-branch.png':   ('73e206480ca90c5239296a685cf994db.jpg', dict(tol=28)),
    'slice-flowers.png':  ('a7a090bbfec5eecd4fb86374aedd6701.jpg', dict(tol=28)),
    'basket.png':         ('b1f5908d40cdf528ac2fb1ddabcdcc81.jpg', dict(tol=26)),
    'lemons-photo.png':   ('63e95f4605fd5403a6bde53d308b18ce.jpg', dict(tol=30)),
    'lemons-photo2.png':  ('e2a36ed5d5abe7c0bc2402cd105dcea5.jpg', dict(tol=30)),
    'duck-yellow.png':    ('63feca29e7e7f18dde1606dc2d94de8c.jpg', dict(tol=30)),
    'duck-white.png':     ('bf4fd3a80fe02dbdbb747a376c4e3cce.jpg', dict(tol=14, checker=True)),
    'tulips.png':         ('91de9237de578fea34121b3034aa1467.jpg', dict(tol=28)),
    'tulips2.png':        ('f68e86044e5982473bd207f8f9523f97.jpg', dict(tol=30)),
    'sunflower-corner.png':('673d4945d1d6eb00bdcb715167423699.jpg', dict(tol=30)),
    'sunflower.png':      ('f1d94341f800fa41e1411a120d352992.jpg', dict(tol=30, largest=True)),
    'jar.png':            ('f6ecfcfaee07ef7fa5892119779745b0.jpg', dict(tol=28)),
    'glass.png':          ('f894510197940799bdb553baa8aad8c1.jpg', dict(tol=24)),
    'bow-gingham.png':    ('37bdea7e903792b19c70275feb5eccde.jpg', dict(tol=26)),
    'bow-gingham-big.png':('b3fd67a98ba034c556fc851049e9fb83.jpg', dict(tol=26)),
    'bow-satin.png':      ('3a819e709317104a679946deb347599a.jpg', dict(tol=22, gray=True)),
    'frame-wood.png':     ('254984bee0e4840c81cbebd04303304f.jpg', dict(tol=28)),
    'frame-citrus.png':   ('8dbf603956eb4fb4f4050d0a04213d70.jpg', dict(tol=28)),
    'board.png':          ('c479be130ba5dc10cb420106c5a8d24b.jpg', dict(tol=26)),
    'wreath.png':         ('08a154a764c132b2ec840c03dd9b0aec.jpg', dict(tol=18, gray=True)),
    'wreath-navy.png':    ('4bdfc88e7f0bc6c4b979ffc12d6c3f3b.jpg', dict(tol=28)),
    'badge-gold.png':     ('b13757f91d48e263866741ee2b5f0bbd.jpg', dict(tol=20, gray=True)),
    'sign-lemonade.png':  ('56d252fd3265fa05c4f4fae724fa1ffa.jpg', dict(tol=28)),
    'seal-lemon.png':     ('f03000a8904d5145c1cb8bb9939f5ce4.jpg', dict(tol=26)),
    'placecard.png':      ('535d65fe31a53e79a3a775e1c8634757.jpg', dict(tol=28)),
}

def transparentize(src, dst, tol=30, largest=False, gray=False, checker=False):
    im = Image.open(src).convert('RGB')
    arr = np.asarray(im).astype(np.int32)
    h, w = arr.shape[:2]

    # Semillas: colores dominantes del borde (cuantizados)
    border = np.concatenate([arr[0], arr[-1], arr[:, 0], arr[:, -1]])
    if checker:  # tablero grises/blancos del falso PNG
        light = border[(border.min(axis=1) > 150)]
        if len(light):
            border = light
    if gray:     # fondos grises: usar solo el color medio del borde
        med = np.median(border, axis=0).reshape(1, 3)
        border = med
    q = (border // 16) * 16
    uniq, counts = np.unique(q, axis=0, return_counts=True)
    seeds = uniq[np.argsort(-counts)][:8]

    # Distancia minima de cada pixel a las semillas
    d = np.full((h, w), 32767, dtype=np.int32)
    for s in seeds:
        dist = np.sqrt(((arr - s.reshape(1, 1, 3)) ** 2).sum(axis=2)).astype(np.int32)
        d = np.minimum(d, dist)
    cand = d < tol

    # Solo los candidatos conectados al borde son fondo
    lbl, n = ndimage.label(cand)
    border_labels = set(np.unique(np.concatenate([lbl[0], lbl[-1], lbl[:, 0], lbl[:, -1]])))
    border_labels.discard(0)
    bg = np.isin(lbl, list(border_labels)) if border_labels else np.zeros((h, w), bool)

    alpha = np.where(bg, 0, 255).astype(np.uint8)

    # Componente mayor si hace falta (quita tijeras / lineas punteadas / restos)
    if largest and alpha.max() > 0:
        fl, fn = ndimage.label(alpha > 0)
        if fn > 1:
            sizes = ndimage.sum(np.ones_like(fl), fl, range(1, fn + 1))
            keep = int(np.argmax(sizes)) + 1
            alpha = np.where(fl == keep, alpha, 0)
            alpha = ndimage.binary_dilation(alpha > 0, iterations=2).astype(np.uint8) * 255

    a_img = Image.fromarray(alpha, 'L').filter(ImageFilter.GaussianBlur(1.2))
    out = im.convert('RGBA')
    out.putalpha(a_img)
    out.save(dst)
    pct = (alpha == 0).mean() * 100
    return pct

for dst, (src, kw) in DECOS.items():
    p = os.path.join(OUT, dst)
    pct = transparentize(os.path.join(SRC, src), p, **kw)
    kb = os.path.getsize(p) // 1024
    print(f'{dst:22s} transparente {pct:5.1f}%  {kb}KB')

# ---------- Mini hoja de contacto para verificar ----------
files = sorted(os.listdir(OUT))
from PIL import ImageDraw, ImageFont
CELL, COLS = 300, 5
font = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 20)
rows = (len(files) + COLS - 1) // COLS
sheet = Image.new('RGB', (COLS * CELL, rows * CELL), (240, 240, 240))
dr = ImageDraw.Draw(sheet)
# fondo a cuadros para apreciar transparencia
for y in range(rows * CELL):
    for_row = ((y // 15) % 2 == 0)
    pass
for i, f in enumerate(files):
    im = Image.open(os.path.join(OUT, f))
    im.thumbnail((CELL - 10, CELL - 34))
    x, y = (i % COLS) * CELL, (i // COLS) * CELL
    # mini tablero de ajedrez como fondo de celda
    c = Image.new('RGB', (CELL, CELL), 'white')
    cd = ImageDraw.Draw(c)
    for yy in range(0, CELL, 15):
        for xx in range(0, CELL, 15):
            if (xx // 15 + yy // 15) % 2 == 0:
                cd.rectangle([xx, yy, xx + 14, yy + 14], fill=(210, 210, 210))
    c.paste(im, ((CELL - im.width) // 2, 28 + (CELL - 34 - im.height) // 2), im if im.mode == 'RGBA' else None)
    dr.text((x + 6, y + 4), f.replace('.png', '').replace('.jpg', ''), fill='#b0004e', font=font)
    sheet.paste(c, (x, y))
sheet.save('/home/z/my-project/scripts/sheets/assets_check.jpg', quality=70)
print('Hoja de verificacion OK -> scripts/sheets/assets_check.jpg', sheet.size)
