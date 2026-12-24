# 183. Volver a ver los 1vX que se te escaparon

estado: disenado
candado: -
rama: -
tipo: funcionalidad
epica: rivales
area: fullstack
prioridad: 3
fuente: ALCANCE.md D23, dejada en el Fuera de alcance de la 172
archivos: backend/replays/analytics/aggregates.py, backend/tests/test_buscador_rondas.py, frontend/src/buscadorRondas.js, frontend/src/buscadorRondas.test.js, frontend/src/clutchRival.js, frontend/src/clutchRival.test.js, frontend/src/components/ClutchRival.jsx, frontend/e2e/clutch-rival.spec.js, docs/metricas.md
turnos: po 20261224T0252Z-r6it48, arquitecto 20261224T2219Z-r6v01

## PR

## Que gana quien usa la app

La 172 dice cuantas veces un rival quedo solo y gano igual, pero no lleva a ninguna de esas rondas. Con un tipo mas en el buscador de Rondas se abren una por una: son las
rondas casi ganadas, las mas utiles de revisar con el equipo.

## Criterios de aceptacion

Implementar despues de #172 (el numero sale de su panel).

- [ ] En Rondas, un tipo mas: «Un rival te ganó el 1vX». Trae las rondas tuyas perdidas en que un jugador del otro equipo quedo como unico vivo del suyo contra al menos uno de los tuyos. Test con
      una que perdieron, una que ganaron y una sin ganador: solo sale la primera.
- [ ] El equipo se compara fila a fila en esa ronda, como en la 172: un clutch de un compañero no cuenta como rival. Test con tu fila en el equipo 0 y en el 1.
- [ ] Con los mismos filtros, el total del buscador es el «Se te escaparon» del Total del panel de Duelos. Test que compara los dos.
- [ ] El panel de Duelos enlaza a esas rondas con los filtros de la barra; sin ninguna escapada no hay enlace. e2e.
- [ ] Una partida excluida no entra, y buscar por este tipo no agrega consultas por fila. Test.
- [ ] El tipo funciona con lo que ya hace el buscador: recorrer las rondas encontradas (168) y bajar el CSV de todas (170).

## Fuera de alcance

- Los 1vX rivales que tu equipo si cerro.
- Filtrar por un rival o por un tramo (1v1, 1v2, 1v3+).
- Buscar por dos condiciones a la vez (idea F33).

## Notas del PO

- Verificado en dev f1d7104c: `TIPOS_DE_RONDA` (`aggregates.py`) son `Q` sobre tu fila; este tipo mira filas de otros en la misma ronda, asi que necesita un `Exists`. Decidir si el diccionario
  admite las dos formas o si el caso va aparte.
- En una ronda hay a lo mas un ultimo vivo del otro equipo: contar rondas y contar intentos da lo mismo.

## Diseno

(arquitecto 20261224T2219Z-r6v01, sobre dev e233e4e6) Implementar despues de #173, #180 y #181: las tres tienen abierto `aggregates.py`. La #172 ya esta en dev. Filtros duros: pasa (sin migracion, red,
POST ni numeros nuevos: la cuenta es la de la 172). Una forma obvia.

**Backend** (`aggregates.py`). `TIPOS_DE_RONDA` admite las dos formas: `Q(Exists(...))` es un `Q` como los otros, asi que `find_rounds` no cambia. Entra una clave mas, al final:
- `"rival-1vx"`: `Q(round__my_team_won=False) & Q(Exists(<fila de otro en la misma ronda>))`. La fila: `round_id=OuterRef("round_id")`, `is_me=False`, `clutch_vs__gt=0`, y
  `.exclude(team_index=OuterRef("team_index"))`. El equipo se compara con tu fila de esa ronda, no con `Match.my_team_index`.
- Es la misma condicion de `escaped` en `rival_clutches`, escrita desde tu fila. No se comparte codigo (una correlaciona desde el rival y la otra desde ti); un test las ata.
- El comentario del diccionario dice hoy «cada uno sobre tu fila»: ajustarlo.

**Spike** (base de `seed_demo` con un rival solo al azar en el 60 % de las rondas): 1044 combinaciones de lado, mapa y operador, 0 diferencias entre `find_rounds("rival-1vx").total` y
`rival_clutches().total.escaped`; 3 consultas con limite 1 y con limite 50.

**Frontend.**
- `buscadorRondas.js`: `{ value: 'rival-1vx', label: 'Un rival te ganó el 1vX' }` al final de `TIPOS`, y la clave en `RESULTADO_FIJO` (siempre son perdidas: un winrate de 0 % no dice nada). El
  recorrido (168) y el CSV de todas (170) leen `TIPOS`: no se tocan.
- `ClutchRival.jsx`: con `data.total.escaped > 0`, debajo de la tabla de tramos, `<Link to={conFiltros(rutaDeTipo('rival-1vx'), filters)}>`: «Ver la ronda que se te escapó» o «Ver las N rondas que se
  te escaparon». Va ahi y no por fila: el buscador no filtra por rival ni por tramo. Con 0 no se pinta. El texto sale de `textoVerEscapadas(n)` en `clutchRival.js`.

**Tests (testing-strategy: la regla en Django, el texto en vitest, el enlace en e2e).**
- `test_buscador_rondas.py`: `test_rival_1vx_trae_solo_las_que_perdiste` (perdida, ganada y sin ganador: sale la primera), `test_el_clutch_de_un_companero_no_cuenta_como_rival` (`subTest` con tu fila
  en el equipo 0 y en el 1), `test_el_total_es_el_se_te_escaparon_de_duelos` (`subTest` sin filtros y con lado, mapa y operador), `test_una_excluida_no_entra`,
  `test_rival_1vx_no_suma_consultas` (las mismas con 1 y con 10 rondas).
- vitest: `textoVerEscapadas` con 1 y con 7; `muestraWinrate('rival-1vx', '')` es falso.
- e2e en `clutch-rival.spec.js`: en `seed_demo` ningun rival tiene `clutch_vs`, asi que se amplia la prueba que ya intercepta la ruta: el enlace lleva el `side` de la barra y abre el buscador con ese
  tipo elegido; con `escaped: 0` no hay enlace. Consola limpia.

**`docs/metricas.md`**: la fila **Buscador de rondas** suma el tipo, con «el *Se te escaparon* de Duelos».

**Orden:** tests de Django en rojo -> la clave -> vitest -> frontend -> e2e -> `metricas.md`.

**Puede romperse:** un test que cuente los tipos del buscador. La base importada antes de la 171 conserva el `clutch_vs` viejo hasta el `recompute`: el panel y el buscador lo leen igual, no se separan.

**Verificacion manual:** en Duelos, «Se te escaparon» del Total y el total de Rondas tras apretar el enlace son el mismo numero.

Skills: no aplica. Skills del repo: testing-strategy (arriba). OMC: plan=— (chica y de una forma obvia) · revisión=— · verificación=—

## Implementacion

## Revision

## QA

## Pendiente

## Para el humano

(nada)
