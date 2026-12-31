# Notas para agentes

Este repositorio es el paquete Blood `duplicados`. El código está en la raíz: `package.blood`, `main.blood` y `pruebas.blood`.

Blood está en pre-alpha. Este proyecto se compiló con **Blood 0.0.28**.

## Órdenes útiles

```sh
export PATH="$HOME/.blood/bin:$PATH"
blood guide
blood guide std
blood guide list
blood check
blood test
blood build --release
```

`blood check` y `blood test` sincronizan el disco solos. El ejecutable queda en `./duplicados`. No lo subas al repositorio: `.gitignore` ya lo excluye.

## Reglas de este proyecto

- El programa **nunca borra ni modifica** los archivos analizados. No añadas opciones de borrado, movimiento ni limpieza.
- Conserva los hechos y las cifras del README. No inventes funciones, mediciones ni resultados.
- La documentación para personas está en español: `README.md`, `docs/COMO-FUNCIONA.md` y `pruebas/LEEME.md`.
- `main.blood` lleva comentarios en español. Si cambias la lógica, actualiza esos comentarios y `docs/COMO-FUNCIONA.md`.
- Tras editar código Blood, ejecuta `blood check` y `blood test`.
- Las pruebas de `pruebas/` esperan el ejecutable en `./duplicados`, en la raíz.

## Mapa rápido

| Ruta | Contenido |
|---|---|
| `main.blood` | programa principal |
| `pruebas.blood` | 3 pruebas unitarias |
| `package.blood` | nombre, versión y punto de entrada |
| `pruebas/` | scripts de validación, mediciones y resultados |
| `capturas/` | capturas reales de terminal |
| `docs/COMO-FUNCIONA.md` | explicación del algoritmo para principiantes |
