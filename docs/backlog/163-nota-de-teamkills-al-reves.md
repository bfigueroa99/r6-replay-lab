# 163. La nota de Teamkills dice que cuentan como bajas

estado: en curso 2026-12-23
candado: dev 2026-12-23T22:06Z
rama: claude/equipo-dev/163-nota-de-teamkills-al-reves
tipo: bug
epica: -
area: frontend
prioridad: 2
fuente: ALCANCE.md T20
archivos: frontend/src/pages/Teammates.jsx, frontend/e2e/humo.spec.js
turnos: po 20261223T2123Z-r6it21, arquitecto 20261223T2112Z-r6it19, dev 20261223T2139Z-r6it24

## PR

## Que gana quien usa la app

La nota del panel Teamkills de Compañeros deja de decir lo contrario de lo que hacen los numeros. Hoy afirma que los
teamkills «siguen contando en Bajas, KPR, Rating y multikills», y desde la ficha 67 no cuentan: quien la lee cree que
su K/D esta inflado, o que matar a un compañero suma.

## Criterios de aceptacion

- [ ] La nota dice que un teamkill no suma en Bajas, K/D, HS%, KPR ni multikills. «Siguen contando en Bajas» no
      aparece en `frontend/src` (`git grep`).
- [ ] La nota dice donde si cuenta, igual que `docs/metricas.md`: si fue la primera baja de la ronda, en Duelos de
      apertura y, por esa via, en el Rating. (Corregido por el Arquitecto: decia que nunca suma en Rating.)
- [ ] Un e2e o vitest fija el texto y falla con la nota de hoy.
- [ ] Ningun numero cambia: el diff no toca `backend/replays`.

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

## Revision

## QA

## Para el humano

(nada)
