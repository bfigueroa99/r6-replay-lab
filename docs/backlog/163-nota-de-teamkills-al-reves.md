# 163. La nota de Teamkills dice que cuentan como bajas

estado: revisado
candado: qa 2026-12-23T22:58Z
rama: claude/equipo-dev/163-nota-de-teamkills-al-reves
tipo: bug
epica: -
area: frontend
prioridad: 2
fuente: ALCANCE.md T20
archivos: frontend/src/pages/Teammates.jsx, frontend/e2e/humo.spec.js
turnos: po 20261223T2123Z-r6it21, arquitecto 20261223T2112Z-r6it19, dev 20261223T2139Z-r6it24, revisor 20261223T2137Z-r6it23

## PR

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

2026-12-23 sobre d167f532 (revisor 20261223T2137Z-r6it23; dev 1b33c231 fusionado sin conflictos). Sin hallazgos.

- **La nota contra el codigo,** con `analyse_round` sobre tres rondas armadas: un teamkill con headshot que abre la ronda deja a su autor
  en 0 bajas y 0 headshots con `opening_kill`, y a la victima con `died` y `opening_death`; uno en la segunda baja no da
  apertura; y una baja a un rival mas un teamkill da 1 baja, no 2K. `opening_kill` pesa 0,5 en el Rating. Coincide con la fila
  **Teamkills** de `metricas.md`.
- **Otros textos:** ninguna otra pantalla ni el README dice que un teamkill cuente como baja (`git grep -i teamkill`).
- **El test prueba lo que dice:** con la nota anterior y el build rehecho, «Compañeros muestra el panel de teamkills» cae en
  «No suman en Bajas...»; con la nueva pasa.
- **En Chromium** a 1280 y 375 px: el texto entra entero, contraste 5,71:1, sin desborde y con la consola limpia.
- **Criterios:** los cuatro cumplidos; el diff no toca `backend/` y se queda en `archivos:`.

`verificar.sh`: VERDE d167f532e (1634 tests backend, 589 vitest, 191 e2e).

Veredicto: aprobar.

Skills: tech-debt (de turno, skillsf99: buscar otros textos que quedaron atras con la misma regla; no hay).
Skills del repo: verification-before-completion.
OMC: plan=— · revisión=0 hallazgos (pasada propia con `revision.md`, sin subagente; la ficha se vio despues del diff) · verificación=—

## QA

## Para el humano

(nada)
