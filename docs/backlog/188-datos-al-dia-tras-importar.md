# 188. Datos se pone al dia cuando termina de importar

estado: propuesto
candado: -
rama: -
tipo: funcionalidad
epica: datos
area: frontend
prioridad: 3
fuente: ALCANCE.md G12 (revision de la 161)
archivos: -
turnos: po 20261224T2223Z-r6v02

## PR

## Que gana quien usa la app

Si importas estando en Datos, las cuentas, la lista de importaciones y «Rondas que faltan» se actualizan solas al terminar. Hoy siguen como antes hasta que sales y vuelves, y parece que no paso nada.

## Criterios de aceptacion

- [ ] En Datos, apretar «Importar replays» y esperar: al terminar, las tres partes se vuelven a pedir una vez y muestran lo nuevo sin recargar la pagina. e2e.
- [ ] Lo mismo si la importacion la empezo el vigilante automatico con Datos abierta. e2e o vitest de la regla que lo decide.
- [ ] Mientras se piden de nuevo no aparece «Cargando» ni se pierde el foco ni la posicion de la pagina. e2e.
- [ ] Una etiqueta a medio escribir en «IDs sin nombre» no se borra con la actualizacion. e2e.
- [ ] Una importacion que falla tambien actualiza la lista, para que se vea la falla.

## Fuera de alcance

- Las otras paginas.
- Avisar de las partidas nuevas (ya lo hace el aviso de la 153).

## Notas del PO

- `runImport` de `App.jsx` ya sabe cuando termino; `Datos.jsx` y `RondasQueFaltan.jsx` tienen el `reload()` de `useApi`.

## Diseno

## Implementacion

## Revision

## QA

## Pendiente

## Para el humano

(nada)
