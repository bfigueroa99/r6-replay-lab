#!/usr/bin/env bash
# Numeros de ficha que no chocan entre sesiones simultaneas.
#
# Por que existe. La regla era "siguiente = max(29, numeros a la vista) + 1".
# Dos sesiones que proponen a la vez (dos disparos que eligen PO, un PO y un
# hotfix) ven el mismo maximo y escriben `NN-slug-a.md` y `NN-slug-b.md`. Son
# archivos distintos: el merge de la receta de `backlog` no da conflicto y el
# papel queda con dos fichas NN, dos ramas `claude/equipo-dev/NN-*` posibles y
# un "Implementar despues de #NN" ambiguo. El push a `backlog` ya es atomico
# (gana uno, el otro es rechazado y mergea): falta que el que mergea renumere lo
# suyo antes de volver a empujar. Sin candados nuevos ni refs fuera de
# `claude/equipo-dev/*`: el orden lo pone el push rechazado.
#
# Uso:
#   numero.sh                     el siguiente numero libre (lo que dice "Numeracion" del playbook)
#   numero.sh --renumerar [BASE]  despues de `git merge origin/claude/equipo-dev/backlog`: las fichas
#                                 que este checkout agrega respecto de BASE (por defecto esa misma
#                                 ref) y cuyo numero ya usa otra ficha o rama pasan al siguiente
#                                 libre (`git mv` y el titulo `# NN.`), quedan en el indice y se
#                                 imprimen como `RENUMERA viejo -> nuevo`. Las lineas que nombran el
#                                 numero viejo en otras fichas propias o en ALCANCE.md salen como
#                                 `REVISAR archivo:linea`. No commitea ni empuja: eso es de la receta.
#   git show <ref>:scripts/equipo-dev/numero.sh | bash -s -- [--renumerar [BASE]]
#
# De donde salen los numeros: `docs/backlog/NN-*.md` del arbol de trabajo, de
# origin/dev, origin/main y de toda rama origin/claude/equipo-dev/*, mas el NN
# del nombre de esas ramas (una rama reserva su numero aunque su ficha cambie
# de nombre). Las `descartado` siguen ahi y reservan el suyo. Solo lee refs
# locales: el fetch lo hace quien llama.
# Salida: 0 bien (con o sin renumerar) · 2 uso invalido o sin repo.
set -u
PISO=${EQUIPO_NUMERO_PISO:-29}
modo=siguiente base=origin/claude/equipo-dev/backlog
case "${1:-}" in
    "") ;;
    --renumerar) modo=renumerar; [ -n "${2:-}" ] && base=$2 ;;
    -h|--help) sed -n '2,32p' "$0" 2>/dev/null; exit 0 ;;
    *) echo "numero: opcion desconocida: $1 (sin opciones o --renumerar [BASE])" >&2; exit 2 ;;
esac
repo="$(git rev-parse --show-toplevel 2>/dev/null)" || { echo "numero: no es un repo git" >&2; exit 2; }
cd "$repo" || exit 2

refs() {
    git for-each-ref --format='%(refname:short)' refs/remotes/origin/dev refs/remotes/origin/main 'refs/remotes/origin/claude/equipo-dev/' 2>/dev/null
}
# Una linea `NN<TAB>origen` por cada ficha o rama numerada. El origen es la
# ruta del archivo (en el arbol o en una ref) o `rama:<ref>`; lo que importa
# para chocar es la ruta: la misma ficha en dev y en backlog no choca consigo.
usados() {
    local r f
    for f in docs/backlog/[0-9]*-*.md; do
        [ -f "$f" ] && printf '%s\t%s\n' "$(basename "$f" | cut -d- -f1)" "$f"
    done
    for r in $(refs); do
        git -c core.quotePath=false ls-tree --name-only "$r" docs/backlog/ 2>/dev/null \
            | sed -n 's#^\(docs/backlog/\([0-9][0-9]*\)-.*\.md\)$#\2\t\1#p'
        case "$r" in origin/claude/equipo-dev/[0-9]*-*)
            n=${r#origin/claude/equipo-dev/}; n=${n%%-*}
            [[ "$n" =~ ^[0-9]+$ ]] && printf '%s\trama:%s\n' "$n" "$r" ;;
        esac
    done
}
maximo() { usados | cut -f1 | sed 's/^0*\([0-9]\)/\1/' | sort -n | tail -1; }
siguiente() {
    local m; m=$(maximo); [ -n "$m" ] && [ "$m" -ge "$PISO" ] || m=$PISO
    echo $(( m + 1 ))
}

if [ "$modo" = siguiente ]; then siguiente; exit 0; fi

git rev-parse -q --verify "$base^{commit}" >/dev/null || { echo "numero: no existe la ref $base (git fetch origin primero)" >&2; exit 2; }
# Propias: fichas numeradas del arbol que BASE no tiene con esa misma ruta.
propias=()
for f in docs/backlog/[0-9]*-*.md; do
    [ -f "$f" ] || continue
    git cat-file -e "$base:$f" 2>/dev/null || propias+=("$f")
done
[ "${#propias[@]}" -gt 0 ] || exit 0
todos=$(usados | sort -u)
extra=0   # los numeros que este mismo comando ya repartio cuentan como usados
for f in "${propias[@]}"; do
    n=$(basename "$f" | cut -d- -f1); n=$((10#$n))
    # Choca si el numero aparece con otra ruta que no sea esta ficha. Una rama
    # cuyo nombre es esta misma ficha (la propia del Dev) no cuenta.
    slug=$(basename "$f" .md)
    otros=$(printf '%s\n' "$todos" | awk -F'\t' -v n="$n" -v f="$f" -v s="rama:origin/claude/equipo-dev/$slug" \
        '($1 + 0) == n && $2 != f && $2 != s')
    [ -n "$otros" ] || continue
    m=$(siguiente); [ "$extra" -ge "$m" ] && m=$(( extra + 1 ))
    extra=$m
    nuevo="docs/backlog/$m-${slug#*-}.md"
    git mv -f "$f" "$nuevo" 2>/dev/null || { mv "$f" "$nuevo" && git add -- "$nuevo" && git rm -q --cached --ignore-unmatch -- "$f"; }
    sed -i "1s/^# 0*$n\\./# $m./" "$nuevo" && git add -- "$nuevo"
    echo "RENUMERA $f -> $nuevo (el $n ya lo usa $(printf '%s\n' "$otros" | cut -f2 | head -1))"
    todos=$(printf '%s\n%s\t%s\n' "$todos" "$m" "$nuevo")
    for g in "${propias[@]}" docs/backlog/ALCANCE.md; do
        [ -f "$g" ] && [ "$g" != "$f" ] || continue
        grep -nE "(#|ficha |Ficha )0*$n\\b" "$g" 2>/dev/null | cut -d: -f1 | sed "s#^#REVISAR $g:#;s#\$# (nombra el $n)#"
    done
done
exit 0
