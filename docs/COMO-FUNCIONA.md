# Cómo funciona `duplicados`

Este documento explica, paso a paso, qué hace el programa por dentro. Está pensado para quien no programa. Casi todos los fragmentos cortos salen de `main.blood`. En ese archivo, las líneas que empiezan por `//` son comentarios: el ordenador las ignora y sirven para que una persona entienda el código. Una de las comprobaciones de nombres se cita desde `pruebas.blood`.

`duplicados` **nunca borra ni modifica archivos**. Solo los abre para leerlos.

## 1. La idea, sin código

Imagina una caja llena de cajas más pequeñas, y dentro, fotos, vídeos y documentos. Quieres saber cuáles están repetidos.

Comparar cada archivo con todos los demás sería muy lento. El programa usa atajos seguros:

1. Si dos archivos tienen **tamaños distintos**, no pueden ser copias exactas. Ni siquiera hace falta abrirlos.
2. Si tienen el mismo tamaño y son grandes, mira primero **solo los primeros 4 KB**. Si ese comienzo ya es distinto, tampoco son copias.
3. Si el comienzo coincide, calcula una **huella** (un hash) de todo el contenido.
4. Si pides `--verificar`, además compara los archivos **byte a byte**.

Al final agrupa las copias y calcula el espacio que sobra si te quedas con una.

## 2. Qué datos guarda de cada archivo

Cuando encuentra un archivo, no se queda solo con el nombre. Anota lo necesario para reconocerlo más tarde:

```blood
struct Archivo {
    ruta: str,        // ruta completa, por ejemplo /home/ana/Fotos/playa.jpg
    nombre: str,      // ruta relativa a la carpeta analizada, más fácil de leer
    bytes: u64,       // tamaño en bytes
    dev: u64,         // identificador del disco o partición
    inode: u64,       // número de inodo: la identidad real del archivo en ese disco
    inode_hi: u64,    // parte alta del inodo, cuando el sistema la usa
    modificado: i64,  // fecha de modificación en nanosegundos
}
```

El **inodo** es el número interno con el que Linux identifica un archivo en un disco. Dos nombres pueden apuntar al mismo inodo: eso es un **enlace duro**. El programa lo tiene en cuenta para no contar el mismo archivo dos veces.

Un grupo de duplicados guarda las posiciones de esos archivos, el tamaño de cada copia y el espacio recuperable:

```blood
struct Grupo {
    indices: Vec<u64>,  // posiciones de esos archivos en la lista general
    bytes: u64,         // tamaño de cada copia
    recuperable: u64,   // tamaño × (número de copias − 1): lo que sobra si se guarda una
}
```

Si hay 3 copias de 12 MB, el espacio recuperable es 12 × (3 − 1) = 24 MB. Se conserva una.

## 3. Las opciones que escribe la persona

Antes de mirar el disco, el programa lee lo que se escribió en la terminal: la carpeta, `-n 10`, `--todo`, `--sha256`, `--verificar`, etc.

```blood
struct Opciones {
    ruta: str,       // carpeta a analizar; por defecto, la carpeta actual (".")
    top: u64,        // cuántos grupos mostrar si no se pide --todo
    todo: bool,      // mostrar todos los grupos y todas las rutas
    sha: bool,       // usar SHA-256 en vez de BLAKE3
    plano: bool,     // salida sencilla, pensada para comparar con fdupes
    verificar: bool, // confirmar cada grupo byte a byte
    color: bool,     // usar colores en la terminal
    ayuda: bool,     // mostrar la ayuda y salir
}
```

Si aparece una opción que no existe, el programa se detiene. Por eso `--borrar` no hace nada: esa opción no está en la lista.

```blood
if a.starts_with("-") && a.len() > 1 { fail std.Malformed { at: i } }
```

## 4. Recorrer la carpeta

El análisis de verdad empieza en la función `ejecutar`. Primero comprueba que la ruta es una carpeta. Luego recorre esa carpeta y todas sus subcarpetas.

En cada entrada decide qué hacer:

**Carpetas.** Se saltan; el recorrido ya entra en ellas.

**Enlaces simbólicos.** Un enlace simbólico es un acceso directo. El programa lo cuenta y **no sigue** el destino. Así no se sale de la carpeta ni se analiza dos veces el mismo sitio por un atajo.

```blood
if st.kind == .Symlink {
    simbolicos += 1
    continue
}
```

**Archivos vacíos.** Un archivo de 0 bytes no permite recuperar espacio. Se ignora.

```blood
if st.len == 0 {
    vacios += 1
    continue
}
```

**Enlaces duros.** Si el mismo archivo tiene varios nombres, solo se guarda la primera ruta. Los demás nombres se cuentan como ignorados, porque no ocupan espacio extra.

```blood
if st.nlink > 1 {
    let id = "${st.dev}:${st.inode_hi}:${st.inode}"
    if !vistos.insert(move id) {
        duros += 1
        continue
    }
}
```

**Archivos normales.** Se guardan en la lista y se apuntan en un mapa según su tamaño. Ese mapa es el primer filtro.

Si un archivo no se puede leer, se suma a los omitidos y el análisis sigue. Al final, si hubo omitidos, aparece un aviso.

## 5. Paso 1: agrupar por tamaño

Dos archivos con distinto tamaño no pueden ser copias exactas. Por eso el primer paso es barato: solo mira tamaños, sin abrir el contenido.

```blood
// Paso 1: agrupar por tamaño. Los archivos con tamaño único no se leen.
for par in move por_tamano.into_entries() {
    if par.1.len() > 1 {
        candidatos += par.1.len()
        if par.0 <= PREFIJO {
            pequenos.push(move par.1)
        } else {
            grandes.push(move par.1)
        }
    }
}
```

`PREFIJO` vale 4096, es decir, 4 KB.

- Si el tamaño es de 4 KB o menos, el archivo es **pequeño**. Más adelante se leerá entero de una vez.
- Si es mayor, es **grande**. Primero se mirarán solo los primeros 4 KB.

Un archivo con un tamaño que no tiene nadie más **no se lee**. En una carpeta con miles de fotos distintas, eso ahorra mucho trabajo.

## 6. Qué es un hash

Un **hash** es una huella del contenido. El programa lee bytes y obtiene un texto corto, por ejemplo:

```
6437b3ac38465133ffb63b75273a8db548c558465d79db03fd359c6cd5bd9d85
```

Esa huella de ejemplo es el BLAKE3 del texto `abc`. Está comprobada en las pruebas unitarias de `pruebas.blood`.

Propiedades útiles:

- el mismo contenido produce la misma huella;
- un cambio pequeño en el contenido produce, casi siempre, una huella distinta;
- la huella no sirve para reconstruir el archivo: solo para compararlo.

Por defecto se usa **BLAKE3**. Con `--sha256` se usa **SHA-256**. Los dos vienen en la biblioteca estándar de Blood.

Sin `--verificar`, el programa considera duplicados los archivos con el mismo tamaño y el mismo hash criptográfico. Una coincidencia de hash entre contenidos distintos es extraordinariamente improbable, pero la confirmación byte a byte solo ocurre si la pides.

## 7. Leer sin cargar el archivo entero

Un vídeo puede ocupar varios gigabytes. El programa no lo carga entero en memoria. Lee **bloques de 128 KB** (`BLOQUE = 131072`) y va actualizando la huella.

```blood
const BLOQUE: u64 = 131072
const PREFIJO: u64 = 4096
```

La función `hash_archivo` abre el archivo **solo para lectura** y no sigue enlaces simbólicos:

```blood
let fd = std.sys.Fs.open(a.ruta, std.sys.OpenHow.ReadNonBlockNoFollow)?
```

`limite` dice cuántos bytes leer: 4 KB en el paso rápido, o el archivo entero en el paso completo.

Antes y después de leer, comprueba que el archivo no ha cambiado de tamaño, de inodo ni de fecha. Si cambió a mitad del análisis, se omite. Así no se mezclan datos de dos versiones distintas.

## 8. Paso 2: los primeros 4 KB de los archivos grandes

Si dos vídeos de 12 MB empiezan de forma distinta, no hace falta leer los 12 MB. El segundo paso calcula el hash solo del comienzo de los archivos grandes que ya compartían tamaño.

```blood
// Paso 2: hash de los primeros 4 KB; paso 3: hash completo solo si coincide.
let intermedios = subdividir(archivos, move grandes, true, o.sha, mut omitidos, mut calculados)
```

El `true` significa “hash parcial”: solo el prefijo.

Dentro de `subdividir`, los archivos se vuelven a agrupar. Esta vez la clave junta el tamaño y la huella:

```blood
let clave = "${archivos[idx].bytes}:$h"
mapa.push_entry(move clave, idx)
```

Si una huella aparece una sola vez, ese archivo deja de ser candidato.

Los archivos pequeños no pasan por este filtro: con 4 KB o menos, el prefijo ya sería el archivo entero.

```blood
for g in move pequenos {
    intermedios.push(move g)
}
```

## 9. Paso 3: el hash completo

Solo los grupos que siguen empatados llegan al hash de todo el contenido.

```blood
let finales = subdividir(archivos, move intermedios, false, o.sha, mut omitidos, mut calculados)
```

El `false` significa “archivo completo”. Sigue leyendo en bloques de 128 KB.

En la carpeta de prueba hay dos archivos de 2 MB con el mismo comienzo y distinto último byte. El tamaño coincide y el prefijo también. El hash completo los separa. Por eso **no** aparecen como duplicados. Eso está comprobado: el resultado esperado de esa carpeta es 4 grupos, no 5.

## 10. Orden estable y `--verificar`

Cuando ya hay grupos con el mismo hash, cada grupo se ordena por nombre. Así la salida es siempre la misma si la carpeta no cambia.

Si **no** se pidió `--verificar`, el grupo queda listo y se calcula el espacio recuperable:

```blood
let b = archivos[indices[0]].bytes
let rec = b * (indices.len() - 1)
grupos.push(Grupo { indices: move indices, bytes: b, recuperable: rec })
```

Si **sí** se pidió `--verificar`, cada archivo del grupo se compara byte a byte con los demás. La función `iguales` lee los dos archivos en paralelo, bloque a bloque:

```blood
if std.bytes.cmp(ba.view_of(), bb.view_of()) != .Equal { return false }
```

Si encuentra una diferencia, separa el grupo. Si un archivo no se puede leer, se omite y se avisa.

`--verificar` es el modo más lento, porque vuelve a leer el contenido entero. En las mediciones de este proyecto siguió siendo más rápido que fdupes, que siempre compara byte a byte.

## 11. Ordenar por espacio recuperable

Los grupos se ordenan para que arriba salgan los que más espacio permitirían recuperar. Si dos grupos empatan, se ordenan por el nombre del primer archivo.

```blood
grupos.sort_by { (a: Grupo, b: Grupo) -> Ordering =>
    if a.recuperable == b.recuperable {
        std.text.cmp(archivos[a.indices[0]].nombre, archivos[b.indices[0]].nombre)
    } else {
        b.recuperable.cmp(a.recuperable)
    }
}
```

Por defecto se muestran 5 grupos (`-n` / `--top`). `--todo` los muestra todos.

## 12. Cómo se escribe el resultado

Hay dos formas de imprimir.

**`--plano`.** Solo rutas, un grupo detrás de otro, separados por una línea en blanco. Sirve para comparar con `fdupes`. No muestra el resumen de espacio.

**Salida normal.** Título, resumen, grupos, total en GB y MB, ignorados y el aviso de que no se ha borrado nada.

Los tamaños se muestran con unidades binarias: 1 KB = 1024 bytes. La función `tamano` escribe, por ejemplo, `1,5 KB`. La función `ancho_gb` escribe el total como `0,027 GB (28,0 MB)`.

Los nombres de archivo se limpian antes de imprimirse: un salto de línea dentro de un nombre se convierte en `?`, para que no descoloque la terminal.

```blood
assert limpiar("foto\nviaje.jpg") == "foto?viaje.jpg"
```

En la salida resumida, las rutas largas se acortan y cada grupo muestra como máximo 4 archivos. `--todo` enseña las rutas completas y todos los archivos.

Los colores se encienden solos si la salida es una terminal. `--sin-color` los apaga. `--color` los fuerza.

## 13. Qué ocurre si algo sale mal

La función `main` traduce los fallos a un código de salida, que otras herramientas pueden leer:

| Código | Significado |
|---:|---|
| 0 | el análisis terminó bien, o se mostró la ayuda |
| 1 | no se pudo leer la carpeta, la ruta no existe o no es una carpeta |
| 2 | la opción no es válida |

Un archivo suelto que no se puede leer **dentro** de la carpeta no detiene el programa: se omite y se avisa.

## 14. Lo que el programa se niega a hacer

Estas decisiones están en el código, no solo en el texto de ayuda:

- abre archivos con `ReadNonBlockNoFollow`: lectura, sin seguir enlaces simbólicos;
- no hay ninguna función que borre, mueva o reescriba archivos de la carpeta analizada;
- una opción desconocida se rechaza;
- al terminar, la propia salida recuerda: `Este programa solo informa: no ha borrado ni modificado nada.`

Las pruebas adicionales crean una carpeta temporal, ejecutan el programa y comprueban que contenido, permisos, inodos y fechas siguen iguales.

## 15. Dónde seguir

- Uso diario, instalación y tablas de pruebas: [README.md](../README.md)
- Código comentado: [main.blood](../main.blood)
- Pruebas unitarias de Blood: [pruebas.blood](../pruebas.blood)
- Scripts y resultados de validación: [pruebas/LEEME.md](../pruebas/LEEME.md)
