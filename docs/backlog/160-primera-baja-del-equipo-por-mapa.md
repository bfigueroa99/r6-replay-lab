# 160. Que hace tu equipo con la primera baja, por mapa

estado: propuesto
candado: arquitecto 2026-12-23T21:33Z
rama: -
tipo: funcionalidad
epica: lado-y-marcador
area: fullstack
prioridad: 3
fuente: ALCANCE.md B15
archivos: -
turnos: po 20261223T1732Z-r6it06

## PR

## Que gana quien usa la app

Por mapa y lado, cuantas rondas gana tu equipo cuando la primera baja es suya (tuya o de un compañero) y cuantas
cuando es del rival: en que mapa convierten la ventaja y en cual la tiran o remontan. Hoy Duelos cuenta tus propias
aperturas y Tendencias dice cuando llega la primera baja, pero ninguna de las dos la parte por mapa ni muestra el
winrate segun quien la saco.

## Criterios de aceptacion

- [ ] Un agregado devuelve, por version de mapa y lado, y en total por lado: `rounds`, y para «abre tu equipo» y
      «abre el rival», sus rondas, las ganadas y el winrate. La apertura es la primera baja de la ronda, la misma de
      *Duelos de apertura*. Test con una ronda que abres tu, una que abre un compañero y una que abre un rival.
- [ ] Solo cuenta una primera baja entre rivales (la regla de *Operadores que te abren*): un teamkill, una muerte sin
      autor o una ronda sin bajas no van a ningun grupo y se informan aparte. Test.
- [ ] Una ronda sin ganador no entra al winrate. Test.
- [ ] Los filtros globales aplican sobre tu fila de la ronda (test de lado y de mapa); una partida excluida no cuenta;
      cantidad de consultas constante.
- [ ] Se ve en Tendencias, junto a «Cuándo llega la apertura»: tabla con el `n` de cada winrate a la vista y aviso de
      muestra chica; e2e con `seed_demo` y consola limpia. Fila nueva en `docs/metricas.md`.

## Fuera de alcance

- Cruzarlo con el segundo en que llega la primera baja (la tabla que ya existe).
- Decir que compañero la saca (idea C11).
- La señal del Coach sobre el mapa donde se tira la ventaja (idea B24).

## Diseno

## Implementacion

## Revision

## QA

## Para el humano

(nada)
