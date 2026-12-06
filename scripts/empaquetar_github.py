"""Empaqueta los archivos que faltan en GitHub para que el usuario los suba
manualmente via web. Compara el arbol local (git main) contra el snapshot del
arbol de GitHub guardado en scripts/gh_delta.py, copia los ficheros a
download/subir-a-github/ conservando la estructura del repo, y crea un zip.
"""
import ast
import os
import shutil
import subprocess
import zipfile

ROOT = "/home/z/my-project"
OUT = os.path.join(ROOT, "download", "subir-a-github")
ZIP = os.path.join(ROOT, "download", "subir-a-github.zip")

# 2. Arbol de GitHub EN VIVO (clone publico en /tmp/ghrepo, commit 895dc13)
out = subprocess.run(
    ["git", "ls-tree", "-r", "main"], cwd="/tmp/ghrepo", capture_output=True, text=True
).stdout
gh = {}
for line in out.splitlines():
    meta, path = line.rstrip("\n").split("\t")
    gh[path] = meta.split()[2]

# 3. Arbol local (contenido confirmado en HEAD f695a3a)
out = subprocess.run(
    ["git", "ls-tree", "-r", "main"], cwd=ROOT, capture_output=True, text=True
).stdout
local = {}
for line in out.splitlines():
    meta, path = line.rstrip("\n").split("\t")
    local[path] = meta.split()[2]

cambios = sorted(p for p in local if p in gh and local[p] != gh[p])
nuevos = sorted(p for p in local if p not in gh)
borrados = sorted(p for p in gh if p not in local)
iguales = sum(1 for p in local if p in gh and local[p] == gh[p])

print(f"iguales={iguales} cambios={len(cambios)} nuevos={len(nuevos)} borrados={len(borrados)}")
for p in cambios:
    print("M", p)
for p in nuevos:
    print("N", p)
for p in borrados:
    print("D", p)

# 3. Copiar archivos conservando la estructura del repo
if os.path.exists(OUT):
    shutil.rmtree(OUT)
enviados = cambios + nuevos
for rel in enviados:
    origen = os.path.join(ROOT, rel)
    destino = os.path.join(OUT, rel.replace("/", os.sep))
    os.makedirs(os.path.dirname(destino), exist_ok=True)
    shutil.copy2(origen, destino)

# 4. Verificacion de integridad: blob SHA de cada copia == blob SHA local
ok = 0
for rel in enviados:
    sha = subprocess.run(
        ["git", "hash-object", os.path.join(OUT, rel.replace("/", os.sep))],
        cwd=ROOT, capture_output=True, text=True,
    ).stdout.strip()
    estado = "OK" if sha == local[rel] else "MISMATCH"
    ok += estado == "OK"
    print(estado, rel, sha[:12])
print(f"integridad: {ok}/{len(enviados)}")

# 5. Zip con solo los archivos a subir (sin LEEME)
if os.path.exists(ZIP):
    os.remove(ZIP)
with zipfile.ZipFile(ZIP, "w", zipfile.ZIP_DEFLATED) as z:
    for dirpath, _, files in os.walk(OUT):
        for f in sorted(files):
            full = os.path.join(dirpath, f)
            z.write(full, os.path.relpath(full, OUT).replace(os.sep, "/"))

with zipfile.ZipFile(ZIP) as z:
    nombres = z.namelist()
print(f"zip: {ZIP} -> {len(nombres)} archivos")
for n in sorted(nombres):
    print("  zip:", n)
print(f"tamano zip: {os.path.getsize(ZIP)} bytes")
