# 176. Una ronda no tiene ganador si el marcador no lo dice

estado: entregado (PR pendiente de merge: #192, condicion c: pregunta abierta en Para el humano)
candado: release 2027-01-02 03:45 UTC
rama: claude/equipo-dev/176-ganador-inventado-si-el-marcador-no-lo-dice
tipo: bug
epica: datos-nuevos-del-parser
area: parser
prioridad: 1
fuente: ALCANCE.md P2 y P11 (issues #130, #133 y #134 de r6-dissect); repro del PO sobre dev b17f188d en `round_end`
archivos: backend/pydissect/events.py, backend/pydissect/match.py, backend/replays/ingest.py, backend/tests/test_round_end.py, backend/tests/test_ingest.py, docs/formato-rec.md
turnos: po 20261224T0123Z-r6it38, arquitecto 20261224T0128Z-r6it39, dev 20261224T0137Z-r6it41, revisor 20261224T0129Z-r6it40, qa 20261224T0210Z-r6it43, release 20261224T0210Z-r6it43, release 20261224T0252Z-r6it48

## PR

`[equipo-dev][parser] Si el marcador no dice quién ganó la ronda, desempata el feed y la partida avisa`. Sin migracion ni dependencias; lo ya importado cambia solo con
`import_replays --force`. La corrida de `check.sh` del commit de entrega, en el PR.

## Que gana quien usa la app

El winrate de rondas deja de sumar victorias y derrotas que el replay no dice. Hoy, desde Y9S4, si el marcador de la cabecera no sube para nadie la
ronda se le da al equipo 1, y si sube para los dos, al equipo 0: sale como ganada o perdida, sin aviso.

## Criterios de aceptacion

- [x] Y9S4+: si sube solo un marcador, gana ese equipo, como hoy. Los tests de `test_round_end.py` siguen verdes sin tocarlos.
- (al tramo 2, idea P14; ver `## Diseno`) Si ningun equipo murio entero, la ronda queda sin ganador. En este tramo conserva el ganador de hoy y la partida lo avisa.
- [x] En esos dos casos, si el feed muestra a un solo equipo muerto entero, gana el otro por eliminacion. Test.
- (al tramo 2, idea P14) Una ronda sin ganador no le da un 1vX a nadie.
- [x] La partida guarda en `warnings` que rondas no traen un ganador legible, y el detalle, que ya muestra esos avisos, lo dice con tildes. Test.
- [x] Antes de Y9S4 nada cambia. `docs/formato-rec.md` dice cuando el marcador no alcanza.

## Fuera de alcance

- El marcador y el resultado de la **partida**: siguen saliendo de la cabecera de la ultima ronda.
- Corregir lo ya importado sin releer los `.rec` (`recompute` no los abre; idea G11).
- Leer el kill feed con un formato nuevo (ideas P4 y P5).

## Diseno

(arquitecto 20261224T0128Z-r6it39) El detalle, en `git log`. En dos tramos. Este: si no sube un solo marcador, gana el rival del unico equipo muerto entero en el feed (solo en
bomba, y no con el ataque muerto tras un plant leido); si tampoco, queda el ganador de hoy y la partida avisa. Tramo 2 (P14): esas rondas sin ganador, fuera del
winrate, que hoy divide por todas. No contradice la 38: la cabecera manda cuando dice algo.

Skills: no aplica. Skills del repo: ninguna. Skill de turno: testing-with-discernment.
OMC: plan=APPROVE (pasada propia, sin subagentes) · revisión=— · verificación=—

## Implementacion

(dev 20261224T0137Z-r6it41) Como el diseno, mas un test del plant sin autor. Rojo antes del arreglo (3 fallas, 9 errores). 20.000 rondas al azar contra el codigo de dev: solo
cambian las que la regla vieja le daba al equipo muerto.

Skills: no aplica. Skills del repo: systematic-debugging, test-driven-development, verification-before-completion. De turno, validate-data (skillsf99).
OMC: plan=— · revisión=0 hallazgos (pasada propia, sin subagentes) · verificación=PASS (pasada propia)

## Revision

2026-12-24 sobre 8a707d07 (revisor 20261224T0129Z-r6it40). Aprobar. 60.000 rondas al azar contra un oraculo aparte, 0 diferencias; dos pruebas nuevas. Un MEDIUM que no frena:
una desactivacion leida en el feed tampoco desempata (igual que en dev, ahora con aviso). Va como P15.

Skills: testing-with-discernment (de turno, skillsf99). Skills del repo: verification-before-completion.
OMC: plan=— · revisión=1 hallazgo MEDIUM (0 arreglados; pasada propia, sin subagente) · verificación=—

## QA

2026-12-24 sobre 6b745a26 (qa 20261224T0210Z-r6it43). Veredicto: aprobado.

120 partidas al azar, 911 archivos `.rec` sinteticos de verdad (cabecera, zstd y paquetes de bajas), importadas con `manage.py import_replays` en esta rama y en dev.
Equipos de 5, 3 y 1; Y9S3, Y9S4 y Y11S3; bomba y zona; con teamkills, muertes sin autor, victimas repetidas y nicks ajenos. El ganador y los avisos se
comparan con una cuenta aparte, hecha al generar.

| criterio | evidencia |
|---|---|
| sube un solo marcador | 369 rondas, identicas a dev |
| desempata el feed | 51 rondas: 28 cambian de ganador, 23 ya coincidian; todas como la cuenta aparte |
| nadie lo dice | 307 rondas con el ganador de dev, y todas avisadas |
| antes de Y9S4 | 184 rondas, identicas a dev |
| avisos | texto exacto en las 120 partidas (94 con aviso); las 24 partidas que cambian lo llevan |

- 0 diferencias. El resultado de la **partida** no cambia en ninguna, y el `won` de cada jugador propio sigue al de la ronda.
- Lo ya importado (base hecha con dev): `import_replays` a secas importa 0 y no cambia nada; `recompute` tampoco cambia ganadores; con `--force` queda igual a la base de esta
  rama y la partida excluida sigue excluida. De turno, content-hash-cache-pattern (skillsf99): la clave para no releer es `match_id` y el conteo de rondas,
  sin la version del parser, que sigue en 0.1.0; la app no sabe que partidas quedaron leidas con la regla vieja. Va a `ALCANCE.md` (G13).
- Aviso mas largo (R1, R2, R3, R4, R9, R10 y R11) en Chromium a 320 y 1280 px: entra, sin correr la pagina, consola limpia.
- API: partida que no existe 404; `until=foo`, `page=-1`, `map=` vacio, overview, trends, rounds y coach 200; sin trazas.
- Mutaciones: etiqueta corrida en uno, aviso sin sumar, `winnerSource` vacio y ganador invertido; cada una tira al menos una prueba.
- Limite: ningun `.rec` real, y ningun plant leido en estas partidas (lo cubren las pruebas de `test_round_end.py`).

Skills del repo: verification-before-completion. validate-data no aplica: ningun numero nuevo en la UI.
OMC: plan=— · revisión=— · verificación=PASS (pasada propia, sin subagente)

## Verificar en el PC

`manage.py backup`, `python manage.py import_replays --force` y mirar en el detalle si alguna partida avisa «el marcador del replay no dice quién ganó». Solo pueden
cambiar de ganador las rondas con aviso. Si no sale ninguno, el problema no pasa en tus replays.

## Para el humano

- (arquitecto 20261224T0128Z-r6it39, P10, no frena este tramo) Si una ronda no tiene ganador legible, ¿sale del winrate de rondas (ganadas / rondas **con ganador**) o cuenta como no ganada, que es lo que hoy dice
  `metricas.md`? Propuesta: que salga, como decidiste con las partidas que el marcador no cierra (fichas 50 y 68). Ningun numero de hoy cambia: toda ronda importada tiene ganador. Con el si, se hace la idea P14.
- (release 20261224T0252Z-r6it48) La pregunta de arriba sigue sin respuesta de Benjamin y la condicion c de la puerta pide que no haya ninguna abierta, como paso con la 109 y la 162.
  La decision provisional del coordinador no la responde. b y d pasan sobre 0c66b832. No se intento la fusion. Basta con que Benjamin conteste, o que diga que este tramo entra sin esperar.
