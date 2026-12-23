# 163. La nota de Teamkills dice que cuentan como bajas

estado: propuesto
candado: arquitecto 2026-12-23T21:31Z
rama: -
tipo: bug
epica: -
area: frontend
prioridad: 2
fuente: ALCANCE.md T20
archivos: -
turnos: po 20261223T2123Z-r6it21

## PR

## Que gana quien usa la app

La nota del panel Teamkills de Compañeros deja de decir lo contrario de lo que hacen los numeros. Hoy afirma que los
teamkills «siguen contando en Bajas, KPR, Rating y multikills», y desde la ficha 67 no cuentan: quien la lee cree que
su K/D esta inflado, o que matar a un compañero suma.

## Criterios de aceptacion

- [ ] La nota dice que un teamkill no suma en Bajas, K/D, KPR, Rating ni multikills. «Siguen contando en Bajas» no
      aparece en `frontend/src` (`git grep`).
- [ ] La nota dice donde si cuenta, igual que `docs/metricas.md`: en Duelos de apertura, si fue la primera baja de la
      ronda.
- [ ] Un e2e o vitest fija el texto y falla con la nota de hoy.
- [ ] Ningun numero cambia: el diff no toca `backend/replays`.

## Fuera de alcance

- Cambiar como cuentan los teamkills (lo decidio el humano el 2026-10-28, ficha 67).
- El resto del panel.

## Notas del PO

- Verificado en dev c0a4d7e9: `hint` en `frontend/src/pages/Teammates.jsx:432`; la regla, en `docs/metricas.md`
  (**Bajas / muertes**) y en `kills` de `backend/replays/analytics/metrics.py`.

## Diseno

## Implementacion

## Revision

## QA

## Para el humano

(nada)
