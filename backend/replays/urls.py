"""Rutas de la API."""

from django.urls import path

from . import views

app_name = "api"

urlpatterns = [
    path("health/", views.health, name="health"),
    path("filters/", views.filter_options, name="filters"),
    path("overview/", views.overview, name="overview"),
    path("coach/", views.coach, name="coach"),
    path("positioning/", views.positioning, name="positioning"),
    path("positioning/site-after-loss/", views.site_after_loss, name="site-after-loss"),
    path("positioning/defense-opener/", views.defense_opener, name="defense-opener"),
    path("positioning/spawn-after-result/", views.spawn_after_result,
         name="spawn-after-result"),
    path("operators/", views.operators, name="operators"),
    path("operators/catalog/", views.operator_catalog, name="operator-catalog"),
    path("operators/sites/", views.operators_by_site, name="operators-by-site"),
    path("operators/pool/", views.operators_pool, name="operators-pool"),
    path("operators/after-result/", views.operators_after_result,
         name="operators-after-result"),
    path("trends/", views.trends, name="trends"),
    path("rounds/", views.round_search, name="round-search"),
    path("rounds/lost-alive/", views.lost_alive, name="lost-alive"),
    path("rounds/by-site/", views.sites_by_side, name="rounds-by-site"),
    path("rounds/first-kill/", views.first_kill, name="first-kill"),
    path("maps/weekly/", views.maps_weekly, name="maps-weekly"),
    path("teammates/", views.teammates, name="teammates"),
    path("duels/", views.duels, name="duels"),
    path("duels/death-state/", views.death_state, name="death-state"),
    path("duels/kill-state/", views.kill_state, name="kill-state"),
    path("duels/closing/", views.closing_kills, name="closing"),
    path("duels/rival-clutches/", views.rival_clutches, name="rival-clutches"),
    path("duels/thrown-advantage/", views.thrown_advantage, name="thrown-advantage"),
    path("sessions/", views.sessions, name="sessions"),
    path("compare/", views.compare, name="compare"),
    path("players/<int:pk>/", views.player_detail, name="player-detail"),
    path("players/<int:pk>/ubisoft/", views.player_ubisoft, name="player-ubisoft"),
    path("matches/", views.match_list, name="match-list"),
    path("matches/<int:pk>/", views.match_detail, name="match-detail"),
    path("matches/<int:pk>/exclude/", views.match_exclude, name="match-exclude"),
    path("export/", views.export_table, name="export"),
    path("unknown/", views.unknown, name="unknown"),
    path("overrides/", views.save_overrides, name="overrides"),
    path("settings/", views.app_settings, name="settings"),
    path("backup/", views.make_backup, name="backup"),
    path("import/", views.run_import, name="import"),
    path("import/status/", views.import_status, name="import-status"),
    path("import/progress/", views.import_progress, name="import-progress"),
    path("import/missing-rounds/", views.missing_rounds, name="missing-rounds"),
]
