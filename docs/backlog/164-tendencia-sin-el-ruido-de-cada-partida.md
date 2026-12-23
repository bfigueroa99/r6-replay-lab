# 164. Tu tendencia, sin el ruido de cada partida

estado: propuesto
candado: arquitecto 2026-12-23T21:31Z
rama: -
tipo: funcionalidad
epica: progreso
area: fullstack
prioridad: 2
fuente: ALCANCE.md E26 (revision de los graficos con la skill create-viz)
archivos: -
turnos: po 20261223T2123Z-r6it21

## PR

## Que gana quien usa la app

Los graficos por partida del Inicio y de Tendencias suman una linea con tus ultimas 10 partidas juntas, y cada partida
queda detras, tenue: se ve si subes o bajas. Hoy cada punto sale de una sola partida, unas 7 rondas, y la linea salta
aunque juegues igual.

## Criterios de aceptacion

- [ ] Cada fila de `by_match` (`/api/trends/`) trae, para la ventana de esa partida y las 9 anteriores con los mismos
      filtros, winrate de rondas, KST, KPR y rating, y las rondas que la forman. Se calculan juntando las rondas, no
      promediando los porcentajes de cada partida. Test con una partida de 4 rondas y otra de 12.
- [ ] Con menos de 10 partidas en la ventana el valor es `null`, no una media mas corta. Las primeras filas que se
      devuelven usan las partidas anteriores al `limit` si existen. Test de los dos casos.
- [ ] Los filtros globales aplican, una partida excluida no entra en ninguna ventana y la cantidad de consultas no crece
      con las partidas. Test.
- [ ] En «Evolución por partida» (Inicio) y «Por partida» (Tendencias) la ventana es la linea principal y la partida
      suelta queda tenue, distinguibles sin depender del color. El tooltip dice mapa, fecha y rondas de la partida.
- [ ] Con menos de 10 partidas el grafico se ve como hoy, con una nota que dice cuantas faltan para la tendencia.
- [ ] e2e en las dos paginas con `seed_demo` y consola limpia. Fila nueva en `docs/metricas.md` con la ventana y como se
      juntan las rondas.

## Fuera de alcance

- Elegir el tamaño de la ventana en la pantalla.
- «Por día de juego» (idea T29) y abrir la partida desde un punto (idea E27).
- Decir si la subida es real: eso ya lo hace «Tu forma contra tu historial» (ficha 110), con su banda de ruido.
- Sumar otra tarjeta: se cambian los dos graficos que ya estan.

## Notas del PO

- Por que 10: con un winrate real de 50 %, el error tipico de una partida de 7 rondas es de 19 puntos; con 70 rondas,
  de 6. Es ademas la cantidad que ya usan la forma reciente y la comparacion de periodos.
- Medido con `seed_demo` en dev c0a4d7e9: el rating salta de 0.38 a 1.78 entre dos partidas seguidas.
- `trend_by_match` tambien alimenta el CSV «por-partida» (`export.py`) y una señal del Coach (`coach.py`): las columnas
  que ya existen no cambian de lugar ni de valor; si las nuevas van al CSV, van al final.

## Diseno

## Implementacion

## Revision

## QA

## Para el humano

(nada)
