# 153. El resultado de importar a la vista y anunciado

estado: propuesto
candado: arquitecto 2026-12-22T02:07Z
rama: -
tipo: bug
epica: -
area: frontend
prioridad: 1
fuente: bfigueroa99/r6-replay-lab#150 (estudio de UX R6-4, WCAG 4.1.3)
archivos: frontend/src/App.jsx, frontend/src/importacion.js, frontend/src/styles.css, frontend/e2e/
turnos: po 20261221T2020Z-crmpqE6

## PR

## Que gana quien usa la app

Al apretar "Importar replays" el resultado ("3 partidas importadas", "No había
partidas nuevas para importar.") se ve aunque estes abajo en la pagina, y un
lector de pantalla lo anuncia.

## Criterios de aceptacion

- [ ] El aviso de importacion vive en un contenedor fijo a la vista
      (`position: fixed` o junto al boton de la cabecera) con `role="status"`
      (`aria-live="polite"`), presente en el DOM desde el inicio para que el
      anuncio funcione.
- [ ] Mientras importa, el boton o el aviso muestra el progreso que ya da
      `/api/import/progress/` (sin endpoints nuevos).
- [ ] El aviso dice el conteo con la etiqueta que ya arma `importacion.js`;
      vitest de esa logica si cambia.
- [ ] e2e: con la pagina desplazada abajo, apretar Importar sobre una base
      ya importada muestra el aviso dentro del viewport y en un elemento
      `role="status"`; el foco no salta.
- [ ] El aviso se puede cerrar o se va solo sin perder lo que dice para
      lectores de pantalla; consola limpia.

## Fuera de alcance

- Cambiar como importa el backend o el vigilante automatico.

## Para el humano

(nada)
