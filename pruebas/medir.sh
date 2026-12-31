#!/usr/bin/env bash
# Mide varias ejecuciones con hyperfine. Todos los programas generan la lista completa de grupos.
set -euo pipefail
cd "$(dirname "$0")/.."
export PATH="$HOME/.blood/bin:$PATH"
medir() {
  local nombre="$1" dir="$2" n="$3"
  echo "=== $dir ($n ejecuciones, 2 de calentamiento) ==="
  hyperfine --warmup 2 --runs "$n" \
    --export-json "pruebas/hyperfine_$nombre.json" \
    --export-markdown "pruebas/hyperfine_$nombre.md" \
    -n "duplicados BLAKE3" "./duplicados --plano $dir" \
    -n "duplicados SHA-256" "./duplicados --plano --sha256 $dir" \
    -n "duplicados BLAKE3 + verificar" "./duplicados --plano --verificar $dir" \
    -n "fdupes" "fdupes -r -n -q $dir"
}
medir prueba /tmp/duplicados-prueba 10
medir opt /opt 10
medir doc /usr/share/doc 10
medir usr /usr 5
