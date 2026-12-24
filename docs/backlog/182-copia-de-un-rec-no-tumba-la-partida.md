# 182. Una copia de un `.rec` no tumba la partida

estado: propuesto
candado: arquitecto 2026-12-24 02:56 UTC
rama: -
tipo: bug
epica: -
area: parser
prioridad: 2
fuente: ALCANCE.md T49 (arquitecto 20261224T0212Z-r6it44); repetido por el PO sobre dev 37eecd0b
archivos: -
turnos: po 20261224T0150Z-r6it42, arquitecto 20261224T0233Z-r6it46

## PR

## Que gana quien usa la app

Si en la carpeta de una partida quedo una copia de un `.rec` («...R02 - copia.rec»), la partida entra igual y avisa que archivo ignoro. Hoy no entra ninguna ronda, y el registro dice
`IntegrityError: UNIQUE constraint failed`, que no le sirve a nadie para arreglarlo.

## Criterios de aceptacion

- [ ] Dos archivos de la misma ronda de la misma partida: entra la partida con cada ronda una vez, y `Match.warnings` nombra el archivo ignorado. Test que falla hoy.
- [ ] Cual queda no depende del orden en que el sistema lista la carpeta: siempre el mismo, con la regla escrita. Test con los dos ordenes.
- [ ] Ninguna cuenta sale doble: `rounds_count`, el marcador y tus rondas son los de la carpeta sin la copia. Test que compara las dos importaciones.
- [ ] La carpeta con la copia no se vuelve a leer en cada importacion ni en cada pasada del vigilante. Test.
- [ ] Un `.rec` de **otra** partida en la carpeta (otro `matchID`) no se toma por copia aunque tenga el mismo numero de ronda: se ignora y el aviso lo dice distinto. Test.

## Fuera de alcance

- Borrar o mover archivos del usuario: la app no toca la carpeta de replays.
- Elegir a mano cual de las dos usar.

## Notas del PO

- Repro: `import_match_folder` con el lector reemplazado por tres rondas numeradas 0, 1 y 1: `IntegrityError: UNIQUE constraint failed: replays_round.match_id, replays_round.number`, 0 partidas.
- Implementar despues de #178: comparten `pydissect/match.py`, `ingest.py` y la forma de avisar un archivo que no entro. La 178 ya guarda una firma de la carpeta para no releerla; con la copia
  adentro tiene que valer lo mismo.
- El ultimo criterio esta sin comprobar en dev: no se sabe que hace hoy `_import` con dos `matchID` en una carpeta (toma el de la primera ronda). Que el Arquitecto lo mire antes de disenar; si
  no hace falta, se saca.

## Diseno

## Implementacion

## Revision

## QA

## Verificar en el PC

Copiar un `.rec` dentro de una carpeta de prueba (no la original) e importarla: la partida entra completa y su aviso nombra la copia.

## Para el humano

(nada)
