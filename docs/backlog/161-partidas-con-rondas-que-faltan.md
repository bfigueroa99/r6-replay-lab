# 161. Partidas con rondas que faltan, en Datos

estado: aprobado
candado: -
rama: claude/equipo-dev/161-partidas-con-rondas-que-faltan
tipo: funcionalidad
epica: datos
area: fullstack
prioridad: 3
fuente: ALCANCE.md G6
archivos: backend/replays/analytics/faltantes.py, backend/replays/views.py, backend/replays/urls.py, backend/tests/test_rondas_que_faltan.py, backend/tests/test_excluir_partida.py, backend/tests/test_api.py, frontend/src/rondasQueFaltan.js, frontend/src/rondasQueFaltan.test.js, frontend/src/components/RondasQueFaltan.jsx, frontend/src/pages/Datos.jsx, frontend/e2e/rondas-que-faltan.spec.js, docs/metricas.md
turnos: po 20261223T1732Z-r6it06, arquitecto 20261223T2249Z-r6it27, arquitecto 20261224T0014Z-r6it33 (revalida), dev 20261224T0004Z-r6it32, revisor 20261224T0034Z-r6it36, qa 20261224T0129Z-r6it40

## PR

## Que gana quien usa la app

Una lista en Datos de las partidas a las que les falta el `.rec` de alguna ronda, con cuantas faltan y la carpeta:
saber por que una partida sale «incompleta» o no entra en remontadas y mitades, y cuales volver a importar si el
archivo aparece. Hoy esos calculos la dejan afuera sin decir cual es.

## Criterios de aceptacion

- [x] Un endpoint GET local lista las partidas con rondas que faltan, de la mas nueva a la mas vieja: fecha, mapa con
      su version, marcador, resultado, carpeta, rondas importadas y cuales faltan. Una partida completa no aparece. Test.
- [x] Detecta huecos en el medio: con R1, R2 y R4 importadas falta la R3. Test.
- [x] Detecta las que faltan al principio desde Y9S4: si la ronda de numero mas bajo no arranca 0-0, faltan tantas como
      suma su `score_before`. En una partida anterior a Y9S4 el marcador no es fiable y ese caso no se afirma. Test de
      los dos.
- [x] Detecta las que faltan al final solo donde hay regla de partida (`reglas_partida`): el marcador final no cierra la
      partida. Se dice «puede faltar el final, o alguien abandonó», sin numero, porque el `.rec` no distingue. Test.
- [x] Panel en Datos con esa tabla y una frase que dice en que numeros no entran esas partidas; sin ninguna, una nota.
      Muestra tambien las excluidas, marcadas: es inventario, no una metrica (`NO_AGREGADOS` en
      `test_excluir_partida.py`). e2e del panel, con consola limpia.

## Fuera de alcance

- Reimportar o borrar desde la lista (seria un POST nuevo).
- Avisos del parser y versiones viejas (idea G1).
- El aviso en el detalle de la partida (idea G10).
- Cambiar que partidas entran en cada calculo.

## Diseno

(arquitecto 20261223T2249Z-r6it27, sobre dev 1b33c231) Se puede tomar ya: la 160 y la 165 estan en dev.
Revalidado por el arquitecto 20261224T0014Z-r6it33 sobre dev ac5dd981: las firmas que usa (`regla_para`, `resultado`, `etiquetas_de_mapas`), `NO_AGREGADOS` y los
paneles de Datos siguen igual, y ninguna rama abierta toca sus archivos (salvo otras filas de `metricas.md`). Filtros duros: pasa (GET local, columnas ya guardadas, sin migracion ni `recompute`). Una forma obvia; la regla se
probo suelta en un spike.

**Dos premisas corregidas:**
- Estas partidas **si** entran en las mitades (`metricas.md`, «Primera / segunda mitad»). Lo que dejan de lado: con un hueco o sin el
  principio, *Remontadas y derrumbes*; sin el final, tambien *Partidas ganadas* (`won` nulo). La frase del panel dice solo eso.
- «Importar replays» **no** relee una carpeta ya importada (`pending_folders` la salta por nombre). Si el archivo aparece hay que correr
  `python manage.py import_replays "<carpeta>"`, que la rehace porque trae mas rondas. El panel lo dice.

**Regla**, en `backend/replays/analytics/faltantes.py` (modulo nuevo: `aggregates.py` es de agregados y su guardia exige `partidas_contables`):
- `huecos(numeros)`: los que faltan entre el menor y el mayor.
- `faltan_al_principio(score_before, code_version)`: la suma del marcador de la ronda de numero mas bajo, desde Y9S4 y con dos enteros
  >= 0; si no, 0. No se mira si el numero mas bajo es 0 o 1: el formato usa los dos (`comebacks`). Antes de Y9S4 el parser deja el marcador en 0.
- `puede_faltar_el_final(match_type, code_version, mio, suyo)`: hay `regla_para(...)` y `resultado(...)` es `None`. Se calcula y no se lee de
  `Match.won`, que puede ser de antes de la regla. Un tipo sin regla no se afirma.
- `partidas_con_rondas_que_faltan()`: todas las partidas, excluidas incluidas, `-played_at, -id`. Tres consultas fijas: partidas, rondas
  (`values_list` de partida, numero y `score_before`) y `etiquetas_de_mapas(slugs, incluir_excluidas=True)`. Fila: `id`, `played_at`, `map`, `score`,
  `result`, `excluded`, `folder`, `rounds` (importadas), `missing_start` (entero), `missing_middle` (`["R3"]`, con la etiqueta `R{number + 1}` del detalle) y
  `maybe_end`. Una partida sin ninguna ronda guardada sale con `rounds: 0` y `maybe_end: false`.

**API:** `GET /api/import/missing-rounds/` (`missing-rounds`) -> `{"matches": [...]}`. Ruta propia: `import/status/` ya lee el disco y la pagina la espera.

**Frontend:**
- `rondasQueFaltan.js`: `textoFaltantes(fila)`: «Falta R3», «Faltan R3 y R5», «Falta la primera», «Faltan las 2 primeras», «Puede faltar el final, o alguien
  abandonó», unidos con « · »; «No quedó ninguna ronda» con 0. `resumenFaltantes(filas)`: «3 partidas» o «1 partida».
- `RondasQueFaltan.jsx`: panel «Rondas que faltan» en Datos, entre «Importación» y «Tus rondas en CSV», con su propio `useApi`. `DataTable`: Cuándo
  (enlace al detalle), Mapa, Marcador, Resultado, Rondas, Qué falta (`wrap`, sin orden), Carpeta (`wrap`); chip «excluida» junto al mapa, como en
  Partidas; `csvName="rondas-que-faltan"`. Arriba, la cuenta y: «No entran en Remontadas y derrumbes; las que no tienen final, tampoco en Partidas ganadas. Sus
  rondas sí cuentan en el resto.» Abajo, el comando para releer una carpeta. Vacia: «No falta ninguna ronda en tus partidas.» Si falla, una nota
  en el panel: el resto de Datos sigue. Mientras carga, «Cargando…», nunca la nota de vacia.

**Tests:**
- `test_rondas_que_faltan.py`: `test_un_hueco_en_el_medio` (R1, R2 y R4: `["R3"]`); `test_faltan_las_primeras` (arranca 1-1: 2);
  `test_antes_de_y9s4_no_se_afirma_el_principio`; `test_un_marcador_ilegible_no_se_afirma` (`[]`, tres equipos, texto); `test_numerada_desde_uno_no_falta_nada`
  (1 a 6, arranca 0-0, 4-2); `test_sin_final_en_ranked` (3-2 y 3-3); `test_sin_regla_no_se_afirma_el_final` (Custom 3-2); `test_una_completa_no_aparece` (4-2 y
  5-3); `test_una_excluida_aparece_marcada`; `test_sin_rondas`; `test_orden_y_version_del_mapa`; `test_consultas_constantes` (2 y 12 partidas, 3 consultas);
  `test_solo_get`. `make_match` no rellena rondas: cada caso arma las suyas con `score_before`.
- `test_excluir_partida.py`: `missing-rounds` en `NO_AGREGADOS`, con su motivo. `test_api.py`: la ruta en la lista que da 200 con la base vacia.
- `rondasQueFaltan.test.js`: cada texto, singular y plural, y los combinados.
- `e2e/rondas-que-faltan.spec.js`: **las 29 partidas de `seed_demo` son Ranked 4-3**, que la regla no cierra: el panel muestra 29 filas de «Puede faltar el
  final…». No se cambia el seed: lo fijan otras pruebas. Un test con esos datos (cuenta y enlace al detalle), uno con la respuesta
  interceptada (hueco, principio y excluida) y uno con lista vacia. Consola limpia.

**`docs/metricas.md`**: fila **Rondas que faltan** en la seccion «Remontadas y derrumbes»: las tres señales, desde que version vale cada una, que el final es
una sospecha (una rendicion deja el mismo marcador) y que las excluidas se muestran.

**Orden:** regla y tests -> vista y ruta -> helper y vitest -> panel -> e2e -> metricas.

**Puede romperse:** los e2e que cuentan `tbody tr` o buscan una tabla suelta en `/datos` ven una mas; el panel lleva `id="rondas-que-faltan"` para acotar. La
lista completa puede ser larga en una base con muchas rendiciones: no se corta, porque la cuenta y el CSV tienen que coincidir.

**Verificacion manual:** en una copia de `MatchReplay`, sacar el `.rec` del medio de una partida, importar en una base vacia y verla en la lista; devolver el
archivo, correr el comando y que desaparezca.

Skills: no aplica (tabla nueva con un armado que ya existe).
Skills del repo: statistical-analysis (que se puede afirmar con cada señal y que es solo sospecha), testing-strategy (la regla en Django, los textos
en vitest, el panel en e2e)
OMC: plan=— · revisión=— · verificación=—

## Implementacion

(dev 20261224T0004Z-r6it32, sobre dev 3bcf0b63) El diseno completo. Sin migracion, `recompute` ni dependencias.

**Quedo:** `analytics/faltantes.py` con la regla y la lista; `GET /api/import/missing-rounds/`; panel «Rondas que faltan» en Datos, con su consulta
propia; fila en `metricas.md`.

**Criterio -> test:**
- Endpoint, orden, version del mapa y completas fuera: `test_un_hueco_en_el_medio` (la fila entera), `test_orden_y_version_del_mapa`,
  `test_una_completa_no_aparece`, `test_consultas_constantes` (3 con 2 y con 12 partidas), `test_solo_get`.
- Hueco del medio: `test_huecos` y `test_un_hueco_en_el_medio` (falta `R3`).
- Principio: `test_faltan_las_primeras`, `test_antes_de_y9s4_no_se_afirma_el_principio`, `test_antes_de_y9s4_el_hueco_del_medio_si_se_ve`,
  `test_un_marcador_ilegible_no_se_afirma`, `test_numerada_desde_uno_no_falta_nada`.
- Final: `test_el_final`, `test_sin_final_en_ranked`, `test_sin_regla_no_se_afirma_el_final`, `test_no_lee_el_resultado_guardado`.
- Panel: `rondas-que-faltan.spec.js` (4), `rondasQueFaltan.test.js` (6), `test_una_excluida_aparece_marcada`; `missing-rounds` en `NO_AGREGADOS`.

**Rojo antes del codigo:** 33 fallas en Django contra funciones vacias y la ruta sin crear; vitest, contra el modulo que no existia. El e2e se
escribio con el panel hecho: no se vio en rojo.

**Mutaciones** en `faltantes.py`, seis: caen tomar la ronda mas alta, no mirar Y9S4, aceptar `True` como puntos y hablar del final sin rondas. Etiquetar sin las
excluidas sobrevivia: se agrego `test_dos_excluidas_no_pierden_la_version_del_mapa`, que la hace caer. Sobrevive quitar `-id` del orden: con la misma
fecha, SQLite devuelve ese orden igual.

**Desvios:**
- La fila de la API suma `won`: lo pide el chip de Resultado.
- «Qué falta» y «Carpeta» sin `wrap`: en 375 px cada fila media 118 px de alto. La tabla se desplaza dentro de su caja, como las otras.
- La frase del panel dice «salvo las excluidas» (sus rondas no cuentan en ningun lado) y «si puede faltar el final», porque es una sospecha.
- Un e2e mas: si la ruta falla, el resto de Datos sigue.
- `metricas.md` dice que no estar en la lista no asegura que la partida este completa: fuera de Ranked el final no se puede juzgar.

`verificar.sh`: VERDE 661c6fc77 (1704 tests backend, 619 vitest, 199 e2e). Despues solo cambio esta ficha.

Skills: no aplica. De turno, choose-metrics (skillsf99): que queda afuera de la lista y con que certeza, dicho en la fila y en el panel.
Skills del repo: test-driven-development (rojo, arriba), modern-web-guidance (`responsive-table`: tabla semantica dentro de su caja, que ya trae
`DataTable`; las tarjetas en movil no, seria otra tabla distinta de las demas), ux-copy (la nota vacia, la falla y el comando dicen que hacer),
verification-before-completion.
OMC: plan=— · revisión=0 hallazgos (pasada propia con `revision.md`, sin subagente) · verificación=—

## Revision

2026-12-24 sobre 5d1fc7f5 (revisor 20261224T0034Z-r6it36), con dev b17f188d adentro (la 168 y la 170). A ciegas primero, despues la ficha. Sin hallazgos.

**Que se probo:**
- 49.960 partidas Ranked simuladas ronda a ronda (primero a 4, prorroga a 5, numeradas desde 0 o desde 1), sacando rondas al azar: lo que dicen `huecos`,
  `faltan_al_principio` y `puede_faltar_el_final` coincide con lo que se saco en todas. 9.073 completas: ninguna señal de mas.
- Seis mutaciones de `faltantes.py`, las seis con un test que cae (version, `True` como puntos, hueco desde 0, sin rondas, excluidas, `-id` en el orden). La
  ultima, que en `## Implementacion` figura como que sobrevive, es otra: cambiar `-id` por `id` si cae; quitarlo no.
- La frase «No entran en Remontadas y derrumbes» contra `comebacks`: sus tres motivos (sin resultado, numeros con hueco, no arranca 0-0) son las tres señales.
- La ayuda del panel contra `ingest.py`: `import_replays "<carpeta>"` rehace la partida si trae mas rondas, e «Importar replays» la salta por nombre. No
  habia prueba: sumo `test_al_releer_la_carpeta_completa_sale_de_la_lista` (dos rondas, tres y las seis).
- Un `.rec` corrupto no se confunde con uno que falta: tumba la carpeta entera y queda en el registro de importacion, no en esta lista.
- Los cinco criterios, cubiertos por un test. El diff no sale de `archivos:`. Textos de la UI con tildes; sin `print` ni `console.log`.
- `verificar.sh`: VERDE 5d1fc7f53 (1705 tests backend, 640 vitest, 211 e2e). Despues solo cambio esta ficha.

**Visto, no es hallazgo:** la lista no se rehace sola si importas estando en Datos; hay que volver a entrar, igual que en los otros paneles de la pagina.

Veredicto: aprobar.

Skills: no aplica. Skills del repo: verification-before-completion.
OMC: plan=— · revisión=0 hallazgos (pasada propia, sin subagente) · verificación=—

## QA

2026-12-24 sobre 4d1935c4 (qa 20261224T0129Z-r6it40), con la 171 de dev adentro. Veredicto: aprobado.

Quince partidas en carpetas `Match-*` con un archivo por ronda; se borraron archivos y se importaron con `manage.py import_replays` de verdad (solo se
reemplazo el lector del `.rec`). El oraculo es lo que se borro: 0 diferencias de 15.

| criterio | evidencia |
|---|---|
| lista, orden, completas fuera | 11 filas, de la mas nueva a la mas vieja; fuera la completa, la prorroga 5-3, el Custom 3-2 y una de Y9S1 sin la primera |
| hueco del medio | sin `02.rec`: `R3`; numerada desde 1 y grabada desde el otro equipo: falta la primera, `R4` y quizas el final |
| principio | sin las dos primeras: 2; con una sola ronda, la sexta: 5; en Y9S1: 0, y su hueco si se ve |
| final | 3-2 y 4-3 de Ranked: sospecha, `won` nulo; una sin rondas: 0 importadas y nada del final |
| panel | excluida con su chip; vacia, cargando y fallando, cada una con su mensaje; consola limpia |

- El archivo de vuelta en su carpeta: «Importar replays» no la toma (0 pendientes); el comando del panel si (6 rondas), y sale de la lista.
- «No entran en Remontadas y derrumbes»: `/api/trends/` cuenta 3 partidas conocidas, justo las completas (la de Y9S1 no llega por version).
- API: base vacia `[]`; con `until=foo`, `page=-1`, `limit=-1` y filtros vacios, 200, igual que cinco rutas vecinas; POST 405; sin trazas. Sin migracion.
- Chromium a 1280, 375 y 320 px: la pagina no se desplaza de lado, solo la tabla, enfocable y con nombre; foco de 2 px en boton, orden y enlaces; Enter
  ordena y abre la partida; contraste minimo 5,71:1. Critical 0, Major 0. Chunk inicial igual que en dev (206,69 kB).
- Mutaciones del panel, cuatro: sin chip, nota de vacia mientras carga y sin mensaje de falla caen; **sin el `csv` de «Qué falta» sobrevivia** (el archivo
  salia con esa columna vacia). Lo cubre ahora el e2e, visto en rojo con la mutacion.
- [LOW] El CSV no dice cual esta excluida: el chip solo se ve en pantalla. No frena: va a `ALCANCE.md` (T48).
- `verificar.sh`: VERDE 4d1935c4f (1711 tests backend, 640 vitest, 211 e2e).

Skills del repo: accessibility-review (arriba), validate-data (listo para compartir: es un inventario, sin tasas; las 15 recontadas aparte),
design-critique (la frase de arriba y el comando de abajo alcanzan para saber que hacer), verification-before-completion. De turno,
testing-with-discernment (skillsf99): «si la funcion se rompe, ¿cae la prueba?», de ahi la del CSV.
OMC: plan=— · revisión=— · verificación=PASS (pasada propia, sin subagente)

## Para el humano

(nada)
