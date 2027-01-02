# R6 Replay Lab

Analizador de replays de Rainbow Six Siege que corre entero en tu PC: lee los
`.rec` que el juego deja en `MatchReplay`, los parsea sin binarios externos y
te dice, con numeros, que estas haciendo mal.

No es otro sitio de stats agregadas. Trabaja sobre **tus replays**, ronda por
ronda: quien tomo el primer duelo, cuanto duraste vivo, si tu muerte se tradeo,
en que sitio se te cae el winrate y con que operadores rindes bajo tu promedio.

```
┌──────────────┐   parser Python    ┌──────────┐   metricas    ┌──────────────┐
│  *.rec       │ ─────────────────► │  SQLite  │ ────────────► │ React + API  │
│ MatchReplay  │   (pydissect)      │  Django  │  + coach      │  dashboards  │
└──────────────┘                    └──────────┘               └──────────────┘
```

## Que hace

**Parser propio en Python puro** (`backend/pydissect/`). No necesita la CLI de
Go de r6-dissect ni ningun `.exe`: descomprime los bloques zstd del `.rec` y
escanea los patrones de bytes de la telemetria. De cada ronda saca mapa, sitio,
equipos y su lado, los 10 jugadores con operador y spawn, el kill feed completo
con reloj y headshot, y el resultado de la ronda.

**Metricas que el juego no te muestra.** Duelos de apertura y que pasa con la
ronda cuando los ganas o los pierdes, trades y muertes sin trade, momento exacto
en que mueres, KST, clutches, multikills, winrate por mapa / sitio / spawn /
operador / lado / numero de ronda, con que companeros de escuadra ganas mas
rondas, contra que operadores rivales pierdes los duelos y como se cae tu
rendimiento segun cuantas partidas llevas en la sesion. Cualquier nombre de la
app lleva al perfil de esa persona: cuanto rindes con ella y sin ella.

**Coach.** Un motor de reglas explicitas que compara cada metrica con tu propio
promedio y exige muestra minima antes de opinar (20 rondas en general, 8-15 por
mapa/sitio/operador). Cada punto trae el numero, con que se compara, cuantas
rondas lo respaldan y que hacer al respecto. Si no hay datos, lo dice en vez de
inventar.

**Ruleta de operadores.** Una rueda al estilo de r6roulette.de para cuando no
sabes con quien jugar: eliges lado, giras (o pulsas espacio) y sale uno. Puedes
sacar operadores de la rueda, quitar al que ya salio para repartir en el equipo
y dejar solo la rueda en pantalla para capturarla en OBS. Es una pagina normal
del navegador, no un overlay.

**El jugador fuera de tus replays.** El perfil de cada persona (y el tuyo, desde
tu nombre en la cabecera) enlaza a su pagina en [stats.cc](https://stats.cc/siege)
y [R6 Tracker](https://r6.tracker.network/) con el profileID que trae el replay.
Si pones una cuenta de Ubisoft en el `.env`, un boton trae de la API de Ubisoft
su rango, MMR, K/D y partidas ganadas de la temporada actual, nivel y horas
jugadas: lo mismo que muestran esos sitios, sin pasar por ellos. Es la unica
parte de la app que sale a internet, y solo cuando aprietas el boton.

**Importacion automatica.** Con la app abierta, en cuanto terminas una partida
se importa sola, y al abrirla entra lo que jugaste desde la ultima vez. Nada de
arrastrar archivos ni de apretar botones. Se apaga en **Ajustes**.

## Descargar y usar

Todo sale de **un solo `.exe`**. No hace falta Python, Node ni abrir una
consola. Baja `R6ReplayLab-x.y.z-setup.exe` de la ultima
[Release](https://github.com/bfigueroa99/r6-replay-lab/releases/latest) y hazle
doble clic:

1. **Se instala solo**, en unos segundos y sin preguntar nada. Es por usuario,
   asi que no pide permisos de administrador. Deja un acceso directo en el
   escritorio y en el menu Inicio.
2. **Se abre la app** y **busca sola la carpeta `MatchReplay`** de Siege
   (Steam, Ubisoft Connect, bibliotecas secundarias y las rutas tipicas de cada
   unidad).
3. **Importa tus partidas sola.** La primera vez lee todo el historial (el
   avance se ve arriba a la derecha). Despues, con la app abierta, cada partida
   entra sola al terminar.

Todo lo demas se maneja desde la pagina **Ajustes**:

- **Carpeta de replays**: si no la encontro o tienes el juego en otro lado,
  *Elegir carpeta…* abre el selector de Windows. Si eliges la carpeta del juego
  en vez de su `MatchReplay`, la corrige sola.
- **Importacion automatica**: prendida por defecto; se apaga con un clic.
- **Copias de seguridad**: la app copia la base sola una vez por semana al
  abrir, y hay un boton para hacer una al instante.

Para **actualizar**, baja el `.exe` nuevo y haz lo mismo: se instala encima y
tus datos se quedan. Para **desinstalar**, "Agregar o quitar programas".

Los datos van a `%APPDATA%\r6-replay-lab`: la base, las copias, las etiquetas
de IDs desconocidos y el `.env` donde Ajustes guarda lo que cambias.
Desinstalar no los borra.

El `.exe` **no esta firmado**: la primera vez Windows muestra SmartScreen
(*Mas informacion* -> *Ejecutar de todas formas*). Firmarlo necesita un
certificado de codigo, que se paga.

## Instalacion desde el codigo

Para desarrollar, o si prefieres correrlo con tu propio Python. Necesitas
Python 3.11+ y Node 18+.

```powershell
cd r6-replay-lab

# 0. inicializar el repositorio git (solo la primera vez)
.\scripts\init-git.ps1

# 1. backend
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt

# 2. configuracion
copy .env.example .env
#    fija REPLAY_DIR solo si la app no encuentra tu MatchReplay sola

# 3. base de datos
cd backend
python manage.py migrate

# 4. frontend
cd ..\frontend
npm install
npm run build
```

O corre `.\scripts\setup.ps1`, que hace todo lo de arriba (menos el `init-git`).

Los scripts de `scripts/` son todos PowerShell y asumen el venv en `.venv`:
`setup.ps1`, `init-git.ps1`, `import.ps1`, `start.ps1`, `desktop.ps1`,
`watch.ps1`, `dev.ps1`, `test.ps1`, `check.ps1`, `package.ps1`.

Para trabajar en el codigo, ademas:

```powershell
pip install -r requirements-dev.txt   # ruff y pyinstaller
.\scripts\check.ps1                  # lint + tests + build + e2e, en un comando
.\scripts\check.ps1 -SinE2E          # lo mismo sin el end to end, cuando tienes apuro
cd frontend; npm test                 # solo los tests del frontend
```

`check.ps1` es lo unico que hay que pasar antes de commitear. Corre `ruff check`
pero no `ruff format`: el linter busca errores, el formateador impone gustos y
reescribiria medio repo.

El ultimo paso es el que mira la app de verdad: levanta Django con una base
sembrada aparte (nunca la tuya), compila el frontend y maneja la aplicacion en
Chromium, pagina por pagina, fallando si alguna ensucia la consola. Es la unica
red que caza un error de runtime en una pantalla que ningun test unitario
renderiza; ya paso una vez y esta contado en `docs/roadmap.md`. El navegador se
baja una sola vez (`.\scripts\setup.ps1` ya lo hace; si no,
`cd frontend; npm run e2e:browser`). Para escribir o depurar pruebas,
`npm run e2e:ui` abre el modo interactivo de Playwright.

El mismo chequeo esta en `.github/workflows/ci.yml`, pero GitHub Actions no
asigna runners en esta cuenta (ver *Publicar una version*): la verificacion que
cuenta es la de tu maquina.

`main` no recibe push directo: todo entra por pull request, y la rama no se
puede borrar ni reescribir con force push. La regla vive en
`.github/rulesets/main.json` y se carga en GitHub desde Settings → Rules →
Rulesets → New ruleset → Import a ruleset. GitHub no lee ese archivo solo: si
cambias la regla en la web, exportala y reemplaza el archivo.

## Uso

```powershell
# importar todo lo que haya en la carpeta de replays
cd backend
python manage.py import_replays

# levantar la app (sirve el build de React en la misma URL)
python manage.py runserver
```

Abre <http://127.0.0.1:8000>.

### App de escritorio

Si prefieres una ventana propia en vez de una pestana del navegador, hay una app
de Electron que envuelve la misma UI:

```powershell
cd frontend
npm run desktop        # o .\scripts\desktop.ps1
```

El proceso principal levanta el backend solo con `backend/serve.py` (el mismo
punto de entrada del `.exe`: migra, hace la copia semanal y deja la importacion
automatica corriendo), espera a que la API responda y recien ahi muestra la
ventana. Si ya tenias un `runserver` corriendo en otra consola, lo reutiliza y
**no** te lo mata al cerrar. El menu tiene accesos directos a Ajustes y a tu
carpeta `MatchReplay`.

Que quede claro, porque es la duda obvia: **no es un overlay**. Es una ventana
normal, sin always-on-top, sin transparencia y sin ningun tipo de hook al juego.
Siege no se entera de que existe. Es un no-goal del proyecto, no algo pendiente.

#### Armar el .exe

```powershell
.\scripts\package.ps1
```

Se prepara solo: si falta el venv, las dependencias o `node_modules`, los
instala, asi que en un clon recien bajado basta con tener Python 3.11+ y
Node 18+. Deja en `packaging\installer\` un solo `.exe`, el instalador de un clic
(`-setup.exe`), de unos 135 MB. Adentro va un Python completo, asi que **corre
en una maquina sin Python instalado**: el frontend compilado viaja dentro del
ejecutable del backend y Django lo sirve igual que desde el repo. Antes se
armaba tambien un `-portable.exe`; se saco para que haya un solo archivo que
bajar, y porque se descomprimia en `%TEMP%` en cada arranque.

#### Publicar una version

```powershell
# sube "version" en frontend\package.json, commitea en main, y despues:
.\scripts\release.ps1
```

El script no publica nada en rojo: corre `check.ps1` entero (lint, tests, build
y **e2e**), arma los dos `.exe` con `package.ps1`, crea el tag `v<version>`, lo
pushea y sube la Release con los archivos. Para subirla usa el CLI de GitHub
(`winget install GitHub.cli`); si no esta, abre la pagina de la Release con el
tag puesto y te deja los `.exe` listos para arrastrar. Con `-SoloArmar`
verifica y empaqueta sin tocar git ni GitHub.

Todo esto corre en tu PC a proposito. Hay un workflow equivalente en
`.github/workflows/release.yml` (push de un tag `v*` en un runner de Windows),
pero GitHub Actions no asigna runners en esta cuenta: los jobs mueren en
segundos sin ejecutar nada, y pasa igual en `main`. Mientras eso siga asi, el
CI de GitHub no cuenta como verificacion y la release sale de aca.

La app empaquetada guarda sus datos en `%APPDATA%\r6-replay-lab`, no donde
este instalada: Program Files es de solo lectura.

Para desarrollar la UI dentro de la ventana, con hot reload:

```powershell
cd frontend
npm run desktop:dev    # apunta a Vite en :5173; Django tiene que estar corriendo
```

La app de escritorio y `.\scripts\start.ps1` corren `serve.py`, que ya importa
solo cada partida al terminar. Si levantas el server pelado con
`manage.py runserver`, la importacion automatica no corre: dejala en otra
consola con

```powershell
python manage.py watch_replays
```

Durante desarrollo conviene el server de Vite con hot reload (proxea `/api` a
Django, no hay que tocar CORS):

```powershell
cd frontend
npm run dev     # http://localhost:5173
```

### Comandos

| Comando | Para que |
|---|---|
| `manage.py import_replays [ruta]` | Importa una carpeta de replays o una partida puntual. `--force` reimporta, `--limit N` corta. |
| `manage.py watch_replays` | Vigila `REPLAY_DIR` e importa cada partida al terminar. `--once` hace una pasada. |
| `manage.py export_round <ruta>` | Escupe el JSON crudo del parser para un `.rec` o una carpeta. Para depurar. |
| `manage.py unknown_ids` | Lista IDs de mapa, operador, modo y tipo de partida que el parser no supo nombrar. `--write` los deja listos en `data/overrides.json`. |
| `manage.py retag` | Re-aplica `overrides.json` sobre lo ya importado, sin reparsear los `.rec`. `--dry-run` muestra que cambiaria. |
| `manage.py recompute` | Recalcula trades, muertes sin trade y KST con la ventana configurada, los intentos de clutch de partidas importadas antes y saca los teamkills de bajas y headshots. Desde Y9S4 rehace tambien quien gano cada ronda, sin los `.rec`: la que el replay no decide queda sin ganador y no cuenta como ganada ni perdida. `--window N` la fuerza, `--dry-run` muestra que cambiaria, cuantas rondas cambian y cuantas quedan sin ganador. |
| `manage.py backup` | Copia la base a `data/backups/` con fecha. `--keep N` cuantas conservar, `--list` las muestra. |
| `manage.py test tests` | Corre la suite completa. |
| `python serve.py` | Lo que corre el `.exe`: migra, copia la base si toca, vigila la carpeta y sirve la app. |

### Sacar los datos

Cada tabla de la app tiene un boton **Descargar CSV** que baja exactamente lo que
estas viendo: las mismas columnas, con los filtros y el orden aplicados. En
Partidas y Rondas, que van de a 50, trae todas las paginas. Ese archivo va con punto y coma y coma decimal, que es lo que Excel en espanol abre
sin preguntar nada. Un récord o un marcador va con raya (`3–1`), porque con
guion Excel lo abre como fecha, y un texto que Excel ejecutaria como formula
(un nick de un replay ajeno que empieza con `=`, `+`, `-` o `@`) va con un
apostrofo adelante.

Para scripts hay un endpoint aparte, con CSV estandar (coma, punto decimal):

```powershell
curl "http://127.0.0.1:8000/api/export/?table=maps&ranked_only=1" -o mapas.csv
curl "http://127.0.0.1:8000/api/export/"      # lista las tablas disponibles
```

Acepta los mismos filtros que el resto de la API (`side`, `map`, `operator`,
`site`, `match_type`, `since`, `until`, `days`, `session`, `ranked_only`) y
`sep=;` si lo quieres con punto y coma.

`table=round_players` no es un agregado: baja una fila por jugador de cada ronda
tuya (los diez, con tu fila en `is_me`), para calcular lo que la app no calcula.
Tambien se baja desde la pagina **Datos**, con los filtros que tengas puestos. Un
nick que Excel ejecutaria como formula lleva el mismo apostrofo; para cruzar
jugadores usa `player_id`.

`since` y `until` aceptan fecha sola (`2026-09-08`) o fecha y hora. Una fecha
sola en `until` significa **el dia completo**: `since=2026-09-08&until=2026-09-08`
es esa noche y nada mas.

## Configuracion

Todo vive en `.env` (ver `.env.example`). Las dos primeras se cambian tambien
desde la pagina **Ajustes**, que escribe en ese mismo archivo (respetando tus
comentarios) y aplica el cambio sin reiniciar:

| Variable | Default | Que hace |
|---|---|---|
| `REPLAY_DIR` | se detecta sola | Carpeta `MatchReplay` de Siege. Sin fijar, se busca en Steam, Ubisoft Connect y las rutas tipicas de cada unidad. |
| `AUTO_IMPORT` | `true` | La app vigila `REPLAY_DIR` e importa cada partida al terminar. |
| `IMPORT_QUIET_SECONDS` | `60` | Segundos sin cambios en los `.rec` para considerar terminada una partida. |
| `WATCH_INTERVAL_SECONDS` | `20` | Cada cuanto se revisa la carpeta. |
| `MIN_ROUNDS_DEFAULT` | `5` | Muestra minima para que un agregado aparezca en las tablas. |
| `SESSION_GAP_MINUTES` | `120` | Minutos sin jugar para cortar una sesion. |
| `TRADE_WINDOW_SECONDS` | `3` | Segundos para considerar vengada una muerte. Cambiarlo pide `manage.py recompute`. |
| `SQLITE_PATH` | `data/db.sqlite3` | Base de datos. |
| `OVERRIDES_PATH` | `data/overrides.json` | Nombres para IDs de temporadas nuevas. |
| `UBI_EMAIL` / `UBI_PASSWORD` | vacias | Cuenta de Ubisoft para el panel *Temporada en Ubisoft*. Vacias, la app no sale a internet. Sin verificacion en dos pasos: usa una cuenta secundaria. |
| `UBI_SESION_PATH` | `data/ubisoft-sesion.json` | Donde queda el ticket de sesion entre consultas. La clave no se guarda en ningun lado fuera del `.env`. |

### Ubisoft, stats.cc y R6 Tracker

Los enlaces a stats.cc y R6 Tracker no necesitan nada: los abre tu navegador.
La app no lee esas paginas (estan detras de Cloudflare y bloquean a todo lo que
no es un navegador); trae los mismos numeros de la API de Ubisoft, de donde los
sacan ellos.

La API de Ubisoft no es publica ni documentada. Los endpoints son los que
mantiene [siegeapi](https://github.com/CNDRD/siegeapi); si Ubisoft los cambia,
el panel muestra el error en vez de numeros viejos. Ubisoft bloquea la IP por un
rato si se loguea muy seguido, por eso la app reusa el ticket hasta que vence.

### Copias de seguridad

La app copia la base sola, una vez por semana, al abrir (si ya importaste algo),
y en **Ajustes** hay un boton para hacer una al instante. Por consola es lo
mismo:

```powershell
cd backend
python manage.py backup
```

Deja `data/backups/db-20260910-231155.sqlite3` y conserva las 10 ultimas. Vale
la pena tenerlas, porque **rehacer el historial no siempre es posible**: el
juego va borrando los replays viejos de `MatchReplay`, y lo que ya importaste
puede no existir mas en disco.

Usa la API de backup online de SQLite y no una copia de archivo, asi que sale
consistente aunque el server este corriendo.

## Cada temporada rompe algo

Ubisoft cambia los IDs de mapas revampeados y agrega operadores, asi que el
parser esta hecho para degradar bien en vez de reventar:

- **Operador nuevo**: el nombre sale de la cabecera del propio replay
  (campo `rolename`), y su lado se deduce por mayoria de los operadores
  conocidos de su equipo. No hay que tocar codigo.
- **Mapa revampeado (ID nuevo)**: aparece como `Unknown(<id>)`. La pagina
  **Datos** de la app los lista con los sitios de bomba que vio en cada uno (con
  eso lo identificas al tiro): le pones el nombre, lo guardas y el historial ya
  importado se reetiqueta solo. Por consola es lo mismo en dos pasos:
  `manage.py unknown_ids --write` deja las entradas en `data/overrides.json` y
  `manage.py retag` las aplica. En los dos casos no se vuelve a leer un solo
  `.rec`: los IDs ya estan en la base. Si editas `overrides.json` a mano, da
  igual que el editor lo guarde con BOM; si queda sin poder leerse (una coma de
  mas), la app lo ignora y, al guardar una etiqueta desde **Datos**, deja lo que
  habia en `overrides.json.roto` en vez de pisarlo.
- **Modo o tipo de partida nuevo**: tambien sale como `Unknown(<id>)` (en
  Partidas y en los filtros) y aparece en **Datos** con los tipos o modos con
  que se vio. Se etiqueta igual, y en `overrides.json` va bajo `gamemodes` o
  `match_types`. Como la base guarda solo el texto, el ID se lee del propio
  `Unknown(<id>)`: una etiqueta mal puesta se corrige para lo que se importe
  despues, no sobre lo ya etiquetado.
- **Cambio de formato binario**: ahi si hay que trabajar. `docs/formato-rec.md`
  documenta la estructura del `.rec`, los patrones de bytes y como diagnosticar
  cual dejo de funcionar.

## Que NO puede hacer (y por que)

Vale la pena ser explicito, porque son limitaciones del formato, no del codigo:

- **No hay coordenadas de las bajas.** El `.rec` no expone posiciones, asi que
  no existe heatmap sobre el minimapa. La granularidad espacial real que entrega
  el replay es sitio de bomba y spawn de ataque, y asi se exporta a CSV y la
  usa el Coach.
- **Plants y defuses no se detectan en las temporadas nuevas.** El paquete del
  timer del defuser cambio y ya no trae el string del contador. Se infiere: si
  el reloj de la ronda se corta muy arriba y el equipo perdedor no fue barrido,
  se marca como *plant probable*. Nunca se cuenta como dato duro.
- **Asistencias y score por jugador.** Los paquetes del scoreboard siguen ahi
  pero el ID del jugador ya no aparece donde estaba, asi que no se pueden
  atribuir. La app lo reporta como no disponible en vez de mostrar ceros.
- **Solo ves lo que grabaste tu.** Los replays son desde tu cliente; las stats
  de los rivales salen del kill feed, no de su scoreboard. Lo unico de afuera es
  el panel opcional de Ubisoft (temporada actual), y ninguna metrica depende de
  el.

`docs/formato-rec.md` explica el detalle tecnico de cada punto y por donde
seguir si alguien quiere resolverlos. Lo que si esta en carpeta, con lo que
hacen las herramientas parecidas y lo que se descarto a proposito, esta en
`docs/roadmap.md`.

## Estructura

```
packaging/              spec de PyInstaller para el .exe del backend
backend/
  serve.py              punto de entrada del .exe: migra, copia, vigila y sirve
  pydissect/            parser del formato .rec (independiente de Django)
    reader.py           lector binario, zstd chunked, escaneo de patrones
    header.py           cabecera en texto plano, nombres, roles de equipo
    events.py           listeners: jugadores, reloj, kill feed, scoreboard
    stats.py            stats por ronda compatibles con r6-dissect
    match.py            lectura de una partida completa
    constants.py        IDs de mapas, operadores, modos y versiones
    overrides.py        etiquetas para IDs de temporadas nuevas
  externo/              lo que sale a la red (independiente de Django)
    enlaces.py          URLs del perfil en stats.cc y R6 Tracker
    ubisoft.py          cliente de la API de Ubisoft: login, rango, temporada
  replays/
    models.py           Match / Round / RoundPlayer / Event / Player
    ingest.py           parseo -> base de datos, idempotente
    export.py           agregados a CSV
    backup.py           copia de la base con la API online de SQLite
    ajustes.py          lo que cambia la pagina Ajustes, escrito en el .env
    vigilante.py        importacion automatica en un hilo del servidor
    recompute.py        rehace los trades con otra ventana, sin reparsear
    retag.py            re-etiqueta IDs ya importados sin reparsear
    unknowns.py         IDs sin nombre y el archivo de etiquetas
    perfil_externo.py   credenciales, ticket guardado y consulta a Ubisoft
    analytics/
      metrics.py        metricas derivadas por ronda
      aggregates.py     agregaciones para la API
      coach.py          motor de insights
      narrative.py      resumen en palabras de cada ronda
    views.py, urls.py   API JSON
  tests/                tests (parser, metricas, agregados, coach, API)
frontend/               React + Vite + recharts (tests con vitest)
  components/           tabla, filtros, graficos, helpers de formato
  pages/                una por ruta, cada una en su propio chunk
  electron/             app de escritorio (proceso principal y preload)
docs/                   formato del .rec, metricas y roadmap
data/                   SQLite y overrides (no se versiona)
```

## Metricas

Las definiciones completas estan en `docs/metricas.md`. En la app, el «¿Qué es?»
de las tarjetas y **Ajustes > Ayuda** llevan al glosario, con una linea por
termino. Las que mas se usan:

- **Duelo de apertura**: la primera baja de la ronda. Se cuenta como ganado para
  quien mata y perdido para quien muere.
- **Trade**: mataron a tu asesino dentro de 3 segundos. Si no pasa, tu muerte es
  una *muerte sin trade*, la mas cara del juego.
- **KST**: rondas donde mataste, sobreviviste o tu muerte se tradeo. Es KOST sin
  la O, porque los eventos de objetivo no estan disponibles.
- **KPR**: bajas por ronda.
- **Rating**: un solo numero de aporte por ronda, normalizado contra tu propio
  promedio (1.00 es tu ronda tipica). Los pesos estan a la vista en
  `docs/metricas.md`: son un juicio, no una medicion, y no es el rating de
  ningun sitio.

## Credito

El trabajo de reverse engineering del formato Dissect es de
[r6-dissect](https://github.com/redraskal/r6-dissect) (redraskal, licencia MIT).
`pydissect` es un port a Python de esa logica, con los ajustes necesarios para
las temporadas nuevas. Si el parser te sirve, el credito es de alla.
Los IDs de Y10S4 e Y11S1 (Solid Snake, el Fortress rehecho y las dos
versiones) salen del fork [ImAAhmad/r6-dissect](https://github.com/ImAAhmad/r6-dissect)
(MIT, commit `1f0cc42`).

Este proyecto no esta afiliado a Ubisoft.

## Licencia

MIT. Ver `LICENSE`.
