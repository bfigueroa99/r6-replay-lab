# 171. El 1vX cuenta como baja un teamkill propio

estado: propuesto
candado: arquitecto 2026-12-24T00:19Z
rama: -
tipo: bug
epica: -
area: backend
prioridad: 1
fuente: ALCANCE.md T38 (revision de la 163, 20261223T2215Z-r6it25)
archivos: -
turnos: po 20261223T2302Z-r6it29

## PR

## Que gana quien usa la app

Los clutches y el rating dejan de premiar matar a tu ultimo compañero. Hoy, si eso pasa y tu equipo gana, el «1v2» sale como 1v3, y con los
rivales ya muertos aparece un 1v1 que nunca existio y que suma al rating.

## Criterios de aceptacion

- [ ] 2v2 en que matas a tu compañero con los dos rivales vivos y ganas: `one_vx` da 2, igual que `clutch_vs`; hoy da 3. Test.
- [ ] El mismo teamkill con los dos rivales ya muertos: `one_vx` da 0; hoy da 1. Test.
- [ ] Una baja propia a un rival estando solo sigue sumando, y una victima que no figura en la ronda tambien (la regla de `bajas_a_rivales`). Los
      tests de `one_vx` que ya existen no cambian.
- [ ] `manage.py recompute` corrige lo importado antes: test con una fila guardada con el valor viejo. Sin migracion.
- [ ] El docstring de `one_vx` y la fila **1vX (clutch)** de `docs/metricas.md` nombran esta segunda diferencia con r6-dissect.

## Fuera de alcance

- `clutch_vs` y `clutch_kills`: ya estan bien. `pydissect/stats.py`, que sigue a r6-dissect a proposito.
- Los otros dos casos raros que hereda de r6-dissect (baja repetida, ronda sin ganador conocido).

## Notas del PO

- Reproducido en dev 2dab3de0 con `metrics.one_vx`: da 3 y 1 en los dos casos de arriba.
- No es una definicion nueva (P10): `metricas.md` ya dice «tus bajas», y el humano decidio en la ficha 67 que un teamkill no es una baja.
- El `x += 1` de `one_vx` no mira el equipo de la victima. QA: va con `## Verificar en el PC` por el `recompute`.

## Diseno

## Implementacion

## Revision

## QA

## Para el humano

(nada)
