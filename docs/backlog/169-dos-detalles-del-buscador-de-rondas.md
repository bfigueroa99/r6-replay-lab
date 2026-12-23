# 169. El buscador de rondas no suelta el foco ni dice un 100 % obvio

estado: propuesto
candado: arquitecto 2026-12-23T23:23Z
rama: -
tipo: bug
epica: -
area: frontend
prioridad: 4
fuente: ALCANCE.md T28 (revision de la 159, 20261223T2027Z-r6it18)
archivos: -
turnos: po 20261223T2127Z-r6it22, arquitecto 20261223T2302Z-r6it29

## PR

## Que gana quien usa la app

Quien pagina con el teclado en Rondas o en Partidas no pierde el lugar al llegar a la ultima pagina, y «Ganaste un 1vX» deja de
decir «ganaste el 100% (2 de 2), pocas rondas», que es la definicion del tipo y no un dato.

## Criterios de aceptacion

- [ ] En Rondas y en Partidas, con el foco en «Siguientes», Enter hasta la ultima pagina deja el foco en ese boton, que se anuncia
      como no disponible y ya no hace nada; lo mismo «Anteriores» en la primera. e2e en Rondas, que falla con el codigo de hoy.
- [ ] Las dos paginas usan la misma paginacion: hoy el bloque esta copiado en `Matches.jsx` y `Rondas.jsx`.
- [ ] `/rondas/clutch-ganado` dice la cantidad de rondas y ningun porcentaje, como ya hace «Perdiste un 1vX». Caso en
      `buscadorRondas.test.js`, y la fila **Buscador de rondas** de `docs/metricas.md` lo nombra.
- [ ] Ningun numero de la API cambia: el diff no toca `backend/replays`.

## Fuera de alcance

- El foco de Partidas al volver de un resultado vacio (idea T25), que tiene otra causa.
- Cambiar el tamaño de pagina o agregar saltos a una pagina.

## Notas del PO

- Verificado en dev 9594fa73: `disabled` en los cuatro botones; `one_vx` solo se da al equipo ganador (`metrics.py`).
- El precedente es «Importar replays» (ficha 153): `aria-disabled` y sin accion.
- En `seed_demo` Partidas tiene 29 partidas: una sola pagina, por eso el e2e va en Rondas.

## Diseno

## Implementacion

## Revision

## QA

## Para el humano

(nada)
