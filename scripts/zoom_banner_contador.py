"""Zooms: zona banner/texto/caja y zona contador del puesto."""
from PIL import Image

im = Image.open("scripts/shots/banner_abierto.png")

# Banner + texto + caja (x 540-820, y 430-710)
a = im.crop((540, 430, 820, 710)).resize((560, 560), Image.LANCZOS)
a.save("scripts/shots/zoom_banner.png")

# Contador sobre el toldo (x 890-1160, y 290-390)
b = im.crop((890, 290, 1160, 390)).resize((810, 300), Image.LANCZOS)
b.save("scripts/shots/zoom_contador.png")
print("ok")
