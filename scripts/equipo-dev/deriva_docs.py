#!/usr/bin/env python3
"""Deriva de docs: lo que la documentacion manda a correr o pedir, contra el codigo (M9).

QA la buscaba a mano en sus turnos sin trabajo y cada vez de otra forma. Esto la busca igual
siempre, sin Django ni red (lee los archivos como texto):

- `manage.py <comando>`: un comando de Django o un `management/commands/<comando>.py` del backend.
- `npm run <script>`: un script de `frontend/package.json`.
- `scripts/...` y `.\\scripts\\...`: el archivo existe.
- `/api/...`: alguna ruta de `backend/replays/urls.py` la atiende (`<int:pk>`, `<id>` o un numero
  valen como un tramo cualquiera; la query string no cuenta).

Lee `README.md`, `CLAUDE.md`, `docs/*.md` y `docs/backlog/README.md`. No lee `docs/roadmap.md` (es
historia: nadie lo toca) ni las fichas, que nombran lo que todavia no existe a proposito.

Uso:
    python3 scripts/equipo-dev/deriva_docs.py [RAIZ]   # RAIZ: el checkout (por defecto, el actual)

Salida: 0 `DERIVA_OK (n citas)` | 1 una linea `archivo:linea: ...` por cita rota y
`DERIVA: k` | 2 sin repo. Solo la stdlib.
"""
import json
import re
import sys
from pathlib import Path

DJANGO = {
    "changepassword", "check", "clearsessions", "collectstatic", "compilemessages",
    "createcachetable", "createsuperuser", "dbshell", "diffsettings", "dumpdata", "findstatic",
    "flush", "inspectdb",
    "loaddata", "makemessages", "makemigrations", "migrate", "optimizemigration",
    "remove_stale_contenttypes", "runserver", "sendtestemail", "shell", "showmigrations",
    "sqlflush", "sqlmigrate", "sqlsequencereset", "squashmigrations", "startapp", "startproject",
    "test", "testserver",
}
# Lo que viene despues de `manage.py` y no es un comando: opciones, `<...>` y `...` de la prosa.
MANAGE_RE = re.compile(r"manage\.py\s+([a-z][a-z0-9_]*)")
NPM_RE = re.compile(r"npm run ([A-Za-z0-9:_-]+)")
SCRIPT_RE = re.compile(r"(?<![\w/.-])\.?[\\/]?scripts[\\/]([A-Za-z0-9_./\\-]+\.(?:sh|ps1|py))")
API_RE = re.compile(r"(?<![\w.-])(/api/[A-Za-z0-9_<>:./{}-]*)")
URL_RE = re.compile(r'path\(\s*"([^"]*)"')


def documentos(raiz):
    for nombre in ("README.md", "CLAUDE.md", "docs/backlog/README.md"):
        p = raiz / nombre
        if p.is_file():
            yield p
    for p in sorted((raiz / "docs").glob("*.md")):
        if p.name != "roadmap.md":
            yield p


def comandos(raiz):
    hechos = raiz.glob("backend/*/management/commands/*.py")
    return DJANGO | {p.stem for p in hechos if not p.stem.startswith("_")}


def npm_scripts(raiz):
    try:
        paquete = json.loads((raiz / "frontend/package.json").read_text(encoding="utf-8"))
        return set(paquete.get("scripts", {}))
    except (OSError, ValueError):
        return set()


def tramos(ruta):
    """La ruta en tramos; un `<...>`, un `{...}` o un numero valen como comodin."""
    ruta = ruta.split("?")[0].split("#")[0].strip("/")
    salida = []
    for t in ruta.split("/"):
        salida.append("*" if (t.startswith(("<", "{")) or t.isdigit()) else t)
    return salida


def rutas_api(raiz):
    urls = raiz / "backend/replays/urls.py"
    try:
        texto = urls.read_text(encoding="utf-8")
    except OSError:
        return []
    return [["api", *tramos(p)] for p in URL_RE.findall(texto)]


def atiende(patron, cita):
    if len(patron) != len(cita):
        return False
    return all(p == c or "*" in (p, c) for p, c in zip(patron, cita, strict=True))


def revisar(raiz):
    cmds, npm, api = comandos(raiz), npm_scripts(raiz), rutas_api(raiz)
    rotas, n = [], 0
    for doc in documentos(raiz):
        rel = doc.relative_to(raiz).as_posix()
        for i, linea in enumerate(doc.read_text(encoding="utf-8").splitlines(), 1):
            for c in MANAGE_RE.findall(linea):
                n += 1
                if c not in cmds:
                    rotas.append(f"{rel}:{i}: manage.py {c}: no hay comando con ese nombre")
            for s in NPM_RE.findall(linea):
                n += 1
                if s not in npm:
                    rotas.append(f"{rel}:{i}: npm run {s}: no esta en frontend/package.json")
            for s in SCRIPT_RE.findall(linea):
                n += 1
                ruta = "scripts/" + s.replace("\\", "/")
                if not (raiz / ruta).is_file():
                    rotas.append(f"{rel}:{i}: {ruta}: no existe")
            for a in API_RE.findall(linea):
                a = a.rstrip(".,:;")
                if a in ("/api", "/api/") or "..." in a:
                    continue
                n += 1
                cita = tramos(a)
                # Con o sin barra final da igual: tramos() la saca.
                if not any(atiende(p, cita) for p in api):
                    rotas.append(f"{rel}:{i}: {a}: ninguna ruta de replays/urls.py la atiende")
    return rotas, n


def main(argv):
    raiz = Path(argv[1] if len(argv) > 1 else ".").resolve()
    if not (raiz / "backend").is_dir():
        print(f"deriva_docs: {raiz} no parece el repo (falta backend/)", file=sys.stderr)
        return 2
    rotas, n = revisar(raiz)
    for r in rotas:
        print(r)
    if rotas:
        print(f"DERIVA: {len(rotas)}")
        return 1
    print(f"DERIVA_OK ({n} citas)")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
