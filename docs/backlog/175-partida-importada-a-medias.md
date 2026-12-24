# 175. Una partida importada a medias se completa cuando llegan sus otras rondas

estado: propuesto
candado: arquitecto 2026-12-24 01:29 (20261224T0128Z-r6it39)
rama: -
tipo: bug
epica: -
area: backend
prioridad: 1
fuente: repro del PO sobre dev b17f188d; `pending_folders` en `backend/replays/ingest.py`
archivos: backend/replays/ingest.py, backend/replays/views.py, backend/tests/test_ingest.py
turnos: po 20261224T0123Z-r6it38

## PR

## Que gana quien usa la app

Si una partida entra cuando a su carpeta le faltan rondas, las que llegan despues se suman solas. Hoy quedan afuera para siempre, con el
marcador cortado, la app no lo dice y la app instalada no tiene ningun boton que lo arregle.

## Criterios de aceptacion

- [ ] Con R1 y R2 importadas, llega la R3 a la carpeta: «Importar replays» la toma, y quedan 3 rondas, el marcador y el resultado de la R3, y una sola
      partida. Test que falla con el codigo de hoy.
- [ ] La importacion automatica (`vigilante.revisar`) hace lo mismo en la pasada siguiente. Test.
- [ ] Una carpeta importada que no cambio no se vuelve a leer: ni con el boton ni en cada pasada del vigilante. Test.
- [ ] Si la carpeta tiene **menos** `.rec` que las rondas guardadas (Siege los rota), no se toca nada. Test.
- [ ] Una partida excluida sigue excluida despues de completarse. Test.
- [ ] `/api/import/status/` la cuenta como pendiente mientras le falten rondas por leer, y no como importada. Test.

## Fuera de alcance

- Releer una partida completa con un parser mas nuevo (idea G11).
- Que un `.rec` ilegible no tumbe la partida (idea T46).
- La lista de partidas con rondas que faltan (ficha 161) y su aviso en el detalle (idea G10).
- Cambiar los 60 s de espera (`IMPORT_QUIET_SECONDS`).

## Notas del PO

- Reproducido con `.rec` sinteticos en dev b17f188d: importar R1 y R2, sumar la R3 y volver a importar da 0 carpetas con el vigilante y con el boton;
  `import/status` dice 1 de 1 importada y nada pendiente.
- La causa: `pending_folders` salta toda carpeta cuyo nombre ya esta en `Match`. `_import` si sabe completar (rehace la partida si la carpeta trae mas
  rondas que `rounds_count`): llamado a mano sobre esa carpeta, sin `force`, la deja en 3 rondas y conserva la exclusion.
- Cuando pasa: una pausa de mas de 60 s sin escribir `.rec` con la partida en juego, o una carpeta que se copia o sincroniza de a poco. No se pudo comprobar
  en la nube cada cuanto escribe Siege durante una ronda: **puede ser raro o pasar en cada partida**, y el arreglo es el mismo.
- La 161 (en cola) ya anoto que el boton no relee una carpeta importada, y su panel da un comando de consola para hacerlo. Si entra antes, este cambio
  corrige ese texto: con mas archivos en la carpeta ya no hace falta.
- `_ya_intentada` del vigilante compara cantidad y fecha de los `.rec`: ya deja pasar una carpeta que cambio.
- No hay migracion ni `recompute`. Las partidas a medias que ya estan en la base se completan solas si sus `.rec` siguen en el disco.

## Diseno

## Implementacion

## Revision

## QA

## Verificar en el PC

## Pendiente

## Para el humano

(nada)
