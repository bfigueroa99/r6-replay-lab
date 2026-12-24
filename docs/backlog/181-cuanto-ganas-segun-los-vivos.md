# 181. Cuanto ganas segun los vivos de cada equipo

estado: propuesto
candado: arquitecto 2026-12-24 02:47 UTC
rama: -
tipo: funcionalidad
epica: impacto
area: fullstack
prioridad: 2
fuente: ALCANCE.md K1 ([nomiun, flaws of win probability](https://nomiun.substack.com/p/flaws-of-win-probability))
archivos: -
turnos: po 20261224T0150Z-r6it42

## PR

## Que gana quien usa la app

Una tabla que dice cuantas rondas ganas cuando pasas por 5v4, 4v4, 3v4 o 2v2, por lado: si cierras las ventajas y si das vuelta las desventajas. Hoy «Ventaja numérica
tirada» solo mira las rondas en que ibas arriba y junta en «uno» un 5v4 y un 2v1, que no se juegan igual.

## Criterios de aceptacion

- [ ] La API da, por estado `{tus vivos, vivos rivales}` con los dos lados mayores que 0, en cuantas rondas pasaste por ahi y cuantas ganaste, en total y por lado. Una ronda suma
      una sola vez a cada estado por el que paso. Test con una ronda contada a mano.
- [ ] El recorrido del feed es el de *Ventaja numérica tirada*: `Kill`, `Death` y `PlayerLeave` restan un vivo, un teamkill tambien, y las bajas del mismo segundo se miden juntas
      salvo las del ultimo reloj. Un trade simultaneo desde 5v5 va a 4v4 y no pasa por 5v4. Test.
- [ ] Una ronda sin ganador no entra. Una partida excluida tampoco (`test_excluir_partida.py`). Todos los filtros globales aplican sobre tu fila. Test.
- [ ] Panel con la tabla: tus vivos por un eje, los rivales por el otro, y en cada celda el % de rondas ganadas con su cuenta. Menos de 30 rondas en la celda se avisa, no se oculta; una celda
      sin rondas lleva `—`. Se lee sin depender del color y con lector de pantalla (encabezados de fila y de columna). e2e con consola limpia.
- [ ] La ayuda dice que haber pasado por un estado no es haberlo causado, y que una ronda cuenta en varias celdas: no suman el total.
- [ ] Fila en `docs/metricas.md`, con la diferencia con *Ventaja numérica tirada* y con *Clutch: intentos y conversión*.

## Fuera de alcance

- El peso de cada baja (K2) y el reloj (K4 y K12): salen de esta tabla, en otra ficha.
- Comparar con otros jugadores: en tus replays la fila del rival es la tuya dada vuelta (su 5v4 es tu 4v5), asi que no hay una media ajena que mostrar.
- Abrir las rondas de una celda (idea K20).

## Notas del PO

- No existe: la 116 y la 134 agrupan por estado al morir y al matar (con ventaja, en paridad, en desventaja), la 133 cuenta solo rondas con ventaja, y la 55 solo cuando quedas ultimo vivo.
- Se puede calcular al consultar, sin columna ni `recompute`: `_equipos_y_feeds` (`aggregates.py`) ya trae equipos y salidas de tus rondas. Prueba con 240 rondas inventadas de 5 contra 5, sin
  agrupar por segundo: 19 ms y los 25 estados. Mejor que comparta el recorrido con `thrown_advantage` en vez de copiarlo.
- El invariante sirve de prueba: las rondas de 5v5 son todas las que arrancaron completas y tienen ganador.
- Variante conservadora: 25 celdas es mucho para el telefono. Si no entra, una lista con los estados a un vivo de diferencia (5v4, 4v3...) y sus espejos; lo decide el Arquitecto.
- Va en Duelos, al lado de *Ventaja numérica tirada*, salvo que el Arquitecto vea mejor lugar.

## Diseno

## Implementacion

## Revision

## QA

## Para el humano

(nada)
