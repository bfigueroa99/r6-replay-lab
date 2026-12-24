# 185. Excluir una partida no te cambia de ronda

estado: propuesto
candado: arquitecto 2026-12-24 22:20 UTC
rama: -
tipo: bug
epica: -
area: frontend
prioridad: 3
fuente: ALCANCE.md T27, visto en Chromium por el revisor de la 162 (sesion 20261223T2027Z-r6it18)
archivos: -
turnos: po 20261224T0252Z-r6it48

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

## Implementacion

## Revision

## QA

## Pendiente

## Para el humano

(nada)
