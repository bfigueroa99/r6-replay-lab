# 168. Recorrer las rondas encontradas una tras otra

estado: propuesto
candado: arquitecto 2026-12-23T22:50Z
rama: -
tipo: funcionalidad
epica: revision-de-rondas
area: frontend
prioridad: 2
fuente: ALCANCE.md F32, segundo tramo de la ficha 159; «Playlists de rondas para revisar» ([r6-replay.com](https://r6-replay.com/roadmap))
archivos: -
turnos: po 20261223T2127Z-r6it22

## PR

## Que gana quien usa la app

Desde Rondas abres la primera que encontraste y pasas a la siguiente sin volver a la lista, aunque sea de otra partida:
revisar tus 27 aperturas perdidas de corrido. Hoy cada una pide volver atras, buscar por donde ibas y hacer clic de nuevo.

## Criterios de aceptacion

- [ ] Al abrir una ronda desde `/rondas`, el detalle muestra una barra con el tipo buscado, el lugar en la lista («3 de 27») y
      los enlaces «Ronda anterior» y «Ronda siguiente». La siguiente es la de abajo en la lista (de la mas nueva a la mas vieja).
- [ ] Pasa de una partida a otra y de una pagina del buscador a la siguiente (la 50 y la 51). En la primera y en la ultima, el
      enlace que no lleva a nada no esta, o lo dice, y el foco no cae al `body`. e2e de los dos bordes.
- [ ] La lista es la misma que se veia: tipo, resultado y filtros globales. Recargar el detalle la conserva, y «Volver a la
      lista» deja el tipo, el resultado y la pagina donde estaban.
- [ ] Abrir la partida por otro camino (Partidas, Tendencias, un enlace pegado sin la busqueda) se ve como hoy, sin barra.
- [ ] Moverse a mano a otra ronda de la partida (pestañas, ← →, P) no rompe la barra: sigue diciendo desde que ronda de la lista
      se cuenta. Un lugar que ya no existe (una partida excluida entre medio) no deja la pagina en error.
- [ ] e2e con `seed_demo` (`/rondas/apertura-perdida`, 27 rondas) y consola limpia; los enlaces se usan con el teclado.

## Fuera de alcance

- Marcar rondas como vistas o anotarlas (necesita POST: idea F2).
- Buscar por dos condiciones (idea F33) y recorrer las listas cortas de Tendencias o Duelos.
- Cambiar «Partida anterior» y «Partida siguiente», ni las teclas que ya existen.

## Notas del PO

- Verificado en dev 9594fa73: `/api/rounds/` ya pagina con `offset`, asi que la vecina de la ronda N es `limit=1&offset=N±1`; el
  detalle lee el ancla `#ronda-N` (`navegacionRondas.js`) y no lee la query.
- El efecto de `App.jsx` reescribe la query con `CLAVES_DE_URL` solo en las paginas con barra de filtros: mirar que pasa en
  `/partidas/<id>?…` antes de decidir donde viaja la busqueda.
- La ficha 159 acepto perder el resultado y la pagina al volver con Atras; este tramo lo cierra para quien vuelve con el enlace.

## Diseno

## Implementacion

## Revision

## QA

## Para el humano

(nada)
