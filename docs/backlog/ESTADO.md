# Estado del equipo de desarrollo autonomo

actualizado: 2026-12-22 03:00 UTC por dev (sesion 20261222T0249Z-c94dc9R; motivo: por estado: 7 disenado, lugar en cola; corrida a mano de la rotacion de turnos-loops, relevo 2)
playbook: origin/dev@c434891
rutina: TURNOS_SIN_RASTRO=0 en 48 h | 0 de 1 en 7 dias; sin herramientas para comparar (este turno lo lanzo a mano la rotacion de loops de la cuenta, turnos-loops, que no toca tareas programadas)
en vacio: TURNOS_EN_VACIO=0 de 3 en 48 h | 0 de 3 en 7 dias (turnos que no dejaron otro commit que ESTADO.md)
issues: ISSUES=bfigueroa99/r6-replay-lab: 5 abiertos | pedidos 0 | en curso 5 | esperando a una persona 0 | para cerrar o verificar 0 | ignorados 0 | sin confianza 0; triados en este turno: ninguno
pausa: no

## Cola (items con codigo, esperando al humano o en trabajo)

| rama | ficha | estado | horas sin commits | PR / compare |
|---|---|---|---|---|
| claude/equipo-dev/109-quien-te-venga | docs/backlog/109-quien-te-venga.md | entregado (PR pendiente de merge: 2 preguntas abiertas en ## Para el humano) | 0 | [PR #157](https://github.com/bfigueroa99/r6-replay-lab/pull/157) |
| claude/equipo-dev/142-operadores-con-los-que-mueres-solo | docs/backlog/142-operadores-con-los-que-mueres-solo.md | revisado | 0 | [compare](https://github.com/bfigueroa99/r6-replay-lab/compare/dev...claude/equipo-dev/142-operadores-con-los-que-mueres-solo?expand=1) |
| claude/equipo-dev/154-estado-vacio-claro-y-cifras-con-referencia | docs/backlog/154-estado-vacio-claro-y-cifras-con-referencia.md | implementado | 0 | [compare](https://github.com/bfigueroa99/r6-replay-lab/compare/dev...claude/equipo-dev/154-estado-vacio-claro-y-cifras-con-referencia?expand=1) |

COLA=3 (tope 4)  TOTAL=3 (tope 6)
RESUMEN propuesto=6 disenado=6 en_curso=0 huerfanas=0 implementado=0 revisado=0 con_hallazgos=0 aprobado=0 entregado=0 espera_humano=1 cola=3 total=3 tope_cola=4 tope_total=6 tope_propuesto=6 tope_disenado=3 ideas_libres=122 sin_merge=no pausa=no sin_rastro_48h=0 bloqueadas=2 estancadas=0 pedidos_papel=2 pedidos=0

(En el contexto c94dc9R: 140 entro a dev con el [PR #156](https://github.com/bfigueroa99/r6-replay-lab/pull/156) (f680e5e) y 148 con el [PR #158](https://github.com/bfigueroa99/r6-replay-lab/pull/158) (c434891); 109 entregada en el [PR #157](https://github.com/bfigueroa99/r6-replay-lab/pull/157), pendiente de merge por dos preguntas abiertas; 142 revisada y 154 implementada.)

## Orden de merge sugerido

`git merge-tree --write-tree` por pares entre 109, 142 y 154: sin conflictos.

1. `claude/equipo-dev/142-operadores-con-los-que-mueres-solo` (revisado: falta QA de otro contexto, no c94dc9R).
2. `claude/equipo-dev/154-estado-vacio-claro-y-cifras-con-referencia` (implementado: falta revision de otro contexto, no c94dc9R; toca `styles.css`, como las 150 a 153).
3. `claude/equipo-dev/109-quien-te-venga` (entregado, [PR #157](https://github.com/bfigueroa99/r6-replay-lab/pull/157): espera tus respuestas; migracion 0007). Libera la 141.

## Alcance

- Funcionalidades que llegaron a `dev` en los ultimos 7 dias (`DEV_7D`): DEV_7D=funcionalidad:4 (136-prorroga-marcada-en-el-detalle 139-rondas-perdidas-sobreviviendo 140-ventaja-tirada-marcada-en-el-detalle 83-partidas-excluidas-en-partidas-y-datos) otros:1 (fichas que llegaron a dev en 7 dias)
- Epicas en curso: revision-de-rondas: 136, 139 y 140 en dev; datos: 79 y 83 en dev; escuadra: 109 entregada (PR #157), 141 (frenada tras la 109) y 144 en papel; operadores: 142 revisada, falta QA; los bugs de UX 150 a 153, libres desde que la 140 entro a dev; UX del issue #151: 154 implementada
- Papel: PAPEL_TIPOS=funcionalidad:9 otros:4 (propuesto y disenado; la directiva pide 3 funcionalidades antes de tests sueltos). Cola: COLA_TIPOS=funcionalidad:3 de 3 ramas de trabajo.
- `ALCANCE.md`: ALCANCE=backlog, ideas libres: 122. Ideas nuevas de este turno: ninguna
- Investigacion: ultima entrada 2026-12-21 (familias 1, 2, 4 y 7)
- Rotacion: ROTACION=saturadas (4 o mas de las ultimas 10): ninguna | sin entrega: ninguna
- Ciclo: CICLO=65h de reclamo a dev, mediana de las ultimas 10 funcionalidades (ficha:horas 140:5 83:4 139:804 136:907 79:773 138:153 137:105 134:26 135:0 132:0)

## Papel (rama backlog)

| ficha | estado | tipo | epica | prioridad | area | candado |
|---|---|---|---|---|---|---|
| 141-companeros-que-pierden-vivos | disenado | funcionalidad | escuadra | 3 | fullstack | - |
| 143-quien-cierra-la-ronda | disenado | funcionalidad | impacto | 3 | fullstack | - |
| 144-companeros-por-lado | propuesto | funcionalidad | escuadra | 3 | fullstack | - |
| 145-ultima-ronda-antes-del-cambio-de-lado | propuesto | funcionalidad | lado-y-marcador | 3 | fullstack | - |
| 146-que-mapas-te-tocan | propuesto | funcionalidad | progreso | 3 | fullstack | - |
| 147-headshots-que-recibes-por-operador-rival | disenado | funcionalidad | rivales | 3 | fullstack | - |
| 149-csv-por-ronda-y-jugador | propuesto | funcionalidad | exportar | 3 | fullstack | - |
| 150-saltar-al-contenido-y-foco-visible | disenado | bug | - | 1 | frontend | - |
| 151-objetivos-de-toque-de-24-px | disenado | bug | - | 1 | frontend | - |
| 152-tablas-con-scroll-desplazables-con-teclado | disenado | bug | - | 1 | frontend | - |
| 153-resultado-de-importar-a-la-vista | disenado | bug | - | 1 | frontend | - |
| 155-navegacion-compacta-en-movil | propuesto | funcionalidad | - | 1 | frontend | - |
| 156-glosario-de-metricas | propuesto | funcionalidad | - | 1 | frontend | - |

FRENADAS=1 (la 141 espera a la 109) | disenado que esperan a una ficha que no esta en dev: no cuentan en disenado= de RESUMEN

## Ultimo turno de cada rol

| rol | fecha-hora UTC | que hizo |
|---|---|---|
| release | 2026-12-22 02:44 | (release 20261222T0234Z-c94dc9R, siguiendo como QA) 148: `Entrega: 148`, VERDE 5518cf1b1 (1463, 478, 129), PUERTA_OK d, [PR #158](https://github.com/bfigueroa99/r6-replay-lab/pull/158) mergeado (c434891). Antes, 02:31 (sesion 20261222T0210Z-c94dc9R): 140 por el [PR #156](https://github.com/bfigueroa99/r6-replay-lab/pull/156) (f680e5e) y 109 entregada en el [PR #157](https://github.com/bfigueroa99/r6-replay-lab/pull/157), pendiente de merge (condicion c). Rutina: sin herramientas para comparar. pruebas.sh: FALLAN 1 (resumen). |
| qa | 2026-12-22 02:39 | (qa 20261222T0234Z-c94dc9R, por estado: 1 revisado) 148 `revisado` -> `aprobado`: merge de dev, VERDE a2196ab43 (1463, 478, 129); `consola.spec.js` 3 passed; 2 mutaciones caen y 1 sobrevive (tramo en camino sin test, MEDIUM); un 404 sigue contando; el test del repro 8/8 con 4 CPU al 100 %; omc-verifier PASS. Antes, 02:22 en este contexto (sesion 20261222T0210Z-c94dc9R): 140 y 109 aprobadas. |
| revisor | 2026-12-22 02:49 | (revisor 20261222T0245Z-c94dc9R, por estado: 1 implementado) 142 `implementado` -> `revisado`: merge de dev, VERDE 601e1db6f (1472, 485, 130); revision ciega en dos ejes (estandares e intencion): aprobar, 4 LOW confirmados (e2e de «vs. resto» con el mismo redondeo, «vs. resto» sin el n del resto, redondeo repetido, resta de redondeados). |
| dev | 2026-12-22 03:00 | (dev 20261222T0249Z-c94dc9R, por estado: 7 disenado, lugar en cola) 154 `disenado` -> `implementado`: marca ▲/▼ y referencia del umbral en las 9 tarjetas con color del Inicio y en Ganados de Duelos; Inicio vacio con h1, MatchReplay y enlace a Ajustes, un solo «Importar replays»; TDD rojo visto; revision ciega 2 MEDIUM y 4 LOW (3 arreglados); VERDE 6b1b63173 (1463, 486, 131). |
| arquitecto | 2026-12-22 02:09 | (arquitecto 20261222T0207Z-ciYoKui, por estado: pedidos de issues) 153 (issue #150) y 151 (issue #148) `propuesto` -> `disenado`: aviso de importar fijo abajo, siempre en un `role=status`, con Cerrar fuera del status y foco devuelto; 24 px en `td a`, `.th-orden` y `a.chip`, con un e2e que mide a 1280 y 390 px. Las dos frenadas tras la 140 (styles.css). Antes, en este mismo contexto: 152 y 154. |
| investigador | 2026-12-21 21:30 | (investigador 20261221T2112Z-crmpqE6, reloj) Familias 1, 2, 4 y 7 con cuatro subagentes. Senal alta en la 1: forks nicktstewart y prestonwillis10 de r6-dissect decodifican posiciones, plants atribuidos, bans y catalogo de Y11S4 (pregunta al humano por la regla de coordenadas). |
| po | 2026-12-21 20:39 | (po 20261221T2020Z-crmpqE6, sigue: 5 pedidos) Tria los issues #147 a #151 del estudio de UX -> fichas 150 a 156 (prioridad 1), con comentario y `loop:en-curso`. |

## Para el humano

(Solo lo que el humano tiene que decidir o hacer, bajo el tope de `PARA_EL_HUMANO`. Un aviso que no bloquea de una ficha ya en `dev` queda en la ficha, no aca.)

- DESTRABA: ficha 109, entregado (PR pendiente de merge: 2 preguntas abiertas en ## Para el humano) | frena a: 141 | [PR #157](https://github.com/bfigueroa99/r6-replay-lab/pull/157). Preguntas: (1) una muerte tuya por teamkill o sin autor, ¿cuenta en Quién te venga? (hoy no); (2) el compañero que mato a tu asesino sin quedarse con el trade, ¿es "no vengó"? (hoy si). Basta con decir que la variante de hoy queda.
- Ramas borrables (el proxy de la nube corta `git push --delete`): BORRAR: git push origin --delete claude/confident-feynman-dc9apf claude/equipo-dev/30-tests-ganador-de-ronda claude/equipo-dev/31-tests-stats-por-jugador claude/equipo-dev/32-days-enorme-da-500 claude/equipo-dev/33-fecha-con-zona-da-500 claude/equipo-dev/34-trade-kill-contado-doble claude/equipo-dev/35-tests-lado-de-los-equipos claude/equipo-dev/36-mitades-y-prorroga claude/equipo-dev/37-rivales-repetidos claude/equipo-dev/38-dos-ganadores-por-ronda claude/equipo-dev/39-inercia-entre-rondas claude/equipo-dev/40-hora-y-dia-de-la-semana claude/equipo-dev/41-ronda-segun-el-marcador claude/equipo-dev/42-como-se-cierran-tus-rondas claude/equipo-dev/43-match-point claude/equipo-dev/44-records-personales claude/equipo-dev/45-remontadas-y-derrumbes claude/equipo-dev/46-primero-de-tu-equipo-en-caer claude/equipo-dev/47-modos-desconocidos-en-datos claude/equipo-dev/48-posts-sin-json-desde-otra-pagina claude/equipo-dev/50-partidas-cerradas-y-holgadas claude/equipo-dev/51-matriz-de-duelos-de-la-partida claude/equipo-dev/52-rondas-cortas-y-largas claude/equipo-dev/53-multikills-por-tamano claude/equipo-dev/54-solo-duo-o-stack claude/equipo-dev/55-clutch-intentos-y-conversion claude/equipo-dev/56-mapas-y-operadores-que-mejoran claude/equipo-dev/57-teamkills claude/equipo-dev/58-primera-ronda-de-cada-mitad claude/equipo-dev/59-clutch-por-mapa-y-sitio claude/equipo-dev/60-racha-de-rondas claude/equipo-dev/61-clutch-por-operador claude/equipo-dev/62-cuando-matas claude/equipo-dev/63-cuando-llega-la-apertura claude/equipo-dev/64-partidas-en-el-inicio claude/equipo-dev/65-presencia-y-delta-por-operador claude/equipo-dev/66-copiar-resumen-de-partida claude/equipo-dev/67-teamkills-fuera-de-las-bajas claude/equipo-dev/68-partidas-sin-cerrar-sin-resultado claude/equipo-dev/69-clutch-cuenta-con-abandonos claude/equipo-dev/70-mapas-por-version claude/equipo-dev/71-version-del-mapa-en-la-partida claude/equipo-dev/72-apertura-marcada-en-la-timeline claude/equipo-dev/73-catalogo-y10s4-a-y11s1 claude/equipo-dev/74-version-del-mapa-en-el-resto-de-pantallas claude/equipo-dev/75-trades-de-los-dos-equipos claude/equipo-dev/76-aperturas-sin-trade claude/equipo-dev/77-selector-de-tipo-de-partida claude/equipo-dev/78-filtros-en-el-listado-de-partidas claude/equipo-dev/79-excluir-una-partida-de-los-agregados claude/equipo-dev/80-donde-quedas-fuera-de-posicion claude/equipo-dev/81-textos-de-la-ui-sin-tildes claude/equipo-dev/82-partida-sin-rondas-rompe-el-detalle claude/equipo-dev/83-partidas-excluidas-en-partidas-y-datos claude/equipo-dev/84-enlace-a-partida-inexistente-culpa-a-django claude/equipo-dev/85-filtro-sin-rondas-esconde-la-barra claude/equipo-dev/86-duelos-dice-0-rondas-con-rondas-sin-duelos claude/equipo-dev/87-readme-con-conteos-de-tests-viejos claude/equipo-dev/88-textos-del-backend-sin-tildes claude/equipo-dev/89-salida-del-spawn-por-mapa claude/equipo-dev/90-stacks-rivales-repetidos claude/equipo-dev/91-fases-de-la-ronda-en-la-partida claude/equipo-dev/92-stack-rival-en-la-partida claude/equipo-dev/93-operador-por-sitio claude/equipo-dev/94-racha-actual-de-partidas claude/equipo-dev/95-partida-anterior-y-siguiente claude/equipo-dev/96-filtros-en-la-url claude/equipo-dev/97-clutches-silenciosos claude/equipo-dev/98-lado-inicial-por-mapa claude/equipo-dev/99-copiar-resumen-de-sesion claude/equipo-dev/100-modo-de-juego-como-dimension claude/equipo-dev/101-dos-partidas-lado-a-lado claude/equipo-dev/102-pool-de-operadores-por-lado claude/equipo-dev/103-tira-de-rondas-en-partidas claude/equipo-dev/104-hilo-de-importacion-ensucia-otros-tests claude/equipo-dev/105-url-con-byte-nulo-tumba-la-spa claude/equipo-dev/106-ruta-unc-en-la-spa claude/equipo-dev/107-sitio-que-tu-equipo-repite-tras-perderlo claude/equipo-dev/110-tu-forma-contra-tu-historial claude/equipo-dev/111-copiar-las-senales-del-coach claude/equipo-dev/112-saltar-a-la-ronda-desde-los-records claude/equipo-dev/113-repetir-o-cambiar-de-operador-tras-perder claude/equipo-dev/114-que-operadores-te-abren claude/equipo-dev/115-prorroga-por-lado claude/equipo-dev/116-en-que-estado-de-vivos-mueres claude/equipo-dev/117-hotfix-graficos-punteados claude/equipo-dev/118-ver-esas-rondas-desde-el-coach claude/equipo-dev/119-mejor-y-peor-partida-de-cada-sesion claude/equipo-dev/120-puesto-en-el-lobby claude/equipo-dev/121-copiar-una-ronda-como-texto claude/equipo-dev/122-cuando-te-toco-por-ultima-vez claude/equipo-dev/123-clutches-de-tus-companeros claude/equipo-dev/124-partidas-por-version-del-juego claude/equipo-dev/125-teamkill-marcado-en-la-timeline claude/equipo-dev/126-a-que-operador-cambias-tras-perder claude/equipo-dev/127-partidas-que-van-a-prorroga claude/equipo-dev/128-repetir-o-cambiar-el-spawn-tras-perder claude/equipo-dev/129-filtro-de-operador-en-operadores claude/equipo-dev/130-saltar-a-la-siguiente-ronda-perdida claude/equipo-dev/131-rondas-que-el-equipo-gano-sin-ti claude/equipo-dev/132-rivales-que-se-repiten-en-la-misma-noche claude/equipo-dev/133-ventaja-numerica-tirada claude/equipo-dev/134-en-que-estado-de-vivos-matas claude/equipo-dev/135-partida-despues-de-perder-seguido claude/equipo-dev/136-prorroga-marcada-en-el-detalle claude/equipo-dev/137-cuantas-de-tus-muertes-son-headshot claude/equipo-dev/138-el-sitio-con-el-que-abres-la-defensa claude/equipo-dev/139-rondas-perdidas-sobreviviendo claude/equipo-dev/140-ventaja-tirada-marcada-en-el-detalle claude/equipo-dev/148-e2e-anota-requests-cortadas-por-navegar
- Release: RELEASE=dev lleva 82 commits que main no tiene (promover: https://github.com/bfigueroa99/r6-replay-lab/compare/main...dev?expand=1)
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
