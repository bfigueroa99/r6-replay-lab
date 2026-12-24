# 178. Un `.rec` ilegible no tumba la partida entera

estado: propuesto
candado: arquitecto 2026-12-24 02:13
rama: -
tipo: bug
epica: -
area: parser
prioridad: 1
fuente: ALCANCE.md T46 y T47; repro del PO sobre dev cf3ce3e8
archivos: -
turnos: po 20261224T0129Z-r6it40, arquitecto 20261224T0212Z-r6it44

## PR

## Que gana quien usa la app

Si un archivo de la partida esta vacio o cortado, las otras rondas entran igual y la partida dice cual no se pudo leer. Hoy un solo `.rec` malo deja
afuera la partida entera, y el registro muestra un error que no nombra el archivo.

## Criterios de aceptacion

- [ ] Tres `.rec`, el del medio de 0 bytes: entran la primera y la tercera ronda, y `Match.warnings` nombra el archivo ilegible. Test que falla hoy.
- [ ] Lo mismo con el del medio cortado a mitad de la cabecera: hoy no da `InvalidFile` sino una ronda con los valores por defecto (numero 0), que choca
      con la primera. Se trata como ilegible. Test.
- [ ] Si ningun `.rec` de la carpeta se puede leer, no se crea la partida y el registro lo dice con el nombre del archivo. Test.
- [ ] Una carpeta con un archivo ilegible que no cambio no se vuelve a leer en cada importacion ni en cada pasada del vigilante. Test.
- [ ] Una ronda que entra sin telemetria (sin reloj y sin eventos) sigue entrando, pero la partida avisa que sus muertes no se leyeron. Test.

## Fuera de alcance

- Sacar de Sobrevives y del KST una ronda sin telemetria: cambia numeros que ya se muestran, y falta saber si pasa (queda en T47).
- Recuperar parte de un archivo cortado.
- Releer una partida desde la app (idea G11).

## Notas del PO

- Repro con `build_rec` de `tests/test_pydissect.py`, tres archivos por carpeta e `import_match_folder`:
  - el del medio vacio, o con 500 bytes de basura: `InvalidFile`, 0 partidas;
  - el del medio cortado en 200 bytes: `IntegrityError: UNIQUE constraint failed: replays_round.match_id, replays_round.number`, 0 partidas;
  - uno con la cabecera entera y sin telemetria: entra, y sus jugadores figuran vivos y con aporte (`survived` y `kst` en verdadero), sin aviso.
- `MatchReader.read` (`pydissect/match.py`) lee todos los archivos sin atrapar por archivo, y `to_dict` empareja rondas y rutas con `strict=True`: las dos
  listas tienen que saltarse el mismo.
- `pydissect/` no importa Django: que devuelva cuales no pudo leer, y que `ingest.py` arme el aviso, como `avisos_de_ganador` de la ficha 176.
- Implementar despues de #175 y #176. La 175 compara cuantos `.rec` hay en la carpeta con `rounds_count`: con una ronda ilegible esa cuenta nunca cierra, y sin
  cuidado la carpeta se releeria siempre. La ronda que no entro aparece sola en «Rondas que faltan» (ficha 161).

## Diseno

## Implementacion

## Revision

## QA

## Verificar en el PC

## Pendiente

## Para el humano

- (po, no frena) Si algun aviso de esta ficha aparece en tus partidas, dilo: decide si T47 vale la pena.
