# 154. Estado vacio claro y cifras con referencia

estado: propuesto
candado: arquitecto 2026-12-22T02:05Z
rama: -
tipo: funcionalidad
epica: -
area: frontend
prioridad: 1
fuente: bfigueroa99/r6-replay-lab#151 (estudio de UX R6-6 y R6-8)
archivos: frontend/src/components/ui.jsx, frontend/src/pages/Dashboard.jsx, frontend/e2e/
turnos: po 20261221T2020Z-crmpqE6

## PR

## Que gana quien usa la app

Quien abre la app por primera vez entiende que es `MatchReplay` y donde se
cambia, sin dos botones casi iguales; y una cifra en rojo o verde dice desde
que valor es buena o mala, no solo con el color.

## Criterios de aceptacion

- [ ] `EmptyState` (`ui.jsx`): el titulo es `h1` (la pagina vacia hoy no
      tiene ninguno) y el texto explica "MatchReplay: la carpeta donde Siege
      guarda tus partidas (se detecta sola; puedes cambiarla en Ajustes)" con
      enlace a Ajustes.
- [ ] Un solo texto para la accion de importar en la pagina vacia: el boton
      central y el de la cabecera dicen lo mismo, o el central dice que hace
      distinto (decision de ux-copy anotada).
- [ ] Toda tarjeta `Stat` con `tone` de color muestra tambien la
      referencia (el umbral que decide el color) o una marca ▲/▼ que no
      dependa del color (WCAG 1.4.1); vitest de la regla si es logica.
- [ ] e2e: base vacia muestra un `h1` y el enlace a Ajustes; sobre
      `seed_demo`, cada tarjeta con color tiene su referencia o marca.

## Fuera de alcance

- Glosario y ayudas de cada metrica (ficha 156).
- Cambiar los umbrales de color.

## Para el humano

(nada)
