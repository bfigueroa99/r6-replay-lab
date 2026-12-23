# 169. El buscador de rondas no suelta el foco ni dice un 100 % obvio

estado: disenado
candado: -
rama: -
tipo: bug
epica: -
area: frontend
prioridad: 4
fuente: ALCANCE.md T28 (revision de la 159, 20261223T2027Z-r6it18)
archivos: frontend/src/components/Paginas.jsx, frontend/src/pages/Rondas.jsx, frontend/src/pages/Matches.jsx, frontend/src/buscadorRondas.js, frontend/src/buscadorRondas.test.js, frontend/src/styles.css, frontend/e2e/buscador-rondas.spec.js, docs/metricas.md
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

(arquitecto 20261223T2302Z-r6it29, sobre dev 4d4ed48d) Se puede tomar ya: con las ramas abiertas solo comparte `metricas.md`, en otra fila. Filtros duros: pasa.
Premisas ciertas: los cuatro botones usan `disabled`, y Chromium suelta el foco al `body` cuando el boton enfocado se deshabilita.

**Archivos:**
- `frontend/src/components/Paginas.jsx` (nuevo): `<Paginas offset total porPagina onCambio />`, el bloque que hoy esta en las dos paginas, con los
  mismos textos («Anteriores», «Siguientes», «51–100 de 203») y los mismos estilos. Devuelve `null` si `total <= porPagina`. Los botones son
  `type="button"` con `aria-disabled={enElBorde}`, sin `disabled`, y su `onClick` no hace nada en el borde. `onCambio` recibe el offset nuevo, acotado a 0.
- `Rondas.jsx` y `Matches.jsx`: usan el componente con `onCambio={(o) => setPagina({ clave, offset: o })}`. El boton no se desmonta al cambiar de
  pagina (la respuesta anterior sigue en pantalla mientras carga), asi que el foco queda donde estaba.
- `styles.css`: `.btn[aria-disabled='true']` ya se ve atenuado, pero el `:hover` lo pinta de activo. Una regla
  `.btn:not(.primary)[aria-disabled='true']:hover { border-color: var(--border); color: var(--text); }` junto a la de «Importar replays».
- `buscadorRondas.js`: `SIEMPRE_PERDIDAS` pasa a `RESULTADO_FIJO = ['clutch-ganado', 'clutch-perdido', 'perdida-vivo']`, con su comentario («tipos cuyo
  resultado ya fija la definicion»). `muestraWinrate` no cambia de forma. `one_vx` solo se da al equipo ganador (`metrics.one_vx`): en
  `seed_demo` no hay ninguna ronda con `one_vx` que no sea ganada.
- `docs/metricas.md`, fila **Buscador de rondas**: la ultima frase suma *Ganaste un 1vX* a los tipos sin porcentaje.

**Tests:**
- `buscadorRondas.test.js`: `muestraWinrate('clutch-ganado', '')` es falso y `resumen` de 2 de 2 da «2 rondas.»; con una sin ganador, «3 rondas · 1 sin
  ganador.» El caso de hoy «ganaste el 100% (1 de 1)» es sin tipo y sigue igual.
- `e2e/buscador-rondas.spec.js`, `paginar con el teclado no suelta el foco en los bordes`: `/rondas`, foco en «Siguientes», cuatro Enter esperando cada vez
  el rango («201–203 de 203» al final); el boton sigue enfocado y con `aria-disabled="true"`; otro Enter no cambia el rango. Foco en
  «Anteriores», cuatro Enter hasta «1–50», y lo mismo. Consola limpia. Total y rangos salen de la API. Verlo en rojo con el codigo de hoy.
- Partidas usa el mismo componente y en el seed tiene una sola pagina: no se le hace un e2e aparte.

**Orden:** e2e y vitest en rojo -> componente -> las dos paginas -> texto -> estilo -> `metricas.md`.

**Puede romperse:** un e2e que espere `toBeDisabled()` sigue pasando (Playwright lee `aria-disabled`), pero `click()` sobre el boton del borde ahora
espera hasta el timeout: usar el teclado. La 168 y la 170 (en papel) tambien tocan `Rondas.jsx`, en otros bloques: la segunda se adapta.

**Verificacion manual:** en `/rondas`, Tab hasta «Siguientes» y Enter hasta el final: el anillo de foco no se mueve.

Skills: no aplica (dos arreglos con precedente en el repo: la 153 y «Perdiste un 1vX»).
Skills del repo: testing-strategy (texto en vitest, foco en e2e, nada en Django)
OMC: plan=— · revisión=— · verificación=—

## Implementacion

## Revision

## QA

## Para el humano

(nada)
