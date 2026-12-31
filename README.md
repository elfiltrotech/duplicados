# duplicados

Una utilidad de terminal escrita en **Blood** que responde a una pregunta de todos los días: **¿cuánto espacio pierdo por guardar archivos repetidos?** Sirve para fotos, videos, descargas o cualquier otro archivo.

Muestra los grupos de archivos con contenido idéntico, aunque tengan nombres distintos, ordenados según el espacio que podrías recuperar.

> **Solo informa: nunca borra ni modifica archivos.** No tiene ninguna opción para borrar. Solo abre los archivos analizados en modo lectura.

> Blood está en **pre-alpha** (aquí se usó la versión 0.0.28). El lenguaje cambia sin compatibilidad hacia atrás antes de la 1.0.

Así se ve un análisis real de la carpeta `/opt` de un equipo Linux. El programa lista los grupos que más espacio permitirían recuperar y, al final, el total:

![Datos reales en /opt](capturas/03-datos-reales-opt.png)

Si nunca has usado la terminal, sigue la sección [Instalación paso a paso](#instalación-paso-a-paso). Si ya tienes Blood, ve directo a [Uso](#uso).

## Qué problema resuelve

Cuando copias una foto a otra carpeta, descargas dos veces el mismo vídeo o guardas un respaldo, el disco acaba con **varias copias idénticas**. Esas copias ocupan espacio aunque tengan nombres distintos.

`duplicados` recorre **una carpeta** (y todas sus subcarpetas) y te dice:

- qué archivos tienen exactamente el mismo contenido;
- cuántas copias hay de cada uno;
- cuánto espacio podrías recuperar si conservaras **una** copia de cada grupo.

Tú decides después qué hacer. El programa **no borra nada**.

Ejemplos de uso cotidiano:

- revisar `~/Descargas` después de meses de bajadas repetidas;
- mirar `~/Imágenes` o `~/Videos` si copiaste fotos del móvil a varias carpetas;
- comprobar una carpeta de respaldos antes de archivar.

## Qué es Blood

**Blood** es un lenguaje de programación creado por Anomaly. Sirve para escribir programas rápidos y seguros con la memoria. Su página oficial es [https://blood-lang.org](https://blood-lang.org).

Este proyecto está escrito en Blood. Para usarlo hace falta instalar el compilador de Blood (el programa que convierte el código en un ejecutable). **No hace falta saber programar** para compilarlo y usarlo: basta con copiar las órdenes de esta guía.

Blood está todavía en **pre-alpha**. Eso significa que el lenguaje aún cambia. Este proyecto se compiló y se probó con **Blood 0.0.28**.

## Instalación paso a paso

Esta guía está pensada para **Linux**. El programa solo se ha probado en Linux. Blood en Windows todavía es experimental.

Vas a necesitar:

1. Una **terminal** (también llamada consola).
2. **Clang 16 o posterior**, el compilador de C que Blood usa al generar el ejecutable. Las pruebas originales de este proyecto se hicieron pidiendo clang-19.
3. **Blood 0.0.28**.
4. Una copia de este repositorio.

### 1. Abre la terminal

En la mayoría de escritorios Linux:

- pulsa la tecla **Super** (a menudo tiene el logotipo de Windows) y escribe `Terminal` o `Consola`;
- o usa el atajo `Ctrl + Alt + T`.

Verás una ventana con un cursor. Ahí se pegan las órdenes de esta guía. Después de cada orden, pulsa **Intro**.

Para pegar en muchas terminales se usa `Ctrl + Shift + V` (con Shift).

### 2. Comprueba o instala Clang 16 o posterior

Escribe:

```sh
clang --version
```

Si aparece un número **16 o mayor** (por ejemplo `clang version 18.1.3`), ya puedes seguir.

Si la orden no existe, o la versión es anterior a 16, instálalo. En Ubuntu, Debian y derivadas:

```sh
sudo apt update
sudo apt install clang
```

En Fedora:

```sh
sudo dnf install clang
```

Vuelve a ejecutar `clang --version` y confirma que ahora sí está instalado.

### 3. Instala Blood

Copia esta orden y pégala en la terminal:

```sh
curl -fsSL https://blood-lang.org/install.sh | sh
```

El instalador descarga Blood, comprueba la descarga y lo deja en la carpeta `~/.blood`.

Este proyecto se preparó con **Blood 0.0.28**. Si el instalador te deja una versión más nueva y algo no compila, puedes pedir exactamente esa versión:

```sh
curl -fsSL https://blood-lang.org/install.sh | sh -s -- --version 0.0.28
```

### 4. Añade Blood al PATH

El **PATH** es la lista de carpetas donde la terminal busca los programas. Blood se instala en `~/.blood/bin`, que al principio no está en esa lista.

Para la terminal que tienes abierta ahora:

```sh
export PATH="$HOME/.blood/bin:$PATH"
```

Para que quede guardado también en las terminales futuras (si usas bash, lo habitual en Ubuntu):

```sh
echo 'export PATH="$HOME/.blood/bin:$PATH"' >> ~/.bashrc
source ~/.bashrc
```

Comprueba que funciona:

```sh
blood --version
```

Deberías ver una línea parecida a `blood 0.0.28`.

### 5. Descarga este proyecto

Si tienes `git`:

```sh
git clone https://github.com/elfiltrotech/duplicados.git
cd duplicados
```

Si no tienes `git`, instálalo con `sudo apt install git` (Ubuntu/Debian) o `sudo dnf install git` (Fedora), y repite las dos órdenes de arriba.

### 6. Compila el programa

Dentro de la carpeta `duplicados`:

```sh
blood build --release
```

Si todo va bien, verás un mensaje de éxito y aparecerá el archivo ejecutable `./duplicados`. Ese archivo **no se guarda en el repositorio**: cada persona lo genera en su equipo.

Comprueba que responde:

```sh
./duplicados --ayuda
```

La primera captura muestra una compilación real, las pruebas unitarias y el ejecutable generado:

![Compilar y probar](capturas/01-compilar.png)

## Uso

Necesitas Blood 0.0.28 y clang-19 para reproducir el entorno original. En la práctica, Clang 16 o posterior suele bastar para compilar.

Desde la carpeta del proyecto, con Blood ya en el PATH:

```sh
export PATH="$HOME/.blood/bin:$PATH"
cd duplicados
blood build --release          # genera el ejecutable ./duplicados
./duplicados ~/Descargas       # los 5 grupos que más espacio permitirían recuperar
./duplicados -n 10 ~/Imágenes
./duplicados --todo ~/Videos   # todos los grupos y rutas completas
./duplicados --sha256 --verificar ~/Descargas
./duplicados --ayuda
```

Sin indicar carpeta, analiza la carpeta actual.

### Todas las opciones

| Opción | Qué hace |
|---|---|
| `-n, --top N` | cuántos grupos mostrar (por defecto 5); cada uno muestra hasta 4 rutas |
| `--todo` | muestra todos los grupos, todos los archivos y las rutas completas |
| `--sha256` | usa SHA-256 en vez de BLAKE3 |
| `--verificar` | confirma byte a byte cada grupo de duplicados |
| `--plano` | imprime los grupos separados por líneas en blanco, como `fdupes` |
| `--color` | usa colores aunque la salida no sea una terminal |
| `--sin-color` | nunca usa colores |
| `-h, --ayuda` | muestra la ayuda |

Los colores se activan solos cuando la salida es una terminal.

Detalles útiles:

- `-n` y `--top` hacen lo mismo. `-n 10` muestra los 10 grupos que más espacio permitirían recuperar.
- Si pides `-n 0`, el programa muestra 1 grupo.
- `--sha256` cambia el algoritmo de huella. El resultado de duplicados exactos debe ser el mismo; BLAKE3 es el valor por defecto.
- `--verificar` es más lento, porque lee entero cada archivo del grupo y compara byte a byte.
- `--plano` no imprime el resumen. Sirve para comparar con otras herramientas.
- `--ayuda` también acepta `--help`.
- Solo se analiza **una carpeta** cada vez.
- Una opción que no existe, como `--borrar`, se rechaza. El programa no tiene forma de borrar.

### Cómo leer la salida

Este es un resultado real sobre una **carpeta de prueba creada a propósito** (archivos sintéticos, no fotos personales):

![Carpeta de prueba creada a propósito](capturas/02-carpeta-de-prueba.png)

Cada parte significa lo siguiente:

1. **Título.** `Archivos duplicados en /tmp/duplicados-prueba` indica la carpeta analizada.
2. **Resumen inicial.** `16 archivos revisados (56,0 MB); 11 con tamaños repetidos; hash BLAKE3`
   - cuántos archivos se miraron y cuánto ocupan en total;
   - cuántos archivos tienen un tamaño que también tiene otro archivo (solo esos pueden ser duplicados);
   - qué algoritmo de huella se usó.
3. **Cada grupo.** `Grupo 1  3 copias de 12,0 MB → recuperable 24,0 MB`
   - hay 3 archivos con el mismo contenido;
   - cada uno ocupa 12,0 MB;
   - si conservas uno y quitas los otros dos, podrías recuperar 24,0 MB.
4. **Rutas.** Debajo aparecen los nombres. En la salida resumida se ven como máximo 4 por grupo. Si hay más, el programa lo indica. Usa `--todo` para verlas todas y con la ruta completa.
5. **Cierre.** `4 grupos de duplicados, 5 copias sobrantes (conservando una de cada grupo)` y `Podrías recuperar: 0,027 GB (28,0 MB)`.
6. **Ignorados.** Enlaces duros, archivos vacíos y enlaces simbólicos que no cuentan como copias extra.
7. **Aviso de seguridad.** `Este programa solo informa: no ha borrado ni modificado nada.`

Las unidades son **binarias**: 1 KB = 1024 B, 1 MB = 1024 KB, 1 GB = 1024 MB, igual que en `espaciodisco`. Por eso 29.360.142 bytes se muestran como 28,0 MB.

Otro ejemplo real, ahora con `--sha256` sobre `/usr`:

![Datos reales en /usr](capturas/04-datos-reales-usr.png)

## Seguridad

`duplicados` está pensado para mirar, no para limpiar.

- **Nunca borra archivos.** No existe `--borrar` ni ninguna otra opción de eliminación.
- **Nunca modifica archivos.** No cambia el contenido, los nombres, los permisos ni las fechas.
- **Solo abre en modo lectura.** Si un archivo no se puede leer, lo omite y avisa.
- **No sigue enlaces simbólicos** dentro de la carpeta analizada.
- Antes y después de las pruebas adicionales se comparó contenido, permisos, inodos y fechas de modificación: la carpeta quedó igual.

Si más adelante decides borrar algo a mano, revisa cada archivo. El total que muestra el programa es una estimación del contenido repetido, no una orden de limpieza.

## Cómo funciona

El análisis va de lo barato a lo caro, para no leer el disco más de lo necesario:

1. **Agrupa por tamaño.** Si un archivo tiene un tamaño único, no se lee su contenido.
2. **Calcula el hash de los primeros 4 KB** de los archivos más grandes que comparten tamaño.
3. **Calcula el hash completo** solo de los que siguen coincidiendo. Por defecto usa BLAKE3 (`std.hash.Blake3`); con `--sha256`, SHA-256 (`std.crypto.Sha256`). Ambos son de la biblioteca estándar de Blood. Lee en bloques de 128 KB para no cargar videos enteros en memoria.

Un **hash** es una huella del contenido: si dos archivos tienen bytes distintos, casi siempre tienen huellas distintas. Si las huellas coinciden, el programa los trata como duplicados. Con `--verificar` da un paso más y compara los bytes uno a uno.

El espacio recuperable supone conservar **una copia de cada grupo**: tamaño × (número de copias − 1). Se muestra en GB y MB. Las unidades son binarias (1 KB = 1024 B, 1 GB = 1024 MB), igual que en `espaciodisco`.

- No sigue enlaces simbólicos dentro de la carpeta. Si la propia ruta que le pasas es un enlace a una carpeta, sí analiza esa carpeta.
- Los enlaces duros (varios nombres para el mismo archivo en disco) se cuentan una sola vez; de cada uno se muestra una ruta.
- Ignora archivos vacíos, porque no permiten recuperar espacio.
- Si una carpeta o un archivo no se puede leer, o un archivo cambia durante el análisis, lo omite y avisa.

La explicación paso a paso, con fragmentos cortos de `main.blood`, está en [docs/COMO-FUNCIONA.md](docs/COMO-FUNCIONA.md). El código fuente tiene comentarios en español.

## Pruebas (Linux, Blood 0.0.28)

### Carpeta de prueba creada a propósito

`/tmp/duplicados-prueba` es una **carpeta de prueba creada a propósito**. Contiene archivos sintéticos que simulan fotos, videos y descargas, con duplicados conocidos. Incluye dos archivos del mismo tamaño y mismo comienzo que solo difieren en el último byte, archivos vacíos, un enlace duro y un enlace simbólico.

```sh
# Desde la raíz de este proyecto; la carpeta de destino no debe existir
python3 pruebas/crear_carpeta_prueba.py /tmp/duplicados-prueba
./duplicados /tmp/duplicados-prueba
```

Resultado esperado y obtenido: 4 grupos, 5 copias sobrantes y 29.360.142 bytes recuperables (28,0 MB).

### Comparación con fdupes

**fdupes** es una herramienta conocida que también busca archivos duplicados. Se comparó con **fdupes 2.3.2** (`fdupes -r -n -q`), grupo por grupo, en tres modos de Blood: BLAKE3, SHA-256 y BLAKE3 con `--verificar`. Además, se comprobó con `cmp` que los archivos de cada grupo tienen el mismo contenido.

![Comparación con fdupes](capturas/05-comprobar-con-fdupes.png)

| Carpeta | Grupos en fdupes | Grupos en duplicados | Bytes recuperables | Resultado |
|---|---:|---:|---:|---|
| `/tmp/duplicados-prueba` (creada a propósito) | 4 | 4 | 29.360.142 | Coincide |
| `/home/box/.rustup` | 1 | 1 | 1.115.064 | Coincide |
| `/usr/share/doc` | 120 | 120 | 9.126.595 | Coincide |
| `/home/box/.cache` | 556 | 556 | 442.618 | Coincide |
| `/opt` | 38 | 38 | 56.021.336 | Coincide |
| `/usr` | 2317 | 2317 | 246.765.071 | Coincide por inodo |

En `/usr`, algunos programas eligen rutas distintas para representar un mismo archivo con enlaces duros. Al identificar cada archivo por su dispositivo e inodo, los grupos son idénticos.

El resumen de `fdupes --summarize` usa unidades decimales; por eso su cifra en MB puede parecer distinta aunque los bytes sean los mismos.

Los resultados de aquella comparación están en `pruebas/validacion.json` y `pruebas/validacion-resumen.txt`.

### Reproducir las pruebas

```sh
# Desde la raíz de este proyecto
blood check
blood test

python3 pruebas/validar.py              # guarda pruebas/validacion.json
python3 pruebas/casos_adicionales.py    # otra carpeta de prueba temporal creada a propósito
bash pruebas/medir.sh                   # necesita hyperfine
```

`validar.py` y `casos_adicionales.py` necesitan `fdupes` y el ejecutable `./duplicados`. `medir.sh` necesita además `hyperfine`.

Las 3 pruebas unitarias de Blood pasaron. Las pruebas adicionales también pasaron: cubren límites de los bloques de lectura, nombres con acentos y espacios, archivos sin permisos y errores de uso. Antes y después de ejecutar `duplicados`, comparan contenido, permisos, inodos y fechas de modificación para comprobar que la carpeta no cambió.

Hay una guía de cada archivo de `pruebas/` en [pruebas/LEEME.md](pruebas/LEEME.md).

## Velocidad

Medias en milisegundos medidas con **hyperfine**: 10 ejecuciones por comando (5 en `/usr`) y 2 de calentamiento. Todos los comandos imprimen la lista completa de grupos; `duplicados` usa `--plano`. Los datos estaban en la caché del sistema tras lecturas previas; no se vació la caché.

| Carpeta | duplicados BLAKE3 | duplicados SHA-256 | BLAKE3 + `--verificar` | fdupes |
|---|---:|---:|---:|---:|
| `/tmp/duplicados-prueba` (creada a propósito) | 42,3 | 48,7 | 55,6 | 116,1 |
| `/opt` | 86,1 | 99,9 | 133,9 | 232,9 |
| `/usr/share/doc` | 26,7 | 26,9 | 33,7 | 47,6 |
| `/usr` | 867,2 | 876,1 | 985,4 | 1552,9 |

En esta máquina, `duplicados` fue más rápido que fdupes en las cuatro carpetas. fdupes siempre compara byte a byte; `duplicados` solo lo hace con `--verificar`. Aun con `--verificar`, aquí fue más rápido. Los resultados dependen del equipo y del disco. Los datos completos están en `pruebas/hyperfine_*.json` y `pruebas/velocidad.txt`. Estas mediciones se hicieron antes de dos cambios menores de texto en los mensajes de salida, que no afectan al algoritmo.

La captura `capturas/06-velocidad.png` repite la comparación en `/opt` con otra serie de 10 ejecuciones: 83,5 ms para `duplicados` y 227,0 ms para fdupes.

![Velocidad](capturas/06-velocidad.png)

## Capturas

Todas las capturas de `capturas/` son ejecuciones reales de terminal:

| Archivo | Qué muestra |
|---|---|
| [01-compilar.png](capturas/01-compilar.png) | Compilar, pasar las pruebas unitarias y ver el ejecutable |
| [02-carpeta-de-prueba.png](capturas/02-carpeta-de-prueba.png) | Resultado sobre la carpeta de prueba creada a propósito |
| [03-datos-reales-opt.png](capturas/03-datos-reales-opt.png) | Datos reales en `/opt` |
| [04-datos-reales-usr.png](capturas/04-datos-reales-usr.png) | Datos reales en `/usr` con `--sha256` |
| [05-comprobar-con-fdupes.png](capturas/05-comprobar-con-fdupes.png) | Comparación con fdupes |
| [06-velocidad.png](capturas/06-velocidad.png) | Medición de velocidad en `/opt` |

## Limitaciones

- Probado solo en Linux. Blood en Windows todavía es experimental.
- Analiza una carpeta cada vez.
- Solo detecta archivos exactamente iguales: dos fotos que parecen iguales pero tienen distinto contenido no aparecen como duplicados.
- Sin `--verificar`, considera duplicados los archivos con el mismo tamaño y el mismo hash criptográfico.
- El total es el tamaño lógico del contenido. El espacio que se libere realmente puede variar con compresión, archivos dispersos, reflinks (copias que comparten bloques) o enlaces duros que estén fuera de la carpeta analizada.
- La salida resumida acorta las rutas largas y limita los archivos por grupo; usa `--todo` para ver todo.
- No toma una instantánea del disco: conviene analizar carpetas que no estén cambiando. Antes de borrar manualmente, revisa cada archivo.

No se encontró ningún fallo en las funciones de la biblioteca estándar usadas por este programa.

## Preguntas frecuentes

**¿El programa borra los duplicados?**  
No. Solo informa. No tiene opción para borrar ni para mover archivos. Si quieres liberar espacio, tendrás que hacerlo tú, después de revisar cada grupo.

**¿Hace falta saber programar?**  
No. Con la terminal, Clang, Blood y las órdenes de esta guía puedes compilarlo y usarlo. El código está comentado en español por si más adelante quieres leerlo.

**¿Por qué hay que compilar? ¿No hay un instalador de duplicados?**  
El repositorio guarda el código fuente, no el ejecutable. `blood build --release` crea `./duplicados` en tu equipo.

**¿Puedo analizar dos carpetas a la vez?**  
No. Indica una sola carpeta. Si no indicas ninguna, usa la carpeta actual.

**¿Detecta fotos parecidas, pero no idénticas?**  
No. Solo archivos exactamente iguales, byte a byte en el contenido. Una foto editada, aunque se vea igual, no aparece como duplicado.

**¿Qué diferencia hay entre BLAKE3 y SHA-256?**  
Son dos formas de calcular la huella del contenido. Por defecto se usa BLAKE3. `--sha256` usa SHA-256. En las pruebas, ambos coincidieron con fdupes.

**¿Cuándo debo usar `--verificar`?**  
Cuando quieras una confirmación extra byte a byte. Sin esa opción, el programa se fía del tamaño y del hash criptográfico. En las pruebas, `--verificar` también coincidió con fdupes.

**¿Por qué un archivo vacío no aparece?**  
Porque no permite recuperar espacio. El programa los cuenta en la línea de ignorados.

**¿Por qué un enlace duro no cuenta como copia extra?**  
Porque no es otra copia en el disco: es otro nombre para el mismo archivo. Borrar uno de esos nombres no libera el espacio del contenido.

**La cifra en MB no coincide con la de otra herramienta.**  
`duplicados` usa unidades binarias (1 MB = 1024 KB). Algunas herramientas, como el resumen de `fdupes --summarize`, usan unidades decimales. Los bytes pueden ser los mismos aunque el número en MB se vea distinto.

**¿Funciona en Windows o en macOS?**  
Solo se ha probado en Linux. Blood en Windows todavía es experimental.

**Blood se actualizó y el proyecto ya no compila.**  
Blood está en pre-alpha y puede cambiar sin compatibilidad hacia atrás. Instala la versión 0.0.28, que es la usada aquí.

**Me sale `duplicados: opción no válida`.**  
Revisa la orden. Una opción desconocida, un `-n` sin número o dos carpetas a la vez producen ese error. `./duplicados --ayuda` muestra las opciones válidas.

**Me sale que no se pudo leer la carpeta.**  
Comprueba que la ruta existe, que es una carpeta y que tienes permiso para leerla.

## Licencia

Este proyecto se publica con licencia **MIT**. Copyright (c) 2026 elfiltrotech.

Puedes usarlo, copiarlo, modificarlo y compartirlo, también con fines comerciales, siempre que conserves el aviso de copyright y el texto de la licencia. El software se ofrece tal cual, sin garantía.

El texto completo está en el archivo [LICENSE](LICENSE).
