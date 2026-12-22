# 156. Glosario de metricas

estado: propuesto
candado: arquitecto 2026-12-22T11:52Z
rama: -
tipo: funcionalidad
epica: -
area: frontend
prioridad: 1
fuente: bfigueroa99/r6-replay-lab#151 (estudio de UX R6-7, WCAG 3.1.3)
archivos: frontend/src/glosario.js, frontend/src/components/ui.jsx, frontend/src/App.jsx, frontend/e2e/
turnos: po 20261221T2020Z-crmpqE6

## PR

## Que gana quien usa la app

Quien no es del nicho entiende KST, trade, clutch, apertura, "ganada devuelta"
o "perdida vengada" sin salir de la app: una pagina breve de glosario y un
enlace desde las tarjetas que usan esos terminos.

## Criterios de aceptacion

- [ ] `glosario.js` con una definicion de una linea por termino, tomada de
      `docs/metricas.md` (sin inventar definiciones nuevas); vitest: cada
      termino tiene definicion y cada definicion no pasa de 160 caracteres.
- [ ] Pagina `/glosario` (ruta nueva, sin endpoint) con los terminos en una
      lista de definiciones (`dl`), enlazada desde Ajustes o el pie.
- [ ] Las tarjetas `Stat` y paneles que ya tienen `help` siguen igual; las
      que usan un termino del glosario sin `help` enlazan a su entrada
      (`/glosario#kst`).
- [ ] e2e: la pagina abre, tiene `h1`, y el enlace desde la tarjeta KST del
      inicio lleva a su definicion; consola limpia.

## Fuera de alcance

- Tooltips flotantes nuevos en cada numero (si el Arquitecto los prefiere,
  que lo anote y lo parta).

## Para el humano

(nada)
