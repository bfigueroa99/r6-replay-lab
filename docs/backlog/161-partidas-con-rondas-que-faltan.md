# 161. Partidas con rondas que faltan, en Datos

estado: propuesto
candado: arquitecto 2026-12-23T22:50Z
rama: -
tipo: funcionalidad
epica: datos
area: fullstack
prioridad: 3
fuente: ALCANCE.md G6
archivos: -
turnos: po 20261223T1732Z-r6it06

## PR

## Que gana quien usa la app

Una lista en Datos de las partidas a las que les falta el `.rec` de alguna ronda, con cuantas faltan y la carpeta:
saber por que una partida sale «incompleta» o no entra en remontadas y mitades, y cuales volver a importar si el
archivo aparece. Hoy esos calculos la dejan afuera sin decir cual es.

## Criterios de aceptacion

- [ ] Un endpoint GET local lista las partidas con rondas que faltan, de la mas nueva a la mas vieja: fecha, mapa con
      su version, marcador, resultado, carpeta, rondas importadas y cuales faltan. Una partida completa no aparece. Test.
- [ ] Detecta huecos en el medio: con R1, R2 y R4 importadas falta la R3. Test.
- [ ] Detecta las que faltan al principio desde Y9S4: si la ronda de numero mas bajo no arranca 0-0, faltan tantas como
      suma su `score_before`. En una partida anterior a Y9S4 el marcador no es fiable y ese caso no se afirma. Test de
      los dos.
- [ ] Detecta las que faltan al final solo donde hay regla de partida (`reglas_partida`): el marcador final no cierra la
      partida. Se dice «puede faltar el final, o alguien abandonó», sin numero, porque el `.rec` no distingue. Test.
- [ ] Panel en Datos con esa tabla y una frase que dice en que numeros no entran esas partidas; sin ninguna, una nota.
      Muestra tambien las excluidas, marcadas: es inventario, no una metrica (`NO_AGREGADOS` en
      `test_excluir_partida.py`). e2e del panel, con consola limpia.

## Fuera de alcance

- Reimportar o borrar desde la lista (seria un POST nuevo).
- Avisos del parser y versiones viejas (idea G1).
- El aviso en el detalle de la partida (idea G10).
- Cambiar que partidas entran en cada calculo.

## Diseno

## Implementacion

## Revision

## QA

## Para el humano

(nada)
