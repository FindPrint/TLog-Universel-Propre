# Dev22 chantier 1/4 — branche lisse dehors (protocole gelé)
Gelé le 2026-12-28 avant tout téléchargement de données dev22 et
avant tout résultat dev22. Privé, rien publié, rien redistribué.
Tests hors monolithe ; monolithe non modifié par ce chantier,
original V3.2.4 intact. Aucune retouche de seuil, aucun rerun de
réglage. Un rerun technique à paramètres identiques après échec
d'accès/parse est permis et journalisé ; aucun changement de
fenêtre, de flux, de pas ou de critère après lecture des résultats.
Si une source échoue, le run correspondant est rapporté absent,
sans substitution.

Contexte : dev20 aiguillage tenu en synthétique (protocole
`7b982546…`), dev21 externe 10 runs, routes `lisse_pics` 0/10.
Question dev22 : que fait la branche lisse, telle quelle, sur des
données publiques lisses/exactes officielles (éphémérides,
calibration, signal instrumental propre), avec vérité externe
quand elle existe, descriptif nommé sinon ?

## Instrument gelé
- Monolithe privé `monolith/TLog_Private_Next_Monolith.py`,
  SHA-256 attendu
  `a17b6068c162633587f92816f8f61c42cdc0a1a8ca2f563d466aa4e6e5b02b2f`,
  27 445 lignes, section 35 aiguillage dev20. Vérifié avant/après.
- Route : `--private-aiguillage --input <csv> --control <col>
  --output <json>`. Qualification d'abord, dans la route.
- Seuil bruit inchangé `PN_AIGUILLAGE_SEUIL_BRUIT =
  0.04206727548990689` (≈ 0,0421), bande ambiguë gelée
  [seuil/1,5 ; seuil×1,5] = [0,028045 ; 0,063101] → abstention
  `aiguillage_ambigu`. Au-dessus : `bruite_scan` (grille
  anti-bord). En dessous : `lisse_pics` (familles |corr| > 0,90,
  un vote par famille, pic par colonne = max |dérivée| lissée
  w=5 dans 15–85 % des indices, abstention pics si deux groupes
  cohérents opposés ou IQR des pics de famille > 0,20).
- Sorties attendues : `verdict_regime = None`,
  `prediction = NON_DEMONTREE` partout. Aucun régime, aucune
  prédiction.

## Données gelées (sources officielles, récupération 2026-12-28)
Hash SHA-256 de chaque fichier brut et de chaque CSV préparé
consignés dans `data/PROVENANCE.json` après récupération (le hash
ne peut pas précéder le fichier ; le choix des sources, fenêtres,
flux et préparations, lui, est gelé ici avant récupération).

### A. Éphéméride Soleil — NASA/JPL Horizons (vérité externe)
- Source : NASA/JPL Horizons On-Line Ephemeris System, API
  officielle `https://ssd.jpl.nasa.gov/api/horizons.api`,
  documentation `https://ssd-api.jpl.nasa.gov/doc/horizons.html`
  (API v1.3, 2025-06). Licence : données du gouvernement fédéral
  américain, domaine public, citation demandée : Giorgini, J.D.
  et Solar System Dynamics Group, NASA/JPL Horizons,
  https://ssd.jpl.nasa.gov/horizons/.
- Nature des lignes : éphéméride calculée par modèle dynamique
  (pas une mesure instrumentale ligne à ligne).
- Requêtes gelées, format texte CSV (`CSV_FORMAT='YES'`,
  `ANG_FORMAT='DEG'`, `EPHEM_TYPE='OBSERVER'`, cible Soleil
  `COMMAND='10'`, pas `STEP_SIZE='1d'`, heures 12:00 UT) :
  1. déclinaison apparente géocentrique : `CENTER='500@399'`,
     `QUANTITIES='2'` (RA/DEC apparent ; seule DEC gardée) ;
  2. élévation apparente à longitude 0°, latitudes
     −45, −30, +30, +45, +60 : `CENTER='coord@399'`,
     `SITE_COORD='0,<lat>,0'`, `QUANTITIES='4'` (AZ/EL ; seule
     EL gardée). 12:00 UT à longitude 0 ≈ midi solaire moyen ;
     l'écart d'équation du temps est un confondant nommé.
- Fenêtres gelées : mars `2025-01-01 12:00` → `2025-06-30 12:00`
  (181 lignes attendues) ; septembre `2025-07-01 12:00` →
  `2025-12-31 12:00` (184 lignes attendues). Contrôle
  `t_jours` = jours depuis le début de fenêtre. Flux :
  `dec_deg`, `el_m45`, `el_m30`, `el_p30`, `el_p45`, `el_p60`.
- Vérité externe (USNO, via National Weather Service,
  http://www.weather.gov/dvn/Climate_Astronomical_Seasons,
  table « Earth's Seasons » USNO) : équinoxe de mars 2025
  le 2025-03-20 09:01 UT ; équinoxe de septembre 2025
  le 2025-09-22 18:19 UT. Justification a priori : la dérivée
  de la déclinaison (et des élévations de midi, affines en
  déclinaison hors équation du temps) est maximale en valeur
  absolue à l'équinoxe. Limite nommée d'avance : les 6 flux sont
  quasi affines les uns des autres, donc probablement 1 seule
  famille — l'abstention pics multi-familles n'y sera guère
  exercée ; ce run teste la route et l'exactitude, pas les
  familles.
- Critère gelé, par fenêtre : « compatible » si route
  `lisse_pics`, estimation présente, et |estimation − vérité|
  ≤ 7 jours. Sinon « non tenu » ou abstention, rapportés tels
  quels. Biais en jours et biais normalisé par la longueur de
  fenêtre rapportés dans tous les cas où une estimation existe
  (y compris `estimation_pics_familles` si abstention/ambigu,
  étiquetée non retenue).

### B. Calibration — NIST ITS-90 thermocouples (descriptif)
- Source : NIST ITS-90 Thermocouple Database SRD 60 v2.0,
  tables de NIST Monograph 175 (Burns et al., 1993), DOI
  10.18434/T4S888, page https://its90.nist.gov, catalogue
  https://catalog.data.gov/dataset/nist-its-90-thermocouple-database-srd-60
  (dataset modifié 2000-07-01). Fichiers gelés :
  `https://its90.nist.gov/downloadFiles/type_<x>.tab.txt`
  pour x ∈ {e, j, k, n, r, s, t}. Type B exclu d'avance (table
  commençant à 0 °C, hors grille commune). Licence NIST :
  https://www.nist.gov/open/license.
- Nature des lignes : fonction de référence ITS-90 tabulée au
  pas de 1 °C, EMF arrondie à 0,001 mV (jonction de référence
  0 °C) ; pas des mesures d'un instrument particulier.
- Préparation gelée : parse des tables (sections négative et
  positive), grille commune −50 à 1000 °C pas 1 °C (1 051
  lignes attendues, intersection des plages des 7 types),
  contrôle `t_c`, flux `emf_e_mv`, `emf_j_mv`, `emf_k_mv`,
  `emf_n_mv`, `emf_r_mv`, `emf_s_mv`, `emf_t_mv`. Aucune
  interpolation : seules les valeurs tabulées.
- Vérité externe : aucune pour un « seuil » unique — les pics
  de dérivée sont les maxima du coefficient Seebeck de chaque
  type, différents par type. Descriptif nommé : route,
  familles, pics par colonne et leur dispersion, estimation ou
  abstention. Aucun « tenu » d'exactitude ne sera prononcé.

### C. Signal instrumental propre — EOP IERS/USNO (descriptif)
- Source : IERS Rapid Service/Prediction Center, fichier
  `finals2000A.all` miroir USNO
  `https://maia.usno.navy.mil/ser7/finals2000A.all`, format
  `https://maia.usno.navy.mil/ser7/readme.finals2000A`.
  Licence : miroir d'agence fédérale américaine ; aucune licence
  explicite IERS trouvée — usage privé, rien publié ni
  redistribué, limite nommée.
- Nature des lignes : paramètres d'orientation terrestre
  journaliers combinant observations (VLBI, GNSS, AAM) et
  modèles, avec lissage léger de combinaison (description
  IERS) ; Bulletin A. Ce sont des estimations instrumentales
  propres, pas des mesures brutes.
- Préparation gelée : fenêtre 2024-01-01 → 2024-12-31
  (366 lignes attendues, année bissextile complète, valeurs
  finales, pas de prédiction), contrôle `mjd`, flux Bulletin A
  `pm_x_arcsec` (col. 19-27), `pm_y_arcsec` (38-46),
  `ut1_utc_s` (59-68), `lod_ms` (80-86), `dx_mas` (98-106),
  `dy_mas` (117-125). Règles gelées : si un flag Bulletin A de
  la fenêtre vaut `P` (prédiction), le run est rapporté invalide
  tel quel ; si `lod_ms` a des valeurs manquantes dans la
  fenêtre, le flux `lod_ms` est retiré (nommé, aucune
  imputation), les autres flux inchangés.
- Vérité externe : aucune (composantes annuelles/Chandler
  quasi périodiques ; un pic de dérivée y est une phase, pas un
  seuil). Descriptif nommé, aucun « tenu » d'exactitude.

## Runs gelés (4 primaires + 2 sensibilités, aucun autre)
Primaires : `equinoxe_mars`, `equinoxe_septembre`,
`thermocouples_nist`, `eop_iers_2024`.
Sensibilités descriptives gelées (dépendance au pas
d'échantillonnage, nommée d'avance : pour une courbe lisse, le
ratio bruit de l'aiguillage croît avec le pas, donc la route
peut dépendre du pas autant que de la nature de la série) :
`sens_equinoxe_mars_7j` (1 ligne sur 7 dès la première du CSV
mars) et `sens_thermocouples_10c` (1 ligne sur 10 dès la
première). Les sensibilités ne changent aucun verdict primaire ;
elles sont rapportées à côté, étiquetées.

## Lecture gelée
Pour chaque run, rapporter tels quels : qualification (qualifié,
raisons, avertissements), ratio bruit médian, ratio/seuil,
route, statut, estimation ou abstention + raison, familles et
pics de famille, pics par colonne, scores, abstention pics,
`estimation_pics_familles` (retenue ou non), et si scan : seuil
grille, split, score, anti-bord.
Anti-bord vérifié en lecture seulement : position de
l'estimation et de chaque pic en % de l'étendue du contrôle,
distance au bord le plus proche en points de % (pics : attendu
15–85 % en indices par construction ; en % d'étendue seulement
si le contrôle est uniforme, écart nommé sinon).
Échecs, abstentions et routes contre-intuitives rapportés tels
quels. Toute retouche du seuil, de la bande ou des flux
exigerait un nouveau protocole gelé ; rien ne sera retouché ici.
Ce chantier ne démontre ni T_log, ni la référence 4, ni une
prédiction, ni un régime, quoi qu'il arrive.
