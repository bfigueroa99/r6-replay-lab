# 167. A cuantos compañeros vengas

estado: entregado
candado: -
rama: claude/equipo-dev/167-a-cuantos-companeros-vengas
tipo: funcionalidad
epica: escuadra
area: fullstack
prioridad: 3
fuente: ALCANCE.md C9 ([Refrag, rating explicado](https://refrag.gg/blog/refrag-rating-explained/))
archivos: backend/replays/analytics/metrics.py, backend/replays/analytics/aggregates.py, backend/replays/views.py, backend/tests/test_a_quien_vengas.py, frontend/src/aQuienVengas.js, frontend/src/aQuienVengas.test.js, frontend/src/components/AQuienVengas.jsx, frontend/src/pages/Teammates.jsx, frontend/e2e/a-quien-vengas.spec.js, docs/metricas.md
turnos: po 20261223T2121Z-r6it20, arquitecto 20261223T2302Z-r6it29, arquitecto 20261224T0014Z-r6it33 (revalida), dev 20261224T0034Z-r6it36, revisor 20261224T0103Z-r6it37, qa 20261224T0150Z-r6it42, release 20261224T0150Z-r6it42

## PR

`[equipo-dev][fullstack] Compañeros dice a cuántos vengas`. Sin migracion, `recompute` ni dependencias. Como probarlo: abrir `/companeros` y mirar «A cuántos
vengas» (con los datos de la demo sale su nota). La corrida de `check.sh` del commit de entrega, en el PR.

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

## Diseno

(arquitecto 20261223T2302Z-r6it29, revalidado 20261224T0014Z-r6it33) El detalle, en `git log`. Se calcula al consultar sobre el feed, como `death_state`, y lee
`Event.traded` en vez de aplicar la ventana: si no, cambiarla en Ajustes moveria este panel y no *Muerte tradeada* ni *Quién te venga*. Las dos tasas van
sobre todas las oportunidades: que vengue otro no es fallo tuyo. Aviso con `*` bajo 30. La fila de `metricas.md` dice lo que infla *Nadie* (distancia, fin de
ronda, abandono que el `.rec` no trae desde Y9S1) y por que no suma igual que *Trade kills*.

Skills: no aplica. De turno, data-visualization (skillsf99). Skills del repo: statistical-analysis, testing-strategy.
OMC: plan=— · revisión=— · verificación=—

## Implementacion

(dev 20261224T0034Z-r6it36) Como el diseno. Regla en `metrics.companeros_por_vengar`, agregado en `aggregates.avenge_chances` (tres consultas), clave
`avenge_chances` en `/api/teammates/`, pantalla en `AQuienVengas.jsx`. Tests en rojo antes del codigo; 40.000 rondas al azar contra fuerza bruta, 0
diferencias. No se probo con un replay real: `seed_demo` no tiene ninguna baja de un compañero.

### Verificar en el PC

En Compañeros, elegir una partida propia corta y contar en el feed del detalle las bajas de compañeros antes de la tuya: tienen que ser las *Oportunidades*.

Skills: no aplica. Skills del repo: test-driven-development, modern-web-guidance, ux-copy, verification-before-completion.
OMC: plan=— · revisión=0 hallazgos (pasada propia, sin subagentes) · verificación=PASS (pasada propia)

## Revision

2026-12-24 sobre f481c1f8 (revisor 20261224T0103Z-r6it37). Aprobar, sin hallazgos. Oraculo aparte sobre 60.000 feeds al azar y 300 partidas por la base, 0
diferencias; siete mutaciones, las siete caen. Limite: relojes siempre hacia abajo; con uno que sube, el vengador puede no ser el que marco
`annotate_trades` (la regla de la migracion 0007).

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
