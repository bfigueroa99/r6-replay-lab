# 172. Rivales que te ganan el 1vX

estado: aprobado
candado: -
rama: claude/equipo-dev/172-rivales-que-te-clutchean
tipo: funcionalidad
epica: rivales
area: fullstack
prioridad: 3
fuente: ALCANCE.md D12
archivos: backend/replays/analytics/aggregates.py, backend/replays/views.py, backend/replays/urls.py, backend/tests/test_clutch_rival.py, backend/tests/test_excluir_partida.py, frontend/src/clutchRival.js, frontend/src/clutchRival.test.js, frontend/src/components/ClutchRival.jsx, frontend/src/pages/Duelos.jsx, frontend/e2e/clutch-rival.spec.js, docs/metricas.md
turnos: po 20261223T2302Z-r6it29, arquitecto 20261224T0004Z-r6it32, dev 20261224T0252Z-r6it48, revisor 20261224T0235Z-r6it47, qa 20261224T0333Z-r6it50

## PR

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

## Notas del PO

- Verificado en dev 2dab3de0: `clutch_vs` se guarda para los diez jugadores de la ronda, asi que no hay migracion ni `recompute`; ninguna
  pantalla lo lee en filas de rivales. `teammate_clutches` es la consulta gemela.
- En `seed_demo` ningun rival tiene `clutch_vs`: el e2e contra la app real solo ve la nota vacia (como la idea T6).
- Casi nadie se repite como rival: por rival es anecdota y por eso el total va primero.

## Diseno

(arquitecto 20261224T0004Z-r6it32, sobre dev con la 166 y la 168) Implementar despues de #161 y #167: comparten `views.py`, `urls.py`, `aggregates.py` y
`test_excluir_partida.py`, en otros bloques. Filtros duros: pasa (GET local; sin migracion, `recompute`, red ni dependencias). Una forma obvia, la de
`teammate_clutches`. La consulta se probo en un spike.

**Regla.** Intento: una fila con `is_me=False`, `clutch_vs > 0` y `round__my_team_won` no nulo, en una ronda donde hay una fila tuya (con los filtros de la barra) con
**otro** `team_index`. Se te escapo: `round__my_team_won=False`. El equipo se compara fila a fila, no con `Match.my_team_index`.

**Agregado**, debajo de `teammate_clutches`: `rival_clutches(**filters)`, **una** consulta:
- `mia = base_queryset(**filters).filter(round_id=OuterRef("round_id")).exclude(team_index=OuterRef("team_index"))`, y sobre `RoundPlayer` el filtro de arriba con
  `Exists(mia)`, `.order_by().values("player_id", "player__username", "clutch_vs")` con `attempts` y `escaped`.
- El total, los tramos y los rivales salen de sumar esas filas en Python: asi no pueden descuadrar entre si.
- Tramos: `min(clutch_vs, CLUTCH_RIVAL_X_MAX)` con `CLUTCH_RIVAL_X_MAX = 3`, etiquetas `1v1`, `1v2`, `1v3+`; solo los que tienen intentos.
- `CLUTCH_RIVAL_MIN = 5` marca la fila (`low_sample`), en total, tramo y rival: el mismo corte y la misma marca que las otras tablas de clutch.
- Rivales: solo con 2 intentos o mas (`CLUTCH_RIVAL_MIN_INTENTOS = 2`), por intentos, escapados y nick. Con uno solo la tasa es 0 o 100 y la lista tendria
  cientos de filas; se dice cuantos quedan afuera (`single_attempt`).

**API.** `GET /api/duels/rival-clutches/` (`rival-clutches`), vista junto a la de `closing` -> `{"min_attempts": 5, "total": {"attempts", "escaped", "pct", "low_sample"},
"by_vs": [{"vs", "label", ...}], "rivals": [{"player_id", "username", ...}], "single_attempt": n}`. Sin intentos: ceros, `pct` nulo y listas vacias.

**Numeros (statistical-analysis).** `pct` = escapados / intentos, sumando conteos. El total mezcla situaciones muy distintas (un 1v1 se escapa mucho mas que un 1v3), asi que
comparar totales de dos periodos o mapas puede medir solo la mezcla: por eso los tramos van en la misma tabla, y la fila lo dice. Con 5 intentos el error
tipico ronda ±22 puntos: el `*` avisa, no habilita a concluir. Sin color ni veredicto, y sin poner al lado tu conversion: son rondas distintas.
Un 1v1 cuenta aca y en *Clutch: intentos y conversión*, visto de cada lado.

**Frontend:**
- `clutchRival.js`: `filasPorTramo(data)` (los tramos y al final `Total`, con `clave` y `orden`), `filasRivales(data)` y `notaUnSoloIntento(n)`: «Otros 12 rivales tuvieron un
  solo intento.», «Otro rival tuvo un solo intento.» o `''`.
- `components/ClutchRival.jsx`, con su propio `useApi` y la forma de `CierreDeRonda.jsx`; en `Duelos.jsx`, un import y una linea despues de `<VentajaTirada>`. Titulo «Rivales
  que te ganan el 1vX». Hint: «Rondas en que un rival quedó solo contra tu equipo, y cuántas ganó igual. 1v2: quedaba solo contra dos de ustedes.»
  Tabla 1: Situación, Intentos, «Se te escaparon», «% escapadas» (con `*` atenuado, clase `muestra-chica`, si `low_sample`); `csvName` `clutch-rival`. Tabla 2, «Por rival», solo si hay filas:
  Rival (enlace a `/jugadores/<id>`) y las mismas tres; `csvName` `clutch-rival-jugadores`. Debajo, la nota de un solo intento y la del `*`. Vacio: «Ningún rival quedó
  solo contra tu equipo con estos filtros.»

**Tests (testing-strategy: la regla en Django, los textos en vitest, el panel en e2e).** `test_clutch_rival.py`:
- `test_uno_que_ganas_y_uno_que_se_escapa`; `test_tramos_suman_el_total` (1v1, 1v2, 1v3 y 1v5: los dos ultimos juntos); `test_sin_ganador_no_es_intento`.
- `test_el_equipo_se_lee_en_cada_ronda` (el mismo jugador, compañero en una y rival en otra; y una ronda con tu fila en el equipo 1);
  `test_tus_clutches_y_los_de_tu_equipo_no_entran`.
- `test_un_cambio_de_nick_no_parte_la_fila`; `test_un_solo_intento_no_se_lista_y_se_cuenta`; `test_4_avisan_y_5_no`.
- `test_filtro_de_lado_y_de_mapa` (el lado es el tuyo); `test_una_excluida_no_cuenta`; `test_sin_intentos`; `test_consultas_constantes` (1).
- `test_excluir_partida.py`: `rival-clutches` en `COMPARADAS`, con su URL donde ese test arma las rutas; que la partida X tenga un rival con `clutch_vs`, o la comparacion no prueba nada.
- e2e `clutch-rival.spec.js`, consola limpia: con `seed_demo`, la nota vacia (ningun rival tiene `clutch_vs`, comprobado); con la ruta interceptada, los tramos, el total, el `*` solo donde
  toca, el enlace al perfil y la nota de un solo intento.

**`docs/metricas.md`**: fila **Rivales que te ganan el 1vX** debajo de *Clutches de tus compañeros*, con la regla, el aviso de la mezcla y el limite de siempre (desde Y9S1 el `.rec` no trae el
abandono: si un compañero suyo se fue, figura vivo y ese intento no se ve); y su linea en `## Muestra minima`.

**Orden:** tests de Django en rojo -> agregado -> vista y ruta -> vitest -> panel -> e2e -> `metricas.md`.

**Puede romperse:** los e2e que buscan una tabla o un titulo con «1vX» en `/duelos` sin acotar. Nada mas lee estas filas.

**Verificacion manual:** en una partida propia, contar en la linea de tiempo las rondas en que quedo un solo rival y comparar con el panel filtrado por ese mapa.

Skills: no aplica (tabla con precedente en el repo).
Skills del repo: statistical-analysis (mezcla, minimo y error, arriba), testing-strategy (reparto de arriba).
OMC: plan=— · revisión=— · verificación=—

## Implementacion

(dev 20261224T0252Z-r6it48) Como el diseno: `rival_clutches` (una consulta), `/api/duels/rival-clutches/`, panel despues de *Ventaja tirada* y sus filas en `metricas.md`. Sin migracion ni `recompute`.

- **En rojo antes:** 14 errores y 5 fallas en `test_clutch_rival.py` y `test_excluir_partida.py`; el vitest, sin modulo.
- **Mutaciones:** sin comparar el equipo caen 2 pruebas; sin exigir ganador, 1; sin los filtros de la barra, 1. Quitar `is_me=False` no tira ninguna: es redundante, tu fila nunca esta en el otro equipo.
- **Criterios:** intento y escapada, `test_uno_que_ganas_y_uno_que_se_escapa` y `test_sin_ganador_no_es_intento`; tramos, `test_tramos_suman_el_total` y `test_4_avisan_y_5_no`; por rival,
  `test_un_cambio_de_nick_no_parte_la_fila` y `test_un_solo_intento_no_se_lista_y_se_cuenta`; equipo por ronda, `test_el_equipo_se_lee_en_cada_ronda`; filtros, excluidas y consultas,
  `test_filtro_de_lado_y_de_mapa`, `test_una_excluida_no_cuenta` y `test_consultas_constantes`; panel, `clutch-rival.spec.js`.
- **Desvios:** `notaUnSoloIntento` recibe cuantos hay en la lista, para no decir «Otros 12» sin nadie arriba. El `*` lleva ademas una nota al pie, como *A cuántos vengas*. El orden final
  desempata por `player_id`. En `test_excluir_partida.py` la partida X suma un `clutch_vs` rival y la ruta entra a las que tienen que cambiar al excluirla.
- **Visto de paso:** `closing`, `defense-opener`, `kill-state`, `spawn-after-result` y `thrown-advantage` estan en `COMPARADAS` pero no en `_rutas()`: ese test no las compara. Va como idea.
- En Chromium a 1280 y 375 px, con un nick de 15 letras anchas: la pagina no se desplaza de costado y la tabla lo hace dentro de su caja, como las demas.

`verificar.sh`: VERDE 104b7c173 (1746 tests backend, 650 vitest, 218 e2e); despues solo cambio esta ficha.

Skills: react-patterns (de turno, skillsf99: todo derivado en el render, claves por id); create-viz descartada, no hay grafico.
Skills del repo: test-driven-development (rojo arriba), ux-copy (nota sin lista, estado vacio), modern-web-guidance (responsive-table: cabeceras y caja propias, ya en `DataTable`), verification-before-completion.
OMC: plan=— · revisión=0 hallazgos (pasada propia, sin subagente) · verificación=—

## Revision

2026-12-24 sobre 18b0594b (revisor 20261224T0235Z-r6it47), con dev 0d6f42f1 adentro (la 174 y la 169). Primero el diff a ciegas, despues la ficha. Veredicto: aprobar.

- **Contra un calculo aparte:** 480 rondas al azar armadas evento por evento (teamkills no, abandonos, muertes sin autor, equipos incompletos, jugadores que un dia son compañeros y otro
  rivales, tu fila en los dos equipos, rondas sin ganador, partidas excluidas), con `clutch_vs` escrito por `recompute`. El conteo a mano y la API coinciden en 72 de 72 combinaciones de lado, mapa,
  operador y rankeds: total, tramos, rivales con su orden y los de un solo intento (145 intentos).
- Bordes: `until=foo`, `side=x`, `map=`, `session=foo`, `operator='` en 200; POST en 405. 5760 rondas: 41 ms, una consulta (`teammate_clutches`, 136 ms).
- Chromium: 1280 y 320 px sin que la pagina se corra de costado, consola limpia, los filtros llegan. *Total* se ordena con las demas filas, igual que en *Cómo se cierra la ronda* y *Ventaja tirada*.
- Mutaciones: agrupar mal los tramos, pisar en vez de sumar, subir el minimo a 3 e invertir el desempate caen, cada una con su prueba.
- **Criterios:** los seis cubiertos. El diff no sale de `archivos:`; la fila de `metricas.md` esta.

Hallazgos:

- [regla | LOW] `docs/metricas.md`, fila *Rivales que te ganan el 1vX*. Que pasa: dice que son rondas distintas de tus clutches «salvo un 1v1», y no es exacto. Por que es cierto: si el queda solo
  contra dos y mata a tu compañero, la misma ronda es 1v2 aca y 1v1 en tu tabla; y si vos remontas un 1v3, es 1v3 en la tuya y 1v1 aca. En la base de arriba pasa. Arreglo sugerido: «casi
  siempre son rondas distintas; las que terminan mano a mano cuentan en las dos, cada una con su situación». No frena: ningun numero cambia. Lo puede ajustar quien entregue.
- `verificar.sh`: VERDE 18b0594be (1746 tests backend, 650 vitest, 220 e2e). Despues solo cambio esta ficha.

Skills del repo: verification-before-completion.
OMC: plan=— · revisión=1 hallazgo LOW (pasada propia de los dos ejes, sin subagentes) · verificación=—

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

## Para el humano

(nada)
