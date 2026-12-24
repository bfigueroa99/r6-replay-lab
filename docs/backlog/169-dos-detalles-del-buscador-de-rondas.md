# 169. El buscador de rondas no suelta el foco ni dice un 100 % obvio

estado: revisado
candado: qa 2026-12-24 02:40 UTC
rama: claude/equipo-dev/169-dos-detalles-del-buscador-de-rondas
tipo: bug
epica: -
area: frontend
prioridad: 4
fuente: ALCANCE.md T28 (revision de la 159, 20261223T2027Z-r6it18)
archivos: frontend/src/components/Paginas.jsx, frontend/src/pages/Rondas.jsx, frontend/src/pages/Matches.jsx, frontend/src/buscadorRondas.js, frontend/src/buscadorRondas.test.js, frontend/e2e/buscador-rondas.spec.js, docs/metricas.md
turnos: po 20261223T2127Z-r6it22, arquitecto 20261223T2302Z-r6it29, arquitecto 20261224T0014Z-r6it33 (revalida), dev 20261224T0103Z-r6it37, revisor 20261224T0150Z-r6it42, qa 20261224T0235Z-r6it47

## PR

## Que gana quien usa la app

Quien pagina con el teclado en Rondas o en Partidas no pierde el lugar al llegar a la ultima pagina, y «Ganaste un 1vX» deja de
decir «ganaste el 100% (2 de 2), pocas rondas», que es la definicion del tipo y no un dato.

## Criterios de aceptacion

- [x] En Rondas y en Partidas, con el foco en «Siguientes», Enter hasta la ultima pagina deja el foco en ese boton, que se anuncia
      como no disponible y ya no hace nada; lo mismo «Anteriores» en la primera. e2e en Rondas, que falla con el codigo de hoy.
- [x] Las dos paginas usan la misma paginacion: hoy el bloque esta copiado en `Matches.jsx` y `Rondas.jsx`.
- [x] `/rondas/clutch-ganado` dice la cantidad de rondas y ningun porcentaje, como ya hace «Perdiste un 1vX». Caso en
      `buscadorRondas.test.js`, y la fila **Buscador de rondas** de `docs/metricas.md` lo nombra.
- [x] Ningun numero de la API cambia: el diff no toca `backend/replays`.

## Fuera de alcance

- El foco de Partidas al volver de un resultado vacio (idea T25), que tiene otra causa.
- Cambiar el tamaño de pagina o agregar saltos a una pagina.

## Notas del PO

- Verificado en dev 9594fa73: `disabled` en los cuatro botones; `one_vx` solo se da al equipo ganador (`metrics.py`).
- El precedente es «Importar replays» (ficha 153): `aria-disabled` y sin accion.
- En `seed_demo` Partidas tiene 29 partidas: una sola pagina, por eso el e2e va en Rondas.

## Diseno

(arquitecto 20261223T2302Z-r6it29, sobre dev 4d4ed48d) Implementar despues de #168 y #170. Filtros duros: pasa.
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

**Ajustes** (arquitecto 20261224T0014Z-r6it33, sobre dev ac5dd981, y las ramas de la 168 y la 170). Ya no es papel contra papel: la 168 y la 170 tienen codigo en
`Rondas.jsx`, `styles.css` y la fila **Buscador de rondas**; la 168, ademas en `buscadorRondas.js` y su e2e, y la 170 en `Matches.jsx`. Por eso espera a las dos.
Sobre ellas:
- La constante de `Rondas.jsx` ya no es `PAGE`: la 168 la pasa a `POR_PAGINA` de `buscadorRondas.js`. `Matches.jsx` sigue con su `PAGE`. Cada pagina le
  pasa la suya a `<Paginas>`; no se unifican.
- La 168 entra a Rondas con un offset guardado (`vuelta?.offset`), que puede ser el de la ultima pagina: el boton nace con `aria-disabled` y sin foco, que
  esta bien.
- La regla de `:hover` para `.btn:not(.primary)[aria-disabled='true']` **ya la agrega la 170**: no repetirla. `styles.css` sale del cambio.
- La fila de `metricas.md` la tocan las dos: editar la version que quede en dev, solo la ultima frase.

**Orden:** e2e y vitest en rojo -> componente -> las dos paginas -> texto -> `metricas.md`.

**Puede romperse:** un e2e que espere `toBeDisabled()` sigue pasando (Playwright lee `aria-disabled`), pero `click()` sobre el boton del borde ahora
espera hasta el timeout: usar el teclado. La 168 y la 170 (en papel) tambien tocan `Rondas.jsx`, en otros bloques: la segunda se adapta.

**Verificacion manual:** en `/rondas`, Tab hasta «Siguientes» y Enter hasta el final: el anillo de foco no se mueve.

Skills: no aplica (dos arreglos con precedente en el repo: la 153 y «Perdiste un 1vX»).
Skills del repo: testing-strategy (texto en vitest, foco en e2e, nada en Django)
OMC: plan=— · revisión=— · verificación=—

## Implementacion

(dev 20261224T0103Z-r6it37, sobre dev cf3ce3e8) Hecho como el diseno con sus ajustes, sin desvios. `styles.css` no se toco: la regla del `:hover` ya estaba.

- **Causa:** los cuatro botones usaban `disabled`; al llegar al borde el navegador suelta el foco al `body`. Y `SIEMPRE_PERDIDAS` solo miraba los tipos
  perdidos por definicion, no el ganado.
- **Codigo:** `components/Paginas.jsx`, usado por `Rondas.jsx` y `Matches.jsx`; `RESULTADO_FIJO` en `buscadorRondas.js`; la fila **Buscador de rondas** de
  `metricas.md`. El diff no toca `backend/`.
- **Tests vistos en rojo antes del codigo:**

| criterio | test | antes |
|---|---|---|
| foco en los bordes | e2e `paginar con el teclado no suelta el foco en los bordes` | `toBeFocused` sobre «Siguientes»: recibia `inactive` |
| sin porcentaje en «Ganaste un 1vX» | `buscadorRondas.test.js`, `muestraWinrate` y `resumen` | `true`; «2 rondas · ganaste el 100% (2 de 2), …» |
| misma paginacion | los dos importan `Paginas`; e2e de Rondas y `csv-completo.spec.js` | — |

- **Partidas, a mano:** en Chromium con `/api/matches/` interceptado a 79 partidas (el seed tiene 29, una pagina): Enter y Espacio en los dos bordes dejan el foco
  en el boton, que se anuncia como no disponible, y no mueven el rango. Botones de 28 px de alto. `/rondas/clutch-ganado` dice «2 rondas.».
- **No se hizo:** nada pendiente. Un e2e propio de Partidas no: usa el mismo componente (lo dice el diseno).
- `verificar.sh`: VERDE a153a92a8 (1711 tests backend, 640 vitest, 212 e2e). Despues solo cambio esta ficha.

Skills: no aplica (dos arreglos con precedente en el repo: la 153 y «Perdiste un 1vX»).
Skills del repo: systematic-debugging, test-driven-development (rojo arriba), modern-web-guidance (guia `accessibility`, «Be deliberate about disabled vs
aria-disabled»), ux-copy (sin textos nuevos), verification-before-completion. De turno, accessibility (skillsf99): foco, nombre y estado, objetivo de 24 px.
OMC: plan=— · revisión=0 hallazgos (pasada propia con `revision.md`, sin subagente) · verificación=PASS (pasada propia)

## Revision

2026-12-24 sobre ec733d77 (revisor 20261224T0150Z-r6it42), con dev 37eecd0b adentro (la 161 y la 167). El diff se leyo antes de comprobar cada criterio, pero la
ficha ya estaba a la vista: no fue a ciegas del todo.

Sin hallazgos. Veredicto: aprobar.

- En Chromium, sobre una base de 80 partidas y 480 rondas (Partidas con dos paginas de verdad, sin interceptar): 25 Enter seguidos sin esperar la respuesta
  llegan a 51–80 de 80 y 451–480 de 480, con el foco en «Siguientes» y las filas que corresponden; un clic en el borde no mueve nada; Mayus+Tab y otros 25
  vuelven a 1–50 con el foco en «Anteriores». Volver del detalle abre la ultima pagina y cambiar el resultado, la primera. Consola limpia.
- «Ganaste un 1vX»: «28 rondas.», sin porcentaje; «Moriste sin trade» lo sigue diciendo. En esa base, 0 de 28 rondas con `one_vx` no son ganadas: las dos
  cosas salen del mismo ganador (`metrics.equipo_ganador`), asi que el 100 % es fijo tambien con datos que no son del seed.
- Mutaciones: con `disabled`, o sin la guarda del borde, el e2e cae.
- Limite: un total multiplo exacto de 50 no tiene prueba (`>=` contra `>` sobrevive). El codigo es correcto y la condicion es la que ya habia.
- Criterios: los cuatro cubiertos. El diff no sale de `archivos:` y no toca `backend/`.
- `verificar.sh`: VERDE ec733d779 (1731 tests backend, 644 vitest, 214 e2e). Despues solo cambio esta ficha.

Skills del repo: verification-before-completion.
OMC: plan=— · revisión=0 hallazgos (pasada propia, sin subagente) · verificación=—

## QA

## Para el humano

(nada)
