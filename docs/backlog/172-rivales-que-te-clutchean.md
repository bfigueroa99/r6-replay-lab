# 172. Rivales que te ganan el 1vX

estado: propuesto
candado: arquitecto 2026-12-24T00:58Z
rama: -
tipo: funcionalidad
epica: rivales
area: fullstack
prioridad: 3
fuente: ALCANCE.md D12
archivos: -
turnos: po 20261223T2302Z-r6it29

## PR

## Que gana quien usa la app

En Duelos, cuantas veces un rival quedo solo contra tu equipo y cuantas de esas rondas las gano igual, en total, por cuantos quedaban
vivos de los tuyos y por rival. Hoy los clutches solo se miran de tu lado: no se ve cuantas rondas casi ganadas se escapan.

## Criterios de aceptacion

- [ ] Intento rival = ronda tuya en que un jugador del otro equipo quedo como unico vivo del suyo contra al menos uno de los tuyos
      (`clutch_vs` de su fila), con ganador conocido. Se te escapo = la gano su equipo. Test con uno que ganas y uno que pierdes.
- [ ] Total y partido por 1v1, 1v2 y 1v3 o mas, sumando conteos, con el `n` a la vista y aviso de muestra chica. Test.
- [ ] Por rival, por jugador y no por nick: intentos y ganados, con su perfil enlazado. Un cambio de nick no parte la fila. Test.
- [ ] El equipo se lee en cada ronda: quien fue compañero en una y rival en otra solo suma en la segunda. Test.
- [ ] Los filtros globales aplican sobre tu fila, una partida excluida no cuenta y las consultas son constantes.
- [ ] Panel en Duelos con e2e y consola limpia, y fila en `docs/metricas.md`.

## Fuera de alcance

- La lista de esas rondas con enlace (idea D23) y una señal del Coach.
- Tus clutches y los de tus compañeros: ya estan (fichas 55 y 123).

## Notas del PO

- Verificado en dev 2dab3de0: `clutch_vs` se guarda para los diez jugadores de la ronda, asi que no hay migracion ni `recompute`; ninguna
  pantalla lo lee en filas de rivales. `teammate_clutches` es la consulta gemela.
- En `seed_demo` ningun rival tiene `clutch_vs`: el e2e contra la app real solo ve la nota vacia (como la idea T6).
- Casi nadie se repite como rival: por rival es anecdota y por eso el total va primero.

## Diseno

## Implementacion

## Revision

## QA

## Para el humano

(nada)
