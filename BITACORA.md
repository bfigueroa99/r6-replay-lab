# Bitácora de avances

Qué ha avanzado en R6 Replay Lab, para leer de corrido. El detalle de cada mejora está en su ficha, en `docs/backlog/`, y el estado del día en `docs/backlog/ESTADO.md` de la rama `claude/equipo-dev/backlog`. La entrada nueva va arriba.

## 2026-12-28 · Revisión general

**En qué va:** la app lee tus repeticiones de Rainbow Six Siege en tu propio computador y te dice cómo juegas, con números por mapa, lado, operador y compañero. Desde el 21 de diciembre sumó muchas vistas nuevas, casi todas en `dev`. Un arreglo del ganador de la ronda espera una respuesta del dueño.

### Avances desde el 14 de diciembre

- 2026-12-21: la prórroga se ve marcada en la partida (#152) y las partidas excluidas quedan a la vista (#155).
- 2026-12-21: se ven las rondas que perdiste estando vivo (#154) y las ventajas que se tiraron (#156).
- 2026-12-22: hay un glosario de métricas (`46751ee8`), el menú cabe en el teléfono (`03553b92`) y se usa mejor con teclado (#161, #163 y #164).
- 2026-12-23: Compañeros dice quién te venga (#157), a quién vengas tú (#190) y con quién te va bien por lado (#175).
- 2026-12-23: Tendencias muestra las rondas ganadas por mapa y sitio (#172), qué mapas te tocan (#176) y qué hace tu equipo con la primera baja (#184).
- 2026-12-23: la página nueva Rondas junta todas tus rondas de un tipo, y cada una se abre con un clic (#178).
- 2026-12-23: los gráficos muestran tu tendencia de diez partidas (#181) y cada partida se compara con tu media en ese mapa (#183).
- 2026-12-23: tus rondas se bajan en CSV (#180), y el CSV de las listas trae todas las páginas (#187).
- 2026-12-23: Datos avisa qué partidas tienen rondas que faltan (#189).
- 2026-12-24: una partida importada a medias se completa sola cuando llegan las rondas que faltaban (#194).
- 2026-12-24: el detalle de la ronda entra entero en el teléfono (#191), y Duelos dice cuántas veces un rival solo le ganó la ronda a tu equipo (#195).
- 2026-12-26: Tendencias muestra tus números por temporada (#196).

### Hecho en una rama, todavía sin fusionar

- PR #192, abierto el 24 de diciembre: si el marcador no dice quién ganó una ronda, decide el registro de bajas y la partida avisa. No se ha probado con repeticiones reales.
- Ficha 173: los sitios de la partida, con tu historial en cada uno. Espera revisión y no tiene PR.
- Ficha 177: una línea que muestra cuántos quedan vivos durante la ronda. Espera revisión y no tiene PR.
- Ficha 181: cuánto ganas según los jugadores vivos de cada lado. Espera revisión y no tiene PR.

### En `dev`, todavía sin pasar a `main`

`dev` lleva 461 commits que no están en `main`. El último paso fue el 22 de diciembre (#162) y llegó hasta el #161. Falta casi todo lo del 22 de diciembre en adelante: la página Rondas, los CSV, los números por temporada y las vistas de compañeros y mapas.

### Trabado o a la espera de una decisión

- Para el #192: si nada dice quién ganó una ronda, ¿sale del porcentaje de rondas ganadas o cuenta como no ganada? La respuesta también destraba la ficha 178.
- Dos proyectos abiertos ya leen posiciones de jugadores en la temporada actual. Las reglas de este repo dicen que ese dato no existe. El dueño decide si se cambia esa regla para tener mapas de calor.
- Falta una repetición real de la temporada Y11S4, y revisar en el computador del dueño varias pantallas que ya están en `dev`.
- Pasar `dev` a `main` y borrar las ramas viejas le toca al dueño.

### Lo que sigue

- La cola de ramas está llena, con cuatro de cuatro. Primero se revisan las fichas 173, 181 y 177.
- Después vienen que un archivo ilegible no bote la partida entera (178), que no se guarde una copia de seguridad vacía (186) y filtrar toda la app por temporada (190).

## Hitos anteriores

- 2026-12-07: paso de `dev` a `main` (#145).
- 2026-11: vengadas por equipo, fases de la ronda, versiones de los mapas, consejos del Coach y más duelos. Hubo tres pasos a `main` (#74, #97 y #138).
- 2026-10: empieza el equipo autónomo que hoy hace las mejoras. Llegan el instalador para Windows (#12), el perfil de temporada (#13), los récords y las rondas ganadas en desventaja. Desde el día 27, `dev` es la rama donde se junta todo (#58).
- 2026-09: nace el proyecto, el día 10, con su propio lector de repeticiones, la primera versión de la app y las sesiones de juego.
