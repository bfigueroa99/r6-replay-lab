# 181. Cuanto ganas segun los vivos de cada equipo

estado: entregado
candado: -
rama: claude/equipo-dev/181-cuanto-ganas-segun-los-vivos
tipo: funcionalidad
epica: impacto
area: fullstack
prioridad: 2
fuente: ALCANCE.md K1 ([nomiun, flaws of win probability](https://nomiun.substack.com/p/flaws-of-win-probability))
archivos: backend/replays/analytics/metrics.py, backend/replays/analytics/aggregates.py, backend/replays/views.py, backend/replays/urls.py, backend/tests/test_ganas_segun_vivos.py, backend/tests/test_excluir_partida.py, frontend/src/ganasSegunVivos.js, frontend/src/ganasSegunVivos.test.js, frontend/src/components/GanasSegunVivos.jsx, frontend/src/pages/Duelos.jsx, frontend/e2e/ganas-segun-vivos.spec.js, docs/metricas.md
turnos: po 20261224T0150Z-r6it42, arquitecto 20261224T0210Z-r6it43, dev 20261224T0333Z-r6it50, revisor 20270102T0404Z-r6it56, qa 20270102T0415Z-r6it58, release 20270102T0415Z-r6it58

## PR

`[equipo-dev][fullstack] Duelos muestra cuánto ganas según los vivos de cada equipo`. Sin migracion, `recompute` ni dependencias: se calcula al consultar, tambien sobre lo ya
importado. La corrida de `check.sh` del commit de entrega, en el PR.

## Que gana quien usa la app

Una tabla que dice cuantas rondas ganas cuando pasas por 5v4, 4v4, 3v4 o 2v2, por lado: si cierras las ventajas y si das vuelta las desventajas. Hoy «Ventaja numérica
tirada» solo mira las rondas en que ibas arriba y junta en «uno» un 5v4 y un 2v1, que no se juegan igual.

## Criterios de aceptacion

- [x] La API da, por estado `{tus vivos, vivos rivales}` con los dos lados mayores que 0, en cuantas rondas pasaste por ahi y cuantas ganaste, en total y por lado. Una ronda suma
      una sola vez a cada estado por el que paso. Test con una ronda contada a mano.
- [x] El recorrido del feed es el de *Ventaja numérica tirada*: `Kill`, `Death` y `PlayerLeave` restan un vivo, un teamkill tambien, y las bajas del mismo segundo se miden juntas
      salvo las del ultimo reloj. Un trade simultaneo desde 5v5 va a 4v4 y no pasa por 5v4. Test.
- [x] Una ronda sin ganador no entra. Una partida excluida tampoco (`test_excluir_partida.py`). Todos los filtros globales aplican sobre tu fila. Test.
- [x] Panel con la tabla: tus vivos por un eje, los rivales por el otro, y en cada celda el % de rondas ganadas con su cuenta. Menos de 30 rondas en la celda se avisa, no se oculta; una celda
      sin rondas lleva `—`. Se lee sin depender del color y con lector de pantalla (encabezados de fila y de columna). e2e con consola limpia.
- [x] La ayuda dice que haber pasado por un estado no es haberlo causado, y que una ronda cuenta en varias celdas: no suman el total.
- [x] Fila en `docs/metricas.md`, con la diferencia con *Ventaja numérica tirada* y con *Clutch: intentos y conversión*.

## Fuera de alcance

- El peso de cada baja (K2) y el reloj (K4 y K12): salen de esta tabla, en otra ficha.
- Comparar con otros jugadores: en tus replays la fila del rival es la tuya dada vuelta (su 5v4 es tu 4v5), asi que no hay una media ajena que mostrar.
- Abrir las rondas de una celda (idea K20).

## Notas del PO

Se calcula al consultar y comparte el recorrido con `thrown_advantage`. Va en Duelos, al lado de *Ventaja numérica tirada*. El detalle, en `git log`.

## Diseno

(arquitecto 20261224T0210Z-r6it43) El detalle, en `git log`. `metrics.recorrido_de_vivos` da los estados `(tus vivos, rivales)` de la ronda, con el de arranque primero; `ventaja_maxima` sale de ahi sin cambiar
ningun numero. `aggregates.win_by_alive` cuenta una ronda en cada estado por el que paso, en total y por lado: `GET /api/duels/by-alive/`. Denominador propio y visible en cada celda, `*` por debajo de 30
rondas y ninguna celda pintada de verde o rojo: con 30 rondas el margen es de unos 18 puntos. La matriz entera tambien en el telefono: la lista corta perderia los 3v5 y los 2v4.

Verificacion manual (PC): en Duelos, sin filtros, la celda 5 contra «vs 5» tiene que traer casi todas tus rondas: las que faltan arrancaron incompletas o no tienen ganador.

Skills: no aplica. Skills del repo: statistical-analysis, testing-strategy.
OMC: plan=— · revisión=— · verificación=—

## Implementacion

(dev 20261224T0333Z-r6it50) Como el diseno. Los 20 tests nuevos y 4 de `test_excluir_partida.py`, en rojo antes; `test_ventaja_tirada.py` y `test_ventaja_tirada_en_detalle.py`, sin tocar, en verde.

- El e2e encontro que a 320 px la pagina se corria 44 px: los `solo-lector` de las celdas no los recortaba su caja. Va `position: relative` en linea en esa caja.
- Desvios: si un lado arranca sin jugadores el recorrido viene vacio, y por eso el arranque se quita con `[1:]`; la ayuda suma «Debajo de cada porcentaje, cuántas rondas son».

Skills: no aplica. Skill de turno: statistical-analysis. Skills del repo: test-driven-development, systematic-debugging, ux-copy, modern-web-guidance, verification-before-completion.
OMC: plan=— · revisión=0 hallazgos (pasada propia con `revision.md`, sin subagente) · verificación=—

## Revision

2027-01-02 sobre 9dfd4907 (revisor 20270102T0404Z-r6it56). Aprobar. `ventaja_maxima` igual a la de dev en 60.000 feeds al azar; los 25 estados iguales a un SQL aparte; cuatro mutaciones caen; tres
consultas fijas. Un LOW que no frena y queda abierto: si en todas las rondas filtradas un equipo no tiene jugadores, el panel diria «No hay rondas con ganador con estos filtros.» (`GanasSegunVivos.jsx:78`).

Skill de turno: query-discipline. Skills del repo: verification-before-completion.
OMC: plan=— · revisión=1 hallazgo (0 arreglados; estandares e intencion en pasadas propias, sin subagente) · verificación=—

## QA

2027-01-02 sobre b2681d2c (qa 20270102T0415Z-r6it58; el codigo es el de 9dfd4907, con dev b18b801f adentro). Veredicto: **aprobado**.

Base sembrada desde `factories.py`: 33 partidas y 244 rondas al azar y a mano, equipos de 4 y 5, teamkills, abandonos, bajas del mismo segundo, victima repetida, dos
partidas excluidas, rondas sin ganador, una partida de un jugador y una ronda sin bajas. La cuenta aparte es `sqlite3` puro, sin importar la app.

| criterio | evidencia |
|---|---|
| estados por ronda y por lado | 225 rondas (113 de ataque, 112 de defensa): los 25 estados iguales a la cuenta aparte, en rondas y en ganadas, en las tres tablas |
| recorrido | partida hecha a mano: un trade del mismo segundo va de 5v5 a 4v4; un teamkill y un abandono restan; el ultimo reloj se mide de a una; la victima repetida no resta dos veces |
| sin ganador, excluidas, filtros | fuera de la cuenta; `map=border` (70) y `map=oregon` (72) iguales a la cuenta aparte |
| panel | Chromium a 1280, 768, 375 y 320 px: la pagina no se corre, consola limpia, encabezados de fila y de columna en el arbol de accesibilidad |
| ayuda y nota | las dos a la vista en los cuatro anchos |
| `metricas.md` | la fila dice el recorrido, el denominador, la muestra minima y las dos diferencias; nada de ella contradice lo medido |

- **validate-data:** 5v4 = 55 de 95 = 57,9 y 2v2 = 16 de 28 = 57,1, iguales en la API. `winrate` = ganadas / rondas en cada celda, sin promedios de promedios y cada tasa con su cuenta. Listo para mostrar.
- **Vecinos:** `/api/duels/thrown-advantage/` y el detalle de las 33 partidas, byte a byte iguales con el backend de dev sobre la misma base.
- **Bordes:** base vacia `{"rounds": 0, "states": [], "sides": []}`; `until=foo`, `since=2026-13-45`, `page=-1`, `map=&side=`, `side=Foo`, `days=-1`, `map=%00` y mapa que no existe, 200 sin trazas. 12 ms.
- **accessibility-review:** Critical 0, Major 0. Con solo el teclado a 320 px el foco llega a cada tabla (region con nombre, contorno de 2 px) y las flechas la desplazan. Contraste: 14,2:1 los
  porcentajes, 5,7:1 las cuentas, encabezados y notas.
- **Chunk inicial:** 206,7 kB en dev, 206,8 kB aca. `Duelos` pasa de 24,1 a 27,0 kB.
- **Mutaciones:** separar las bajas del mismo segundo (4 caen), avisar con 30 rondas (2), dar a los lados las celdas del total (1). Quitar el abandono de la consulta del feed solo lo notaban
  las pruebas de *Estado al morir*: se agrega `test_un_abandono_del_feed_resta_su_vivo_en_la_api`, que cae con esa mutacion.
- **El LOW de la revision:** con la partida de un solo jugador, Duelos no llega a dibujar el panel, asi que ese texto no se ve. No frena.
- **design-critique**, a `ALCANCE.md`: a 320 px, al desplazar la tabla se pierde la columna «Tus vivos»; y el Total ocupa todo el ancho y los lados no, asi que las columnas no quedan alineadas.

`verificar.sh`: VERDE b2681d2c7 (1803 tests backend, 664 vitest, 225 e2e), antes de sumar la prueba; la corrida con ella, en el PR.

Skill de turno: create-viz (skillsf99), su lista de exactitud: escalas iguales entre paneles, precision y etiquetas.
Skills del repo: validate-data, accessibility-review (Critical 0, Major 0), design-critique (2 ideas), verification-before-completion.
OMC: plan=— · revisión=— · verificación=PASS (pasada propia, sin subagente: los seis criterios VERIFIED)

## Para el humano

(nada)
