# 170. El CSV de Rondas y Partidas trae todo lo encontrado, no solo la pagina

estado: propuesto
candado: arquitecto 2026-12-23T23:23Z
rama: -
tipo: funcionalidad
epica: exportar
area: fullstack
prioridad: 3
fuente: QA de la 159 (20261223T2127Z-r6it22): con 146 rondas encontradas, «Descargar CSV» baja 50
archivos: -
turnos: po 20261223T2127Z-r6it22, arquitecto 20261223T2302Z-r6it29

## PR

## Que gana quien usa la app

El CSV de Rondas trae todas las que encontraste, no las 50 de la pagina a la vista. Hoy el archivo sale cortado sin decirlo: quien
lo suma en Excel saca un winrate de otra muestra que el que lee arriba.

## Criterios de aceptacion

- [ ] En Rondas, con mas de 50 encontradas, el CSV trae tantas filas como dice la cuenta de arriba, en el mismo orden, con el tipo,
      el resultado y los filtros puestos. e2e con `seed_demo` sin tipo: 203 filas, contando la descarga.
- [ ] Mismas columnas, mismo formato (punto y coma, coma decimal, tildes) y mismo escape de formulas que las otras tablas.
- [ ] Una partida excluida no aparece. Con 50 o menos, el archivo es el de hoy.
- [ ] Lo mismo en Partidas, que tambien pagina de a 50 con el mismo boton (`Matches.jsx`). Test con mas de 50 partidas.
- [ ] Si la descarga falla o tarda, la pagina lo dice; no baja un archivo a medias.

## Fuera de alcance

- Columnas nuevas o los diez jugadores de cada ronda: eso es la ficha 149.
- Otro formato que no sea CSV.

## Notas del PO

- Verificado en dev 9594fa73: `DataTable` exporta las filas que recibe (`frontend/src/components/ui.jsx`), y `/api/rounds/` acota
  `limit` a 200, asi que pedir todo de una vez no alcanza con el tope de hoy.
- Dos caminos: juntar las paginas en el navegador o una tabla nueva en `export.py`. Lo decide el Arquitecto; la columna de la
  ronda es 1-based en la pantalla (R1) y 0-based en la API.

## Diseno

## Implementacion

## Revision

## QA

## Para el humano

(nada)
