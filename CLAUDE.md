# CLAUDE.md

Contexto para trabajar en este repo. Lee tambien `docs/roadmap.md` (backlog) y
`docs/formato-rec.md` (limites del formato).

## Que es

Analizador local de replays de Rainbow Six Siege. Parser propio en Python puro
(`backend/pydissect/`), Django + SQLite para la API, React + Vite para la UI.
Corre entero en el PC del usuario: sin servicios externos, sin cuentas propias.

La unica salida a la red es opcional y explicita: el panel **Temporada en
Ubisoft** del perfil de un jugador consulta la API de Ubisoft
(`backend/externo/`) si el usuario puso su cuenta en el `.env` y aprieta el
boton. Los enlaces a stats.cc y R6 Tracker los abre el navegador; la app no
hace esas requests.

## Comandos

```powershell
cd backend; python manage.py test tests    # suite completa, tiene que quedar en verde
cd backend; python manage.py runserver     # sirve el build de React en la misma URL
cd frontend; npm run build                 # obligatorio si tocas frontend/src
cd frontend; npm test                      # logica pura del frontend (vitest)
cd frontend; npm run e2e                   # end to end sobre la app real (playwright)
cd frontend; npm run e2e:browser           # baja Chromium, una sola vez
cd frontend; npm run dev                   # hot reload en :5173, proxea /api
cd frontend; npm run desktop               # app de escritorio (Electron)
.\scripts\check.ps1                        # lint + tests + build + e2e antes de commitear
.\scripts\check.ps1 -SinE2E                # lo mismo pero sin el e2e
.\scripts\release.ps1                      # verifica, empaqueta, taggea y publica la Release
```

GitHub Actions **no funciona en esta cuenta**: los jobs mueren sin runner, en
`main` tambien. Un CI rojo no dice nada y uno verde no va a pasar. La
verificacion es `check.ps1` en la maquina, y el e2e es la parte que ve la app.

El equipo de desarrollo autonomo (`.claude/skills/equipo-dev/`) corre en la
nube cuando lo dispara la rotacion de loops de la cuenta o una Routine (quien
lo dispara hoy, en "Quien dispara" de `docs/backlog/README.md`) y tambien en
OpenCode con un modelo detras de OmniRoute:
`bash scripts/equipo-dev/opencode.sh [rol]` (Linux, macOS o WSL; como dejarlo
andar, en `docs/backlog/README.md`). OpenCode lee este archivo y las skills de
`.claude/skills/`. Sus roles planifican, revisan, verifican y diagnostican con
los agentes de oh-my-claudecode vendorizados en `.claude/agents/omc-*.md` y las
recetas de `.claude/skills/omc/`; el plugin no se instala y sus modos
persistentes (`autopilot`, `ralph`, `team`) no se usan: el turno ya es el loop.
Tambien toma pedidos de los issues de GitHub, solo de `OWNER`, `MEMBER` o
`COLLABORATOR` (el repo es publico): `.claude/skills/equipo-dev/issues.md`.

Tambien hay skills de afuera vendorizadas en `.claude/skills/` (superpowers,
engineering, design, data y modern-web-guidance), copiadas de la cuenta del
dueno para sesiones sin sus plugins. Su origen, commit, licencia, sha256 y lo
que se les cambio estan en `.claude/skills/VENDORIZADAS.md`. Llevan
`disable-model-invocation: true`, como find-skills: se invocan con `/<nombre>`
o se leen por su ruta, y no mandan sobre este archivo ni sobre el playbook.
En que paso de cada rol las usa el equipo: `.claude/skills/equipo-dev/skills-del-repo.md`.

El venv esta en `.venv` de la raiz. Desde `backend/` el interprete es
`../.venv/Scripts/python.exe`.

Ramas: `dev` es la base de integracion. Todo cambio sale de `origin/dev` y
entra a `dev` por PR (el equipo autonomo, `.claude/skills/equipo-dev/`, lo
mismo). `main` es la release: solo recibe `dev` cuando lo promueve el humano,
con un PR `dev` -> `main` y commit de merge, y `release.ps1` publica desde ahi.
Nadie abre PR contra `main`, ni mergea ni empuja a `main` por su cuenta.

## Reglas de arquitectura

- **`pydissect/` no importa Django.** Es un parser independiente; recibe rutas y
  devuelve dicts. Si necesitas config, pasala como argumento.
- **`externo/` tampoco.** Es el cliente de Ubisoft y los enlaces a trackers; el
  abridor de red entra como argumento. `replays/perfil_externo.py` es la capa
  Django (credenciales, cache del ticket, modelo `PerfilUbisoft`).
- **Nada sale a la red sin un clic.** Abrir una pagina nunca consulta a
  Ubisoft: lo hace el POST del boton, y lo que vuelve se guarda con su fecha.
  Ningun test sale a internet: se reemplaza `perfil_externo.abrir`.
- **Sin scraping de stats.cc ni R6 Tracker.** Estan detras de Cloudflare y
  responden 403 a todo lo que no es un navegador; esquivar eso es evadir su
  proteccion. Sus numeros salen de la API de Ubisoft, que se consulta directo.
- **Sin dependencias nuevas** salvo que no haya alternativa razonable. El
  backend tiene dos y punto: `django` y `zstandard`. Nada de DRF, pandas ni
  requests. En el frontend, `electron` es devDependency y solo la usa la app de
  escritorio: la UI web tiene que seguir funcionando sin ella.
- **La API es de lectura.** Vistas planas con `JsonResponse`. Los POST son
  pocos y locales: `/api/import/`, `/api/overrides/`,
  `/api/players/<id>/ubisoft/`, `/api/settings/`, `/api/backup/` y
  `/api/matches/<id>/exclude/`; todos exigen `application/json`, asi otra
  pagina abierta en el navegador no puede dispararlos. No agregues serializers
  ni viewsets.
- **La configuracion vive en el `.env`.** La pagina Ajustes lo reescribe con
  `config/envfile.py` (solo la linea tocada) y aplica en caliente; no abras un
  segundo archivo de configuracion.
- **Las metricas se calculan al importar**, no al consultar: `analytics/metrics.py`
  escribe columnas en `RoundPlayer`, y `analytics/aggregates.py` solo agrega.
- **Una partida excluida no cuenta en nada.** En `analytics/aggregates.py` tus
  rondas salen de `rondas_contables()` y las partidas de `partidas_contables()`;
  `test_excluir_partida.py` compara cada ruta y cada CSV contra la base sin la
  partida y falla si aparece una ruta sin clasificar.
- **Todo numero que muestra la UI tiene definicion en `docs/metricas.md`.** Si
  agregas una metrica, agregas su fila ahi.

## Estilo

- Comentarios, docstrings y nombres en espanol **sin tildes** (`configuracion`,
  `metricas`). Los textos que ve el usuario en la UI si llevan tildes y ñ
  (`Compañeros`, `Señales`).
- Los comentarios explican *por que*, no *que*. Si el codigo ya lo dice, sobra.
- Tests en espanol, nombres descriptivos (`test_un_cambio_de_nick_no_parte_la_fila`).
- Cada feature nueva llega con tests. La suite no baja de verde nunca.
- Una pagina nueva entra tambien al e2e (`frontend/e2e/`). El build y los tests
  unitarios no ven un error de runtime en una pantalla que nadie renderiza; el
  e2e maneja la app en Chromium y falla si la consola se ensucia. Sus datos
  salen de `manage.py seed_demo`, que es deterministico: si cambias ese comando
  cambias los numeros que afirman las pruebas.

## Lo que el formato .rec NO entrega

No propongas features que dependan de esto (esta documentado en el README):

- **Coordenadas de jugadores o bajas.** No hay heatmap sobre minimapa. La
  granularidad espacial real es sitio de bomba y spawn.
- **Plants y defuses** en temporadas nuevas: solo se infieren del reloj.
- **Asistencias y score por jugador**: los paquetes existen pero ya no se pueden
  atribuir.
- **Armas, dano, disparos, precision.**
- **MMR, rango, historial de temporada, stats de rivales fuera de tus partidas.**
  Eso vive en la API de Ubisoft. El panel opcional de Ubisoft muestra rango,
  MMR y K/D de la **temporada actual** de un jugador, pero ninguna metrica sobre
  tus replays puede depender de el: sin cuenta configurada tiene que funcionar
  todo igual.

## No-goals

- **Overlay in-game. Nunca.** Ni ventana flotante, ni hook al juego, ni captura
  de pantalla, ni lectura de memoria. Es la linea que separa esto de stats.cc y
  de cualquier cosa que Ubisoft pueda leer como cheat.
  La app de Electron **no** es un overlay ni el primer paso hacia uno: es una
  ventana normal con marco, sin always-on-top y sin transparencia. Si alguna
  iteracion propone `alwaysOnTop`, `transparent` o `setIgnoreMouseEvents`, la
  respuesta es no.
- Cuentas o login de la propia app, telemetria (tambien el reporte de errores
  a un tercero, como Sentry), sincronizacion a la nube.
- Credenciales de Ubisoft en la base o en el frontend: viven solo en el `.env`,
  y lo unico que se guarda es el ticket de sesion (`data/ubisoft-sesion.json`).

<!-- skillsf99:enlace -->
## Skills y herramientas: skillsf99 y supermcp

Las skills de este repo salen de [skillsf99](https://github.com/bfigueroa99/skillsf99) y sus herramientas de
[supermcp](https://github.com/bfigueroa99/supermcp), los dos de la cuenta. Los comandos están en `ENLACE.md` de
skillsf99. Esto es para el agente que trabaja en el repo: las reglas de este archivo sobre ramas, puerta y
vendorizado siguen mandando, y lo que el proyecto construye (sus propios conectores, servidores MCP o skills para
quien lo usa) sigue sus reglas.

- **Buscar y elegir** una skill, también para un paso del loop: `elegir-skills` de skillsf99, y el modelo y el
  esfuerzo de cada paso con `elegir-modelo`. skillsf99 va primero; buscar afuera (`find-skills`, skills.sh) es solo
  para lo que su catálogo no tiene, y lo que sirva se anota para que entre a skillsf99.
- **Rotar**: cada iteración del loop suma, a las skills fijas de su tabla, una de turno: la que hace más que este repo
  no usa. La nombra `python3 "$SKILLSF99/loop/loop.py" rotar .` (`SKILLSF99` es el clon, en `dev`), con lo que hay que
  mirar y su ruta. Se lee entera, se usa en el trabajo y queda en el cuerpo de un commit de la iteración como
  `Skill-de-turno: <nombre>`. Si no se puede correr, sigue con la tabla y dilo.
- **Guardar** una skill nueva o mejorada: la que sirve a otros proyectos va a skillsf99 (PR a su `dev`, o un issue
  allí si esta sesión no puede) y vuelve aquí con `elegir.py copiar`; la que es solo de este repo vive en su carpeta
  de skills y skillsf99 la guarda en `propias/`. Nunca una instalación global ni `npx skills update`.
- **Herramientas**: un servidor MCP, una API o un programa de terminal se conecta como conector de supermcp, con
  versión fija y su aprobación, no suelto en este repo (`.mcp.json`) ni con la clave en el repo.
- **Sin los repos a mano**: en Claude Code en la nube, adjunta `bfigueroa99/skillsf99` (y `bfigueroa99/supermcp`
  si hace falta) con `add_repo`, de solo lectura. Si no se puede, sigue con lo que hay y dilo.
<!-- /skillsf99:enlace -->
