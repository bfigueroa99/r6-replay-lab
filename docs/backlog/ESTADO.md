# Estado del equipo de desarrollo autonomo

actualizado: 2026-12-23 22:15 UTC por qa, release, dev y po (sesion 20261223T2127Z-r6it22; motivo: por estado: 1 revisado)
playbook: origin/dev@9594fa73
rutina: TURNOS_SIN_RASTRO=no aplica: los turnos los lanza la rotacion bfigueroa99/turnos-loops, sin disparos fijos que contar (docs/backlog/README.md, Quien dispara)
en vacio: TURNOS_EN_VACIO=0 de 10 en 48 h | 0 de 11 en 7 dias (turnos que no dejaron otro commit que ESTADO.md)
issues: ISSUES=bfigueroa99/r6-replay-lab: 0 abiertos | pedidos 0 | en curso 0 | esperando a una persona 0 | para cerrar o verificar 0 | ignorados 0 | sin confianza 0; triados en este turno: ninguno
pausa: no

## Cola (items con codigo, esperando al humano o en trabajo)

| rama | ficha | estado | horas sin commits | PR / compare |
|---|---|---|---|---|
| claude/equipo-dev/149-csv-por-ronda-y-jugador | docs/backlog/149-csv-por-ronda-y-jugador.md | entregado | 0 | [compare](https://github.com/bfigueroa99/r6-replay-lab/compare/dev...claude/equipo-dev/149-csv-por-ronda-y-jugador?expand=1) |
| claude/equipo-dev/163-nota-de-teamkills-al-reves | docs/backlog/163-nota-de-teamkills-al-reves.md | en curso 2026-12-23 (candado dev 2026-12-23T22:06Z) | 0 | [compare](https://github.com/bfigueroa99/r6-replay-lab/compare/dev...claude/equipo-dev/163-nota-de-teamkills-al-reves?expand=1) |
| claude/equipo-dev/164-tendencia-sin-el-ruido-de-cada-partida | docs/backlog/164-tendencia-sin-el-ruido-de-cada-partida.md | implementado | 0 | [compare](https://github.com/bfigueroa99/r6-replay-lab/compare/dev...claude/equipo-dev/164-tendencia-sin-el-ruido-de-cada-partida?expand=1) |

COLA=3/4  TOTAL=3/6
RESUMEN propuesto=6 disenado=1 en_curso=1 huerfanas=0 implementado=0 revisado=0 con_hallazgos=0 aprobado=0 entregado=1 espera_humano=0 cola=3 total=3 tope_cola=4 tope_total=6 tope_propuesto=6 tope_disenado=3 ideas_libres=138 sin_merge=no pausa=no sin_rastro_48h=0 bloqueadas=1 estancadas=0 pedidos_papel=0 pedidos=0

## Orden de merge sugerido

`git merge-tree --write-tree` de cada una con dev 9594fa73 y por pares: ninguna choca.

1. `claude/equipo-dev/149-csv-por-ronda-y-jugador`: entregado.
2. `claude/equipo-dev/163-nota-de-teamkills-al-reves`: en curso 2026-12-23.
3. `claude/equipo-dev/164-tendencia-sin-el-ruido-de-cada-partida`: implementado.

## Alcance

- Funcionalidades que llegaron a `dev` en los ultimos 7 dias (`DEV_7D`): 18 (83, 109, 136, 139, 140, 141, 142, 143, 144, 145, 146, 147, 154, 155, 156, 157, 158, 159).
- Epicas en curso: revision-de-rondas: 159 en dev, 168 en papel; progreso: 146 en dev, 164 en cola, 165 en papel; operadores: 158 en dev; exportar: 149, y 170 en papel; escuadra: 109, 141 y 144 en dev, 167 en papel; lado-y-marcador: 145 en dev, 160 en papel; datos: 161 en papel.
- Papel: PAPEL_TIPOS=funcionalidad:6 otros:2 (propuesto y disenado; la directiva pide 3 funcionalidades antes de tests sueltos). Cola: COLA_TIPOS=funcionalidad:2 de 3 ramas de trabajo.
- `ALCANCE.md`: 138 ideas libres. Ideas nuevas de este turno: E29 (la tabla detras del grafico por partida), F35 (que tienen en comun las rondas encontradas), T36 (los enlaces de las tablas se ven como enlaces); H17 nacio como ficha 170.
- Investigacion: ultima entrada: 2026-12-21.
- Rotacion: ROTACION=saturadas (4 o mas de las ultimas 10): ninguna | sin entrega: ninguna
- Ciclo: CICLO=1h de reclamo a dev, mediana de las ultimas 10 funcionalidades (ficha:horas 158:1 159:2 146:1 144:1 145:1 157:1 141:1 147:0 143:20 109:33)

## Papel (rama backlog)

| ficha | estado | tipo | epica | prioridad | area | candado |
|---|---|---|---|---|---|---|
| 49-mapas-rehechos-mezclan-lados | descartado (premisa falsa: las versiones de un mapa ya comparten slug y nombre; separarlas es decision de producto P10) | bug | temporada-y-modo | 2 | backend | - |
| 108-rivales-que-te-abren | descartado (premisa falsa: Duelos, tabla Por rival, ya tiene la columna De apertura con le abriste-te abrió por rival, con el mismo criterio de nemesis, sin teamkills y con los filtros globales) | funcionalidad | rivales | 3 | fullstack | - |
| 149-csv-por-ronda-y-jugador | en curso | funcionalidad | exportar | 3 | fullstack | - |
| 160-primera-baja-del-equipo-por-mapa | disenado | funcionalidad | lado-y-marcador | 3 | fullstack | - |
| 161-partidas-con-rondas-que-faltan | propuesto | funcionalidad | datos | 3 | fullstack | - |
| 163-nota-de-teamkills-al-reves | en curso | bug | - | 2 | frontend | - |
| 164-tendencia-sin-el-ruido-de-cada-partida | en curso | funcionalidad | progreso | 2 | fullstack | - |
| 165-esta-partida-contra-tu-media-del-mapa | disenado | funcionalidad | progreso | 3 | fullstack | - |
| 166-resumen-de-ronda-sin-abandonos | propuesto | bug | - | 2 | backend | - |
| 167-a-cuantos-companeros-vengas | propuesto | funcionalidad | escuadra | 3 | fullstack | - |
| 168-recorrer-las-rondas-encontradas | propuesto | funcionalidad | revision-de-rondas | 2 | frontend | - |
| 169-dos-detalles-del-buscador-de-rondas | propuesto | bug | - | 4 | frontend | - |
| 170-csv-de-todas-las-rondas-encontradas | propuesto | funcionalidad | exportar | 3 | fullstack | - |

FRENADAS=1 (la 160 espera a la 149) | disenado que esperan a una ficha que no esta en dev: no cuentan en disenado= de RESUMEN

## Ultimo turno de cada rol

| rol | fecha-hora UTC | que hizo |
|---|---|---|
| release | 2026-12-23 22:15 | (sesion 20261223T2127Z-r6it22) 159 `aprobado` -> `entregado` -> en dev, [PR #178](https://github.com/bfigueroa99/r6-replay-lab/pull/178) (453b763a), VERDE 736b92da9 (1619, 574, 189). Pruebas del playbook ok (29). En paralelo o antes, (release 20261223T2112Z-r6it19) la 162 la fusiono otra sesion mientras arrancaba ([PR #177](https://github.com/bfigueroa99/r6-replay-lab/pull/177)); mantenimiento: ramas contra dev y pruebas del playbook ok (29). |
| qa | 2026-12-23 22:15 | (sesion 20261223T2127Z-r6it22) 159 `revisado` -> `aprobado`: 81 combinaciones de tipo y resultado contra SQL directo sin diferencias, teclado, contraste y cinco anchos, cuatro mutaciones en rojo. En paralelo o antes, (qa 20261223T2121Z-r6it20) la 159 la tenia otra sesion: reviso la 158 (fila revisor). |
| revisor | 2026-12-23 21:38 | (sesion 20261223T2121Z-r6it20) 158 `implementado` -> `revisado`, 1 LOW (la celda y la nota pueden diferir en 1 punto por doble redondeo, a T33). VERDE 248631a7c (1597, 573, 183). En paralelo o antes, (revisor 20261223T2112Z-r6it19) 149 `implementado` -> `revisado`, 1 LOW (decimales con punto en Excel en español, a Verificar en el PC). VERDE b9fe1e4f8 (1610, 568, 183). |
| dev | 2026-12-23 22:15 | (sesion 20261223T2127Z-r6it22) 164 `disenado` -> `implementado`: linea de tus ultimas 10 partidas en Inicio y Tendencias, con cada partida como punto. VERDE 0a1d2d9b5 (1629, 592, 191). En paralelo o antes, (dev 20261223T2005Z-r6it16) 149 `disenado` -> `implementado`: CSV de tus rondas en Datos, un jugador por fila; `won` vacio si la ronda no tiene ganador. VERDE 2e90200e0 (1594, 558, 182). |
| arquitecto | 2026-12-23 21:38 | (sesion 20261223T2121Z-r6it20) 160 `propuesto` -> `disenado`, con un spike sobre `seed_demo` (3 consultas); espera a la 149 y la 159. En paralelo o antes, (arquitecto 20261223T2112Z-r6it19) 163, 164 y 165 `propuesto` -> `disenado`. La 163 corrige su criterio: un teamkill que abre la ronda si suma en el Rating. La 164 sale de un spike con capturas: partida suelta en puntos, ventana en linea, y el Rating cambia de color porque naranja y ambar no se distinguen. |
| investigador | 2026-12-21 21:30 | (investigador 20261221T2112Z-crmpqE6, reloj) Familias 1, 2, 4 y 7 con cuatro subagentes. Senal alta en la 1: forks nicktstewart y prestonwillis10 de r6-dissect decodifican posiciones, plants atribuidos, bans y catalogo de Y11S4 (pregunta al humano por la regla de coordenadas). |
| po | 2026-12-23 22:15 | (sesion 20261223T2127Z-r6it22) propone 168 (recorrer las rondas encontradas), 169 (foco y 100 % obvio del buscador) y 170 (el CSV de Rondas y Partidas trae todo); ideas E29, F35 y T36. En paralelo o antes, (po 20261223T2121Z-r6it20) propone 166 (bug: el resumen de la ronda no ve a quien se fue y llama duelo a un teamkill) y 167 (a cuantos compañeros vengas); ideas C23, F34, T32 y T33. |

## Para el humano

(Solo lo que el humano tiene que decidir o hacer, bajo el tope de `PARA_EL_HUMANO`. Un aviso que no bloquea de una ficha ya en `dev` queda en la ficha, no aca.)

- Ramas borrables (el proxy de la nube corta `git push --delete`): BORRAR: git push origin --delete claude/confident-feynman-dc9apf claude/equipo-dev/30-tests-ganador-de-ronda claude/equipo-dev/31-tests-stats-por-jugador claude/equipo-dev/32-days-enorme-da-500 claude/equipo-dev/33-fecha-con-zona-da-500 claude/equipo-dev/34-trade-kill-contado-doble claude/equipo-dev/35-tests-lado-de-los-equipos claude/equipo-dev/36-mitades-y-prorroga claude/equipo-dev/37-rivales-repetidos claude/equipo-dev/38-dos-ganadores-por-ronda claude/equipo-dev/39-inercia-entre-rondas claude/equipo-dev/40-hora-y-dia-de-la-semana claude/equipo-dev/41-ronda-segun-el-marcador claude/equipo-dev/42-como-se-cierran-tus-rondas claude/equipo-dev/43-match-point claude/equipo-dev/44-records-personales claude/equipo-dev/45-remontadas-y-derrumbes claude/equipo-dev/46-primero-de-tu-equipo-en-caer claude/equipo-dev/47-modos-desconocidos-en-datos claude/equipo-dev/48-posts-sin-json-desde-otra-pagina claude/equipo-dev/50-partidas-cerradas-y-holgadas claude/equipo-dev/51-matriz-de-duelos-de-la-partida claude/equipo-dev/52-rondas-cortas-y-largas claude/equipo-dev/53-multikills-por-tamano claude/equipo-dev/54-solo-duo-o-stack claude/equipo-dev/55-clutch-intentos-y-conversion claude/equipo-dev/56-mapas-y-operadores-que-mejoran claude/equipo-dev/57-teamkills claude/equipo-dev/58-primera-ronda-de-cada-mitad claude/equipo-dev/59-clutch-por-mapa-y-sitio claude/equipo-dev/60-racha-de-rondas claude/equipo-dev/61-clutch-por-operador claude/equipo-dev/62-cuando-matas claude/equipo-dev/63-cuando-llega-la-apertura claude/equipo-dev/64-partidas-en-el-inicio claude/equipo-dev/65-presencia-y-delta-por-operador claude/equipo-dev/66-copiar-resumen-de-partida claude/equipo-dev/67-teamkills-fuera-de-las-bajas claude/equipo-dev/68-partidas-sin-cerrar-sin-resultado claude/equipo-dev/69-clutch-cuenta-con-abandonos claude/equipo-dev/70-mapas-por-version claude/equipo-dev/71-version-del-mapa-en-la-partida claude/equipo-dev/72-apertura-marcada-en-la-timeline claude/equipo-dev/73-catalogo-y10s4-a-y11s1 claude/equipo-dev/74-version-del-mapa-en-el-resto-de-pantallas claude/equipo-dev/75-trades-de-los-dos-equipos claude/equipo-dev/76-aperturas-sin-trade claude/equipo-dev/77-selector-de-tipo-de-partida claude/equipo-dev/78-filtros-en-el-listado-de-partidas claude/equipo-dev/79-excluir-una-partida-de-los-agregados claude/equipo-dev/80-donde-quedas-fuera-de-posicion claude/equipo-dev/81-textos-de-la-ui-sin-tildes claude/equipo-dev/82-partida-sin-rondas-rompe-el-detalle claude/equipo-dev/83-partidas-excluidas-en-partidas-y-datos claude/equipo-dev/84-enlace-a-partida-inexistente-culpa-a-django claude/equipo-dev/85-filtro-sin-rondas-esconde-la-barra claude/equipo-dev/86-duelos-dice-0-rondas-con-rondas-sin-duelos claude/equipo-dev/87-readme-con-conteos-de-tests-viejos claude/equipo-dev/88-textos-del-backend-sin-tildes claude/equipo-dev/89-salida-del-spawn-por-mapa claude/equipo-dev/90-stacks-rivales-repetidos claude/equipo-dev/91-fases-de-la-ronda-en-la-partida claude/equipo-dev/92-stack-rival-en-la-partida claude/equipo-dev/93-operador-por-sitio claude/equipo-dev/94-racha-actual-de-partidas claude/equipo-dev/95-partida-anterior-y-siguiente claude/equipo-dev/96-filtros-en-la-url claude/equipo-dev/97-clutches-silenciosos claude/equipo-dev/98-lado-inicial-por-mapa claude/equipo-dev/99-copiar-resumen-de-sesion claude/equipo-dev/100-modo-de-juego-como-dimension claude/equipo-dev/101-dos-partidas-lado-a-lado claude/equipo-dev/102-pool-de-operadores-por-lado claude/equipo-dev/103-tira-de-rondas-en-partidas claude/equipo-dev/104-hilo-de-importacion-ensucia-otros-tests claude/equipo-dev/105-url-con-byte-nulo-tumba-la-spa claude/equipo-dev/106-ruta-unc-en-la-spa claude/equipo-dev/107-sitio-que-tu-equipo-repite-tras-perderlo claude/equipo-dev/109-quien-te-venga claude/equipo-dev/110-tu-forma-contra-tu-historial claude/equipo-dev/111-copiar-las-senales-del-coach claude/equipo-dev/112-saltar-a-la-ronda-desde-los-records claude/equipo-dev/113-repetir-o-cambiar-de-operador-tras-perder claude/equipo-dev/114-que-operadores-te-abren claude/equipo-dev/115-prorroga-por-lado claude/equipo-dev/116-en-que-estado-de-vivos-mueres claude/equipo-dev/117-hotfix-graficos-punteados claude/equipo-dev/118-ver-esas-rondas-desde-el-coach claude/equipo-dev/119-mejor-y-peor-partida-de-cada-sesion claude/equipo-dev/120-puesto-en-el-lobby claude/equipo-dev/121-copiar-una-ronda-como-texto claude/equipo-dev/122-cuando-te-toco-por-ultima-vez claude/equipo-dev/123-clutches-de-tus-companeros claude/equipo-dev/124-partidas-por-version-del-juego claude/equipo-dev/125-teamkill-marcado-en-la-timeline claude/equipo-dev/126-a-que-operador-cambias-tras-perder claude/equipo-dev/127-partidas-que-van-a-prorroga claude/equipo-dev/128-repetir-o-cambiar-el-spawn-tras-perder claude/equipo-dev/129-filtro-de-operador-en-operadores claude/equipo-dev/130-saltar-a-la-siguiente-ronda-perdida claude/equipo-dev/131-rondas-que-el-equipo-gano-sin-ti claude/equipo-dev/132-rivales-que-se-repiten-en-la-misma-noche claude/equipo-dev/133-ventaja-numerica-tirada claude/equipo-dev/134-en-que-estado-de-vivos-matas claude/equipo-dev/135-partida-despues-de-perder-seguido claude/equipo-dev/136-prorroga-marcada-en-el-detalle claude/equipo-dev/137-cuantas-de-tus-muertes-son-headshot claude/equipo-dev/138-el-sitio-con-el-que-abres-la-defensa claude/equipo-dev/139-rondas-perdidas-sobreviviendo claude/equipo-dev/140-ventaja-tirada-marcada-en-el-detalle claude/equipo-dev/141-companeros-que-pierden-vivos claude/equipo-dev/142-operadores-con-los-que-mueres-solo claude/equipo-dev/143-quien-cierra-la-ronda claude/equipo-dev/144-companeros-por-lado claude/equipo-dev/145-ultima-ronda-antes-del-cambio-de-lado claude/equipo-dev/146-que-mapas-te-tocan claude/equipo-dev/147-headshots-que-recibes-por-operador-rival claude/equipo-dev/148-e2e-anota-requests-cortadas-por-navegar claude/equipo-dev/150-saltar-al-contenido-y-foco-visible claude/equipo-dev/151-objetivos-de-toque-de-24-px claude/equipo-dev/152-tablas-con-scroll-desplazables-con-teclado claude/equipo-dev/153-resultado-de-importar-a-la-vista claude/equipo-dev/154-estado-vacio-claro-y-cifras-con-referencia claude/equipo-dev/155-navegacion-compacta-en-movil claude/equipo-dev/156-glosario-de-metricas claude/equipo-dev/157-winrate-por-sitio-a-la-vista claude/equipo-dev/158-participacion-en-aperturas claude/equipo-dev/159-buscador-de-rondas claude/equipo-dev/162-quien-abandona-figura-vivo
- Release: RELEASE=dev lleva 258 commits que main no tiene (promover: https://github.com/bfigueroa99/r6-replay-lab/compare/main...dev?expand=1)
- Verificar en el PC (97): `manage.py backup`, `migrate` (0005_roundplayer_clutch_kills), `recompute --dry-run` sin filas nuevas por `clutch_kills`; en Compañeros, Silenciosos con numeros creibles (no 100 % en todas las filas).
- Verificar en el PC (155 y 156, ya en dev): ventana angosta: «Menú» abre la lista y Escape la cierra; en 1280 px las tarjetas del Inicio en 5+4; el «¿Qué es?» del Inicio y del detalle abre el glosario en su termino.
- Y11S4 en el PC: P9, P11, A11 y A13 de `ALCANCE.md` necesitan un `.rec` real de Y11S4 (code version, IDs de Ranked Solo/Duo y Flex, worldid de Bank).
- Pregunta (P10, regla dura de `CLAUDE.md`): dos forks MIT de r6-dissect (nicktstewart y prestonwillis10) ya decodifican en Y11S4 posiciones por jugador, plants y defuses atribuidos y bans (commits en `INVESTIGACION.md`, 2026-12-21). `CLAUDE.md` dice que el `.rec` no trae coordenadas y que los plants solo se infieren. ¿Se abre esa regla para portarlos (heatmaps, post-plant, P10 de mira)? Mientras no respondas, quedan en Ideas descartadas.
- CI remota: GitHub Actions no ejecuta pasos (los jobs mueren en segundos; el de dev, por un bloqueo de facturacion de la cuenta). Lo que vale es `check.sh` local. (Aviso unico; no se repite por turno.)
- Verificar en el PC (143, ya en dev): en Duelos, «Quién cierra la ronda»: Ganadas + Perdidas del Total + las que no entran = rondas por eliminación de Tendencias con los mismos filtros.
- Verificar en el PC (109, ya en dev): `manage.py backup`, `migrate` (0007_roundplayer_avenged_me), `recompute --dry-run`, `recompute`; en Compañeros, Quién te venga con tasas creibles.
- Verificar en el PC (153, ya en dev): con NVDA o Narrador, apretar «Importar replays»: el resultado se anuncia sin mover el foco.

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
- 2026-12-23 (humano, tarjeta en el hilo de las 50 iteraciones): ficha 162: quien abandona la partida sin caer sigue contando como vivo, como hoy. Solo se corrige el texto; sin `recompute`.
- 2026-12-23 20:26 (dev 20261223T1957Z-r6it15): leido lo de la 162: corregido solo el texto de `metricas.md`, sin `recompute`; ningun numero cambia. Espera revision.
