# 172. Rivales que te ganan el 1vX

estado: entregado
candado: -
rama: claude/equipo-dev/172-rivales-que-te-clutchean
tipo: funcionalidad
epica: rivales
area: fullstack
prioridad: 3
fuente: ALCANCE.md D12
archivos: backend/replays/analytics/aggregates.py, backend/replays/views.py, backend/replays/urls.py, backend/tests/test_clutch_rival.py, backend/tests/test_excluir_partida.py, frontend/src/clutchRival.js, frontend/src/clutchRival.test.js, frontend/src/components/ClutchRival.jsx, frontend/src/pages/Duelos.jsx, frontend/e2e/clutch-rival.spec.js, docs/metricas.md
turnos: po 20261223T2302Z-r6it29, arquitecto 20261224T0004Z-r6it32, dev 20261224T0252Z-r6it48, revisor 20261224T0235Z-r6it47, qa 20261224T0333Z-r6it50, release 20261224T0333Z-r6it50

## PR

`[equipo-dev][fullstack] Duelos dice cuántos 1vX te ganan los rivales`. Sin migracion, `recompute` ni dependencias. Como probarlo, abajo en «Como probarlo».
La corrida de `check.sh` del commit de entrega, en el PR.

## Que gana quien usa la app

En Duelos, cuantas veces un rival quedo solo contra tu equipo y cuantas de esas rondas las gano igual, en total, por cuantos quedaban
vivos de los tuyos y por rival. Hoy los clutches solo se miran de tu lado: no se ve cuantas rondas casi ganadas se escapan.

## Criterios de aceptacion

- [x] Intento rival = ronda tuya en que un jugador del otro equipo quedo como unico vivo del suyo contra al menos uno de los tuyos
      (`clutch_vs` de su fila), con ganador conocido. Se te escapo = la gano su equipo. Test con uno que ganas y uno que pierdes.
- [x] Total y partido por 1v1, 1v2 y 1v3 o mas, sumando conteos, con el `n` a la vista y aviso de muestra chica. Test.
- [x] Por rival, por jugador y no por nick: intentos y ganados, con su perfil enlazado. Un cambio de nick no parte la fila. Test.
- [x] El equipo se lee en cada ronda: quien fue compañero en una y rival en otra solo suma en la segunda. Test.
- [x] Los filtros globales aplican sobre tu fila, una partida excluida no cuenta y las consultas son constantes.
- [x] Panel en Duelos con e2e y consola limpia, y fila en `docs/metricas.md`.

## Fuera de alcance

- La lista de esas rondas con enlace (idea D23) y una señal del Coach.
- Tus clutches y los de tus compañeros: ya estan (fichas 55 y 123).


## Diseno

(arquitecto 20261224T0004Z-r6it32) El detalle, en `git log`. Intento: fila con `is_me=False`, `clutch_vs > 0` y ganador conocido, en una ronda donde tu fila (con los filtros de la barra) tiene **otro**
`team_index`; se te escapo si `my_team_won=False`. Una consulta, `rival_clutches`; total, tramos y rivales se suman de las mismas filas y no pueden descuadrar. Tramos 1v1, 1v2 y 1v3+
(`CLUTCH_RIVAL_X_MAX`); `*` con menos de 5 intentos (`CLUTCH_RIVAL_MIN`); por rival, desde 2 (`CLUTCH_RIVAL_MIN_INTENTOS`), y se dice cuantos quedan afuera. El total mezcla situaciones: por eso los tramos
van en la misma tabla. En `seed_demo` ningun rival tiene `clutch_vs`: el e2e contra la app real solo ve la nota vacia.

Skills del repo: statistical-analysis, testing-strategy.
OMC: plan=— · revisión=— · verificación=—

## Implementacion

(dev 20261224T0252Z-r6it48) Como el diseno. 14 errores y 5 fallas en rojo antes. Desvios: `notaUnSoloIntento` recibe cuantos hay en la lista; el `*` lleva nota al pie; el orden desempata por `player_id`.
Visto de paso: cinco rutas de `COMPARADAS` no estan en `_rutas()` de `test_excluir_partida.py` (idea).

Skills del repo: test-driven-development, ux-copy, modern-web-guidance, verification-before-completion. De turno: react-patterns.
OMC: plan=— · revisión=0 hallazgos (pasada propia, sin subagente) · verificación=—

## Revision

2026-12-24 sobre 18b0594b (revisor 20261224T0235Z-r6it47). Aprobar. 480 rondas al azar contra un calculo aparte: 72 de 72 combinaciones iguales. 5760 rondas: 41 ms. Un LOW: `metricas.md` decia que un 1v1
cuenta en las dos tablas, y no es exacto; corregido al entregar.

Skills del repo: verification-before-completion.
OMC: plan=— · revisión=1 hallazgo LOW (arreglado al entregar; pasada propia de los dos ejes, sin subagentes) · verificación=—

## QA

2026-12-24 sobre baa0ba7c, con dev 0d6f42f1 adentro (qa 20261224T0333Z-r6it50). Veredicto: aprobado. `runserver` con una base de 40 partidas y 360 rondas armadas evento por evento sobre
`factories.py` (abandonos, rondas sin ganador, una partida excluida, un compañero que otro dia es rival, tu fila en los dos equipos) y `recompute`, y otra vacia.

| criterio | que se hizo | resultado |
|---|---|---|
| intento y escapada; tramos y total | conteo aparte en `sqlite3` puro sobre los eventos, sin leer `clutch_vs`, contra la API por HTTP | 15 de 15 cortes de lado y mapa iguales; total 279 intentos, 96 escapadas, 34,4 % |
| por rival, por jugador | el mismo conteo por `player_id`, y los de un solo intento | iguales; 26 filas y 2 afuera |
| el equipo en cada ronda | `mate1`, compañero en unas y rival en otras | sale con sus 2 intentos de rival, nada mas |
| filtros, excluida, consultas | `side`, `map`; una excluida que el conteo salta | iguales; una consulta (prueba) |
| panel y consola | Chromium a 1280, 390 y 320 px | sin desborde de la pagina, consola limpia, el enlace abre el perfil |

- Bordes sobre el endpoint y tres vecinos, en las dos bases: `until=foo`, `page=-1`, `side=x`, `map=`, `map=nada`, `operator='`, `days` enorme, `session=foo`: 200, sin trazas. Base vacia: ceros y `pct` nulo.
- A mano: 1v1 21/116 = 18,1 % y total (21+20+55)/(116+42+121) = 96/279 = 34,4 %; la pantalla dice 18 % y 34 %. El total no promedia los tramos.
- Mutaciones: contar las ganadas por ti (4 pruebas), ignorar los filtros (5), contar a todos como de un solo intento (1): caen.
- Accesibilidad del panel: Critical 0, Major 0. Contraste 5,7:1 en las notas y 14,2:1 en la tabla; `h2` y `h3` en orden; cabeceras y enlaces con teclado y foco de 2 px. Chunk inicial 207 KB, como en dev.
- El hallazgo LOW de la revision es mas fuerte de lo que decia: en los 43 casos en que la misma ronda es tambien un clutch tuyo, **ninguno** es 1v1 en las dos tablas (quien quedo solo primero lo estaba contra dos o
  mas). La frase de `metricas.md` se corrige al entregar; ningun numero cambia.

Hallazgos, ninguno frena:
- [LOW] Por rival, ordenar por % pone arriba al azar: con 24 rivales de 6 a 24 intentos y la **misma** tasa real (34 %), el primero da 67 % de mediana. El `*` de 5 no lo cubre. La lista entra por intentos, que es lo
  correcto. Idea a `ALCANCE.md`.
- [LOW] Con muchos rivales la lista es larga y deja abajo la nota (26 filas aca; con datos reales casi nadie se repite). A 320 px la tabla se corre dentro de su caja, como las demas.

`verificar.sh`: VERDE baa0ba7c4 (1746 tests backend, 650 vitest, 220 e2e).

Skills del repo: accessibility-review y design-critique (arriba), validate-data (dos valores a mano), verification-before-completion. Skill de turno: statistical-analysis (comparaciones multiples y error con 5 intentos: ±21 a 22 puntos).
OMC: plan=— · revisión=— · verificación=PASS (6 de 6 criterios; pasada propia, sin subagentes)

## Como probarlo

`cd frontend; npm run build` y `cd backend; python manage.py runserver`; abrir `/duelos` y bajar a «Rivales que te ganan el 1vX». Con tus partidas: elegir un mapa en la barra, contar en la linea de tiempo las rondas
en que quedo un solo rival y comparar con la tabla.

## Para el humano

(nada)
