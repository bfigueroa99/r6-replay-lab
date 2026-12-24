# 185. Excluir una partida no te cambia de ronda

estado: disenado
candado: -
rama: -
tipo: bug
epica: -
area: frontend
prioridad: 3
fuente: ALCANCE.md T27, visto en Chromium por el revisor de la 162 (sesion 20261223T2027Z-r6it18)
archivos: frontend/src/pages/MatchDetail.jsx, frontend/e2e/ancla-de-ronda.spec.js, frontend/e2e/recorrer-rondas.spec.js
turnos: po 20261224T0252Z-r6it48, arquitecto 20261224T2219Z-r6v01

## PR

## Que gana quien usa la app

Si llegas al detalle desde un enlace a una ronda (Tendencias, Resumen o el buscador), pasas a otra y aprietas «Excluir de mis números», la pagina ya no te devuelve a la ronda del enlace ni salta de
lugar. Hoy pierdes la ronda que estabas mirando.

## Criterios de aceptacion

- [ ] Abrir `/partidas/<id>#ronda-2`, elegir la R5 y excluir la partida: sigue elegida la R5 y la pagina no se desplaza. e2e que falla hoy.
- [ ] Lo mismo al volver a contarla, y al cambiar de ronda con el teclado en vez de con el mouse. e2e.
- [ ] El enlace sigue abriendo su ronda la primera vez, tambien si los datos tardan en llegar; volver a apretar el mismo enlace lo aplica de nuevo. Pruebas de hoy en verde y una para el segundo clic.
- [ ] Pasar a la partida anterior o siguiente y a la proxima ronda encontrada (168) sigue parando en la ronda que corresponde. e2e.

## Fuera de alcance

- Guardar en la URL la ronda que eliges a mano.

## Notas del PO

- La causa, leida en dev f1d7104c: el efecto del ancla de `MatchDetail.jsx` depende de `data`, que cambia con el `reload()` de excluir; por eso se aplica otra vez. Tiene que aplicarse una vez por navegacion.

## Diseno

(arquitecto 20261224T2219Z-r6v01, sobre dev e233e4e6) Implementar despues de #173: tiene abierto `MatchDetail.jsx`. Filtros duros: pasa. Una forma obvia.

**La causa** es la que anoto el PO: `[hash, navegacion, data]`, y `reload()` trae un `data` nuevo. `data` no puede salir de la lista: en la primera carga el ancla espera a los datos.

**`MatchDetail.jsx`**, en `DetallePartida`: `const anclaAplicada = useRef(null)`. El efecto sale si no hay `data` o si `anclaAplicada.current === navegacion`; si no, guarda `navegacion` y recien ahi busca
el indice. Se marca con `data` presente aunque el ancla no sea de una ronda, para que tampoco se aplique sola en una recarga posterior.
- `navegacion` es `location.key`: cambia en cada clic (tambien en el mismo enlace) y es estable entre recargas de datos. Atras y Adelante traen la key de su entrada, distinta de la ultima aplicada:
  se aplica, como hoy.
- Con otra partida el `key={id}` de `MatchDetail` monta un componente nuevo y el ref parte en `null`.

Un arreglo de dos lineas: sin funcion aparte ni vitest.

**Tests**, e2e `ancla-de-ronda.spec.js`, consola limpia. El `afterEach` vuelve a contar la partida, como `partidas-excluidas.spec.js`:
- `excluir y volver a contar no te cambian de ronda`: abrir `#ronda-2`, elegir la R5, bajar la pagina, guardar `scrollY`, excluir y esperar «Volver a contarla»: activa la R5 y el mismo `scrollY`. Volver a
  contarla: igual. En rojo antes del arreglo. El boton esta en la cabecera: apretarlo con `dispatchEvent('click')`, porque `click()` desplaza la pagina y taparia el salto.
- `con el teclado tampoco`: lo mismo llegando a la R5 con flecha derecha.
- `el enlace espera a los datos`: respuesta del detalle demorada con `page.route`; queda la R2.
- `el mismo enlace dos veces se aplica de nuevo`: desde un record del Resumen, elegir otra ronda, Atras y el mismo enlace: vuelve a la suya.
- Partida anterior o siguiente y ronda encontrada: ya los prueban `navegar-partidas.spec.js` y `recorrer-rondas.spec.js`. Se suma en el segundo «Ronda siguiente» dentro de la misma partida despues de
  excluirla: ahi el componente no se vuelve a montar y el ancla tiene que aplicarse.

**`docs/metricas.md`**: nada. **Orden:** e2e en rojo -> el ref -> e2e.

**Puede romperse:** la 179 suma otro ancla en Datos con el mismo criterio («una vez por navegacion»), sin tocar este archivo en ese punto.

**Verificacion manual:** desde Resumen, un record; pasar a otra ronda; excluir.

Skills: no aplica. Skills del repo: ninguna. OMC: plan=— (chica y de una forma obvia) · revisión=— · verificación=—

## Implementacion

## Revision

## QA

## Pendiente

## Para el humano

(nada)
