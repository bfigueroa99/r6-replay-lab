# 159. Buscar rondas de un tipo entre todas tus partidas

estado: propuesto
candado: arquitecto 2026-12-23T19:12Z
rama: -
tipo: funcionalidad
epica: revision-de-rondas
area: fullstack
prioridad: 2
fuente: ALCANCE.md F1 (primer tramo); `replica/features.csv`, «Playlists de rondas para revisar» ([r6-replay.com](https://r6-replay.com/roadmap))
archivos: -
turnos: po 20261223T1732Z-r6it06

## PR

## Que gana quien usa la app

Una pagina que junta, con los filtros de siempre, todas tus rondas de un tipo (clutches perdidos, aperturas perdidas
sin trade, 3 bajas o mas) y abre cada una en el detalle de su partida: elegir que revisar sin entrar partida por
partida. Hoy la app dice cuantas son, pero casi nunca cuales. Es el primer tramo; el siguiente es recorrerlas una tras
otra desde el detalle (F32).

## Criterios de aceptacion

- [ ] Pagina nueva `/rondas`, en el menu y enlazada desde Partidas, con la barra de filtros global completa y un
      selector «Tipo de ronda»: todas; ganaste un 1vX (`one_vx > 0`); perdiste un 1vX (`clutch_vs > 0` y ronda perdida);
      ganaste la apertura (`opening_kill`); perdiste la apertura (`opening_death`); perdiste la apertura sin trade
      (ademas `was_traded` falso); moriste sin trade (`untraded_death`); 3 bajas o mas (`kills >= 3`); y perdiste vivo
      (`survived` y `my_team_won` falso). El tipo elegido va en la URL y un valor desconocido se lee como «todas».
- [ ] Un selector de resultado de la ronda (todas, ganadas, perdidas). Arriba de la lista, cuantas rondas son y tu
      winrate en ellas, sobre las que tienen ganador. Test con una ronda sin ganador: suma al total y no al winrate.
- [ ] Endpoint GET nuevo, paginado (50 por pagina, mismo contrato `total`/`limit`/`offset` que `/api/matches/`), de la
      ronda mas nueva a la mas vieja: fecha, mapa con su version, numero de ronda, lado, sitio, operador, bajas, si
      moriste y resultado. Test por cada tipo, con una ronda que entra y otra que no.
- [ ] Cada fila lleva a `/partidas/<id>` parada en esa ronda (el ancla que ya usan las listas de Tendencias). e2e con
      `seed_demo`: elegir un tipo, ver la cantidad de la API, abrir la primera y llegar a esa ronda; consola limpia.
- [ ] Una partida excluida no aparece ni cuenta (la ruta entra a `COMPARADAS` de `test_excluir_partida.py`), y la
      cantidad de consultas no depende de cuantas rondas haya (`assertNumQueries`).
- [ ] Los tipos usan las definiciones que ya estan en `docs/metricas.md`; se agrega la fila del buscador, que dice de
      que metrica sale cada uno.

## Fuera de alcance

- Combinar dos tipos a la vez, o buscar por composicion de operadores (la ampliacion de F1).
- Pasar a la siguiente ronda de la lista desde el detalle (F32).
- Guardar busquedas o marcar rondas como vistas (necesita POST; es F2).
- Reemplazar las listas cortas que ya tienen Tendencias, Duelos y Compañeros.

## Diseno

## Implementacion

## Revision

## QA

## Para el humano

(nada)
