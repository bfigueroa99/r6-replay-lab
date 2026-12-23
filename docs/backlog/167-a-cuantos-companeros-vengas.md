# 167. A cuantos compañeros vengas

estado: propuesto
candado: arquitecto 2026-12-23T23:23Z
rama: -
tipo: funcionalidad
epica: escuadra
area: fullstack
prioridad: 3
fuente: ALCANCE.md C9 ([Refrag, rating explicado](https://refrag.gg/blog/refrag-rating-explained/))
archivos: -
turnos: po 20261223T2121Z-r6it20, arquitecto 20261223T2302Z-r6it29

## PR

## Que gana quien usa la app

De las veces que un rival mato a un compañero contigo vivo, en cuantas lo vengaste tu, en cuantas lo hizo otro y en cuantas
nadie, por lado. Hoy ves cuantos trades hiciste, pero no cuantos dejaste pasar; y «Quién te venga» solo mira tus muertes.

## Criterios de aceptacion

- [ ] Oportunidad = un rival mata a un compañero tuyo mientras tu sigues vivo y no te fuiste. Se parte en tres que suman el
      total: *la vengaste tú*, *la vengó otro* y *nadie*, dentro de la ventana de trade configurada (el borde cuenta, como en
      *Muerte tradeada*). Test con una de cada una.
- [ ] No es oportunidad un teamkill, una muerte sin autor, ni la baja de un compañero cuando tu ya habias caido o te habias ido.
      Test de los tres.
- [ ] Si el rival mato a dos compañeros y lo matas a tiempo, son dos oportunidades vengadas y un solo *Trade kill*: la fila de
      `docs/metricas.md` lo dice y un test lo fija.
- [ ] Por lado y total, con los filtros globales; una partida excluida no cuenta. Test.
- [ ] Panel en Compañeros junto a la tabla de «Quién te venga», con el `n` a la vista y aviso de muestra chica; sin
      oportunidades, una nota. e2e con consola limpia.
- [ ] Fila en `docs/metricas.md`: la oportunidad es de tiempo, no de distancia. El `.rec` no trae posiciones, asi que no
      vengar no siempre es culpa tuya, y el panel tambien lo dice.

## Fuera de alcance

- Partirlo por compañero (idea C23) o por operador.
- La matriz de trades del equipo (idea C2) y el tiempo que tarda el refrag (idea C6).
- Cambiar *Trade kills* o el rating.

## Notas del PO

- Verificado en dev c0a4d7e9: `trade_kills` no tiene denominador en ninguna pantalla; la 109 guarda quien te vengo
  (`avenged_me`), que es la pregunta inversa.
- `annotate_trades` (`metrics.py`) ya marca `traded_by` en cada baja al importar, pero no lo guarda. Calcularlo al consultar
  sobre el feed, como `death_state`, evita migracion y `recompute`; lo decide el Arquitecto.
- Los eventos de `seed_demo` no tienen por que traer las tres clases: mirarlo antes de escribir el e2e.

## Diseno

## Implementacion

## Revision

## QA

## Para el humano

(nada)
