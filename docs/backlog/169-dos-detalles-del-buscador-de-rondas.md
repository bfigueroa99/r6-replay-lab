# 169. El buscador de rondas no suelta el foco ni dice un 100 % obvio

estado: entregado
candado: -
rama: claude/equipo-dev/169-dos-detalles-del-buscador-de-rondas
tipo: bug
epica: -
area: frontend
prioridad: 4
fuente: ALCANCE.md T28 (revision de la 159, 20261223T2027Z-r6it18)
archivos: frontend/src/components/Paginas.jsx, frontend/src/pages/Rondas.jsx, frontend/src/pages/Matches.jsx, frontend/src/buscadorRondas.js, frontend/src/buscadorRondas.test.js, frontend/e2e/buscador-rondas.spec.js, docs/metricas.md
turnos: po 20261223T2127Z-r6it22, arquitecto 20261223T2302Z-r6it29, arquitecto 20261224T0014Z-r6it33 (revalida), dev 20261224T0103Z-r6it37, revisor 20261224T0150Z-r6it42, qa 20261224T0235Z-r6it47, release 20261224T0235Z-r6it47

## PR

`[equipo-dev][frontend] Paginar Rondas y Partidas con el teclado no suelta el foco`. Un componente compartido y un texto; sin migracion,
`recompute` ni dependencias. Como probarlo: en `/rondas`, Tab hasta «Siguientes» y Enter hasta el final. La corrida de `check.sh` del commit de entrega, en el PR.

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

(arquitecto 20261223T2302Z-r6it29, revalidado por 20261224T0014Z-r6it33) El detalle, en `git log`. `components/Paginas.jsx` reemplaza el bloque copiado en
las dos paginas, con `aria-disabled` y sin accion en el borde en vez de `disabled`, que en Chromium suelta el foco al `body`. `SIEMPRE_PERDIDAS` pasa a
`RESULTADO_FIJO` y suma `clutch-ganado`: `one_vx` solo se da al equipo ganador. Cada pagina conserva su tamaño de pagina.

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

2026-12-24 sobre ec733d77 (revisor 20261224T0150Z-r6it42). Aprobar, sin hallazgos. En una base de 80 partidas y 480 rondas, 25 Enter seguidos llegan al borde con el
foco en su lugar en las dos paginas. Limite anotado: un total multiplo exacto de 50 no tenia prueba (la agrego la QA).

Skills del repo: verification-before-completion.
OMC: plan=— · revisión=0 hallazgos (pasada propia, sin subagente) · verificación=—

## QA

2026-12-24 sobre d8f473fb (qa 20261224T0235Z-r6it47), con la 167 de dev adentro. Veredicto: aprobado.

Chromium sobre el build de la rama y cinco bases armadas desde `seed_demo` para caer justo en los bordes. Cuatro teclas seguidas (Enter y Espacio) y la vuelta con Mayus+Tab:

| partidas / rondas | Partidas | Rondas |
|---|---|---|
| 29 / 50 | sin botones | sin botones, 50 filas |
| 29 / 100 y 50 / 150 | sin botones | 51–100 de 100 y 101–150 de 150, 50 filas; no hay pagina vacia |
| 51 / 51 y 100 / 101 | 51–51 de 51 y 51–100 de 100 | 51–51 de 51 y 101–101 de 101, 1 fila |

- En todos, el foco queda en «Siguientes» y al volver en «Anteriores»; consola limpia. Con la respuesta demorada 1,2 s el foco tampoco se mueve.
- Texto: `/rondas/clutch-ganado` dice «1 ronda.», tambien con Resultado en Ganadas, y «0 rondas.» en Perdidas; «Moriste sin trade» conserva su porcentaje (79 de 121, 65%).
- Accesibilidad de lo que cambia: Critical 0, Major 0. Chromium expone «Siguientes» como boton no disponible, enfocable y con foco; contorno de 2 px (7.1:1); texto
  12.9:1; 79x28 px; a 320 y 375 px los botones entran y la pagina no se corre de costado.
- **Test nuevo:** e2e `un total multiplo de la pagina no deja una pagina vacia` (100 y 50 rondas).
- Mutaciones, todas caen: `>=` por `>` y `<=` por `<` en `Paginas.jsx` (solo las ve el test nuevo), `disabled` en vez de `aria-disabled` (dos e2e), `clutch-ganado`
  fuera de `RESULTADO_FIJO` (dos de vitest).
- API, base sembrada: `offset=150`, `offset=-1`, `until=foo`, `kind=x&result=x`, `map=`, `limit=0` en 200. Base vacia: `/partidas`, `/rondas`, sus dos API en 200. Sin trazas.
- El chunk inicial pesa 206,69 kB, igual que antes del cambio.
- `verificar.sh`: VERDE d8f473fbb (1731 tests backend, 644 vitest, 214 e2e), antes del test nuevo; la del commit de entrega, en el PR.

Skills del repo: accessibility-review (arriba), verification-before-completion. De turno, react-patterns (skillsf99): estado derivado en el render y sin efectos; de ahi
la prueba con la red lenta.
OMC: plan=— · revisión=— · verificación=PASS (pasada propia, sin subagente)

## Para el humano

(nada)
