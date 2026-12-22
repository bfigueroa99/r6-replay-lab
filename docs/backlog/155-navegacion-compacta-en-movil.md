# 155. Navegacion compacta en movil

estado: propuesto
candado: arquitecto 2026-12-22T11:52Z
rama: -
tipo: funcionalidad
epica: -
area: frontend
prioridad: 1
fuente: bfigueroa99/r6-replay-lab#151 (estudio de UX R6-5)
archivos: frontend/src/App.jsx, frontend/src/styles.css, frontend/e2e/
turnos: po 20261221T2020Z-crmpqE6

## PR

## Que gana quien usa la app

En el telefono el contenido empieza arriba: hoy las 10 secciones ocupan tres
filas (~290 px) antes del titulo. En escritorio, la rejilla de tarjetas del
inicio no deja una segunda fila medio vacia.

## Criterios de aceptacion

- [ ] Bajo 600 px de ancho la navegacion se colapsa en un boton "Menú" con
      `aria-expanded` y `aria-controls`, que abre la lista completa; Escape
      la cierra y devuelve el foco al boton. Sobre 600 px no cambia.
- [ ] A 390 px de ancho el `h1` de la pagina empieza a menos de 160 px del
      borde superior (e2e).
- [ ] La rejilla de tarjetas del inicio reparte las 9 tarjetas sin una fila
      con menos de la mitad ocupada en 1280 px (por ejemplo 5+4 o 3x3).
- [ ] Los e2e de navegacion existentes siguen verdes; uno nuevo navega con
      el menu a 390 px.

## Fuera de alcance

- Barra inferior tipo app (variante descartada por ahora: el menu es la
  opcion reversible y mas chica).

## Para el humano

(nada)
