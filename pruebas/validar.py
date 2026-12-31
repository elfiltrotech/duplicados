#!/usr/bin/env python3
"""Compara duplicados (Blood) con fdupes, grupo por grupo. Solo lee los archivos analizados."""
import json, os, subprocess, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
# El ejecutable se genera en la raíz del repositorio con: blood build --release
BIN = str(ROOT / "duplicados")
DIRS = sys.argv[1:] or [
    "/tmp/duplicados-prueba",
    "/home/box/.rustup",
    "/usr/share/doc",
    "/home/box/.cache",
    "/opt",
    "/usr",
]

def run(cmd):
    p = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    if p.returncode != 0:
        raise RuntimeError(f"{cmd} terminó con {p.returncode}: {p.stderr.decode(errors='replace')}")
    return p.stdout.decode("utf-8", errors="surrogateescape")

def groups(text):
    out = []
    current = []
    for line in text.split("\n"):
        if line:
            current.append(os.path.normpath(line))
        elif current:
            out.append(tuple(sorted(current)))
            current = []
    if current:
        out.append(tuple(sorted(current)))
    return set(out)

def recoverable(gs):
    total = 0
    for g in gs:
        total += os.path.getsize(g[0]) * (len(g) - 1)
    return total

def por_inodo(gs):
    """Los enlaces duros son el mismo archivo: cada programa puede mostrar una ruta distinta."""
    out = set()
    for g in gs:
        ids = []
        for p in g:
            st = os.stat(p)
            ids.append((st.st_dev, st.st_ino))
        out.add(tuple(sorted(ids)))
    return out

def main():
    results = []
    ok = True
    for d in DIRS:
        ref = groups(run(["fdupes", "-r", "-n", "-q", d]))
        variants = {}
        for name, flags in [("blake3", []), ("sha256", ["--sha256"]), ("blake3_verificado", ["--verificar"])]:
            variants[name] = groups(run([BIN, "--plano", *flags, d]))
        ref_ids = por_inodo(ref)
        matches = {k: (v == ref or por_inodo(v) == ref_ids) for k, v in variants.items()}
        same = all(matches.values())
        # Confirmar adicionalmente que el contenido de cada grupo es idéntico byte a byte.
        identical = True
        for g in variants["blake3"]:
            for other in g[1:]:
                if subprocess.run(["cmp", "-s", g[0], other]).returncode != 0:
                    identical = False
        ok = ok and same and identical
        r = {
            "carpeta": d,
            "grupos_fdupes": len(ref),
            "grupos_blood": len(variants["blake3"]),
            "copias_sobrantes": sum(len(g) - 1 for g in ref),
            "bytes_recuperables": recoverable(ref),
            "coinciden": matches,
            "mismas_rutas": {k: v == ref for k, v in variants.items()},
            "contenido_identico": identical,
        }
        results.append(r)
        estado = "COINCIDE" if same and identical else "DIFERENCIA"
        if same and ref != variants["blake3"]:
            estado = "COINCIDE (enlaces duros con otra ruta)"
        print(f"{estado}: {d} | fdupes {len(ref)} grupos | Blood {len(variants['blake3'])} | {r['bytes_recuperables']} bytes recuperables", flush=True)
        if not same:
            for name, v in variants.items():
                for g in sorted(v ^ ref)[:10]:
                    print(" ", name, "solo fdupes" if g in ref else "solo Blood", g)
    if len(sys.argv) == 1:
        (ROOT / "pruebas" / "validacion.json").write_text(json.dumps(results, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print("Comparadas las tres variantes: BLAKE3, SHA-256 y BLAKE3 con --verificar.")
    sys.exit(0 if ok else 1)

if __name__ == "__main__":
    main()
