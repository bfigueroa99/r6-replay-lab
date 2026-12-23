# 109. Quien te venga

estado: entregado
candado: -
rama: claude/equipo-dev/109-quien-te-venga
tipo: funcionalidad
epica: escuadra
area: fullstack
prioridad: 3
fuente: ALCANCE.md C14 (primer tramo de C2 mirado desde ti)
archivos: backend/replays/models.py, backend/replays/migrations/0007_roundplayer_avenged_me.py, backend/replays/analytics/metrics.py (annotate_trades traded_by, quien_te_venga), backend/replays/ingest.py (_import_round), backend/replays/recompute.py, backend/replays/management/commands/recompute.py (help), backend/replays/analytics/aggregates.py (teammate_synergy), backend/replays/management/commands/seed_demo.py, backend/tests/test_quien_te_venga.py, backend/tests/test_seed_demo.py, frontend/src/quienTeVenga.js, frontend/src/quienTeVenga.test.js, frontend/src/pages/Teammates.jsx, frontend/e2e/humo.spec.js, docs/metricas.md
turnos: po 20261112T1127Z-cT8M5Vz, arquitecto 20261112T1603Z-cor3JBP, dev 20261221T2046Z-crmpqE6, revisor 20261222T0123Z-ciYoKui, qa 20261222T0210Z-c94dc9R, release 20261222T0210Z-c94dc9R, release 20261223T0631Z-cYFigLx

## PR

Titulo: `[equipo-dev][backend] Quién te venga en Compañeros`

### Que cambia

En Compañeros, un panel nuevo «Quién te venga» dice por compañero habitual cuantas de tus muertes
vengo (mato a tu asesino dentro de la ventana de trade) y cuantas veces estaba vivo y no lo hizo,
con la tasa. Separa con quien tus muertes no salen gratis.

### Por que esto y no otra cosa

Ficha 109 (epica escuadra). Dos booleanos en la fila del compañero, calculados al importar con la
misma ventana que `was_traded` (`annotate_trades`); calcularlo al consultar duplicaba la ventana y se
descarto en el plan por consenso (2 rondas, APPROVE).

### Como se probo

- `check.sh` (con `verificar.sh`): VERDE sobre el commit de entrega (la QA: 1482 tests backend,
  476 vitest, 126 e2e).
- Tests nuevos: `tests.test_quien_te_venga` (25: ventana 2 s y 5 s, compañero muerto o ido, trade de
  otro, teamkill, muerte sin autor, `traded_by`, recompute con ventanas 3, 1 y 10, migracion 0007),
  `test_seed_demo`, `quienTeVenga.test.js`, e2e «Compañeros muestra quién te venga».
- QA: 0007 sobre una base con el esquema de dev y `recompute` idempotente despues; API contra conteos
  a mano (7/113, 6/81, 0/72); bordes; contraste 5.71:1; mutacion.
- OMC: plan=APPROVE (2 rondas) [arquitecto] · revisión=5 LOW (3 arreglados) [dev] · revisión=5 LOW
  (0 arreglados) [revisor] · verificación=PASS [qa]
- Skills del repo: test-driven-development, testing-strategy, accessibility-review, validate-data,
  verification-before-completion.

### Riesgos y lo que no entra

Migracion `0007_roundplayer_avenged_me` (dos columnas y su llenado desde `Event`) y `recompute`:
no se corrieron sobre la base real (no evaluado en la nube). Sobre el seed, `recompute` deja Vengo
en 0, como Muerte tradeada (documentado en `metricas.md`).

### Como probarlo en 2 minutos

`cd backend; python manage.py seed_demo; python manage.py runserver`, abrir
`http://127.0.0.1:8000/companeros`: panel «Quién te venga» con 3 filas (6/81, 7/113, 0/72).

### Verificar en el PC

`manage.py backup`, `manage.py migrate` (0007), `manage.py recompute --dry-run`, `manage.py
recompute`; en Compañeros, «Quién te venga» con tasas creibles.

### Para el humano

Respondidas el 2026-12-22 (comentario en el PR y `## Para el equipo`): queda la variante de hoy.
Una muerte por teamkill o sin autor no cuenta, y el compañero que mato a tu asesino sin quedarse con
el trade es "no vengo". Queda `Verificar en el PC`.

### Candidatos descubiertos

Ninguno.

## Que gana quien usa la app

En Compañeros, por compañero habitual: cuantas de tus muertes vengo (mato a
tu asesino dentro de la ventana de trade) y cuantas veces estaba vivo y no lo
hizo. Dice con quien tus muertes no salen gratis, que el winrate por
compañero no separa.

## Criterios de aceptacion

- [x] `/api/teammates/` devuelve por compañero (las mismas filas y muestra
      minima que `synergy`): `avenged` (tus muertes donde el fue quien mato
      a tu asesino dentro de `TRADE_WINDOW_SECONDS`), `alive_not_avenged`
      (tus muertes sin trade suyo con el vivo en ese momento) y la tasa.
      Test con una ronda armada: el compañero mata a tu asesino a 2 s cuenta
      `avenged`; a 5 s, con ventana 3, cuenta `alive_not_avenged`.
- [x] Un compañero ya muerto cuando caiste no suma en ninguna columna; un
      trade hecho por otro compañero no le suma a el. Test.
- [x] Usa la misma ventana que `was_traded` y no la duplica: cambiar
      `TRADE_WINDOW_SECONDS` y correr `recompute` mueve los dos numeros
      igual (test con `self.settings`, como `test_recompute`).
- [x] La columna o tabla se ve en Compañeros; sin datos, un texto vacio y no
      un error. El e2e de humo pasa por Compañeros con la consola limpia.
- [x] Fila nueva en `docs/metricas.md` ("Quien te venga").

## Fuera de alcance

- La matriz de trades de todo el equipo (C2).
- Tiempo de refrag (C6) y quien te venga a ti como rival (D*).

## Diseno

(arquitecto 20261112T1603Z-cor3JBP, plan por consenso: APPROVE en la ronda 2) Opcion A: dos
booleanos en la fila del compañero (`avenged_me`, `alive_not_avenged_me`) puestos al importar por
la funcion pura `quien_te_venga` sobre `traded_by` de `annotate_trades`; `recompute` y la 0007 los
rehacen; `teammate_synergy` suma `avenged`, `alive_not_avenged` y `avenge_rate`. Regla completa en
`docs/metricas.md`; plan entero en `git log`.

## Para el humano

Preguntas no bloqueantes (variante conservadora en el diseno): (1) una muerte
tuya por teamkill vengado o sin autor, ¿deberia contar? Hoy no suma a nadie.
(2) El compañero que mato a tu asesino pero se quedo sin el trade (otro lo
mato antes en la ventana), ¿es "no vengó"? Hoy si.

Respuesta del humano (2026-12-22, release 20261223T0631Z-cYFigLx la anota):
queda la variante de hoy en las dos. (1) No cuenta. (2) Si es "no vengó". Sin
cambios de diseno ni de codigo.

## Implementacion

(dev 20261221T2046Z-crmpqE6) El diseno completo con TDD. Desvios: la muerte es el primer `Kill`
sobre ti aunque antes haya un `Death` sin autor; el fixture de `test_recompute` suma la marca; el
test de reloj no monotono usa dos `Kill` sobre tu asesino. Revision ciega del Dev: 5 LOW, 3
arreglados.
OMC: plan=APPROVE (2 rondas) · revisión=5 LOW (3 arreglados) · verificación=—

## Verificar en el PC

`manage.py backup`, `manage.py migrate` (0007_roundplayer_avenged_me),
`manage.py recompute --dry-run` (solo cambian filas si cambiaste la ventana),
`manage.py recompute`; en Compañeros, "Quién te venga" con tasas creibles (no
0 % ni 100 % en todos).


## Revision 2026-12-22 sobre c667d6b

(revisor 20261222T0123Z-ciYoKui) Aprobar, 5 LOW sin corregir y que no bloquean: el test de mismas
filas solo mira `[]`; el hint dice "mismos compañeros" y el panel saca a los 0/0; el texto vacio sin
test; la 0007 solo recorre filas con `died=True` (hoy equivalente); dos consultas por ronda al migrar.
OMC: plan=— · revisión=5 LOW (0 arreglados) · verificación=—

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
