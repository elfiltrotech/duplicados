#!/usr/bin/env python3
"""Crea una CARPETA DE PRUEBA a propósito, con duplicados conocidos.
Los archivos son datos sintéticos que simulan fotos, videos y descargas.
Uso: crear_carpeta_prueba.py [destino]   (por defecto /tmp/duplicados-prueba)
El destino no debe existir; este script nunca borra nada.
"""
import os, random, sys
from pathlib import Path

dest = Path(sys.argv[1] if len(sys.argv) > 1 else "/tmp/duplicados-prueba")
dest.mkdir(parents=True, exist_ok=False)
rng = random.Random(2026)
MB = 1024 * 1024

def save(rel, data):
    p = dest / rel
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_bytes(data)

video = rng.randbytes(12 * MB)
foto = rng.randbytes(3 * MB)
descarga = rng.randbytes(1 * MB)
casi = bytearray(rng.randbytes(2 * MB))
casi2 = bytearray(casi)
casi2[-1] ^= 1  # mismo tamaño y mismo comienzo, distinto último byte

save("Videos/viaje.mp4", video)
save("Descargas/viaje (1).mp4", video)
save("Respaldo/viaje-copia.mp4", video)          # 12 MB * 2 = 24 MB
save("Fotos/playa.jpg", foto)
save("Respaldo/playa.jpg", foto)                 # 3 MB
save("Descargas/manual.pdf", descarga)
save("Documentos/manual-descargado.pdf", descarga)  # 1 MB
save("Documentos/nota.txt", "nota repetida\n".encode())
save("Descargas/nota.txt", "nota repetida\n".encode())
save("Fotos/editada-a.jpg", bytes(casi))
save("Fotos/editada-b.jpg", bytes(casi2))
save("Fotos/unica.jpg", rng.randbytes(4 * MB))
save("Documentos/vacio1.txt", b"")
save("Documentos/vacio2.txt", b"")
(dest / "Enlaces").mkdir()
os.link(dest / "Fotos/unica.jpg", dest / "Enlaces/unica-enlace-duro.jpg")
os.symlink(dest / "Videos/viaje.mp4", dest / "Enlaces/viaje-enlace-simbolico.mp4")
(dest / "LEEME-CARPETA-DE-PRUEBA.txt").write_text(
    "Carpeta de prueba creada a propósito. Contiene archivos sintéticos y duplicados conocidos.\n",
    encoding="utf-8")

print(f"Carpeta de prueba creada a propósito en: {dest}")
print("Esperado: 4 grupos, 5 copias sobrantes (28 MB + una nota de texto).")
