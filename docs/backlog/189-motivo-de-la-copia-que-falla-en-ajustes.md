# 189. Ajustes dice por que fallo la copia de seguridad

estado: propuesto
candado: -
rama: -
tipo: bug
epica: -
area: backend
prioridad: 2
fuente: tramo 2 de la ficha 186, partida por el arquitecto 20261224T2227Z-r6v03
archivos: -
turnos: arquitecto 20261224T2227Z-r6v03 (tramo de la 186)

## PR

## Que gana quien usa la app

Si la copia falla, Ajustes dice el motivo (la base está dañada, no queda espacio) y que las copias anteriores siguen ahi. Hoy solo muestra «500 Internal Server Error en /backup/».

## Criterios de aceptacion

- [ ] El POST de `/api/backup/` con una base danada responde con `{"error": ...}` en JSON, con el motivo. Test.
- [ ] La pagina Ajustes muestra ese texto en el aviso rojo y la lista de copias no cambia. e2e.
- [ ] Sin base sigue siendo el 409 de hoy. Test (ya existe).

## Fuera de alcance

- Todo lo de la 186: que la falla no deje archivos ni borre copias.

## Notas del PO

Implementar despues de #173, #180, #181 y #186. Las tres primeras tienen abierto `views.py`; la 186 crea `CopiaFallida`, con el mensaje listo para mostrar.

`make_backup` (`views.py`) solo atrapa `FileNotFoundError`. `app_settings`, al lado, ya devuelve un 500 con `{"error": ...}` cuando no puede guardar, y `post` (`api.js`) ya muestra ese campo: no haria falta tocar el
frontend.

## Diseno

## Implementacion

## Revision

## QA

## Pendiente

## Para el humano

(nada)
