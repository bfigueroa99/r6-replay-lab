# 165. Esta partida contra tu media en ese mapa

estado: propuesto
candado: -
rama: -
tipo: funcionalidad
epica: progreso
area: fullstack
prioridad: 3
fuente: ALCANCE.md E17
archivos: -
turnos: po 20261223T2123Z-r6it21

## PR

## Que gana quien usa la app

En el detalle de una partida, junto a tus numeros, cuanto quedaste por encima o por debajo de lo que haces siempre en ese
mapa. Responde si jugaste bien o si solo ganaron, sin abrir otra pagina ni restar de cabeza.

## Criterios de aceptacion

- [ ] `/api/matches/<id>/` trae tu media en el mismo mapa y version (`map_slug` y `map_id`), **sin contar esa partida**:
      rondas, partidas, winrate de rondas, KPR, KST y rating. Test que falla si la propia partida entra en la media.
- [ ] Las partidas excluidas no entran en la media. El detalle de una partida excluida se sigue viendo, comparado contra
      las que si cuentan. Test.
- [ ] Dos versiones del mismo mapa no se mezclan. Test.
- [ ] Se ve la diferencia de esas cuatro cifras contra la media, con signo y unidad (puntos en los porcentajes) y con las
      rondas de la media a la vista. El sentido se lee sin depender del color.
- [ ] Con menos de 15 rondas en el resto del mapa (el minimo de Mapa de `metricas.md`) no se muestra la diferencia, y una
      nota dice cuantas rondas hay. Sin ninguna otra partida en el mapa, la nota dice que es la primera.
- [ ] e2e en el detalle con `seed_demo` y consola limpia. Fila en `docs/metricas.md`: dice que una sola partida es muestra
      chica y que la diferencia describe esa partida, no una tendencia.

## Fuera de alcance

- Comparar por sitio (idea R8), por lado o por operador.
- Un veredicto («jugaste mal») o una señal del Coach.
- Sumarlo al resumen que se copia como texto.

## Notas del PO

- Verificado en dev c0a4d7e9: el detalle solo trae `my_totals` (`backend/replays/views.py:726`) y ninguna pantalla lo
  compara con el historial; `by_map` ya agrupa por slug y version.
- Los filtros globales no aplican: el detalle de una partida no los usa.
- Rating: el mismo `rating_baseline()` en los dos lados, para que se puedan restar.

## Diseno

## Implementacion

## Revision

## QA

## Para el humano

(nada)
