from django.db import migrations, models

from replays.analytics.metrics import KILL, quien_te_venga


def _con_vengador(eventos: list[dict], team_of: dict) -> list[dict]:
    """Pone `traded_by` a cada `Kill` tradeado copiando `Event.traded`, sin la ventana.

    El vengador es el autor del primer `Kill` posterior (por posicion) de un
    companero de la victima sobre su asesino. Equivale a `annotate_trades`
    porque un asesino muere una sola vez; con un reloj que no baja y dos `Kill`
    sobre el mismo asesino puede elegir otro, y `recompute` lo corrige.
    """
    for i, e in enumerate(eventos):
        e["traded_by"] = ""
        if e["kind"] != KILL or not e["traded"]:
            continue
        equipo = team_of.get(e["target"])
        for despues in eventos[i + 1:]:
            if (despues["kind"] == KILL and despues["target"] == e["actor"]
                    and team_of.get(despues["actor"]) == equipo):
                e["traded_by"] = despues["actor"]
                break
    return eventos


def llenar(apps, schema_editor):
    """Llena `avenged_me` y `alive_not_avenged_me` de lo ya importado.

    Congela la firma y la semantica de `metrics.quien_te_venga` al dia de la
    ficha 109: si la regla cambia, se corrige con `manage.py recompute`, nunca
    editando esta migracion (precedente 0005).

    No recalcula trades: como la 0004, copia la marca `Event.traded` que dejo
    `annotate_trades` con la ventana del import o del ultimo `recompute`, la
    misma que sostiene el `was_traded` que se muestra, en vez de rehacerla con
    la ventana vigente. Corre en la base real al primer `runserver`: rondas sin
    jugadores o sin eventos no pueden tumbarla. Solo mira tus rondas en que
    moriste: en el resto nadie suma.
    """
    RoundPlayer = apps.get_model("replays", "RoundPlayer")
    Event = apps.get_model("replays", "Event")

    rondas = (
        RoundPlayer.objects.filter(is_me=True, died=True)
        .values_list("round_id", "username")
    )
    cambiados = []
    for round_id, yo in list(rondas):
        # la consulta parte de tu fila: la ronda tiene al menos un jugador
        jugadores = list(RoundPlayer.objects.filter(round_id=round_id))
        team_of = {p.username: p.team_index for p in jugadores}
        eventos = [
            {"kind": kind, "actor": actor, "target": target, "traded": traded}
            for kind, actor, target, traded in Event.objects.filter(round_id=round_id)
            .order_by("order")
            .values_list("kind", "actor_name", "target_name", "traded")
        ]
        valores = quien_te_venga(_con_vengador(eventos, team_of), team_of, yo)
        for p in jugadores:
            vengo = valores.get(p.username) == "avenged"
            vivo_y_no = valores.get(p.username) == "alive_not"
            if p.avenged_me != vengo or p.alive_not_avenged_me != vivo_y_no:
                p.avenged_me = vengo
                p.alive_not_avenged_me = vivo_y_no
                cambiados.append(p)
        if len(cambiados) >= 200:
            RoundPlayer.objects.bulk_update(cambiados, ["avenged_me", "alive_not_avenged_me"])
            cambiados = []
    if cambiados:
        RoundPlayer.objects.bulk_update(cambiados, ["avenged_me", "alive_not_avenged_me"])


class Migration(migrations.Migration):

    dependencies = [
        ("replays", "0006_match_excluded"),
    ]

    operations = [
        migrations.AddField(
            model_name="roundplayer",
            name="avenged_me",
            field=models.BooleanField(default=False),
        ),
        migrations.AddField(
            model_name="roundplayer",
            name="alive_not_avenged_me",
            field=models.BooleanField(default=False),
        ),
        migrations.RunPython(llenar, migrations.RunPython.noop),
    ]
