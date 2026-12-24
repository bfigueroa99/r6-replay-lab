# 167. A cuantos compañeros vengas

estado: aprobado
candado: release 2026-12-24T02:10Z
rama: claude/equipo-dev/167-a-cuantos-companeros-vengas
tipo: funcionalidad
epica: escuadra
area: fullstack
prioridad: 3
fuente: ALCANCE.md C9 ([Refrag, rating explicado](https://refrag.gg/blog/refrag-rating-explained/))
archivos: backend/replays/analytics/metrics.py, backend/replays/analytics/aggregates.py, backend/replays/views.py, backend/tests/test_a_quien_vengas.py, frontend/src/aQuienVengas.js, frontend/src/aQuienVengas.test.js, frontend/src/components/AQuienVengas.jsx, frontend/src/pages/Teammates.jsx, frontend/e2e/a-quien-vengas.spec.js, docs/metricas.md
turnos: po 20261223T2121Z-r6it20, arquitecto 20261223T2302Z-r6it29, arquitecto 20261224T0014Z-r6it33 (revalida), dev 20261224T0034Z-r6it36, revisor 20261224T0103Z-r6it37, qa 20261224T0150Z-r6it42

## PR

## Que gana quien usa la app

De las veces que un rival mato a un compañero contigo vivo, en cuantas lo vengaste tu, en cuantas lo hizo otro y en cuantas
nadie, por lado. Hoy ves cuantos trades hiciste, pero no cuantos dejaste pasar; y «Quién te venga» solo mira tus muertes.

## Criterios de aceptacion

- [x] Oportunidad = un rival mata a un compañero tuyo mientras tu sigues vivo y no te fuiste. Se parte en tres que suman el
      total: *la vengaste tú*, *la vengó otro* y *nadie*, dentro de la ventana de trade configurada (el borde cuenta, como en
      *Muerte tradeada*). Test con una de cada una.
- [x] No es oportunidad un teamkill, una muerte sin autor, ni la baja de un compañero cuando tu ya habias caido o te habias ido.
      Test de los tres.
- [x] Si el rival mato a dos compañeros y lo matas a tiempo, son dos oportunidades vengadas y un solo *Trade kill*: la fila de
      `docs/metricas.md` lo dice y un test lo fija.
- [x] Por lado y total, con los filtros globales; una partida excluida no cuenta. Test.
- [x] Panel en Compañeros junto a la tabla de «Quién te venga», con el `n` a la vista y aviso de muestra chica; sin
      oportunidades, una nota. e2e con consola limpia.
- [x] Fila en `docs/metricas.md`: la oportunidad es de tiempo, no de distancia. El `.rec` no trae posiciones, asi que no
      vengar no siempre es culpa tuya, y el panel tambien lo dice.

## Fuera de alcance

- Partirlo por compañero (idea C23) o por operador.
- La matriz de trades del equipo (idea C2) y el tiempo que tarda el refrag (idea C6).
- Cambiar *Trade kills* o el rating.

## Notas del PO

- Verificado en dev c0a4d7e9: `trade_kills` no tiene denominador en ninguna pantalla; la 109 guarda quien te vengo
  (`avenged_me`), que es la pregunta inversa.
- `annotate_trades` (`metrics.py`) ya marca `traded_by` en cada baja al importar, pero no lo guarda. Calcularlo al consultar
  sobre el feed, como `death_state`, evita migracion y `recompute`; lo decide el Arquitecto.
- Los eventos de `seed_demo` no tienen por que traer las tres clases: mirarlo antes de escribir el e2e.

## Diseno

(arquitecto 20261223T2302Z-r6it29, sobre dev 4d4ed48d) Se puede tomar ya: la 160 y la 165 estan en dev. Filtros duros: pasa
(GET local, sin migracion, `recompute`, red ni dependencias). Una forma obvia, la de *Quién te venga*. La regla se probo en un spike.

**Premisas revisadas.**
1. *Se calcula al consultar, sobre el feed*, como `death_state`: tres consultas, 8 ms con las 203 rondas de `seed_demo`.
2. *No se vuelve a aplicar la ventana.* `Event.traded` ya guarda si esa baja fue vengada, con la ventana del import o del ultimo `recompute`. Si el
   panel aplicara la de Ajustes al consultar, cambiarla moveria este panel y no *Muerte tradeada* ni *Quién te venga*, que estan en la misma
   pagina. El vengador es el autor del primer `Kill` posterior de un compañero sobre ese rival: la regla de la migracion 0007.
3. *`seed_demo` no tiene ninguna baja de un compañero en el feed*: el panel sale con su nota. No se toca el seed (moveria duelos y
   narrativa); la tabla se prueba en el e2e con la respuesta armada a mano.

**Regla** (va a `metricas.md`). Se recorre el feed de la ronda por `order`. Oportunidad: un `Kill` con autor rival y victima de tu equipo que no
eres tu, mientras tu no saliste. Salir es ser victima de un `Kill`, o tener un `Death` o un `PlayerLeave`. Teamkill, `Death`, autor sin fila o
victima sin fila: no hay oportunidad. Cada una va a un solo grupo: *tú* o *otro* segun el vengador, y *nadie* con `traded` falso. Si caes
despues de esa baja y antes de que cierre la ventana, sigue siendo oportunidad. Tus rondas filtradas, con lado; una ronda sin ganador cuenta: aca no
hay winrate. Total = Ataque + Defensa, sumando conteos.

**Numeros (statistical-analysis).** Dos tasas sobre **todas** las oportunidades: *La vengaste tú* y *Nadie*. No sobre «tú + nadie»: que la vengue otro
no es fallo tuyo, y sacarlo del denominador subiria tu tasa cuando juegas con gente que venga. Aviso con `*` bajo 30 oportunidades de la fila, el
minimo de *Trades*: con una tasa real de 20 % son ±7 puntos. Dos bajas del mismo rival en una ronda no son independientes, asi que el error real
es algo mayor. Sin color ni veredicto; no hace falta calibrar.

**Cuadre con *Trade kills*.** No suman lo mismo, y la fila lo dice: dos compañeros vengados con una baja son 2 oportunidades y 1 *Trade kill*; vengar a
un compañero que mato otro compañero es *Trade kill* y no oportunidad; y una baja tuya despues de caer (trampa) vale para las dos si estabas
vivo cuando cayo el compañero.

**API.** `/api/teammates/` suma `avenge_chances`: `{"min_chances": 30, "rows": [{"side", "chances", "by_me", "by_other", "nobody", "by_me_pct",
"nobody_pct", "low"}]}`. `side`: `Attack`, `Defense`, `total`, en ese orden y solo los lados con oportunidades; sin ninguna, `rows` vacia. `low` es
`chances < 30`.

**Archivos:**
- `metrics.py`, debajo de `quien_te_venga`: `companeros_por_vengar(eventos, team_of, yo) -> list[str]` (`"me"`, `"other"`, `"nobody"`, una por
  oportunidad). Generica en la clave del jugador, como `estado_al_morir`: nick en los tests, `player_id` en el agregado.
- `aggregates.py`: `_equipos_y_feeds` suma `traded` a cada evento (los otros dos que la usan lo ignoran); debajo de `teammate_synergy`,
  `VENGAR_MIN_OPORTUNIDADES = 30` y `avenge_chances(**filters)`.
- `views.py`, `teammates`: la clave nueva. La ruta ya esta en `COMPARADAS` de `test_excluir_partida.py`.
- `aQuienVengas.js` + `.test.js`: `filasAQuienVengas(data)` (etiqueta «Ataque», «Defensa», «Total» y `orden`) y `hayPocas(filas)`.
- `components/AQuienVengas.jsx`, sin consulta propia: recibe `datos`. En `Teammates.jsx`, un import y una linea despues del panel «Quién te venga».
  Titulo «A cuántos vengas». Hint: «Cada vez que un rival mata a un compañero contigo vivo: si lo vengaste tú, otro o nadie, dentro de la
  ventana de trade. El replay no trae posiciones: no vengar puede ser que estabas lejos.» Columnas: Lado, Oportunidades, «La vengaste tú», «%
  tú», «La vengó otro», «Nadie», «% nadie»; los dos % con `*` atenuado (`muestra-chica`) si `low`. Al pie, si hay pocas: «* menos de 30
  oportunidades: puede ser varianza.» `csvName`: `a-cuantos-vengas`. Sin filas: «Ningún compañero cayó ante un rival contigo vivo con estos filtros.»
- `metricas.md`, `## Trades`, debajo de **Quién te venga**: **A cuántos vengas**, con la regla, que es una oportunidad de tiempo y no de distancia, y el
  cuadre con *Trade kills*; en `## Muestra minima`: «A cuántos vengas | 30 oportunidades (`VENGAR_MIN_OPORTUNIDADES`): no se oculta, se avisa con * |».

**Tests (testing-strategy: la regla en Django, textos en vitest, pantalla en e2e).** `test_a_quien_vengas.py`; los que dependen de la ventana pasan por
`recompute()`, que es quien llena `traded`:
- `test_una_de_cada_una` (a 3,0 s la vengas tu: el borde cuenta; a 1 s otro; a 4 s nadie) y que las tres sumen `chances`.
- `test_teamkill_y_muerte_sin_autor_no_son_oportunidad`, con un autor sin fila; `test_si_ya_caiste_o_te_fuiste_no_es_oportunidad` (`Kill`, `Death`
  y `PlayerLeave` tuyos).
- `test_dos_vengados_con_una_baja_son_un_trade_kill` (2 `by_me`, `trade_kills` 1); `test_caer_despues_no_borra_la_oportunidad`.
- `test_cambiar_la_ventana_se_aplica_con_recompute`: con la ventana cambiada y sin `recompute` no se mueve; despues si.
- `test_por_lado_y_total`, `test_filtro_de_lado_y_de_mapa`, `test_una_excluida_no_cuenta`, `test_29_avisan_y_30_no`, `test_consultas_constantes` (3).
- vitest: filas y etiquetas, sin datos, `hayPocas`.
- e2e `a-quien-vengas.spec.js`, consola limpia: con el seed, la nota y ninguna tabla; con `/api/teammates/` interceptado (la respuesta real mas
  `avenge_chances` con 40 y 12 oportunidades), las filas, el `*` solo donde toca y el pie.

**Ajustes** (arquitecto 20261224T0014Z-r6it33, sobre dev ac5dd981). El resto del diseno sigue valido: `_equipos_y_feeds` no cambio y `/api/teammates/` no gano claves.
Dos limites que la fila de `metricas.md` tiene que decir, porque los dos inflan *Nadie* sin que sea culpa tuya:
- *La ronda puede terminar antes que la ventana.* Si un compañero cae a menos de 3 s del final, la oportunidad cuenta y no hubo tiempo de vengarla. No se saca:
  `Event.traded` no distingue ese caso y *Muerte tradeada* tiene el mismo borde. Se dice.
- *Desde Y9S1 el `.rec` no trae el abandono* (`PlayerLeave`): si te fuiste, figuras vivo y las bajas de tus compañeros siguen sumando oportunidades. El caso
  `PlayerLeave` del test vale solo para replays anteriores.

El hint del panel no cambia: con el de las posiciones alcanza en pantalla.

**Orden:** tests de Django en rojo -> `metrics.py` -> agregado y vista -> vitest -> panel -> e2e -> `metricas.md`.

**Puede romperse:** el test que fije las consultas de `/api/teammates/`, si lo hay: sube en 3. Si el panel de al lado se busca en un e2e por «venga» sin
`exact`, encontrara dos.

**Verificacion manual:** en una partida propia, contar en el feed las bajas de compañeros antes de la tuya.

Skills: no aplica (tabla con precedente en el repo). De turno, data-visualization (skillsf99): cada tasa junto a su `n`, aviso que no depende
del color, y tabla en vez de barras apiladas porque lo que se lee son dos tasas y no la composicion.
Skills del repo: statistical-analysis (denominador, minimo y dependencia, arriba), testing-strategy (reparto de arriba).
OMC: plan=— · revisión=— · verificación=—

## Implementacion

(dev 20261224T0034Z-r6it36, sobre dev 3bcf0b63) Hecho como el diseno.

- **Regla:** `metrics.companeros_por_vengar`, debajo de `quien_te_venga`. **Agregado:** `aggregates.avenge_chances`, tres consultas;
  `_equipos_y_feeds` suma `traded`. **API:** `avenge_chances` en `/api/teammates/`. **Pantalla:** `AQuienVengas.jsx`, despues de «Quién te venga».
- **Tests vistos en rojo** con las dos funciones vacias (`manage.py test tests.test_a_quien_vengas`: 7 fallas y 9 errores de 20; los otros 4 esperan una
  lista vacia y son guardias). El de vitest fallo por el modulo que no existia.

| criterio | test |
|---|---|
| tres grupos que suman, borde de la ventana | `test_una_de_cada_una`, `test_tu_otro_o_nadie` |
| teamkill, sin autor, ya caido o ido | `test_teamkill_y_muerte_sin_autor_no_son_oportunidad`, `test_si_ya_caiste_o_te_fuiste_no_es_oportunidad` |
| dos vengados, un trade kill | `test_dos_vengados_con_una_baja_son_un_trade_kill` |
| lado, total, filtros, excluida | `test_por_lado_y_total`, `test_filtro_de_lado_y_de_mapa`, `test_una_excluida_no_cuenta` |
| panel, `n`, aviso y nota | `e2e/a-quien-vengas.spec.js` (dos pruebas, consola limpia), `test_29_avisan_y_30_no` |
| fila en `metricas.md` | **A cuántos vengas** en Trades y su fila en Muestra minima |

- **De mas:** la fila dice un tercer caso que infla *Nadie*: el rival ya habia caido cuando su trampa mato al compañero.
- **Comprobado aparte:** 40.000 rondas al azar contra una cuenta por fuerza bruta sobre el reloj, sin leer `traded`: 36.512 oportunidades, 0 diferencias.
  Cinco mutaciones de la regla (abandono, tu muerte, autor sin fila, vengador rival, `traded`), las cinco con un test que cae.
- **Mirado** en Chromium a 1280 y 375 px con la respuesta armada: sin desborde de pagina; en el movil la tabla se desplaza sola, como las demas.
- **Lo que no se probo:** ningun replay real. `seed_demo` no tiene ninguna baja de un compañero, asi que la tabla solo se vio con datos armados.
- `verificar.sh`: VERDE 5f2e2b8fc (1706 tests backend, 629 vitest, 204 e2e). Despues solo cambio esta ficha. Dev avanzo con la 170: se fusiona sin
  conflicto (`git merge-tree`), y esa union la corre el Revisor.

### Verificar en el PC

En Compañeros, elegir una partida propia corta y contar en el feed del detalle las bajas de compañeros antes de la tuya: tienen que ser las *Oportunidades*.

Skills: no aplica (tabla con precedente en el repo).
Skills del repo: test-driven-development (rojo antes del codigo), modern-web-guidance (busqueda hecha: solo `accessibility`, 0,42 de parecido; no se aplico
ninguna guia), ux-copy (textos del diseno, sin cambios), verification-before-completion.
OMC: plan=— · revisión=0 hallazgos (pasada propia, sin subagentes) · verificación=PASS (pasada propia)

## Revision

2026-12-24 sobre f481c1f8 (revisor 20261224T0103Z-r6it37), con dev e5d8a1bd adentro (la 170 y la 171). A ciegas primero, despues la ficha.

Sin hallazgos. Veredicto: aprobar.

- Oraculo aparte, escrito desde `metricas.md`, con el reloj y la ventana y sin leer `traded`: 60.000 feeds al azar (teamkills, suicidios, nicks sin fila,
  autor vacio, bajas repetidas, `Death` y `PlayerLeave`), 34.297 oportunidades (184 tuyas, 738 de otro), **0 diferencias**.
- Lo mismo por la base: 300 partidas de una ronda, una de cada diez excluida, `recompute` y `avenge_chances()`: conteos y % iguales por lado y en total.
- Mutaciones, todas con un test que cae: tu `Death` o tu abandono no cortan, tu muerte no corta, vengador rival, autor sin fila, feed sin `traded`, borde en 30.
- Limite de lo probado: relojes siempre hacia abajo. Con un reloj que sube, el vengador puede no ser el que marco `annotate_trades`; es la regla
  de la migracion 0007, ya aceptada.
- Criterios: los seis cubiertos por un test, el e2e o el texto. El diff no sale de `archivos:`; la fila de `metricas.md` y la de Muestra minima estan.
- `verificar.sh`: VERDE f481c1f83 (1712 tests backend, 638 vitest, 209 e2e). Despues solo cambio esta ficha.

Skills del repo: verification-before-completion.
OMC: plan=— · revisión=0 hallazgos (pasada propia de los dos ejes, sin subagentes) · verificación=—

## QA

2026-12-24 sobre cadd552f (qa 20261224T0150Z-r6it42), con la 161 y la 171 de dev adentro. Veredicto: aprobado.

40 partidas de 6 rondas al azar (teamkills, muertes sin autor, abandonos, bajas a 3,0 s justos) importadas con `manage.py import_replays` de verdad: solo se
reemplazo el lector del `.rec`. La respuesta de `/api/teammates/` se comparo entera con una cuenta aparte desde los segundos del feed.

| criterio | evidencia |
|---|---|
| tres grupos que suman | 318 = 20 tú + 19 otro + 279 nadie, igual que la cuenta aparte, y otra vez tras `recompute` (nada que recalcular) |
| que no es oportunidad | el azar trae los tres casos: 0 diferencias |
| espejo | las mismas partidas grabadas por cada uno de los cuatro compañeros: *Quién te venga* dice que los vengue 20 veces y que estaba vivo y no 298 = 318 |
| lado, filtros, excluida | ataque 171/9/8/154, defensa 147/11/11/125; mapa 156; sin la partida excluida 308; ventana de 8 s con `recompute`: 31 tú, 248 nadie |
| panel | Chromium a 1280, 375 y 320 px: la pagina no se corre, solo la tabla, que es una region enfocable y con nombre; consola limpia |

- A mano (validate-data): 9/171 = 5,3 %, 11/147 = 7,5 %, 20/318 = 6,3 % (sobre la suma, no el promedio de los lados); 279/318 = 87,7 %. Sin
  oportunidades no hay fila, asi que no hay division por cero. Listo para compartir.
- API: base vacia `rows: []`; `until=foo`, `since=foo`, `page=-1`, `min_rounds=-1`, `min_rounds=abc`, filtros vacios, lado y mapa que no existen, 200; POST
  405; seis rutas vecinas, 200; sin trazas. Sin migracion.
- Con 2.880 rondas y 19.716 eventos: 3 consultas y 138 ms, de 39 y 970 ms que tarda `/api/teammates/`.
- Accesibilidad: foco de 2 px en el boton y las siete columnas, Enter ordena y lo dice `aria-sort`, contraste minimo 5,71:1, botones de 28 px o mas.
  Critical 0, Major 0. Chunk inicial 206,69 kB, igual que en la 161. Con la API caida la pagina muestra su error y el panel no sale.
- Mutaciones del panel, tres: sin orden inicial y sin el pie de muestra chica caen; **sin el `csv` de «Lado» el archivo diria `Attack` y ninguna prueba lo
  veia**. Lo cubre ahora el e2e, visto en rojo con la mutacion.
- `verificar.sh`: VERDE cadd552f2 (1731 tests backend, 644 vitest, 213 e2e). Despues, solo el e2e del CSV (los dos del panel, en verde) y esta ficha.

Skills del repo: accessibility-review y validate-data (arriba), design-critique (sin hallazgos: las dos tasas van junto a su conteo y el aviso de las
posiciones se lee antes que la tabla), verification-before-completion. De turno, django-patterns (skillsf99): las consultas y su costo en una base grande.
OMC: plan=— · revisión=— · verificación=PASS (pasada propia, sin subagente)

## Para el humano

(nada)
