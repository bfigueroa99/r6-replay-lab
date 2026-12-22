# Contexto nuevo: lo que la sesion no puede firmar, en la misma sesion

Para que sirve. Con la rotacion de la cuenta (`docs/backlog/README.md`,
Quien dispara) este loop recibe un turno cada varios dias, y una ficha
necesita dev, revisor y QA de tres contextos distintos (principio 4). El
turno del 2026-12-14 23:31 reviso la 136 y arreglo la 139 en 14 de sus 135
minutos y cerro con `bloqueadas=2`: la QA de la 136 llego siete dias
despues. Un subagente arranca sin la memoria de la sesion y firma con su
propio contexto, como pide `scripts/equipo-dev/independencia.sh`.

## Quien lo lanza y cuando

La sesion que arranco el turno, despues del `# fin:` de `--seguir` y del
paso 1 del cierre comun (candados en `-`, push), y antes del paso 2:

    git show $EQUIPO_REF:scripts/equipo-dev/turno.sh | bash -s -- --contexto-nuevo

- `# contexto nuevo: <rol> | ...`: lanzar un subagente (herramienta Agent,
  en primer plano: se espera su informe) con el prompt de abajo y las lineas
  que imprimio `turno.sh`, tal cual. Al volver, `--contexto-nuevo` otra vez.
- `# fin contexto nuevo: <motivo>`: los pasos 2 a 4 del cierre comun, una
  sola vez, por la sesion y sus contextos nuevos. `.git/equipo-dev.env`
  vuelve a la sesion del arranque; `actualizado:` de `ESTADO.md` lleva las
  demas sesiones de esa linea como contextos nuevos.

Hasta 2 por sesion, con el reloj del arranque (el cierre no se mueve) y solo
para release, qa, revisor y dev. Sin la herramienta Agent no se llama a
`--contexto-nuevo` (reescribe el env para otro contexto; si se llamo,
`--contexto-nuevo --cancelar` lo devuelve): `**Turno:**` dice "sin contexto
nuevo: sin subagentes" y se cierra. Mientras un contexto nuevo no da su
`# fin:`, `turno.sh` no lanza otro. La sesion nunca lidera ella misma el rol de un contexto nuevo:
firmaria con un contexto que no es el suyo.

## Prompt del subagente

Se copia tal cual, con la ruta del clon y las lineas de `turno.sh`. Quien lo
lanza no agrega nada suyo: ni lo que hizo, ni lo que espera, ni su opinion
de las fichas. Lo que el contexto nuevo sabe sale del repo.

```
Eres un contexto nuevo del equipo de desarrollo autonomo de r6-replay-lab:
no tienes la memoria de la sesion que te lanza. Trabajas en el clon
<ruta del clon>. turno.sh ya eligio tu rol y escribio .git/equipo-dev.env
con tu contexto; estas son sus lineas:

<lineas de turno.sh, tal cual>

1. Corre cada linea `# leer:` en su propia llamada a Bash y lee la salida
   entera antes de hacer nada.
2. Lidera ese rol como dicen SKILL.md y roles/<rol>.md, con la EQUIPO_SESION
   del env en `turnos:` y en los commits. Cada comando que use las variables
   empieza con `source "$(git rev-parse --git-dir)/equipo-dev.env"`.
3. Al terminar el rol, `--seguir` como dice la ultima linea (solo sigue
   con release, qa, revisor o dev). Con `# fin:`, `candado: -` en toda ficha
   que hayas candado, con su estado final, y push. ESTADO.md y el informe
   final no son tuyos: lo que tu rol mande ahi (motivos, `## Alcance`,
   `**Playbook:**`, `**Rutina:**`) va en tu informe.
4. No corras turno.sh sin `--seguir` ni lances subagentes: si el rol pide
   revisores o verificadores en subagentes, haz esas pasadas tu y dilo en la
   ficha (`OMC:` y `**OMC:**`, como pasada propia).
5. Termina con un informe corto: roles con su motivo; fichas con estado
   anterior -> nuevo y rama; verificar.sh (VERDE o ROJO, con conteos); lo
   que queda para el humano.
```

## Con su informe

- `**Turno:**` nombra la sesion y cada contexto nuevo en orden: `<rol>
  (<motivo>)`, despues `contexto <id>: <rol> (<motivo>)`.
- `**Entregado:**`, `**Verificacion:**`, `**Para el humano:**` y las demas
  lineas suman lo de todos.
- Un contexto nuevo que no informo (se corto, fallo la herramienta):
  `--contexto-nuevo --cancelar` y el resto del cierre; sus fichas dicen donde
  quedo y el turno siguiente lo retoma por candado (P8).
- Lo que cuesta: un subagente no lanza otros, asi que sus revisiones y
  verificaciones de OMC son pasadas propias, no ciegas. Es el precio de que
  la QA o la revision lleguen hoy y no en el turno siguiente.
