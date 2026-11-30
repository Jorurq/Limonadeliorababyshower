"""Reemplaza el bloque del sobre interactivo en page.tsx por la nueva versión."""

from pathlib import Path

PAGE = Path("/home/z/my-project/src/app/page.tsx")
BLOCK = Path("/home/z/my-project/scripts/envelope_block.tsx")

lines = PAGE.read_text(encoding="utf-8").splitlines(keepends=True)

si = next(i for i, l in enumerate(lines) if "SOBRE INTERACTIVO + INVITACIÓN" in l)
fi = next(i for i, l in enumerate(lines) if "FECHA Y LUGAR (stand de limonada)" in l)

start = si - 1  # línea "/* ====..." del comentario de inicio
end = fi - 1    # línea "/* ====..." del comentario de la sección siguiente

assert lines[start].lstrip().startswith("/*"), lines[start]
assert lines[end].lstrip().startswith("/*"), lines[end]
assert start < end

new_block = BLOCK.read_text(encoding="utf-8")
if not new_block.endswith("\n"):
    new_block += "\n"

out = lines[:start] + [new_block] + lines[end:]
PAGE.write_text("".join(out), encoding="utf-8")
print(f"Bloque reemplazado: líneas {start + 1}-{end} -> bloque nuevo")
