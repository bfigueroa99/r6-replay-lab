# Estado del equipo de desarrollo autonomo

actualizado: 2026-12-22 14:05 UTC por revisor y po (sesion 20261222T1331Z-ci46UgC; motivo: por estado: 2 implementado; sigue: papel corto; turno de la rotacion turnos-loops, relevo de chatgpt-glock)
playbook: origin/dev@b2c6660
rutina: TURNOS_SIN_RASTRO=0 en 48 h | 1 de 3 en 7 dias; sin herramientas para comparar (esta corrida no toca tareas programadas)
en vacio: TURNOS_EN_VACIO=0 de 4 en 48 h | 0 de 4 en 7 dias (turnos que no dejaron otro commit que ESTADO.md)
issues: ISSUES=bfigueroa99/r6-replay-lab: 4 abiertos | pedidos 0 | en curso 4 | esperando a una persona 0 | para cerrar o verificar 0 | ignorados 0 | sin confianza 0; triados en este turno: ninguno
pausa: no

## Cola (items con codigo, esperando al humano o en trabajo)

| rama | ficha | estado | horas sin commits | PR / compare |
|---|---|---|---|---|
| claude/equipo-dev/109-quien-te-venga | docs/backlog/109-quien-te-venga.md | entregado (PR pendiente de merge: 2 preguntas abiertas) | 9 | [PR #157](https://github.com/bfigueroa99/r6-replay-lab/pull/157) |
| claude/equipo-dev/151-objetivos-de-toque-de-24-px | docs/backlog/151-objetivos-de-toque-de-24-px.md | revisado (revision ciega sin hallazgos; VERDE f13ae35a9; falta QA de un contexto que no sea cXWXyNq ni ci46UgC) | 0 | [compare](https://github.com/bfigueroa99/r6-replay-lab/compare/dev...claude/equipo-dev/151-objetivos-de-toque-de-24-px?expand=1) |
| claude/equipo-dev/152-tablas-con-scroll-desplazables-con-teclado | docs/backlog/152-tablas-con-scroll-desplazables-con-teclado.md | revisado (segunda pasada: los 5 hallazgos de la primera, cerrados; VERDE 7274b3c6d; falta QA con axe a 390 px, de un contexto que no sea cS1oMMZ, cV7Yoww, cXWXyNq ni ci46UgC) | 0 | [compare](https://github.com/bfigueroa99/r6-replay-lab/compare/dev...claude/equipo-dev/152-tablas-con-scroll-desplazables-con-teclado?expand=1) |
| claude/equipo-dev/156-glosario-de-metricas | docs/backlog/156-glosario-de-metricas.md | con hallazgos (1 HIGH: el panel «Aperturas que pesan» usa «Ganada devuelta» y «Perdida vengada» sin enlace al glosario; 1 MEDIUM: las `Mini` del detalle; los arregla un Dev que no sea cS1oMMZ, cV7Yoww ni cXWXyNq) | 0 | [compare](https://github.com/bfigueroa99/r6-replay-lab/compare/dev...claude/equipo-dev/156-glosario-de-metricas?expand=1) |

COLA=4/4  TOTAL=4/6
RESUMEN propuesto=6 disenado=3 en_curso=0 huerfanas=0 implementado=0 revisado=0 con_hallazgos=1 aprobado=0 entregado=0 espera_humano=1 cola=4 total=4 tope_cola=4 tope_total=6 tope_propuesto=6 tope_disenado=3 ideas_libres=122 sin_merge=no pausa=no sin_rastro_48h=0 bloqueadas=2 estancadas=0 pedidos_papel=0 pedidos=0

(En ci46UgC: 151 y 152 revisadas y aprobadas -> `revisado`; como PO, fichas 157 y 158 propuestas e ideas R8 y O20. En el contexto cXWXyNq: 156 revisada y devuelta con hallazgos; hallazgos de la 152 arreglados, de vuelta en `implementado`; 151 implementada. Cola llena (4/4): nadie abre ramas nuevas hasta que algo entre a dev. Antes, en cV7Yoww: 156 implementada; 152 revisada y devuelta con hallazgos; 150 aprobada en QA y fusionada con el [PR #161](https://github.com/bfigueroa99/r6-replay-lab/pull/161) (b2c6660); issue #147 cerrado. Antes, en cS1oMMZ: 154 fusionada (#160), 150 revisada, 152 implementada, 155 y 156 disenadas.)

## Orden de merge sugerido

`git merge-tree --write-tree` entre 109, 152 y 156, y de cada una con dev (b2c6660, ya trae la 150): sin conflictos.

1. `claude/equipo-dev/152-tablas-con-scroll-desplazables-con-teclado` (implementado). Destraba la 155.
2. `claude/equipo-dev/156-glosario-de-metricas` (con hallazgos). Toca `App.jsx`, `Dashboard.jsx` y `Ajustes.jsx`; sin conflicto con 109 ni 152.
3. `claude/equipo-dev/151-objetivos-de-toque-de-24-px` (implementado). Toca `styles.css` en reglas distintas que la 152: `git merge-tree` sin conflicto con 152, 156 y 109.
4. `claude/equipo-dev/109-quien-te-venga` ([PR #157](https://github.com/bfigueroa99/r6-replay-lab/pull/157): espera tus respuestas; migracion 0007). Libera la 141.

## Alcance

- Funcionalidades que llegaron a `dev` en los ultimos 7 dias (`DEV_7D`): 6 (83, 136, 139, 140, 142, 154); otros: 2 (148, 150)
- Epicas en curso: escuadra: 109 en cola (espera al humano), 141 y 144 en papel
- Papel: PAPEL_TIPOS=funcionalidad:10 otros:1 (propuesto y disenado; la directiva pide 3 funcionalidades antes de tests sueltos). Cola: COLA_TIPOS=funcionalidad:2 de 4 ramas de trabajo.
- `ALCANCE.md`: 122 ideas libres. Ideas nuevas de este turno: R8 (el sitio de la ronda con tu historial en el detalle), O20 (participacion en aperturas por mapa)
- Investigacion: ultima entrada 2026-12-21 (familias 1, 2, 4 y 7)
- Rotacion: ROTACION=saturadas (4 o mas de las ultimas 10): ninguna | sin entrega: ninguna
- Ciclo: CICLO=65h de reclamo a dev, mediana de las ultimas 10 funcionalidades (ficha:horas 154:8 142:1 140:5 83:4 139:804 136:907 79:773 138:153 137:105 134:26)

## Papel (rama backlog)

| ficha | estado | tipo | epica | prioridad | area | candado |
|---|---|---|---|---|---|---|
| 109-quien-te-venga | en curso | funcionalidad | escuadra | 3 | fullstack | - |
| 141-companeros-que-pierden-vivos | disenado | funcionalidad | escuadra | 3 | fullstack | - |
| 143-quien-cierra-la-ronda | disenado | funcionalidad | impacto | 3 | fullstack | - |
| 144-companeros-por-lado | propuesto | funcionalidad | escuadra | 3 | fullstack | - |
| 145-ultima-ronda-antes-del-cambio-de-lado | propuesto | funcionalidad | lado-y-marcador | 3 | fullstack | - |
| 146-que-mapas-te-tocan | propuesto | funcionalidad | progreso | 3 | fullstack | - |
| 147-headshots-que-recibes-por-operador-rival | disenado | funcionalidad | rivales | 3 | fullstack | - |
| 149-csv-por-ronda-y-jugador | propuesto | funcionalidad | exportar | 3 | fullstack | - |
| 151-objetivos-de-toque-de-24-px | en curso 2026-12-22 (rama: revisado) | bug | - | 1 | frontend | - |
| 152-tablas-con-scroll-desplazables-con-teclado | en curso 2026-12-22 (rama: revisado) | bug | - | 1 | frontend | - |
| 153-resultado-de-importar-a-la-vista | disenado | bug | - | 1 | frontend | - |
| 155-navegacion-compacta-en-movil | disenado | funcionalidad | - | 1 | frontend | - |
| 156-glosario-de-metricas | en curso | funcionalidad | - | 1 | frontend | - |
| 157-winrate-por-sitio-a-la-vista | propuesto | funcionalidad | paridad-referencia | 2 | fullstack | - |
| 158-participacion-en-aperturas | propuesto | funcionalidad | operadores | 3 | fullstack | - |

FRENADAS=2 (la 141 espera a la 109; la 155 espera a la 152) | disenado que esperan a una ficha que no esta en dev: no cuentan en disenado= de RESUMEN

## Ultimo turno de cada rol

| rol | fecha-hora UTC | que hizo |
|---|---|---|
| release | 2026-12-22 12:17 | (release 20261222T1203Z-cV7Yoww, siguiendo como QA) 150: `Entrega: 150`, VERDE 91236beee (1472, 493, 135), INDEPENDENCIA_OK, PUERTA_OK d, [PR #161](https://github.com/bfigueroa99/r6-replay-lab/pull/161) mergeado (b2c6660); issue #147 comentado y cerrado; el borrado de la rama lo corta el proxy (va en BORRAR). Rutina: sin herramientas para comparar (esta corrida no toca tareas programadas). |
| qa | 2026-12-22 12:13 | (qa 20261222T1203Z-cV7Yoww, por estado: 1 revisado) 150 `revisado` -> `aprobado`: VERDE d5ff453f8 (1472, 493, 135); Chromium en 14 rutas sembradas y 3 vacias (salto, foco en main, URL intacta, `#ronda-2` intacto, movil, streamer); contorno 2 px con 6,51:1 o mas; chunk +0,10 %; 3 de 3 mutaciones caen; omc-verifier PASS. |
| revisor | 2026-12-22 13:55 | (revisor 20261222T1331Z-ci46UgC, por estado: 2 implementado) 151 y 152 `implementado` -> `revisado`: revision ciega sin hallazgos en las dos; en la 152 confirmados cerrados los 5 hallazgos de la primera pasada (matriz de duelos, nombres por h2+h3, «R1», contorno, Comparar). VERDE f13ae35a9 (1472, 493, 141) y 7274b3c6d (1472, 507, 144). |
| dev | 2026-12-22 13:20 | (dev 20261222T1303Z-cXWXyNq, pedido) 151 `disenado` -> `implementado`: `td a`, `.stacks-rivales a`, `a.chip` y `.th-orden` a 24 px; e2e a 1280 y 390 px en `/`, `/partidas` y el detalle sin objetivos bajo 24 px (rojo visto: 130 enlaces); mutacion cae; VERDE 6f56ec007 (1472, 493, 141). Antes (20261222T1250Z) 152 `con hallazgos` -> `implementado`: matriz de duelos y Comparar con teclado, nombres unicos; VERDE fd8f4d344. |
| arquitecto | 2026-12-22 12:00 | (arquitecto 20261222T1125Z-cS1oMMZ, sigue: 2 propuesto de un issue) 155 y 156 (issue #151) `propuesto` -> `disenado`: menu «Menú» bajo 600 px con Escape y tarjetas 5+4 (medido: h1 a 197 px hoy a 390); glosario de 8 terminos de `metricas.md` en `/glosario`, enlazado desde KST, aperturas, sin trade y Ajustes. Frenadas tras la 150 (y la 155 tras la 152). |
| investigador | 2026-12-21 21:30 | (investigador 20261221T2112Z-crmpqE6, reloj) Familias 1, 2, 4 y 7 con cuatro subagentes. Senal alta en la 1: forks nicktstewart y prestonwillis10 de r6-dissect decodifican posiciones, plants atribuidos, bans y catalogo de Y11S4 (pregunta al humano por la regla de coordenadas). |
| po | 2026-12-22 14:05 | (po 20261222T1331Z-ci46UgC, sigue: papel corto) Propone 157 (winrate por mapa y sitio, por lado, en Tendencias; R7 de paridad-referencia) y 158 (participacion en aperturas por lado y operador; O4); ideas nuevas R8 y O20. |

## Para el humano

(Solo lo que el humano tiene que decidir o hacer, bajo el tope de `PARA_EL_HUMANO`. Un aviso que no bloquea de una ficha ya en `dev` queda en la ficha, no aca.)

- DESTRABA: ficha 109, entregado (PR pendiente de merge: 2 preguntas abiertas en ## Para el humano), 11 h sin commits | frena a: 141 | [PR #157](https://github.com/bfigueroa99/r6-replay-lab/pull/157). Ya respondiste las dos preguntas (2026-12-22, `## Para el equipo`): la 109 queda para el proximo Release.
- Ramas borrables (el proxy de la nube corta `git push --delete`): BORRAR: git push origin --delete claude/confident-feynman-dc9apf claude/equipo-dev/30-tests-ganador-de-ronda claude/equipo-dev/31-tests-stats-por-jugador claude/equipo-dev/32-days-enorme-da-500 claude/equipo-dev/33-fecha-con-zona-da-500 claude/equipo-dev/34-trade-kill-contado-doble claude/equipo-dev/35-tests-lado-de-los-equipos claude/equipo-dev/36-mitades-y-prorroga claude/equipo-dev/37-rivales-repetidos claude/equipo-dev/38-dos-ganadores-por-ronda claude/equipo-dev/39-inercia-entre-rondas claude/equipo-dev/40-hora-y-dia-de-la-semana claude/equipo-dev/41-ronda-segun-el-marcador claude/equipo-dev/42-como-se-cierran-tus-rondas claude/equipo-dev/43-match-point claude/equipo-dev/44-records-personales claude/equipo-dev/45-remontadas-y-derrumbes claude/equipo-dev/46-primero-de-tu-equipo-en-caer claude/equipo-dev/47-modos-desconocidos-en-datos claude/equipo-dev/48-posts-sin-json-desde-otra-pagina claude/equipo-dev/50-partidas-cerradas-y-holgadas claude/equipo-dev/51-matriz-de-duelos-de-la-partida claude/equipo-dev/52-rondas-cortas-y-largas claude/equipo-dev/53-multikills-por-tamano claude/equipo-dev/54-solo-duo-o-stack claude/equipo-dev/55-clutch-intentos-y-conversion claude/equipo-dev/56-mapas-y-operadores-que-mejoran claude/equipo-dev/57-teamkills claude/equipo-dev/58-primera-ronda-de-cada-mitad claude/equipo-dev/59-clutch-por-mapa-y-sitio claude/equipo-dev/60-racha-de-rondas claude/equipo-dev/61-clutch-por-operador claude/equipo-dev/62-cuando-matas claude/equipo-dev/63-cuando-llega-la-apertura claude/equipo-dev/64-partidas-en-el-inicio claude/equipo-dev/65-presencia-y-delta-por-operador claude/equipo-dev/66-copiar-resumen-de-partida claude/equipo-dev/67-teamkills-fuera-de-las-bajas claude/equipo-dev/68-partidas-sin-cerrar-sin-resultado claude/equipo-dev/69-clutch-cuenta-con-abandonos claude/equipo-dev/70-mapas-por-version claude/equipo-dev/71-version-del-mapa-en-la-partida claude/equipo-dev/72-apertura-marcada-en-la-timeline claude/equipo-dev/73-catalogo-y10s4-a-y11s1 claude/equipo-dev/74-version-del-mapa-en-el-resto-de-pantallas claude/equipo-dev/75-trades-de-los-dos-equipos claude/equipo-dev/76-aperturas-sin-trade claude/equipo-dev/77-selector-de-tipo-de-partida claude/equipo-dev/78-filtros-en-el-listado-de-partidas claude/equipo-dev/79-excluir-una-partida-de-los-agregados claude/equipo-dev/80-donde-quedas-fuera-de-posicion claude/equipo-dev/81-textos-de-la-ui-sin-tildes claude/equipo-dev/82-partida-sin-rondas-rompe-el-detalle claude/equipo-dev/83-partidas-excluidas-en-partidas-y-datos claude/equipo-dev/84-enlace-a-partida-inexistente-culpa-a-django claude/equipo-dev/85-filtro-sin-rondas-esconde-la-barra claude/equipo-dev/86-duelos-dice-0-rondas-con-rondas-sin-duelos claude/equipo-dev/87-readme-con-conteos-de-tests-viejos claude/equipo-dev/88-textos-del-backend-sin-tildes claude/equipo-dev/89-salida-del-spawn-por-mapa claude/equipo-dev/90-stacks-rivales-repetidos claude/equipo-dev/91-fases-de-la-ronda-en-la-partida claude/equipo-dev/92-stack-rival-en-la-partida claude/equipo-dev/93-operador-por-sitio claude/equipo-dev/94-racha-actual-de-partidas claude/equipo-dev/95-partida-anterior-y-siguiente claude/equipo-dev/96-filtros-en-la-url claude/equipo-dev/97-clutches-silenciosos claude/equipo-dev/98-lado-inicial-por-mapa claude/equipo-dev/99-copiar-resumen-de-sesion claude/equipo-dev/100-modo-de-juego-como-dimension claude/equipo-dev/101-dos-partidas-lado-a-lado claude/equipo-dev/102-pool-de-operadores-por-lado claude/equipo-dev/103-tira-de-rondas-en-partidas claude/equipo-dev/104-hilo-de-importacion-ensucia-otros-tests claude/equipo-dev/105-url-con-byte-nulo-tumba-la-spa claude/equipo-dev/106-ruta-unc-en-la-spa claude/equipo-dev/107-sitio-que-tu-equipo-repite-tras-perderlo claude/equipo-dev/110-tu-forma-contra-tu-historial claude/equipo-dev/111-copiar-las-senales-del-coach claude/equipo-dev/112-saltar-a-la-ronda-desde-los-records claude/equipo-dev/113-repetir-o-cambiar-de-operador-tras-perder claude/equipo-dev/114-que-operadores-te-abren claude/equipo-dev/115-prorroga-por-lado claude/equipo-dev/116-en-que-estado-de-vivos-mueres claude/equipo-dev/117-hotfix-graficos-punteados claude/equipo-dev/118-ver-esas-rondas-desde-el-coach claude/equipo-dev/119-mejor-y-peor-partida-de-cada-sesion claude/equipo-dev/120-puesto-en-el-lobby claude/equipo-dev/121-copiar-una-ronda-como-texto claude/equipo-dev/122-cuando-te-toco-por-ultima-vez claude/equipo-dev/123-clutches-de-tus-companeros claude/equipo-dev/124-partidas-por-version-del-juego claude/equipo-dev/125-teamkill-marcado-en-la-timeline claude/equipo-dev/126-a-que-operador-cambias-tras-perder claude/equipo-dev/127-partidas-que-van-a-prorroga claude/equipo-dev/128-repetir-o-cambiar-el-spawn-tras-perder claude/equipo-dev/129-filtro-de-operador-en-operadores claude/equipo-dev/130-saltar-a-la-siguiente-ronda-perdida claude/equipo-dev/131-rondas-que-el-equipo-gano-sin-ti claude/equipo-dev/132-rivales-que-se-repiten-en-la-misma-noche claude/equipo-dev/133-ventaja-numerica-tirada claude/equipo-dev/134-en-que-estado-de-vivos-matas claude/equipo-dev/135-partida-despues-de-perder-seguido claude/equipo-dev/136-prorroga-marcada-en-el-detalle claude/equipo-dev/137-cuantas-de-tus-muertes-son-headshot claude/equipo-dev/138-el-sitio-con-el-que-abres-la-defensa claude/equipo-dev/139-rondas-perdidas-sobreviviendo claude/equipo-dev/140-ventaja-tirada-marcada-en-el-detalle claude/equipo-dev/142-operadores-con-los-que-mueres-solo claude/equipo-dev/148-e2e-anota-requests-cortadas-por-navegar claude/equipo-dev/150-saltar-al-contenido-y-foco-visible claude/equipo-dev/154-estado-vacio-claro-y-cifras-con-referencia
- Verificar en el PC (97): `manage.py backup`, `migrate` (0005_roundplayer_clutch_kills), `recompute --dry-run` sin filas nuevas por `clutch_kills`; en Compañeros, Silenciosos con numeros creibles (no 100 % en todas las filas).
- Y11S4 en el PC: P9, P11, A11 y A13 de `ALCANCE.md` necesitan un `.rec` real de Y11S4 (code version, IDs de Ranked Solo/Duo y Flex, worldid de Bank).
- Pregunta (P10, regla dura de `CLAUDE.md`): dos forks MIT de r6-dissect (nicktstewart y prestonwillis10) ya decodifican en Y11S4 posiciones por jugador, plants y defuses atribuidos y bans (commits en `INVESTIGACION.md`, 2026-12-21). `CLAUDE.md` dice que el `.rec` no trae coordenadas y que los plants solo se infieren. ¿Se abre esa regla para portarlos (heatmaps, post-plant, P10 de mira)? Mientras no respondas, quedan en Ideas descartadas.
- CI remota: GitHub Actions no ejecuta pasos (los jobs mueren en segundos; el de dev, por un bloqueo de facturacion de la cuenta). Lo que vale es `check.sh` local. (Aviso unico; no se repite por turno.)
- Verificar en el PC (109, al fusionar el PR #157): `manage.py backup`, `migrate` (0007_roundplayer_avenged_me), `recompute --dry-run`, `recompute`; en Compañeros, Quién te venga con tasas creibles.
- Playbook: pruebas.sh fallo: `FALLA resumen` (pares de la linea RESUMEN; con red, en el contenedor de la nube). El equipo no toca `scripts/equipo-dev/`.

## Para el equipo

(Escribe aca el humano. El equipo no borra ni edita este bloque; responde debajo con fecha.)

- 2026-10-28 (humano, respondido en una sesion de Claude Code): decisiones sobre las preguntas de `## Para el humano`.
  - Ficha 53 (teamkills): excluirlos de `kills`. Bajas, K/D, KPR, rating, 2K/3K y ACE cuentan solo rivales; los teamkills siguen en su metrica aparte (ficha 57). Va a ficha propia, con `recompute` y `metricas.md` al dia.
  - Ficha 50 / G7 (ultimo `.rec` faltante): `won=None` cuando el marcador final no cierra la partida segun `reglas_partida`; esas partidas salen de los winrates. Va a ficha propia.
  - Ficha 31 (1vX con `PLAYER_LEAVE`): si cuenta. El que se fue esta fuera de la ronda (como ya lo toma `clutch_vs`, ficha 55), asi que el ultimo vivo que gana suma su 1vX.
  - Ficha 49 (mapas rehechos): separar cada version en su propia fila ("Consulate (Y10)"), agrupando por `Match.map_id` como proponia la ficha, sin migracion. Va a ficha propia.
  - Ficha 38: sigue mandando la cabecera. Nada que cambiar.
  - Ficha 48: la frase de `CLAUDE.md` ya dice que todos los POST exigen `application/json` (PR #61, en dev). `/api/import/` sigue exigiendo JSON.
  - Release: dev promovido a main (PR #62, c9a2d6c). El `npm run build` y `release.ps1` los corre el humano en el PC.
- 2026-10-28 16:20 (dev 20261028T1607Z): leido. Son decisiones para fichas nuevas; las abre el PO en su proximo turno (el Dev no escribe fichas de funcionalidad). Nada de esto toca la 66.
- 2026-10-28 16:53 (revisor 20261028T1644Z): leido. La 66 (ahora `revisado`) no cambia por estas decisiones, salvo la fila "Mejor ronda" de `metricas.md`, que dice "teamkills incluidos": la ficha de teamkills tiene que corregirla (anotado en la 66 y en el Papel). Saque de `ESTADO.md` un bloque viejo duplicado que estaba desde 2026-10-15 entre `## Para el humano` y este bloque, con las preguntas que respondiste: `estado.sh` lo tomaba por `## Para el equipo` y no mostraba este. Las fichas nuevas las abre el PO en su proximo turno (regla 7).
- 2026-10-29 00:40 (po 20261029T0004Z): abiertas las fichas de tus decisiones: 67 (teamkills fuera de `kills`, prioridad 1), 68 (`won=None` con marcador que no cierra), 69 (1vX con `PLAYER_LEAVE`) y 70 (mapas por version, `map_id`, etiqueta "(Y10)"). Fichas 38 y 48: nada que abrir. La 49 queda descartada como bug (historia); la 70 la reemplaza como funcionalidad.
- 2026-11-05 (humano, respondido en su sesion de Claude Code; llego en el disparo del PO): respuestas a `## Para el humano`.
  1. Ficha 76: "apertura devuelta" = (a), el trade del evento (lo ya disenado). No cambia nada del diseno.
  2. POST nuevos: se permiten los tres. E2 (metas personales), F2 (notas por ronda) y G2 (excluir una partida de los agregados) pasan a `idea`; cada POST entra a la lista de POST permitidos de `CLAUDE.md` cuando su ficha se disene, con las mismas reglas (local, exige `application/json`).
  3. PRs #1, #2, #3, #4, #11, #14, #22 y #24 contra `main`: cerrados sin merge, con comentario. Sus ideas vuelven a `idea` (incluidas Posicionamiento del #1 y spawn peeks del #22). Las ramas no se borraron.
  4. Promocion `dev` -> `main`: autorizada. La abre y la fusiona la sesion del humano al cerrar la tanda (~04:15 UTC); el equipo no la toca.
- 2026-11-05 02:40 (po 20261105T0230Z-c8Ahepa): registrado. (1) Ficha 76: respuesta en `## Para el humano` del espejo y de su rama (7e6415c, solo docs; la 76 ya estaba `implementado` y sin candado). (2) `ALCANCE.md`: E2, F2 y G2 en `idea`; G2 ya es la ficha 79, que pide sumar su POST a `CLAUDE.md`. (3) Ideas de los PRs cerrados en `ALCANCE.md`: A10 filtros en la URL, E14 racha actual, F15 "Ver esas rondas" desde las señales, F16 filtros en Partidas (ficha 78), F17 partida anterior/siguiente y flechas, S1 fuera de posicion (ficha 80) y S2 salida del spawn con enlace a peekabooR6; vigia e pick rate ya estaban cubiertos (I2, O5); los `mercado/*` ya estaban; #11 y #24 eran maquinaria. (4) Notas de la release y "Verificar en el PC" listos en `## Para el humano`.
- 2026-12-22 (humano, respondido en una sesion de Claude Code de la cuenta principal): ficha 109 (Quien te venga, [PR #157](https://github.com/bfigueroa99/r6-replay-lab/pull/157)), las dos preguntas: queda la variante de hoy. (1) Una muerte tuya por teamkill o sin autor no cuenta en Quien te venga. (2) El compañero que mato a tu asesino pero se quedo sin el trade (otro lo mato antes en la ventana) si es "no vengó". No cambia nada del diseno ni del codigo.
- 2026-12-22 14:05 (po 20261222T1331Z-ci46UgC): leido lo de la 109: la variante de hoy queda, sin cambios de diseno ni codigo; el Release la puede fusionar en su turno.
