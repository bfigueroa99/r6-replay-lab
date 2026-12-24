# 161. Partidas con rondas que faltan, en Datos

estado: entregado
candado: -
rama: claude/equipo-dev/161-partidas-con-rondas-que-faltan
tipo: funcionalidad
epica: datos
area: fullstack
prioridad: 3
fuente: ALCANCE.md G6
archivos: backend/replays/analytics/faltantes.py, backend/replays/views.py, backend/replays/urls.py, backend/tests/test_rondas_que_faltan.py, backend/tests/test_excluir_partida.py, backend/tests/test_api.py, frontend/src/rondasQueFaltan.js, frontend/src/rondasQueFaltan.test.js, frontend/src/components/RondasQueFaltan.jsx, frontend/src/pages/Datos.jsx, frontend/e2e/rondas-que-faltan.spec.js, docs/metricas.md
turnos: po 20261223T1732Z-r6it06, arquitecto 20261223T2249Z-r6it27, arquitecto 20261224T0014Z-r6it33 (revalida), dev 20261224T0004Z-r6it32, revisor 20261224T0034Z-r6it36, qa 20261224T0129Z-r6it40, release 20261224T0129Z-r6it40

## PR

`[equipo-dev][fullstack] Datos lista las partidas con rondas que faltan`. Sin migracion, `recompute` ni dependencias. Como probarlo: abrir `/datos` y mirar
«Rondas que faltan». La corrida de `check.sh` del commit de entrega, en el PR.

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

(arquitecto 20261223T2249Z-r6it27, revalidado 20261224T0014Z-r6it33) El detalle, en `git log`. La regla vive en `analytics/faltantes.py`, aparte de
`aggregates.py` porque es inventario y muestra las excluidas. Tres señales: hueco en la numeracion; suma del `score_before` de la ronda mas baja, desde
Y9S4; marcador final que la regla no cierra, que es solo sospecha. Ruta propia `GET /api/import/missing-rounds/`, tres consultas fijas.
Dos premisas corregidas: estas partidas si entran en las mitades (lo que dejan de lado es Remontadas y, sin final, Partidas ganadas); e «Importar replays»
no relee una carpeta ya importada, asi que el panel da el comando.

Skills: no aplica. Skills del repo: statistical-analysis, testing-strategy
OMC: plan=— · revisión=— · verificación=—

## Implementacion

(dev 20261224T0004Z-r6it32) El diseno completo. Desvios: la fila suma `won`, que pide el chip; «Qué falta» y «Carpeta» sin `wrap`, para que en movil cada fila
no mida 118 px; la frase del panel dice «salvo las excluidas»; `metricas.md` avisa que no estar en la lista no asegura que la partida este completa.
Rojo antes del codigo en Django y vitest; el e2e se escribio con el panel hecho.

Skills: no aplica. De turno, choose-metrics (skillsf99). Skills del repo: test-driven-development, modern-web-guidance, ux-copy,
verification-before-completion.
OMC: plan=— · revisión=0 hallazgos (pasada propia, sin subagente) · verificación=—

## Revision

2026-12-24 sobre 5d1fc7f5 (revisor 20261224T0034Z-r6it36). Aprobar, sin hallazgos. 49.960 partidas simuladas sacando rondas al azar, 0 diferencias; seis
mutaciones de `faltantes.py`, las seis caen. Sumo `test_al_releer_la_carpeta_completa_sale_de_la_lista`. Visto: la lista no se rehace sola si
importas estando en Datos, igual que los otros paneles.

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
