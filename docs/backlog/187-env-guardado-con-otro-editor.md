# 187. Un .env guardado con el Bloc de notas no frena la app

estado: disenado
candado: -
rama: -
tipo: bug
epica: -
area: backend
prioridad: 2
fuente: caza de bugs del PO sobre `config/envfile.py` en dev e233e4e6, con la skill cazar-bugs
archivos: backend/config/envfile.py, backend/tests/test_envfile.py, .gitignore
turnos: po 20261224T2223Z-r6v02, arquitecto 20261224T2227Z-r6v03

## PR

## Que gana quien usa la app

Quien edita el `.env` a mano y lo guarda en otra codificacion sigue abriendo la app con lo que escribio. Hoy la app no arranca, o ignora la primera linea sin decir nada.

## Criterios de aceptacion

- [ ] Un `.env` en UTF-8 con BOM se lee entero, tambien su primera linea. Test.
- [ ] Un `.env` guardado en ANSI (Windows-1252) con una ruta con ñ o tildes no impide arrancar, y la ruta se lee bien. Test con `C:/Juegos/Ñuño`.
- [ ] Cambiar un ajuste desde la app sobre cualquiera de los dos conserva las otras lineas y los comentarios, y no deja la clave repetida. Test.
- [ ] Un archivo que no es texto no frena el arranque: la app abre con los valores por defecto y no lo pisa sin guardar antes lo que habia. Test.

## Fuera de alcance

- UTF-16.
- Avisar en la pagina Ajustes de lineas que no se entienden.

## Notas del PO

Reproducido en dev e233e4e6 con `REPLAY_DIR=C:/Juegos/Ñuño` en la primera linea:

- ANSI: `UnicodeDecodeError` al importar `config/settings.py`; la app no abre.
- UTF-8 con BOM: la clave queda como `\ufeffREPLAY_DIR`; la carpeta se busca sola y sale `no_encontrada`, aunque el archivo la dice.
- `pydissect/overrides.py` (`leer_json`) ya resolvio el BOM con `utf-8-sig`, por el mismo motivo.

## Diseno

(arquitecto 20261224T2227Z-r6v03, sobre dev e233e4e6) Filtros duros: pasa. Una forma obvia, probada entera en un spike descartado. No comparte archivos con la 186: van en cualquier orden.

**`backend/config/envfile.py`**, el unico archivo de codigo. `settings.py` no cambia: ya lee por `leer`.
- `class NoEsTexto(ValueError)`.
- `_lineas(ruta) -> list[str]`, que usan `leer` y `escribir` en vez de su `read_text`. `read_bytes`; decodificar `utf-8-sig`; si falla, `cp1252`; si tambien falla, o el texto trae `\0`, `NoEsTexto`. `cp1252` fijo y no la
  pagina de codigos del sistema: es la de Windows en espanol y da lo mismo en cualquier equipo. El `\0` importa: hoy un `.env` en ceros (un corte de luz) se ignora de casualidad y uno con un `\0` en un valor
  no deja arrancar (`embedded null byte`). UTF-16 cae aca: queda fuera de alcance, pero la app abre.
- **Un BOM con la primera clave repetida mas abajo:** `_lineas` descarta la primera linea. Es la huella que dejo el bug: la app no veia `\ufeffREPLAY_DIR`, y al elegir la carpeta en Ajustes agrego otra al
  final. Hoy manda esa; como `leer` se queda con la primera, arreglar solo el BOM le devolveria al usuario la carpeta vieja sin avisar. Descartarla tambien al escribir evita que vuelva cuando el BOM ya no
  este. Solo con BOM: sin el, la primera sigue ganando, como hoy.
- `leer`: con `NoEsTexto`, `logging.getLogger(__name__).warning` con la ruta y `{}`. Ademas se saltan las lineas sin clave (`=algo`), que hoy tumban el arranque (`os.environ.setdefault("", ...)`, `Invalid
  argument`) y que un archivo cualquiera puede traer.
- `escribir`: con `NoEsTexto` parte de `[]` y, **despues de escribir el temporal y antes de `os.replace`**, copia el original con `shutil.copy2` al primer nombre libre entre `.env.roto`, `.env.roto-2`, ... Copiar y no
  mover: si algo falla en el medio, el `.env` sigue donde estaba. Libre y no fijo: el segundo no pisa al primero. Un `OSError` ya lo muestra Ajustes como «No se pudo guardar».
- Se escribe siempre UTF-8 sin BOM, como hoy: un ANSI o un BOM quedan normalizados al primer cambio, con el mismo texto. Conservar el ANSI fallaria con una carpeta que no quepa en el.

**`.gitignore`:** `.env.roto*` y `.env.tmp`, al lado de `.env`. En desarrollo el archivo vive en la raiz del repo y puede traer la clave de Ubisoft; hoy ninguno de los dos esta ignorado. No `.env.*`: taparia `.env.example`.

**Tests**, `backend/tests/test_envfile.py`, nuevo (`test_ajustes.py` lo toca la 186), `SimpleTestCase`, cada uno en rojo antes salvo donde se dice:
- `test_con_bom_se_lee_la_primera_linea` y `test_ansi_lee_la_ruta_con_enie` (`C:/Juegos/Ñuño`).
- `test_cambiar_un_ajuste_conserva_el_resto`: `subTest` BOM y ANSI, con un comentario con tilde, `REPLAY_DIR` primero y otra clave; cambiar `AUTO_IMPORT` y despues `REPLAY_DIR`: comentario y claves iguales, `REPLAY_DIR`
  una sola vez, el archivo es UTF-8 sin BOM.
- `test_con_bom_manda_la_carpeta_que_se_eligio_en_ajustes`: `\ufeffREPLAY_DIR=C:/vieja`, `A=1`, `REPLAY_DIR=D:/nueva`: lee la nueva, y tambien despues de cambiar otra clave. En verde con el `settings.py` de hoy y en rojo si
  se arregla solo el BOM: es la regresion que cuida.
- `test_sin_bom_sigue_ganando_la_primera` (ya en verde).
- `test_un_archivo_que_no_es_texto_se_lee_vacio_y_avisa`: `subTest` ceros, `bytes(range(256))`, UTF-16 y `REPLAY_DIR=C:/a\0b`; `assertLogs`.
- `test_escribir_sobre_uno_que_no_es_texto_guarda_lo_que_habia`: `.env.roto` con los mismos bytes; una segunda vez, `.env.roto-2` y el primero intacto.
- `test_si_no_se_puede_guardar_lo_que_habia_no_se_toca`: `shutil.copy2` con `OSError`; el `.env` queda igual.
- `test_una_linea_sin_clave_no_cuenta`.
- `test_la_app_arranca`: un `subprocess` con `sys.executable`, `cwd` en `backend/` y `R6_ENV_FILE`, sin `REPLAY_DIR` ni `MIN_ROUNDS_DEFAULT` en su entorno y con `DATA_DIR` temporal; importa `config.settings` e imprime
  `ascii(REPLAY_DIR)` y `MIN_ROUNDS_DEFAULT`. `subTest` ANSI, BOM y ceros. Es el unico que prueba el arranque; `ascii` porque la consola de Windows no siempre imprime la enie.

**README y `docs/metricas.md`:** nada. **e2e:** nada, Ajustes no cambia.

**Orden:** tests en rojo -> `_lineas` -> `leer` -> `escribir` -> `.gitignore`.

**Puede romperse:** una primera linea que la app venia ignorando empieza a valer. Si es `DATA_DIR` o `SQLITE_PATH`, la app abre la base que dice el archivo y no la de siempre, y el historial parece vacio: nada se
borro. Es lo que pide el criterio 1; va en las notas del PR. Un ANSI que no es `cp1252` (cirilico, polaco) abre igual, con esas letras cambiadas.

**Verificacion manual:** guardar el `.env` desde el Bloc de notas como «ANSI» y como «UTF-8 con BOM» con una carpeta con ñ, abrir la app y mirar Ajustes. Va a «Verificar en el PC».

Skills: no aplica. Skills del repo: ninguna. OMC: plan=— (chica y de una forma obvia; premortem propio: de ahi salen la clave repetida tras el BOM, el `.env.roto` sin ignorar y copiar antes de reemplazar) ·
revisión=— · verificación=—

## Implementacion

## Revision

## QA

## Pendiente

## Para el humano

(nada)
