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

Titulo: `[equipo-dev][frontend] La nota de Teamkills ya no dice que cuentan como bajas`

### Que cambia

La nota del panel Teamkills de Compañeros decía que los teamkills «siguen contando en Bajas, KPR, Rating y multikills». No es así desde la ficha 67. Ahora dice lo que hacen los números: no suman en Bajas, K/D, HS%, KPR ni multikills; si uno abre la ronda, cuenta como apertura de quien lo hizo (Duelos de apertura y Rating); y quien lo sufre suma una muerte.

### Por que esto y no otra cosa

Ficha 163, bug anotado como T20 en `ALCANCE.md`: la 67 cambió la regla y `metricas.md`, pero no este texto. Se descartó decir que «nunca suman en el Rating», porque es falso si el teamkill abre la ronda.

### Como se probo

- `check.sh` (con `verificar.sh`): VERDE sobre el commit de entrega (el sha y los conteos, en el PR).
- Test nuevo: el e2e «Compañeros muestra el panel de teamkills» fija las tres frases y que la vieja no vuelva. Cae con la nota anterior y con dos mutaciones.
- QA: las mismas tres rondas importadas con y sin teamkills dan iguales Bajas, HS%, KPR y multikills; cambian solo la apertura y la muerte, como dice la nota. Chromium a 1280 y 375 px, sin desborde y con la consola limpia.
- OMC: revisión=0 hallazgos [dev] · revisión=0 hallazgos [revisor] · verificación=PASS [qa]. Todas en pasada propia, sin subagentes.
- Skills del repo: systematic-debugging, test-driven-development, ux-copy, accessibility-review, validate-data, verification-before-completion.

### Riesgos y lo que no entra

Solo cambia un texto: no toca `backend/`, sin migración ni `recompute`. Cómo cuentan los teamkills queda igual.

### Como probarlo en 2 minutos

`cd frontend; npm run build`, `cd ../backend; python manage.py seed_demo; python manage.py runserver` y abrir `http://127.0.0.1:8000/companeros`: la nota del panel Teamkills dice «No suman en Bajas, K/D, HS%, KPR ni multikills.».

### Para el humano

Nada que decidir.

### Candidatos descubiertos

Ninguna ficha. Una idea en `ALCANCE.md`: las notas de los paneles dejan una palabra sola en la última línea en el teléfono.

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

## Notas del PO

- Verificado en dev c0a4d7e9: `hint` en `frontend/src/pages/Teammates.jsx:432`; la regla, en `docs/metricas.md`
  (**Bajas / muertes**) y en `kills` de `backend/replays/analytics/metrics.py`.

## Diseno

(arquitecto 20261223T2112Z-r6it19, sobre dev c0a4d7e9) Filtros duros: pasa. Solo texto.

**Premisa corregida.** El criterio 1 pedia decir que un teamkill «no suma en Rating», y es falso en un caso: si abre la ronda,
`analyse_round` le pone `opening_kill` a su autor sin mirar el equipo, y `rating_points_expr` le da 0.5 por eso. Ya lo dice la
fila **Teamkills** de `metricas.md` («y con eso en Duelos de apertura y en el Rating»). La nota nueva cambiaria un error por
otro, asi que el criterio queda corregido arriba.

**Texto del `hint`** (`frontend/src/pages/Teammates.jsx`, panel Teamkills): «Bajas del feed con autor y víctima en tu equipo esa
ronda. No suman en Bajas, K/D, HS%, KPR ni multikills. Solo si abre la ronda, un teamkill cuenta: es una apertura para quien
lo hizo, en Duelos de apertura y en el Rating.»

**Archivos:** `Teammates.jsx` (el `hint`) y `frontend/e2e/humo.spec.js`, en «Compañeros muestra el panel de teamkills»: el panel
contiene «No suman en Bajas, K/D, HS%, KPR ni multikills» y «en Duelos de apertura y en el Rating», y no contiene «Siguen
contando». En rojo con la nota de hoy. `docs/metricas.md` ya esta bien y no se toca.

**Verificacion:** `git grep -n "Siguen contando" frontend/src` sin resultados.

**Puede romperse:** nada; la 159 y la 158 tocan `humo.spec.js` en otros tests.

Skills: no aplica (un texto).
Skills del repo: ninguna (sin numero, grafico ni flujo nuevo)
OMC: plan=— · revisión=— · verificación=—

## Implementacion

(dev 20261223T2139Z-r6it24, sobre dev 9594fa73) La nota corregida y su e2e. No toca `backend/`: ningun numero cambia.

**Causa.** El texto es de la ficha 57 (6c563d1c, 2026-10-23) y era cierto; la 67 saco los teamkills de `kills` y corrigio
`metricas.md`, pero no la nota. Ningun test la afirmaba.

**Criterio -> prueba:** los cuatro, en el e2e «Compañeros muestra el panel de teamkills». Visto en rojo con la nota de hoy
(`Expected substring: "No suman en Bajas..."`, `Received: "... Siguen contando en Bajas..."`) y en verde con la nueva.
`git grep "Siguen contando" -- frontend/src`: sin resultados.

**Desvio del diseno.** Pedia «Solo si abre la ronda, un teamkill cuenta», y tampoco es cierto: a la victima le suma una muerte
(`analyse_round` con atk1 matando a atk2 en la segunda baja: `atk2.died` es `True`), que baja su K/D y su Rating. Queda «Si un
teamkill abre la ronda, sí cuenta como apertura de quien lo hizo, en Duelos de apertura y en el Rating. Quien lo sufre suma una
muerte, como en cualquier baja.», y el e2e fija tambien esa frase.

Skills: tech-debt (de turno, skillsf99: deuda de documentacion, el texto que quedo atras al cambiar la regla).
Skills del repo: systematic-debugging (causa: la 67 cambio la regla sin la nota), test-driven-development (rojo antes del texto),
ux-copy (frases cortas, los nombres de columna tal cual se ven), verification-before-completion.
OMC: plan=— · revisión=0 hallazgos (pasada propia con `revision.md`, sin subagente) · verificación=—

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
