"""Elimina el bloque del modal 'Lista de regalos' de page.tsx (de su comentario hasta el </AnimatePresence> previo a </main>)."""
f = "/home/z/my-project/src/app/page.tsx"
lines = open(f, encoding="utf-8").read().split("\n")
start = next(i for i, l in enumerate(lines) if "---------- Modal · Lista de regalos" in l)
maini = next(i for i, l in enumerate(lines) if l.strip() == "</main>")
assert start < maini, (start, maini)
del lines[start:maini]
open(f, "w", encoding="utf-8").write("\n".join(lines))
print("eliminadas", maini - start, "lineas; nuevo total:", len(lines))
