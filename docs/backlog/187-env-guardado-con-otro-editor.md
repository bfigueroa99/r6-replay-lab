# 187. Un .env guardado con el Bloc de notas no frena la app

estado: propuesto
candado: arquitecto 2026-12-24 22:28 UTC
rama: -
tipo: bug
epica: -
area: backend
prioridad: 2
fuente: caza de bugs del PO sobre `config/envfile.py` en dev e233e4e6, con la skill cazar-bugs
archivos: -
turnos: po 20261224T2223Z-r6v02

## PR

## Que gana quien usa la app

Quien edita el `.env` a mano y lo guarda en otra codificacion sigue abriendo la app con lo que escribio. Hoy la app no arranca, o ignora la primera linea sin decir nada.

## Criterios de aceptacion

- [ ] Un `.env` en UTF-8 con BOM se lee entero, tambien su primera linea. Test.
- [ ] Un `.env` guardado en ANSI (Windows-1252) con una ruta con ñ o tildes no impide arrancar, y la ruta se lee bien. Test con `C:/Juegos/Ñuño`.
- [ ] Cambiar un ajuste desde la app sobre cualquiera de los dos conserva las otras lineas y los comentarios, y no deja la clave repetida. Test.
- [ ] Un archivo que no es texto no frena el arranque: la app abre con los valores por defecto y no lo pisa sin guardar antes lo que habia. Test.

## Fuera de alcance

- UTF-16.
- Avisar en la pagina Ajustes de lineas que no se entienden.

## Notas del PO

Reproducido en dev e233e4e6 con `REPLAY_DIR=C:/Juegos/Ñuño` en la primera linea:

- ANSI: `UnicodeDecodeError` al importar `config/settings.py`; la app no abre.
- UTF-8 con BOM: la clave queda como `\ufeffREPLAY_DIR`; la carpeta se busca sola y sale `no_encontrada`, aunque el archivo la dice.
- `pydissect/overrides.py` (`leer_json`) ya resolvio el BOM con `utf-8-sig`, por el mismo motivo.

## Diseno

## Implementacion

## Revision

## QA

## Pendiente

## Para el humano

(nada)
