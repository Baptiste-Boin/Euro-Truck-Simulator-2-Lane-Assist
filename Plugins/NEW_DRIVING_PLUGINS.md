# Nouveaux plugins de conduite

Huit plugins ajoutés au fork, chacun activable indépendamment depuis l'interface
ETS2LA (page Settings dédiée). Ils s'intègrent au reste du système via les *tags*
partagés (pas de modification invasive), à l'exception d'un petit point d'accroche
ajouté à `AdaptiveCruiseControl` pour les limites de vitesse par pays.

| Plugin | Dossier | Rôle |
|--------|---------|------|
| Force Feedback | `Plugins/ForceFeedback` | Asservit un volant physique (G29…) vers l'angle calculé par ETS2LA |
| Smart Indicators | `Plugins/SmartIndicators` | Clignote ~3 s avant un virage / changement de voie, coupe après |
| Roundabouts & Junctions | `Plugins/Roundabouts` | Cède la priorité aux véhicules dans le rond-point / l'intersection |
| Traffic Light Assistant | `Plugins/TrafficLightAssistant` | Décision s'arrêter/repartir aux feux, gestion du jaune (zone de dilemme) |
| Smart Overtaking | `Plugins/SmartOvertake` | Juge l'espace dans le trafic et déclenche un dépassement |
| Auto Parking | `Plugins/AutoParking` | Arrêt propre à destination + frein de parking + warnings |
| Contextual Signals | `Plugins/ContextualSignals` | Klaxon d'avertissement, appel de phares de remerciement, feux de route auto |
| Country Speed Limits | `Plugins/CountrySpeedLimits` | Limite de vitesse poids-lourd par pays quand le jeu n'en fournit pas |

## Comment ça communique

Les plugins lisent/écrivent des *tags* déjà utilisés par le cœur d'ETS2LA :

- **`steering`** (écrit par `Map`) → lu par *Force Feedback* pour suivre l'autosteer.
- **`stop_in`** (lu par `AdaptiveCruiseControl`) → écrit par *Roundabouts*,
  *Traffic Light Assistant* et *Auto Parking* pour demander un arrêt à une distance
  donnée. L'ACC prend le minimum de toutes les demandes, donc les plugins coexistent.
- **`next_intersection` / `next_intersection_distance` / `next_intersection_lane`**
  (écrits par `Map`) → lus par *Smart Indicators*, *Roundabouts* et *Smart Overtaking*.
- **`vehicles`** + module `Traffic` → trafic environnant pour les décisions de priorité
  et de dépassement.
- **Clignotants** : activer `lblinker`/`rblinker` via le `SDKController` déclenche un
  changement de voie côté `Map` (`CheckForLaneChangeManual`). *Smart Overtaking* s'en
  sert pour sortir puis revenir ; *Smart Indicators* ne coupe que les clignotants
  qu'il a lui-même posés afin de ne pas interférer.
- **`closest_country` / `road_type`** (écrits par `Map`) → lus par *Country Speed
  Limits*, qui publie **`external_speed_limit`** (km/h). L'ACC l'utilise comme
  repli **uniquement** quand le jeu n'a pas détecté de panneau (modification
  rétro-compatible dans `AdaptiveCruiseControl.get_target_speed`).
- **`AEB`** (écrit par l'ACC) et **`overtake_state`** (écrit par *Smart Overtaking*)
  → lus par *Contextual Signals* pour klaxonner / faire un appel de phares au bon moment.

## Force Feedback : backends

`Plugins/ForceFeedback/backends.py` isole le matériel :

1. **Logitech SDK** (Windows) — `LogitechSteeringWheelEnginesWrapper.dll`, force
   constante + ressort mis à jour à chaque frame. À placer à côté du plugin ou dans le `PATH`.
2. **evdev** (Linux) — API force feedback du noyau (`FF_CONSTANT`), pilote
   `hid-logitech-hidpp`. Nécessite le paquet `evdev` (`pip install evdev`).
3. **none** — repli silencieux si aucun matériel/lib n'est disponible.

La force appliquée est `strength·(cible − position) − damping·vitesse + autocenter`,
plafonnée par `max_force`, avec détection de reprise en main (on relâche la force quand
le conducteur force le volant) et coupure sur l'événement `takeover`.

## Limites connues

Ces plugins sont marqués **expérimentaux**. Ils suivent les conventions d'ETS2LA mais
n'ont pas pu être validés en jeu dans cet environnement :

- La détection de rond-point repose sur une heuristique de courbure du trafic à
  l'intersection ; le côté de circulation (gauche/droite) est paramétrable.
- Le parking automatique amène le camion à l'arrêt à destination et le sécurise ; il ne
  fait pas (encore) la marche arrière dans l'emplacement, faute de données de slot.
- *Traffic Light Assistant* complète l'ACC (qui gère déjà partiellement les feux) ;
  les deux peuvent être actifs en même temps sans conflit grâce à `stop_in`.

Pensez à tester chaque plugin isolément, manette/volant prêt à reprendre la main.
