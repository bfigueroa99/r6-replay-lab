# 109. Quien te venga

estado: aprobado
candado: -
rama: claude/equipo-dev/109-quien-te-venga
tipo: funcionalidad
epica: escuadra
area: fullstack
prioridad: 3
fuente: ALCANCE.md C14 (primer tramo de C2 mirado desde ti)
archivos: backend/replays/models.py, backend/replays/migrations/0007_roundplayer_avenged_me.py, backend/replays/analytics/metrics.py (annotate_trades traded_by, quien_te_venga), backend/replays/ingest.py (_import_round), backend/replays/recompute.py, backend/replays/management/commands/recompute.py (help), backend/replays/analytics/aggregates.py (teammate_synergy), backend/replays/management/commands/seed_demo.py, backend/tests/test_quien_te_venga.py, backend/tests/test_seed_demo.py, frontend/src/quienTeVenga.js, frontend/src/quienTeVenga.test.js, frontend/src/pages/Teammates.jsx, frontend/e2e/humo.spec.js, docs/metricas.md
turnos: po 20261112T1127Z-cT8M5Vz, arquitecto 20261112T1603Z-cor3JBP, dev 20261221T2046Z-crmpqE6, revisor 20261222T0123Z-ciYoKui, qa 20261222T0210Z-c94dc9R

## PR

## Que gana quien usa la app

En Compañeros, por compañero habitual: cuantas de tus muertes vengo (mato a
tu asesino dentro de la ventana de trade) y cuantas veces estaba vivo y no lo
hizo. Dice con quien tus muertes no salen gratis, que el winrate por
compañero no separa.

## Criterios de aceptacion

- [ ] `/api/teammates/` devuelve por compañero (las mismas filas y muestra
      minima que `synergy`): `avenged` (tus muertes donde el fue quien mato
      a tu asesino dentro de `TRADE_WINDOW_SECONDS`), `alive_not_avenged`
      (tus muertes sin trade suyo con el vivo en ese momento) y la tasa.
      Test con una ronda armada: el compañero mata a tu asesino a 2 s cuenta
      `avenged`; a 5 s, con ventana 3, cuenta `alive_not_avenged`.
- [ ] Un compañero ya muerto cuando caiste no suma en ninguna columna; un
      trade hecho por otro compañero no le suma a el. Test.
- [ ] Usa la misma ventana que `was_traded` y no la duplica: cambiar
      `TRADE_WINDOW_SECONDS` y correr `recompute` mueve los dos numeros
      igual (test con `self.settings`, como `test_recompute`).
- [ ] La columna o tabla se ve en Compañeros; sin datos, un texto vacio y no
      un error. El e2e de humo pasa por Compañeros con la consola limpia.
- [ ] Fila nueva en `docs/metricas.md` ("Quien te venga").

## Fuera de alcance

- La matriz de trades de todo el equipo (C2).
- Tiempo de refrag (C6) y quien te venga a ti como rival (D*).

## Diseno

(arquitecto 20261112T1603Z-cor3JBP) Filtros duros: pasa (usa Kill, Death y
PlayerLeave del feed, `team_of` y la ventana de trade que ya existen; sin red,
sin dependencias, sin POST). Toca migracion y `recompute`: plan por consenso
en modo deliberado, 2 rondas (ronda 1: critic ITERATE, 3 MAJOR; ronda 2:
critic APPROVE, architect sin bloqueantes).

**Implementar despues de que #79 se mergee**: la migracion es
`0007_roundplayer_avenged_me` sobre `0006_match_excluded`, que solo existe en
la rama de la 79. Si al implementar otra ficha ya mergeo una 0007, renumerar a
0008 y rehacer `dependencies`.

Bloqueo: migracion 0007 sobre 0006_match_excluded; Implementar despues de que #79 se mergee (estado.sh frena la ficha hasta entonces).
Objetivo: en Companeros, por companero habitual (mismas filas y muestra minima que synergy): cuantas de tus muertes vengo, cuantas estaba vivo y no, y la tasa. Misma ventana y regla que was_traded.
RALPLAN-DR: principios: una regla de trade (annotate_trades); calcular al importar; recompute rehace lo que depende de la ventana; sin deps ni tocar firma de analyse_round; seed deterministico. Drivers: no duplicar ventana; /api/teammates/ barato; migracion y recompute seguros. Opciones: A (elegida) dos booleanos en fila del companero avenged_me, alive_not_avenged_me con Count(filter); B avenged_by en tu fila + vivo al consultar (viola a medias); C todo al consultar (viola, duplica ventana).
Regla (en metricas.md): tu muerte = primer Kill (orden del feed) con victima vos. Solo cuenta si su autor es rival segun team_of; Death sin autor, teamkill, autor fuera de team_of o sin Kill tuyo: nadie suma. Vivo = companero (mismo team_of, distinto de vos) sin Kill como victima, Death ni PlayerLeave en posicion anterior a tu muerte. Si ese Kill tiene traded_by y es un companero vivo, suma avenged_me; los demas vivos alive_not_avenged_me. El que tambien mato a tu asesino pero sin el trade (break de annotate_trades asigna el primer vengador) queda alive_not; documentado. Diferencia con was_traded (que vale con cualquier Kill tuyo tradeado, incluido teamkill vengado) documentada. Tasa avenged/(avenged+alive_not), null si 0.
Pasos:
1 metrics.py: annotate_trades resetea e["traded_by"]="" con traded y al marcar pone e["traded_by"]=later["actor"]. Funcion pura quien_te_venga(eventos, team_of, yo) -> {nick: "avenged"|"alive_not"}; lee kind, actor, target, traded_by con .get; orden = posicion en la lista (llamadores ordenan por order). Docstring "Unica implementacion: import, recompute y la migracion 0007; su firma no cambia". analyse_round no se toca.
2 ingest.py _import_round: despues del loop de jugadores y antes del bulk_create: yo = username del RoundPlayer is_me (si no hay, {}); team_of = {p["username"]: p.get("teamIndex",0) for p in round_data["players"]}; quien_te_venga(analysis["events"], team_of, yo) (eventos ya traen traded_by porque kill_events son los mismos dicts); fija los booleanos.
3 recompute.py: planos agrega clock y traded; kill_events = [p for p in planos if kind==KILL] (mismos dicts); claves inicializadas en False en metrics para todos; tras annotate_trades yo = jugador is_me (o None -> nada), quien_te_venga(planos, team_of, yo); CAMPOS suma las dos columnas; docstring y help de recompute.
4 models.py RoundPlayer: avenged_me, alive_not_avenged_me BooleanField(default=False). migrations/0007_roundplayer_avenged_me.py: AddField x2 + RunPython(llenar, noop): solo rondas is_me=True died=True, salta rondas sin jugadores; eventos values_list por order. traded_by se reconstruye desde Event sin llamar a annotate_trades: si tu Kill tiene traded=True, traded_by = autor del primer Kill posterior de un companero sobre tu asesino. Por que: como la 0004, copia la marca que sostiene el was_traded visible (ventana del import o ultimo recompute) en vez de recalcular con la vigente. Con relojes no monotonos el vengador puede diferir; recompute corrige. Luego quien_te_venga y bulk_update en lotes de 200.
5 aggregates.teammate_synergy suma avenged=Count(filter avenged_me), alive_not_avenged=Count(filter alive_not_avenged_me), avenge_rate=_pct(...) o None. Vista sin cambios.
6 seed_demo.py llena columnas sin eventos (convencion was_traded): si murio, companero vivo = not died o death_elapsed > muerte; si tradeado el primer vivo por indice avenged, resto alive_not; si no, todos los vivos alive_not. Toda ronda tradeada (indice%12 en {4,8}) tiene un vivo. Numeros del e2e se calculan con seed_demo real en base temporal. Nota en metricas.md: recompute sobre el seed deja avenged en 0 (igual que was_traded). Frontend: frontend/src/quienTeVenga.js filasQuienTeVenga(synergy) filtra avenged+alive_not>0, ordena por tasa desc y nick; quienTeVenga.test.js; Panel "Quién te venga" debajo de Sinergia en Teammates.jsx con el mismo minRounds; columnas Compañero, Vengó, Vivo y no vengó, %; vacio "Ningún compañero estaba vivo cuando caíste con estos filtros."; npm run build. metricas.md fila con la regla. e2e humo.spec.js "Compañeros muestra quién te venga" junto a Companeros (687-724).
Tests unit test_quien_te_venga.py: vengar_a_los_2_segundos_suma_vengo; 5_segundos_con_ventana_3_cuenta_vivo_y_no_vengo; companero_ya_muerto_no_suma_nada; companero_que_se_fue_antes_no_cuenta_vivo; el_trade_de_otro_companero_deja_al_resto_vivo_y_no_vengo; el_que_tambien_mato_pero_sin_el_trade_queda_vivo_y_no_vengo; sin_muerte_tuya_nadie_suma; muerte_sin_autor_nadie_suma; teamkill_nadie_suma; traded_by_es_el_autor_del_kill_vengador; traded_by_se_resetea_al_achicar_la_ventana. Integracion: api_companeros_trae_vengo_y_tasa; tasa_nula_sin_muertes_con_companeros_vivos; cambiar_la_ventana_y_recompute_mueve_vengo_igual_que_was_traded; import_y_recompute_dan_lo_mismo; recompute_llena_lo_importado; migracion_0007_reconstruye_desde_event_sin_recalcular_ventana; migracion_0007_no_se_cae_con_ronda_sin_jugadores_ni_eventos. Seed: vengo_del_seed_suma_lo_mismo_que_tus_rondas_tradeadas. Vitest.
Pre-mortem: 1 ventana vigente distinta a la del import (0007 copia Event.traded; recompute rehace ambas; test de migracion con ventana cambiada). 2 migracion lenta o rota (filtros, .get, lotes, test ronda rota). 3 seed rompe e2e (solo columnas nuevas; check completo).
Puede romperse: KeyError en recompute sin claves; planos y kill_events dejan de ser los mismos dicts -> traded_by se pierde; e2e de Companeros que cuentan paneles por posicion (687-797).
Preguntas al humano (no bloqueantes): teamkill vengado o muerte sin autor, contar? (hoy no); el que mato a tu asesino sin el trade cuenta como no vengo?

Ajustes del consenso para el Dev (MINOR de la ronda 2):
1. Docstring de la 0007: congela firma y semantica de `quien_te_venga`; si la
   regla cambia, se corrige con `recompute`, nunca editando la 0007 (precedente
   0005). El vengador se reconstruye por posicion, sin reloj: equivale a
   `annotate_trades` porque un asesino muere una sola vez; test de la
   migracion con un reloj no monotono que documente la diferencia.
2. El caso del `break` (otro compañero tambien mata a tu asesino sin el trade)
   es casi teorico: el test se mantiene, `metricas.md` no lo presenta como
   frecuente.
3. `planos` y `kill_events` de `recompute.py` salen los dos de `eventos` ya
   ordenado por `order` (recompute.py:63), para no romper el
   `zip(strict=True)`.
4. Tasa nula se muestra "—" en la columna %, como los demas paneles.
5. El e2e ubica el panel con `section.panel` + heading "Quién te venga", no
   por posicion (no romper los `nth()` de las tablas de clutch).
6. `test_vengo_del_seed_suma_lo_mismo_que_tus_rondas_tradeadas` afirma el
   total exacto, no solo > 0.
7. Test de la migracion llamando a `llenar` directo, como
   `tests/test_aperturas_trade.py:220`.

**Verificacion manual (y `## Verificar en el PC` de QA).** `manage.py backup`,
`migrate` (0007), `recompute --dry-run` (las filas que cambian por las dos
columnas nuevas solo si cambiaste la ventana), `recompute`; en Compañeros, el
panel con tasas creibles (no 0 % ni 100 % en todos).

Skills: no aplica (tabla en una pagina existente y migracion con precedentes 0004 y 0005).
OMC: plan=APPROVE (2 rondas) · revisión=— · verificación=—

## Para el humano

Preguntas no bloqueantes (variante conservadora en el diseno): (1) una muerte
tuya por teamkill vengado o sin autor, ¿deberia contar? Hoy no suma a nadie.
(2) El compañero que mato a tu asesino pero se quedo sin el trade (otro lo
mato antes en la ventana), ¿es "no vengó"? Hoy si.

## Implementacion

(dev 20261221T2046Z-crmpqE6, sobre dev 8bbdb0c, con la 79 ya mergeada: la
migracion queda 0007 sobre 0006_match_excluded)

Quedo el diseno completo (pasos 1 a 6, frontend y docs). Backend con un
subagente y frontend en el lider, en paralelo (archivos sin cruce).

- `metrics.py`: `annotate_trades` pone y resetea `traded_by`; funcion pura
  `quien_te_venga(eventos, team_of, yo)`, unica implementacion para import,
  recompute y la 0007. `analyse_round` sin cambios.
- `ingest.py` y `recompute.py`: fijan `avenged_me` y `alive_not_avenged_me`;
  en recompute `planos` y `kill_events` salen de los mismos dicts ordenados
  por `order` (el `zip(strict=True)` sigue). `CAMPOS` y el help de
  `recompute` suman las dos columnas.
- `models.py` + `0007_roundplayer_avenged_me.py`: AddField x2 y `llenar`
  (copia `Event.traded`, vengador por posicion, lotes de 200; docstring que
  congela la regla y remite a `recompute`).
- `aggregates.teammate_synergy`: `avenged`, `alive_not_avenged` y
  `avenge_rate` (`_pct`, nula sin muertes). El CSV "companeros" las trae.
- `seed_demo.py`: llena las columnas sin eventos (paso 6). Sobre el seed:
  avenged 13 (= tus rondas tradeadas), alive_not 266; en Companeros con
  muestra 10: Nico 6/81 (7 %), Seba 7/113 (6 %), Chamo 0/72 (Chamo cae a
  los 60 s en todas las tradeadas).
- Frontend: `quienTeVenga.js` (`filasQuienTeVenga`) + vitest; panel "Quién
  te venga" debajo de Sinergia en `Teammates.jsx` (Compañero, Vengó, Vivo y
  no vengó, %; tasa nula "—"); e2e "Compañeros muestra quién te venga" con
  `section.panel` + heading.
- `docs/metricas.md`: fila "Quien te venga" en Trades, con la nota de que
  `recompute` sobre el seed deja Vengo en 0 (como Muerte tradeada).

Desvios: (1) la "muerte tuya" es el primer `Kill` con victima vos aunque
antes haya un `Death` sin autor; (2) el fixture de
`test_recompute.ComandoTests` suma la marca que el import de hoy deja (el
amigo que mata a los 6 s con ventana 3 queda "vivo y no vengo"); (3) el test
de reloj no monotono necesita dos `Kill` sobre tu asesino para que la 0007 y
`annotate_trades` difieran.

TDD: `tests.test_quien_te_venga` en rojo primero (`ImportError` de
`quien_te_venga`; con un stub, 21 tests: failures=5, errors=8, p. ej.
`KeyError: 'traded_by'`, `KeyError: 'avenged'`); seed sin llenar `0 != 13`;
vitest en rojo (`Failed to load url ./quienTeVenga.js`).

Revision ciega (eje de estandares, `revision.md`, fallback del agente
`omc-code-reviewer`): aprobar, 5 LOW. Corregidos: comentarios con ñ,
linea en blanco al final de `metrics.py`, guarda muerta de la 0007 (con un
test nuevo de migracion con muerte sin autor y teamkill). Sin corregir, a
proposito: nicks repetidos en la misma ronda cuentan doble (lo mismo que
`rounds` hoy) y la 0007 importa la funcion viva (precedente 0005); N+1 de la
0007 (2 consultas por ronda tuya en que moriste): una vez, al migrar.

Verificacion: `verificar.sh` VERDE 601482ffe en 228s (1467 tests backend,
472 vitest, 125 e2e).

Skills: no aplica (migracion con precedentes 0004 y 0005; tabla en pagina existente).
Skills del repo: test-driven-development (rojo visto en Django y vitest), testing-strategy (regla pura en unit, ventana y recompute en integracion, seed fijado en test_seed_demo, panel en e2e), verification-before-completion (verde a la vista en este turno).
OMC: plan=APPROVE (2 rondas) · revisión=5 LOW (3 arreglados) · verificación=—

## Verificar en el PC

`manage.py backup`, `manage.py migrate` (0007_roundplayer_avenged_me),
`manage.py recompute --dry-run` (solo cambian filas si cambiaste la ventana),
`manage.py recompute`; en Compañeros, "Quién te venga" con tasas creibles (no
0 % ni 100 % en todos).


## Revision 2026-12-22 sobre c667d6b

(revisor 20261222T0123Z-ciYoKui; la rama con `origin/dev` c6a94dd fusionado, sin conflicto)

Veredicto: aprobar -> `revisado`.

Partida en verde: `verificar.sh` VERDE c667d6bb1 en 256s (check.sh completo: lint, tests,
build y e2e).

Revision a ciegas sobre `git diff origin/dev...HEAD -- . ':(exclude)docs/backlog'` (16 archivos,
+679/-24), en tres ejes (el tipo `omc-code-reviewer` no existe en la sesion: subagentes con su
archivo de agente). Estandares: aprobar, 3 LOW. Intencion (contra Que gana, Criterios y Fuera de
alcance): aprobar, 2 LOW. Seguridad (`omc-security-reviewer`, por `ingest.py` y la migracion):
sin hallazgos. Los subagentes corrieron `test_quien_te_venga`, `test_recompute` y
`test_seed_demo` (74 OK) y `makemigrations --check` (sin cambios).

Confirmados por el lider (leidos en el codigo), todos LOW, ninguno bloquea:
- [test] `backend/tests/test_quien_te_venga.py:162`:
  `test_la_sinergia_trae_las_mismas_filas_y_muestra_minima` solo afirma `[]` con `min_rounds=2`;
  no compara las filas. Arreglo: con `min_rounds=1`, afirmar los mismos `player_id`, `rounds` y
  `winrate` que sin las columnas nuevas.
- [formato] `frontend/src/pages/Teammates.jsx:152`: el hint dice "Mismos compañeros y muestra
  mínima que Sinergia", pero `filasQuienTeVenga` (`quienTeVenga.js:9`) saca a los que suman 0/0:
  el panel puede tener menos filas. Arreglo: decirlo en el hint.
- [test] `Teammates.jsx:150-172`: el texto vacio del criterio 4 no lo ejercita ningun test (solo
  `filasQuienTeVenga(undefined)`). Arreglo: un paso e2e con un filtro sin rondas.
- [bug] `migrations/0007_roundplayer_avenged_me.py:45`: solo recorre tus filas con `died=True`;
  import y `recompute` miran el `Kill` sobre ti. Hoy `analyse_round` pone `died` desde el feed,
  asi que no se da, y `recompute` lo cubre. Arreglo: anotarlo en el docstring.
- [perf] `0007:51-57`: dos consultas por ronda tuya en que moriste; ya lo anoto el Dev, corre una
  vez al migrar.

Ficha:
1. Columnas `avenged`, `alive_not_avenged` y la tasa en `synergy`, con su muestra minima; 2 s
   cuenta, 5 s con ventana 3 no: `QuienTeVengaTests`, `ApiTests`. Cubierto (ver LOW 1).
2. Compañero ya muerto y trade de otro no suman: tests propios. Cubierto.
3. Misma ventana que `was_traded`, sin duplicarla: `VentanaTests` con `self.settings` y
   `recompute` a 3, 1 y 10. Cubierto.
4. Panel en Compañeros y e2e de humo con consola limpia: cubierto; el texto vacio, por lectura.
5. Fila "Quien te venga" en `docs/metricas.md`. Cubierto.

`archivos:` y desvios explicados en Implementacion. Identificadores sin tildes, UI con tildes; sin
`print` ni `console.log`.

Skills: no aplica.
Skills del repo: omc (receta 2: estandares, intencion y seguridad a ciegas; 5 LOW confirmados), verification-before-completion (verde a la vista en este turno).
OMC: plan=— · revisión=5 LOW (0 arreglados, confirmados) · verificación=—

## QA 2026-12-22 sobre 96b9f71

(qa 20261222T0210Z-c94dc9R; la rama al dia con `origin/dev`)

Veredicto: todos los criterios con evidencia -> `aprobado`.

- Puerta: `git show origin/dev:scripts/equipo-dev/verificar.sh | bash -s --`
  -> `VERDE 96b9f71b6 en 197s: 1482 tests backend, 476 vitest, 126 e2e` (salida 0).
- Migracion: base con el codigo y el esquema de `origin/dev` (`migrate` hasta 0006, `seed_demo`),
  despues `migrate` con la rama -> `Applying replays.0007_roundplayer_avenged_me... OK`;
  `recompute --dry-run` -> 981 filas cambiarian, la misma cifra que da sobre un seed de dev puro
  (artefacto del seed, no de la 109); `recompute`; segundo `--dry-run` -> `Nada que recalcular
  con ventana de 3s: las 203 rondas ya estan al dia`.
- API sobre `seed_demo` (`runserver 127.0.0.1:8109`): `/api/teammates/` `synergy` da jugador 3
  `7/113` (5.8), jugador 4 `6/81` (6.9), jugador 2 `0/72` (0.0). Recalculado a mano contando
  `RoundPlayer.avenged_me` y `alive_not_avenged_me` por compañero: 7/113, 6/81, 0/72;
  7/120 = 5.83 y 6/87 = 6.90.
- Bordes: `?until=foo`, `?since=2099-01-01`, `?map=`, `?map=Nada`, `?min_rounds=-1` -> 200; con
  `since=2099` `synergy` vacio.
- Pantalla (Playwright, `/companeros`): panel «Quién te venga» con Compañero, Vengó, Vivo y no
  vengó y %, 3 filas, cabeceras con `<button>` ordenable; consola 0 errores. Sin datos
  (`?since=2099-01-01`): «Ninguna ronda con estos filtros. Cambia alguno o usa Limpiar.», sin error.
- Accesibilidad (skill `accessibility-review`): contraste minimo del panel 5.71:1; orden por teclado
  con botones nativos. Sin Critical ni Major en lo agregado. Los `<th>` sin `scope` son de
  `DataTable`, de antes de la ficha.
- Chunk inicial: 200.38 kB en dev -> 200.50 kB (+0.06 %).
- Mutacion: sacar `nick not in afuera` en `quien_te_venga` tumba 2 tests; contar teamkills
  (sin `asesino == equipo`) tumba 2; `>= 0` en `filasQuienTeVenga` tumba 1 vitest. Restaurado.
- `validate-data` sobre «Quién te venga»: la tasa es `avenged / (avenged + alive_not_avenged)`,
  nula sin muertes contadas, y la tabla muestra los dos conteos al lado (la `n` esta a la vista).
- No evaluado: la 0007 y `recompute` sobre la base real (ver «Verificar en el PC»).

Skills del repo: accessibility-review (contraste medido y teclado: 0 hallazgos en lo agregado),
validate-data (tasa con su n; 3 valores recalculados a mano), verification-before-completion
(verde a la vista en este turno).
OMC: plan=— · revisión=— · verificación=PASS (omc-verifier: 5/5 VERIFIED; 1 LOW: el texto vacio del panel sin e2e; 1 MEDIA no evaluable: la 0007 sobre la base real)
