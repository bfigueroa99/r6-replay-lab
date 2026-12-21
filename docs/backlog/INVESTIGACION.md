# Investigacion: ideas de afuera

Bitacora del Investigador del equipo (cuando el estado lo pide; por reloj,
la franja 7 de los dias pares; ver
`.claude/skills/equipo-dev/SKILL.md`). Vive en la rama
`claude/equipo-dev/backlog`; esta copia del playbook es la semilla que el
primer turno copia alla si no existe.

Para que sirve: que cada turno sepa que fuentes ya se miraron, cuales dieron
algo y que trampas tienen, para no repetir busquedas secas y para seguir las
que rinden. Las ideas no viven aca: van a `ALCANCE.md` con su fuente, y aca
queda solo el registro de donde salieron.

Reglas que no cambian: ninguna idea entra sin un link que el turno haya
abierto; la investigacion es del equipo y nunca hace que la app consulte
estas fuentes; nada esquiva una proteccion (un 403 se anota y se sigue).

## Fuentes

Puntos de partida, no una lista cerrada. El primer turno verifica que siguen
vivos y corrige lo que no. `ultima visita` y `senal` las actualiza cada turno
(`senal`: `alta`, `baja`, `seca` o `-` si nunca se visito).

| familia | donde mirar | ultima visita | senal |
|---|---|---|---|
| 1. Parsers abiertos del `.rec` | Primera fuente ahora: **nicktstewart/r6-dissect** (MIT; `docs/format/` y `seasons.md` con Y11S4: code 10050079, match types 2/22, mapas Y11; `movement` con posicion y mira; su app r6replay.com es AGPL). **prestonwillis10/r6-dissect** (914 commits, 35 el 2026-12-21: posiciones 577e1fe, plant/defuse atribuidos a202ad5, bomba plantada 4b5500c, bans c34e6b1, controller Y11S4 e088103, HUD). ImAAhmad: Y11S3, Noor, VillaY11. Upstream redraskal quieto desde e6c2ca8; issues #133 a #136 (2026-12-19) con bugs de Y11S4. Solo paginas HTML de github.com y raw (api.github.com 403) | 2026-12-21 | alta |
| 2. Herramientas de replay de Siege | r6tv.online (Osaka Major 2026-11-10/15), matchanalytics.eu (roadmap sin fechas), r6insights.org/overview (sin anio), rainbowreplays.com (visor 2D, Y11S4, comparte por enlace publico). Secos: busquedas de herramientas nuevas, sixmapper y Statman (coordenadas o sin fechas). SiegeScope 404; r6data.eu vencido | 2026-12-21 | baja |
| 3. Trackers de API | stats.cc y bo3.gg 403; tracker.gg/articles 404 (su TRN Elo de 2025-01-28 abre y dio E24); Siege.GG en diciembre solo esports y apuestas; siegetracker.org, r6tracker.click y wecoach secos. Senal lateral: rainbowreplays.com (visor 2D de `.rec` Y11S4) dice leer posiciones, drones, gadgets, plants y brechas: sin metodo publicado; mirarlo en la familia 1 | 2026-12-21 | baja |
| 4. Otros juegos tacticos | Leetify blog (Recap 2026, 2026-12-07), Valorant 13.10 (Replay Bookmarking, 2026-11-10), skin.club sobre los filtros por ronda de HLTV (2026-11-10), CS Demo Manager releases (v3.21.0, 2026-11-14). Secos: Refrag (impact score = K2), vlr.gg (solo rosters), OP.GG replay (sube a sus servidores). 403: blitz.gg, dotabuff.com/blog, blog.scope.gg; op.gg/news 404 | 2026-12-21 | media |
| 5. Comunidad | Reddit sigue rechazado por WebSearch (sin mirrors). Rinde Siege.GG news (Solo/Duo 2026-11-15) y la prensa de Y11S4 (theweek.in). Secos: portada de siege.gg (apuestas), shattered.io (sin guias), busquedas de VOD review. 403: dotesports; 410: alviran.net; r6data.eu vencido | 2026-12-21 | baja |
| 6. Ubisoft | ubisoft.com news-updates: seasons/vitalsignal, dev blog Ranked Solo/Duo y Flex (2026-12-04), addendum Y11S4 (2026-12-01), Y11S4.1 (2026-12-15), Freeze For All (2026-12-15); news.ubisoft.com (revelacion 2026-11-15, lanzamiento 2026-12-01); MP1st para fechas. No se encontraron las notas base de Y11S4. Ninguna fuente da IDs ni code versions | 2026-12-21 | alta |
| 7. Analitica de esports y deporte | nomiun ("The Cost of Dying" 2025-06-08, "Which players win the most rounds" 2025-06-23), arXiv 2409.05052 (RAPM), nicidob.github.io/qrapm, m-clark empirical Bayes. Secos: arXiv 2612.07298 y 2011.01324 (sin variables), siege.gg rating, csdb.gg. 403: Springer, blix.gg (portada) | 2026-12-21 | media |
| 8. Paridad con la referencia (Replica) | Recon completo 2026-12-21: aurelix.app (portada, /features, /pricing, /blog, terminos, privacidad, cookies; /changelog /faq /help 404); r6-replay.com entero 403 (Cloudflare, sin reintento). Resenas: Trustpilot 404 las dos, HN Algolia sin menciones, sin Overwolf ni App Store. Matriz en `replica/features.csv`; proximo recon completo desde 2027-01-18 | 2026-12-21 (2046Z) | baja (Aurelix suma scrims y DBNO; r6-replay cerrado a lectura) |

## Trampas conocidas

- stats.cc y R6 Tracker responden 403 a lo que no es un navegador (ver
  `CLAUDE.md`). No se insiste ni se esquiva.
- `docs/roadmap.md` ya tiene una tabla de competidores (2026-09). Partir de
  ahi y buscar solo lo nuevo.
- Lo que el `.rec` no trae (coordenadas, armas, dano, asistencias
  atribuibles, plants en temporadas nuevas) no se vuelve a investigar salvo
  que un parser abierto lo haya decodificado: en ese caso la idea entra a la
  epica `datos-nuevos-del-parser` con "verificar con `.rec` reales en el PC".

## Bitacora

La entrada mas nueva arriba. Formato:

```
### AAAA-MM-DD (sesion AAAAMMDDTHHMMZ)

- Familias: 1, 4, 5
- Dio senal: <fuente>: <que>
- Seco: <fuente>
- Ideas agregadas a ALCANCE.md: <id> <titulo>, ...
- Descartadas: <idea> porque <motivo>
```

### 2026-12-21 (sesion 20261221T2112Z-crmpqE6)

- Familias: 1, 2, 4 y 7 (las de 2026-11-09). Segundo turno del dia, lanzado a mano por la rotacion de turnos-loops.
- Dio senal: forks nicktstewart y prestonwillis10 de r6-dissect (Y11S4: posiciones, plants atribuidos, bans, `watching`, catalogo con code version y match types); issues upstream #133 a #136; HLTV filtros por ronda; Leetify Recap 2026; CS Demo Manager v3.21.0; nomiun y RAPM.
- Seco: upstream r6-dissect, herramientas de replay nuevas, vlr.gg, Refrag.
- Ideas agregadas a ALCANCE.md: P11 Y11S4 que importa bien, P12 bans, P13 tiempo en drones y camaras, A14 filtro por tipo de ronda, B23 tramo del reloj, E25 resumen del anio, K17 rondas esperadas segun tu linea, K18 rondas sobre lo esperado por operador, C21 compañero ajustado (RAPM); P9 con code version y match types de Y11S4.
- Descartadas: posiciones y plants decodificados (chocan con `CLAUDE.md`; pregunta al humano en `ESTADO.md`), HUD stats (armas y disparos), marcadores por instante y notas por partida (van con F2), prior empirico (se anota en E8), win method por ronda y operadores por jugador de la partida (probables duplicados de B6, F7 y R2).
- Proxima: familias 3, 5 y 6 (2026-12-21) por rotacion; la 8 desde 2026-12-28. Si el humano abre la regla de coordenadas y plants, la familia 1 trae el metodo de los dos forks con commit.

### 2026-12-21 (sesion 20261221T2046Z-crmpqE6)

- Familias: 8 (recon completo: el anterior era del 2026-10-24), 3, 5 y 6 (las mas viejas, 2026-11-03). Turno lanzado a mano por la rotacion de turnos-loops.
- Paridad: 89.1 / 100, must 16 de 17, skip 22, resenas 0 de 4 fuentes. Sube de 79.4 por A1, O1, R2, R3 y D4 en dev; tres filas nuevas de Aurelix (historial sin limite, portabilidad: yes; iconos de gadgets de organizacion: skip).
- Dio senal: Ubisoft Y11S4 Vital Signal (2026-12-01): Ranked Solo/Duo y Flex, Bank con acceso nuevo, Yacht, Favela y Tower modernizados, indicador de mira en Match Replay, Freeze For All (FFA de 8); Siege.GG (Solo/Duo, 2026-11-15); tracker.gg TRN Elo; aurelix.app/features.
- Seco: trackers (stats.cc 403, sin changelogs), Siege.GG de diciembre, Reddit (rechazado), guias de VOD review, r6-replay.com (403).
- Ideas agregadas a ALCANCE.md: A11 Ranked Solo/Duo y Flex, A12 Solo/Duo contra Flex, A13 mapa modernizado sin cambio de ID, E24 fuerza local partida a partida, P9 catalogo Y11S2 a Y11S4, P10 hacia donde apunta cada operador, R7 winrate por sitio a la vista.
- Descartadas: rating ronda a ronda de los 10 jugadores (rainbowreplays.com; ya lo cubren R2, F7 y F23), Testing Grounds (evento sin partidas propias que analizar), 3v3 de Y11S4 (sin novedad: A9).
- Proxima: familias 1, 2, 4 y 7 (2026-11-09). En la 1: rainbowreplays.com dice sacar posiciones, plants y brechas de `.rec` Y11S4 sin metodo publicado; buscar si algun parser abierto lo decodifica antes de tocar "Lo que el formato .rec NO entrega". P9, A11 y A13 piden `.rec` reales de Y11S4 en el PC.

### 2026-11-09 (sesion 20261109T2004Z-cQbf8yt, condensada)

- Familias 1, 2, 4 y 7. Senal: fork prestonwillis10 (arma, loadout, dano), FanGraphs, metricgate, arXiv 1701.02359, Refrag, matchanalytics.eu. Ideas: B21, K13, D15, D16, F20, F21, P8. Descartadas: arma y dano del fork, winrates encogidos (E8), hot hand.

### 2026-11-03 (sesion 20261103T2005Z-cWAnVGk, condensada)

- Familias 8 (paridad 79.4), 3, 5 y 6. Senal: Siege.GG blog 946 y win probability; Ubisoft splitfire, Checkpoint Recap y Y11S3.3; consolepcgaming, Dexerto. Ideas: A9, B17, H8, H9, K10, K11, P7. Descartadas: KOST, rating por operador, heatmaps y post-plant, Glicko de equipos.

### 2026-10-24 (sesion 20261024T2004Z, condensada)

- Familia 8, primera pasada de Replica: paridad 76.1, epica `paridad-referencia` con R1 a R4; resenas 0 de 8 fuentes. Descartadas por formato, no-goals o Ubisoft: recorridos, heatmaps, plants, cuentas, OCR, overlays, scouting.

### 2026-10-14 (sesiones 20261014T2010Z, 2111Z y 2211Z, condensadas)

- Familias 1, 2, 4, 7 y 3, 5, 6. Senal: r6-dissect #130 y PR #126, forks ImAAhmad, nicktstewart, defiancer6s-hub y lumina-r6, Aurelix, r6-replay.com, r6tv.online, Refrag, CS Demo Manager, vlr.gg, nomiun, HLTV 3.0, Leetify, Siege.GG, FanGraphs, Agresti-Coull, tracker.gg, R6 Analyst, shattered.io, boostroom, temporadas de Ubisoft.
- Ideas: B10, C6, D4, F7, F8, K1-K3, O1, O2, P1-P4; A4, B11, C7, E6, E7, F9, K4; A5, B12, C8, C9, D5, E8, E9, F10, O3, O4, O5, P5, P6.
- Descartadas: posiciones x/y/z (ImAAhmad), score y asistencias por entidad, plant por "arma lista" o bonus de score, bans, consistencia entre partidas, Op Kills, muertes por spawn (PR #22), comparar dos jugadores, tiempo vivo por mapa.
