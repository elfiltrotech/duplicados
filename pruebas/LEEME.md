# Carpeta `pruebas`

Aquí están los scripts y los resultados de las pruebas de `duplicados`. Todo se ejecutó en Linux con Blood 0.0.28.

El programa analizado **nunca borra ni modifica** las carpetas que mira. Los scripts de esta carpeta tampoco borran la carpeta de prueba principal: `crear_carpeta_prueba.py` exige que el destino **no exista** y no elimina nada.

Antes de lanzar las validaciones, genera el ejecutable desde la raíz del repositorio:

```sh
export PATH="$HOME/.blood/bin:$PATH"
blood build --release
```

El ejecutable queda en `./duplicados`.

## Scripts

### `crear_carpeta_prueba.py`

Crea una **carpeta de prueba a propósito**, con archivos sintéticos que simulan fotos, videos y descargas. Incluye duplicados conocidos, dos archivos del mismo tamaño y mismo comienzo que solo cambian en el último byte, archivos vacíos, un enlace duro y un enlace simbólico.

```sh
python3 pruebas/crear_carpeta_prueba.py /tmp/duplicados-prueba
```

La carpeta de destino no debe existir. Resultado esperado del programa: 4 grupos, 5 copias sobrantes y 29.360.142 bytes recuperables (28,0 MB).

### `validar.py`

Compara `duplicados` con **fdupes 2.3.2** (`fdupes -r -n -q`), grupo por grupo, en tres modos: BLAKE3, SHA-256 y BLAKE3 con `--verificar`. Después usa `cmp` para confirmar que los archivos de cada grupo tienen el mismo contenido.

```sh
python3 pruebas/validar.py
```

Sin argumentos, analiza las carpetas de la validación original y guarda `pruebas/validacion.json`. Puedes pasar otras carpetas:

```sh
python3 pruebas/validar.py /tmp/duplicados-prueba /opt
```

Necesita `fdupes` instalado.

### `casos_adicionales.py`

Crea otra carpeta temporal a propósito y comprueba límites de los bloques de lectura (1, 4095, 4096, 4097, 131071, 131072, 131073, 262144 y 300000 bytes), nombres con acentos y espacios, un archivo sin permiso de lectura y errores de uso. También comprueba que no existe `--borrar`. Antes y después compara contenido, permisos, inodos y fechas.

```sh
python3 pruebas/casos_adicionales.py
```

El resultado de aquella ejecución está en `casos_adicionales.txt`.

### `medir.sh`

Mide tiempos con **hyperfine**. Compara BLAKE3, SHA-256, BLAKE3 con `--verificar` y fdupes. Todos imprimen la lista completa de grupos; `duplicados` usa `--plano`.

```sh
bash pruebas/medir.sh
```

Necesita `hyperfine` y que exista `/tmp/duplicados-prueba`. Vuelve a escribir los `hyperfine_*.json`, los `hyperfine_*.md` y no sustituye por sí solo el resumen `velocidad.txt`.

## Resultados guardados

| Archivo | Qué contiene |
|---|---|
| `validacion.json` | comparación carpeta por carpeta con fdupes |
| `validacion-resumen.txt` | la misma comparación, en texto |
| `casos_adicionales.txt` | salida de las pruebas adicionales |
| `velocidad.txt` | medias de hyperfine en las cuatro carpetas medidas |
| `hyperfine_prueba.json` / `.md` | medición de `/tmp/duplicados-prueba` |
| `hyperfine_opt.json` / `.md` | medición de `/opt` |
| `hyperfine_doc.json` / `.md` | medición de `/usr/share/doc` |
| `hyperfine_usr.json` / `.md` | medición de `/usr` |

Las cifras del README salen de estos archivos. Si vuelves a medir, los tiempos pueden cambiar: dependen del equipo, del disco y de la caché.
