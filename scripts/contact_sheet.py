"""Genera hojas de contacto numeradas para catalogar las imagenes del zip."""
from PIL import Image, ImageDraw, ImageFont
import os

SRC = '/home/z/my-project/upload/limonada_zip/Limonada shoower'
OUT = '/home/z/my-project/scripts/sheets'
os.makedirs(OUT, exist_ok=True)

# Unicas: sin duplicados "(1)" y sin los 4 patrones ya vistos
SKIP_SUBSTR = ['3b48b391', '91849446', 'e86ef410', 'f3592afd']  # patrones ya catalogados
files = []
seen_hash = set()
import hashlib
for f in sorted(os.listdir(SRC)):
    if '(' in f:
        continue
    if any(s in f for s in SKIP_SUBSTR):
        continue
    p = os.path.join(SRC, f)
    h = hashlib.md5(open(p, 'rb').read()).hexdigest()
    if h in seen_hash:
        continue
    seen_hash.add(h)
    files.append(f)

print('Unicas a catalogar:', len(files))

CELL = 340
COLS, ROWS = 4, 4
PER = COLS * ROWS
try:
    font = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 26)
except Exception:
    font = ImageFont.load_default()

for s in range((len(files) + PER - 1) // PER):
    batch = files[s * PER:(s + 1) * PER]
    sheet = Image.new('RGB', (COLS * CELL, ROWS * CELL + 10), 'white')
    d = ImageDraw.Draw(sheet)
    for i, f in enumerate(batch):
        im = Image.open(os.path.join(SRC, f)).convert('RGB')
        im.thumbnail((CELL - 8, CELL - 42))
        x = (i % COLS) * CELL
        y = (i // COLS) * CELL
        d.rectangle([x, y, x + CELL - 1, y + CELL - 1], outline='#cccccc')
        sheet.paste(im, (x + (CELL - im.width) // 2, y + 34 + (CELL - 42 - im.height) // 2))
        d.text((x + 8, y + 4), f'#{s*PER+i+1}', fill='#d0006e', font=font)
        d.text((x + 46, y + 4), f[:26], fill='#555555', font=font)
    out = os.path.join(OUT, f'sheet{s+1}.jpg')
    sheet.save(out, quality=72)
    print('OK', out, sheet.size)
