# 163. La nota de Teamkills dice que cuentan como bajas

estado: entregado
candado: -
rama: claude/equipo-dev/163-nota-de-teamkills-al-reves
tipo: bug
epica: -
area: frontend
prioridad: 2
fuente: ALCANCE.md T20
archivos: frontend/src/pages/Teammates.jsx, frontend/e2e/humo.spec.js
turnos: po 20261223T2123Z-r6it21, arquitecto 20261223T2112Z-r6it19, dev 20261223T2139Z-r6it24, revisor 20261223T2137Z-r6it23, qa 20261223T2257Z-r6it28, release 20261223T2257Z-r6it28

## PR

`[equipo-dev][frontend] La nota de Teamkills ya no dice que cuentan como bajas`. La nota del panel Teamkills de Compañeros dice lo que
hacen los numeros desde la ficha 67. Solo texto: sin migracion ni `recompute`. Como probarlo: `seed_demo`, `runserver` y abrir
`/companeros`. La corrida de `check.sh` sobre el commit de entrega, en el PR.

## Que gana quien usa la app

La nota del panel Teamkills de Compañeros deja de decir lo contrario de lo que hacen los numeros. Hoy afirma que los
teamkills «siguen contando en Bajas, KPR, Rating y multikills», y desde la ficha 67 no cuentan: quien la lee cree que
su K/D esta inflado, o que matar a un compañero suma.

## Criterios de aceptacion

- [x] La nota dice que un teamkill no suma en Bajas, K/D, HS%, KPR ni multikills. «Siguen contando en Bajas» no
      aparece en `frontend/src` (`git grep`).
- [x] La nota dice donde si cuenta, igual que `docs/metricas.md`: si fue la primera baja de la ronda, en Duelos de
      apertura y, por esa via, en el Rating. (Corregido por el Arquitecto: decia que nunca suma en Rating.)
- [x] Un e2e o vitest fija el texto y falla con la nota de hoy.
- [x] Ningun numero cambia: el diff no toca `backend/replays`.

## Fuera de alcance

- Cambiar como cuentan los teamkills (lo decidio el humano el 2026-10-28, ficha 67).
- El resto del panel.

## Diseno

(arquitecto 20261223T2112Z-r6it19) Solo el `hint` de `Teammates.jsx` y su e2e. **Premisa corregida:** el criterio pedia decir que un
teamkill «no suma en Rating», y es falso si abre la ronda (`opening_kill` pesa 0,5 en `rating_points_expr`).
OMC: plan=— · revisión=— · verificación=—

## Implementacion

(dev 20261223T2139Z-r6it24) **Causa:** el texto es de la 57 y era cierto; la 67 cambio la regla y `metricas.md`, pero no la nota.
**Desvio del diseno:** «solo si abre la ronda, un teamkill cuenta» tampoco es cierto, porque a la victima le suma una muerte: la nota
lo dice y el e2e lo fija. Visto en rojo con la nota anterior.
Skills: tech-debt. Skills del repo: systematic-debugging, test-driven-development, ux-copy, verification-before-completion.
OMC: plan=— · revisión=0 hallazgos (pasada propia, sin subagente) · verificación=—

## Revision

2026-12-23 sobre d167f532 (revisor 20261223T2137Z-r6it23). Sin hallazgos: la nota coincide con `analyse_round` y con `metricas.md`, el
e2e cae con la nota anterior y ningun otro texto quedo atras. Veredicto: aprobar. Detalle en `git log`.

OMC: plan=— · revisión=0 hallazgos (pasada propia, sin subagente) · verificación=—

## QA

2026-12-23 sobre b4d072c2 (qa 20261223T2257Z-r6it28; dev 4d4ed48d fusionado sin conflictos). Los cuatro criterios pasan.

- **La nota contra los numeros,** por el camino del import (`_import_round`), las mismas tres rondas con y sin teamkills: un teamkill
  mio con headshot que abre la ronda, una baja mas un teamkill, y Ana que me mata sin abrir.

  | `/api/overview/` | con | sin |
  |---|---|---|
  | Bajas / HS% / KPR / multikills | 2 / 50 / 0,67 / 0 | 2 / 50 / 0,67 / 0 |
  | Aperturas ganadas | 2 | 1 |
  | Muertes / K/D | 1 / 2,0 | 0 / — |

  A mano: 2 bajas a rivales / 3 rondas = 0,67; 1 headshot / 2 = 50 %. Los teamkills hechos no mueven Bajas ni K/D; el que abre suma
  apertura; el sufrido suma muerte. `teamkills`: hechos 2, sufridos 1, rondas 3, como se sembro.
- **Bordes:** `/api/teammates/`, `/api/duels/` y `/api/overview/` con `until=foo`, `page=-1`, `map=`, `map=nada`, `side=Attack`, `days`
  enorme y `min_rounds=-1`, en las bases con, sin y vacia: 72 respuestas 200.
- **En Chromium** (`runserver` con la base de teamkills, 1280 y 375 px): panel con datos, contraste 5,71:1, sin desborde, consola limpia.
- **Mutacion:** sin la frase de la victima, o sin «KPR» en la lista, cae «Compañeros muestra el panel de teamkills»; restaurado, pasa.
- `git grep "Siguen contando" -- frontend/src`: nada. `git diff --stat origin/dev -- backend`: vacio.

`verificar.sh`: VERDE b4d072c23 (1643 tests backend, 597 vitest, 192 e2e).

Skills: make-interfaces-feel-better (de turno, skillsf99: a 375 px la nota deja «baja.» sola en la ultima linea; sin
`text-wrap: pretty` en `.panel > .hint`, igual en todos los paneles: va a `ALCANCE.md`, no es de esta ficha).
Skills del repo: accessibility-review (0 Critical, 0 Major; la nota no agrega controles), validate-data (dos valores recalculados),
verification-before-completion.
OMC: plan=— · revisión=— · verificación=PASS (pasada propia, sin subagente)

## Para el humano

(nada)
