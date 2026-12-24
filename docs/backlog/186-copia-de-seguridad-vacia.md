# 186. La copia de seguridad nunca queda vacia ni borra las buenas

estado: propuesto
candado: arquitecto 2026-12-24 22:28 UTC
rama: -
tipo: bug
epica: -
area: backend
prioridad: 1
fuente: caza de bugs del PO sobre `replays/backup.py` en dev e233e4e6, con la skill cazar-bugs
archivos: -
turnos: po 20261224T2223Z-r6v02

## PR

## Que gana quien usa la app

La copia es lo unico que salva el historial cuando el juego borra los replays viejos. Hoy, en dos casos, dice que esta hecha y no guarda nada; en uno de ellos, ademas, termina borrando las copias buenas.

## Criterios de aceptacion

- [ ] Con la base en una carpeta que tiene `#`, `?` o `%20` en el nombre, la copia trae las mismas tablas y filas que la base, y no aparece ningun archivo nuevo fuera de `backups/`. Test con los tres.
- [ ] Una copia que falla a la mitad no deja ningun archivo `db-*.sqlite3`. Test con una base danada.
- [ ] Despues de una que falla, `hace_falta_copia()` sigue diciendo lo mismo que antes. Test.
- [ ] Con `keep` copias buenas, fallar varias veces y despues acertar no borra ninguna buena de mas. Test.
- [ ] El boton de Ajustes dice que fallo y por que, en vez de un error 500 sin texto. Test del POST y e2e o vitest del mensaje.
- [ ] Las copias vacias que ya haya en el disco no cuentan como la mas nueva ni ocupan un lugar en la rotacion, y no se borran solas. Test.

## Fuera de alcance

- Volver a una copia desde la app (idea G14).
- Que la copia no espere para siempre si otro programa tiene la base tomada (idea T53).

## Notas del PO

Reproducido en dev e233e4e6, con una base de 1,5 MB y 3000 filas:

- **Ruta con `#`** (`/tmp/.../Benja #1/db.sqlite3`): `backup_database` termina bien y devuelve una copia de 4096 bytes con 0 tablas. La ruta va sin escapar en `file:{origen}?mode=ro`: lo que sigue al `#`
  se corta, `mode=ro` tambien, y SQLite crea una base vacia llamada `Benja ` al lado de la carpeta. Con `?` pasa lo mismo. Con `%20` da `unable to open database file`. Con tildes y espacios anda bien.
- **Copia que falla** (`database disk image is malformed`): queda `db-<fecha>.sqlite3` de 0 bytes. `hace_falta_copia()` pasa de `True` a `False` con ese archivo, asi que la copia semanal no se
  reintenta en siete dias. Con `keep=3`, tres copias buenas, tres fallas y un acierto quedan `[1544192, 0, 0]`: las tres buenas se borraron.
- `make_backup` (`views.py`) solo atrapa `FileNotFoundError`: `sqlite3.Error` y `OSError` (disco lleno) salen como 500.
- En Windows, `#` y `%` son validos en el nombre de una carpeta; `?` no. `Path.as_uri()` escapa los tres, y hay que comprobarlo con una ruta con unidad.

## Diseno

## Implementacion

## Revision

## QA

## Pendiente

## Para el humano

(nada)
