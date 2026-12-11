# Backlog del equipo de desarrollo autonomo

Desde el item 30, el backlog vive aca y no en `docs/roadmap.md` (que queda
como historia de los items 1 a 19). Cada item es **una ficha**,
`docs/backlog/NN-slug.md`, copiada de `PLANTILLA.md`. La ficha viaja en la
misma rama que su codigo y se mergea con el: en `dev` (y en `main`, cuando
lo promovés) solo hay fichas de items terminados.

## Dos lugares

- **Rama `claude/equipo-dev/backlog`**: el papel. Fichas en `propuesto`,
  `disenado` y `descartado`, mas `ESTADO.md` (el tablero), `ALCANCE.md` (el
  mapa de lo que la app todavia no hace), `INVESTIGACION.md` (la bitacora del
  investigador) y, si existe, el
  marcador `PAUSA`, el veto `SIN_MERGE` y un espejo `en curso` de cada ficha
  reclamada. Nunca tiene PR, nunca se mergea, no cuenta para la cola.
- **Rama `claude/equipo-dev/NN-slug`**: el trabajo de un item. Nace cuando un
  Dev reclama la ficha y termina cuando el release manager la mergea (o el
  humano, en los casos de abajo).

## Estados

`propuesto` -> `disenado` -> `en curso <fecha>` -> `implementado` ->
`revisado` | `con hallazgos` -> `aprobado` | `con hallazgos` -> `entregado`.
Lateral: `descartado (<motivo>)`. "Hecho" no lo escribe nadie: hecho es que
la ficha esta en `dev`.

## El tablero

`ESTADO.md` en la rama `backlog` tiene URL estable:
`https://github.com/bfigueroa99/r6-replay-lab/blob/claude/equipo-dev/backlog/docs/backlog/ESTADO.md`.
Cada turno lo regenera: cola con estados y links de compare, orden de merge
sugerido, ramas borrables con el comando listo, preguntas para el humano.
`## Para el humano` abre con las lineas `DESTRABA` de `estado.sh`: lo que el
equipo no puede mover sin vos (un PR que solo vos mergeas, como el que toca
`CLAUDE.md`), hace cuanto espera y que fichas tiene frenadas detras; y el
aviso de que el equipo gira en vacio, si un tercio o mas de los turnos de 48
horas no dejaron otro commit que `ESTADO.md` (`TURNOS_EN_VACIO`). Si el
ultimo turno con rastro tiene 3 cadencias o mas (y 12 horas), la primera
linea dice que la rutina esta parada (`RUTINA_PARADA`).

## Quien mergea

El **release manager** mergea en `dev`, por PR, lo que paso dev, revision y
QA en tres sesiones distintas, con `check.sh` en verde sobre la rama ya
fusionada con `dev`, sin pedidos tuyos sin responder y sin veto. Despues borra
esa rama.

`main` es la release: solo recibe `dev` cuando vos lo promovés (un PR `dev` ->
`main` con commit de merge; `scripts/release.ps1` publica desde `main`). El
equipo nunca abre PR contra `main`, ni mergea ni empuja ahi; `ESTADO.md` te
deja en `## Para el humano` la linea `RELEASE` de `estado.sh`: cuantos commits
lleva `dev` sin promover y el link para hacerlo.

Lo mergeas vos cuando el cambio toca lo que la nube no puede verificar o las
reglas del propio equipo: `frontend/electron/`, `packaging/`, `scripts/*.ps1`,
`.github/`, `CLAUDE.md`, `.claude/`, `.opencode/`, `scripts/equipo-dev/` y las
plantillas de esta carpeta. Esas fichas quedan `entregado (PR pendiente de merge: ...)` y
aparecen en `ESTADO.md` con el motivo. Da igual merge, squash o rebase: el
equipo detecta los tres. Borra la rama al mergear.

Las reglas del equipo (playbook) viven en `dev` cuando las mergeas, que es de
donde las lee la rutina; `main` y la rama `claude/equipo-dev/playbook` quedan
de respaldo.
Nadie del equipo empuja ahi: la mueven tu merge o una sesion que vos inicies.
Lo pendiente de la maquinaria del loop esta en `MAQUINARIA.md`.

## Guardia y frontera

Dos frenos que no dependen de que el turno se acuerde de la prosa:

- **Guardia** (`.claude/hooks/guardia.py`, hook `PreToolUse` de
  `.claude/settings.json`): antes de cada comando de Bash y de cada escritura
  con el MCP de GitHub frena el push forzado (`--force`, `-f`, `+rama`,
  `--mirror`), todo push a `main` o a `dev` (`.claude/hooks/guardia.json`; la
  rama del playbook no, porque la puede mover una sesion tuya), `--no-verify`,
  `git commit -n`, `core.hooksPath` y `rm -r` sobre `/`, `~` o `.git`. Sale 2,
  el turno ve el motivo y el bloqueo queda en `.git/guardia.log`. Ve lo que
  escribe el agente, no lo que corre un script por dentro. Rige en las
  sesiones que arrancan en una rama que la tenga: para la Routine, desde que
  mergees este cambio en `dev`. OpenCode no lee los hooks de Claude Code: ahi
  no corre. En tu PC con Windows, si no hay `python3` en el PATH el hook sale
  127: Claude Code lo muestra como error del hook, no bloquea nada y la
  sesion sigue, pero ahi la guardia no frena.
- **Frontera** (`scripts/equipo-dev/frontera.py` con `frontera.json`, la
  condicion d de la puerta de merge, que corre `scripts/equipo-dev/puerta.sh`):
  sobre `origin/dev...<rama>` marca pruebas borradas, podadas o saltadas
  (`skip`, `only`, `skipTest`, `fixme`), supresiones en blanco (`noqa`,
  `eslint-disable`, `pragma: no cover`), archivos protegidos (la puerta:
  `check.sh`, `ruff.toml`, la configuracion de vitest y Playwright,
  `package.json`; y todo lo que mergeas vos) y umbrales que se aflojan
  (reintentos del e2e, largo de linea de ruff, topes de `pruebas.sh`). Un
  commit con la linea `Frontera: <motivo>` declara el cambio: frontera.py lo
  da por bueno, pero el Release igual no lo mergea; te lo deja con el motivo a
  la vista. Un umbral flojo no se declara nunca: lo cambias vos.

## Alcance

Desde el 2026-10-10 el equipo trabaja con una **directiva de alcance**: la
prioridad es funcionalidad nueva, no solo endurecer lo que existe (ver
`.claude/skills/equipo-dev/alcance.md`). Cada ficha
lleva `tipo:` (`funcionalidad`, `bug`, `tests`, `deuda`) y, si es parte de
algo grande, `epica:`. El product owner propone al menos una funcionalidad por
turno; tests y deuda sueltos solo entran con 3 funcionalidades esperando; los
bugs reales entran siempre.

`ALCANCE.md` es el mapa: epicas por tema, cada idea con que gana el usuario,
que datos del `.rec` usa, tamano y estado (`idea`, `ficha NN`, `en dev`,
`PR #n`, `no`). Lo hace crecer el product owner en cada turno con lo que ve
adentro del repo, y el **investigador** (cuando el estado lo pide; por
reloj, la franja 7 de los dias pares) con lo que trae de afuera: parsers abiertos del `.rec` (primero
r6-dissect), otras herramientas de replay, trackers, herramientas de otros
juegos, la comunidad, las notas de parche de Ubisoft y la analitica de
esports. Cada idea de afuera llega con su link, y su bitacora (que fuentes se
miraron, que dieron, que salio seco) es `INVESTIGACION.md`.

Una vez por semana el investigador tambien mide la **paridad con la app de
referencia** con el pack Replica (`.claude/skills/replica-*`): mapa de lo que
la referencia hace, matriz de funciones con lo que la app ya tiene, puntaje de
`parity.py` y resenas reales de sus usuarios. Lo que la referencia tiene y el
`.rec` no puede dar queda como `skip`; los `must` que faltan entran a
`ALCANCE.md` en la epica `paridad-referencia`. Los archivos quedan en
`docs/backlog/replica/*` de la rama `backlog`. La referencia es **r6-replay.com y
Aurelix**, y el procedimiento completo esta en
`.claude/skills/equipo-dev/replica.md`. Las semillas de
los dos archivos estan en `docs/backlog/` del playbook y se copian a
`backlog` la primera vez. `ESTADO.md` muestra en `## Alcance` cuantas funcionalidades llegaron a
`dev` en la ultima semana y, si fueron cero, por que.

## Lo que hace el humano

- **Dirigir el crecimiento**: editar `ALCANCE.md` en la rama `backlog` desde
  la web. Lo que subas en una tabla se propone antes; una idea con estado `no`
  o tachada no se propone nunca.
- **Cambiar la referencia de Replica**: editar el bloque "Referencia" de
  `.claude/skills/equipo-dev/replica.md` en un PR y mergearlo. La pasada
  siguiente ve que no coincide con la de `recon.md` y rehace el recon con la
  referencia nueva.
- **Vetar el merge automatico**: crear `docs/backlog/SIN_MERGE` en la rama
  `backlog` desde la web. El equipo sigue trabajando pero deja todo en
  `entregado` para que lo mergees vos. Borrar el archivo lo reactiva.
- **Pedir algo**: un commit propio en la rama del item, o texto bajo
  `## Para el equipo` en `ESTADO.md` (editable desde la web). El equipo
  responde en la ficha y en el tablero en su proximo turno.
- **Pedir algo por un issue** de GitHub: el turno siguiente lo lee un
  product owner (va antes que el papel que el equipo se propone solo), lo
  convierte en una ficha con `prioridad: 1` y `fuente:` con el issue, comenta
  cual y le pone `loop:en-curso`; desde ahi pasa por diseno, dev, revision y
  QA como cualquier ficha, y el issue se cierra cuando el cambio llega a
  `dev`. El repo es publico: solo cuentan los issues y comentarios de
  `OWNER`, `MEMBER` o `COLLABORATOR`, y lo que escribe el equipo empieza con
  `<!-- loop -->`. Si un pedido choca con `CLAUDE.md` (overlay, scraping,
  dependencias nuevas, datos que el `.rec` no trae) o necesita una decision
  tuya, el equipo comenta y pone `loop:necesita-humano`: respondés y quitás
  la etiqueta. `loop:ignorar` deja un issue fuera del equipo. El detalle,
  en `.claude/skills/equipo-dev/issues.md`.
- **Cambiar el prompt de la rutina**: editar
  `.claude/skills/equipo-dev/rutina.md` (llega por merge o por una sesion
  tuya); lo que edites a mano en claude.ai lo revierte el Release al
  compararlo.
- **Crear o reanudar la rutina**: el equipo nunca crea, enciende ni borra
  Routines; si no hay ninguna, el loop solo corre cuando alguien lo lanza (asi
  quedo desde el 2026-10-30 20:13 UTC, cuando la del equipo dejo de existir).
  Para recrearla en claude.ai: repositorio `bfigueroa99/r6-replay-lab`, un
  nombre que lleve `r6-replay-lab` (el Release la busca por nombre), prompt =
  `rutina.md` tal cual, **una sesion nueva por disparo** (con una sesion
  persistente cada turno hereda la memoria del anterior y la independencia
  entre dev, revisor y QA bloquea las fichas que esa sesion ya toco) y
  cadencia de 3 o 4 horas (`1 */3 * * *` calza con la tabla del reloj; con
  otra, `estado.sh` mide la real). Conviene que su permiso incluya `bash`
  sobre `scripts/equipo-dev/*.sh` y las herramientas
  `mcp__claude-code-remote__list_triggers` y `update_trigger` (paso 9 del
  Release). Un orquestador que lance turnos en subagentes de una misma
  sesion le pasa a cada uno su contexto: `turno.sh --contexto <id>`.
- **Cuanto hace cada disparo**: una sesion ya no es un solo rol. Al terminar
  el suyo sigue con el que el estado pida (`turno.sh --seguir`), hasta 4
  roles y dentro del mismo reloj; dev, revisor y QA de una ficha siguen
  saliendo de tres sesiones. A un rol por disparo cada 4 horas, una ficha
  ocupaba tres disparos seguidos (8 horas de dev a `dev`, 44 de mediana desde
  que se propone) y entraban 1,4 por dia. Para gastar menos por disparo, bajar
  `tope_roles` en `scripts/equipo-dev/turno.sh` (con 1 vuelve a ser un rol
  por disparo) en un PR tuyo.
- **Que las ramas mergeadas se borren solas**: en la nube el borrado
  (`git push --delete`) se le niega al equipo, y cada merge suma una rama a
  la linea `BORRAR` del tablero (73 al 2026-11-12). En GitHub, Settings >
  General > "Automatically delete head branches" las borra al mergear el PR;
  las que ya estan, con el comando de `BORRAR` una vez.
- **Pausar**: crear el archivo `docs/backlog/PAUSA` en la rama `backlog`
  desde la web de GitHub. Ningun turno nuevo hace nada mientras exista, y uno
  que ya arranco lo ve antes de su proximo push y cierra.
- **Correr turnos en OpenCode** (ademas de la rutina de la nube, o en su
  lugar), con un modelo detras de OmniRoute:
  `bash scripts/equipo-dev/opencode.sh [rol]` en Linux, macOS o WSL. Arma un
  worktree al lado del repo (`../r6-replay-lab-equipo`, o
  `EQUIPO_OPENCODE_DIR`), le pone el entorno que pide `estado.sh` (venv,
  `frontend/node_modules`, Chromium) y corre
  `opencode run --command equipo-dev --auto` con la rutina de `origin/dev`.
  Hace falta OpenCode 1.19 o mas nuevo (`npm i -g opencode-ai`), OmniRoute
  (`npm i -g omniroute` y `omniroute`, con un proveedor conectado en
  http://localhost:20128) y `gh auth login`: ahi `gh` es la herramienta de
  GitHub del equipo. El proveedor lo deja `omniroute setup-opencode` en la
  configuracion de OpenCode; si no, `scripts/equipo-dev/opencode_proveedor.py`
  lo arma en cada turno con `OMNIROUTE_URL` y `OMNIROUTE_API_KEY` (la clave
  nunca queda escrita). El modelo es `omniroute/auto`; `OMNIROUTE_MODEL` o
  `EQUIPO_OPENCODE_MODEL` lo cambian. Sus commits firman `OpenCode`, que el
  equipo reconoce como propio. En un cron, cada 3 horas como la rutina:
  `1 */3 * * * bash /ruta/a/r6-replay-lab/scripts/equipo-dev/opencode.sh >> ~/equipo-dev.log 2>&1`.

## Sesiones simultaneas

El equipo aguanta varias sesiones a la vez: dos disparos de la rutina que se
pisan, la rutina y OpenCode, o varios turnos de OpenCode. Todo lo que se
reparten pasa por un push que solo uno gana:

- **Fichas**: el candado es el primer commit del rol sobre la ficha, y la
  rama de trabajo se llama como la ficha. El segundo push es rechazado y esa
  sesion pasa a otra ficha (P8 de `SKILL.md`).
- **Numeros de ficha**: el siguiente lo da `scripts/equipo-dev/numero.sh`. Dos
  PO simultaneos sacan el mismo; el que pierde el push a `backlog` mergea y
  corre `numero.sh --renumerar`, que pasa su ficha al siguiente libre (el
  titulo `# NN.` incluido) y lista con `REVISAR` las lineas que nombraban el
  numero viejo. Antes quedaban dos fichas con el mismo NN, porque son archivos
  distintos y el merge no daba conflicto. Lo prueba `pruebas.sh` (numeracion).
- **`ESTADO.md`**: se regenera entero en vez de mergearse.
- **Merge**: el Release, justo antes de mergear, mira que `origin/dev` siga
  dentro de la rama. Si otro Release mergeo despues de su `verificar.sh`, el
  verde ya no vale y vuelve a verificar (condicion f de `roles/release.md`).
- **Maquina**: cada sesion de la nube es su propio contenedor. En una maquina
  propia, cada turno va en su worktree (`.git/equipo-dev.env` y los
  resultados de `verificar.sh` viven en el git-dir de cada worktree) y
  `scripts/check.sh` toma un puerto libre para el e2e (antes era siempre el
  8099 y dos corridas se pisaban). `E2E_PORT` fijo sigue mandando.

Como correr N a la vez:

- **OpenCode**: `EQUIPO_MAX_PARALELO=N bash scripts/equipo-dev/opencode.sh`.
  Cada turno toma el primer lugar libre de 1 a N: worktree propio
  (`../r6-replay-lab-equipo` para el 1, `../r6-replay-lab-equipo-k` para los
  demas, cada uno con su `.venv` y `node_modules`, asi que el primer turno de
  cada lugar instala), candado propio (`flock`, o `mkdir` con pid en macOS) y
  puerto del e2e `8099+k-1`. El turno N+1 sale con 2 sin hacer nada. Por
  defecto N=1: lo de siempre. En un cron, por ejemplo cada hora con N=3:
  `1 * * * * EQUIPO_MAX_PARALELO=3 bash /ruta/a/r6-replay-lab/scripts/equipo-dev/opencode.sh >> ~/equipo-dev.log 2>&1`.
- **Rutina de la nube**: los disparos ya son sesiones aparte. Para mas de una
  a la vez, acortar la cadencia o crear una segunda rutina con el mismo
  prompt; el equipo no toca las Routines (es tuyo).

El tope que queda: la cola (`COLA` 4, `TOTAL` 6) se mira antes de reclamar
y no es atomica, asi que dos Dev simultaneos con `COLA=3` pueden dejarla en
5 (se corrige sola: nadie abre otra hasta que baje). Mas sesiones que fichas
tomables no rinde: las sobrantes caen en otro rol o en `# fin:`. Un N
razonable es 2 o 3; con mas, `check.sh` (unos 200 s cada uno) compite por
CPU y la rama `backlog` gasta sus 3 intentos de push.
