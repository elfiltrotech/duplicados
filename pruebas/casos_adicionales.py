#!/usr/bin/env python3
"""Casos límite en otra carpeta de prueba creada a propósito; comprueba además que no se modifica nada."""
import hashlib, os, stat, subprocess, sys, tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "pruebas"))
from validar import BIN, groups, run

def snapshot(root):
    out = {}
    for base, dirs, files in os.walk(root):
        for name in sorted(dirs + files):
            p = os.path.join(base, name)
            st = os.lstat(p)
            content = None
            if stat.S_ISREG(st.st_mode) and os.access(p, os.R_OK):
                with open(p, "rb") as fh:
                    content = hashlib.sha256(fh.read()).hexdigest()
            elif stat.S_ISLNK(st.st_mode):
                content = os.readlink(p)
            out[os.path.relpath(p, root)] = (st.st_mode, st.st_size, st.st_mtime_ns, st.st_ino, content)
    return out

def check(cond, msg):
    print(("OK: " if cond else "FALLO: ") + msg, flush=True)
    if not cond:
        raise SystemExit(1)

with tempfile.TemporaryDirectory(prefix="duplicados-casos-") as tmp:
    root = Path(tmp) / "datos"
    root.mkdir()
    print("Carpeta de prueba adicional creada a propósito en un directorio temporal.")
    expected = []
    for n in [1, 4095, 4096, 4097, 131071, 131072, 131073, 262144, 300000]:
        data = bytes((i * 31 + n) % 251 for i in range(n))
        a = root / f"a-{n}.bin"
        b = root / f"b-{n}.bin"
        a.write_bytes(data)
        b.write_bytes(data)
        expected.append((str(a), str(b)))
        if n > 1:
            other = bytearray(data)
            other[-1] ^= 255
            # Crear solo un duplicado propio y un archivo distinto del mismo tamaño.
            (root / f"distinto-{n}.bin").write_bytes(other)

    special = root / "canción con espacios.txt"
    special.write_bytes(b"contenido especial")
    (root / "copia especial.txt").write_bytes(b"contenido especial")
    expected.append((str(special), str(root / "copia especial.txt")))

    locked = root / "sin-permiso.bin"
    locked.write_bytes(b"x" * 77)
    (root / "legible.bin").write_bytes(b"x" * 77)
    locked.chmod(0)
    os.mkfifo(root / "tuberia")

    before = snapshot(root)
    for flags in [[], ["--sha256"], ["--verificar"]]:
        got = groups(run([BIN, "--plano", *flags, str(root)]))
        ref = groups(run(["fdupes", "-r", "-n", "-q", str(root)]))
        want = {tuple(sorted(g)) for g in expected}
        check(got == want == ref, f"límites de bloque, Unicode y archivo ilegible; opciones={flags}")

    normal = run([BIN, "--todo", "--sin-color", str(root)])
    check("Aviso:" in normal, "avisa del archivo ilegible")
    check(before == snapshot(root), "la carpeta queda igual: contenido, permisos, inodos y fechas")

    p = subprocess.run([BIN, str(Path(tmp) / "no-existe")], capture_output=True, text=True)
    check(p.returncode == 1, "carpeta inexistente devuelve código 1")
    p = subprocess.run([BIN, str(special)], capture_output=True, text=True)
    check(p.returncode == 1, "un archivo como argumento devuelve código 1")
    p = subprocess.run([BIN, "--borrar", str(root)], capture_output=True, text=True)
    check(p.returncode == 2, "no existe una opción --borrar: devuelve código 2")
    empty = Path(tmp) / "vacia"
    empty.mkdir()
    check("0 grupos de duplicados" in run([BIN, str(empty)]), "carpeta vacía informa cero duplicados")
    locked.chmod(0o644)

# La carpeta de prueba principal también debe conservarse.
main_test = "/tmp/duplicados-prueba"
if os.path.isdir(main_test):
    before = snapshot(main_test)
    run([BIN, "--todo", "--verificar", main_test])
    check(before == snapshot(main_test), "/tmp/duplicados-prueba queda sin cambios")
print("Todas las pruebas adicionales pasaron.")
