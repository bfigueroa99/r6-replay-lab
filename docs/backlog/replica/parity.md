## Parity: 89.1 / 100

features 89.1  (42 counted, must-haves 16 of 17 done)

Not shippable yet: 1 must-have features are not done.

## By area, weakest first
- mapas                         78.6  (3 features)
- ronda                         81.8  (10 features)
- historial                     83.3  (3 features)
- otros                         85.7  (4 features)
- comparar                      90.0  (3 features)
- importar                      91.7  (5 features)
- perfil                        91.7  (6 features)
- partida                      100.0  (4 features)
- operadores                   100.0  (3 features)
- progreso                     100.0  (1 features)

## Missing, in build order
- [must] mapas: Win rate por sitio de defensa con W-L, partial  (agregados por sitio en el Coach y en el CSV; la pagina de mapas y sitios se retiro a proposito (096fd52))
- [should] ronda: Tags o notas por ronda y filtro por tag, no  (idea F2, en decision del humano (POST nuevo))
- [should] historial: Borrar una partida importada, partial  (MatchDetail > excluir la partida de todos los agregados (/api/matches/<id>/exclude/, ficha 79); borrarla de la base no existe)
- [should] ronda: Como cambia la ventaja numerica dentro de la ronda, partial  (resumen de la ronda con segundos en inferioridad; Duelos > Estado al morir, Estado al matar y Ventaja numerica tirada; falta la tira de vivos por ronda (idea F13))
- [could] importar: Carga manual de resultados de partida, no  (la app solo lee .rec; un POST nuevo seria decision del humano)
- [could] otros: Tema claro u oscuro y color de equipo, no  (la UI tiene un solo tema)
- [could] perfil: Deteccion del rol del jugador, no  (idea O2)
- [could] ronda: Playlists de rondas para revisar, no  (buscador de rondas F1 (idea))
- [could] comparar: Operadores y sitios preferidos del rival, partial  (Duelos por operador rival y Operadores que te abren; falta la meta rival por mapa y sitio (idea D2))

## Left out on purpose (not scored)
- Importar replays desde Google Drive: nube y cuentas: no-goal de CLAUDE.md
- Subida masiva por API key: cuentas y servicio remoto: no-goal; la importacion local ya es masiva
- Cargar partida desde captura de pantalla (OCR): necesita una dependencia de OCR (CLAUDE.md: sin dependencias nuevas)
- Plants y defuses con el jugador que los hizo: plants y defuses de temporadas nuevas no vienen en el .rec (CLAUDE.md, formato-rec.md); solo plant probable inferido del reloj
- Resultado de la ronda cruzado con el momento del plant: mismo motivo: plants fuera del .rec en temporadas nuevas
- Reporte de preparacion contra un rival: scouting de rivales fuera de tus replays vive en la API de Ubisoft (CLAUDE.md)
- Recorridos de jugadores sobre el plano del mapa: coordenadas: el .rec no las entrega (CLAUDE.md)
- Heatmaps de posiciones: coordenadas: el .rec no las entrega (CLAUDE.md)
- Visor 2D del replay: coordenadas: el .rec no las entrega (CLAUDE.md)
- Visualizador de setups defensivos: necesita posiciones y utilidad, que el .rec no entrega
- Stats de post-plant y retakes: plants fuera del .rec en temporadas nuevas
- Sincronizar audio de Discord con el replay: captura de audio y servicio externo: fuera de alcance
- Dashboard de torneo con overlays de broadcast: overlay: no-goal absoluto de CLAUDE.md
- Hub publico de partidas oficiales: nube y datos fuera de tus replays: no-goal
- Leaderboards globales o por rango: rango y jugadores fuera de tus replays viven en la API de Ubisoft
- Cuenta con login y recuperacion de password: cuentas de la propia app: no-goal
- Espacio de equipo u organizacion con historial compartido: nube y cuentas: no-goal
- Planes pagos y almacenamiento extra: la app no se vende ni guarda nada fuera del PC
- Borrar la cuenta y sus datos: sin cuentas; los datos viven en el PC
- Consentimiento de analytics: telemetria: no-goal
- Revision comunitaria anti-cheat (SiegeWatch): comunidad en la nube; no es analisis de tus replays
- Iconos de gadgets propios de la organizacion: organizaciones y subidas a la nube: no-goal de CLAUDE.md (cuentas, nube)
