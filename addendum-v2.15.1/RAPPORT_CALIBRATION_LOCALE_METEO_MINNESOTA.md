# Rapport — confirmation calibration locale, météo Minnesota ASOS

**Verdict d'abord : non évaluable, aucun mix calculé, aucune
intégration, monolithe 2.15.0 et théorie C1–C8 inchangés.**
Éligibilité **0/40** en calibration et **0/40** en réservés, contre la
porte gelée **≥ 34/40** des deux côtés. Ni confirmation ni
réfutation de la calibration locale.

En simple : les stations avaient bien des données, mais la grille
horaire d'un semestre (4 392 et 4 368 heures) est trop courte pour
la règle de fenêtres gelée : une fenêtre de 1 024 points au pas 2
couvre 2 048 heures, les départs sont espacés de 256, et quelques
heures manquantes dispersées suffisent à invalider presque tous les
départs. Même des stations quasi complètes (ex. 4 391/4 392 heures
observées au semestre chaud) n'obtiennent pas les 2 fenêtres exigées
dans chaque cellule. C'est un défaut de dimensionnement du protocole
horaire semestriel, constaté à la porte d'éligibilité, avant toute
batterie : aucun signe, aucun mix, aucun réservé lu pour un signe.
La porte n'a pas été déplacée après lecture.

## Chiffres

- Terrain : Iowa Environmental Mesonet (IEM), réseau MN_ASOS,
  sélection aveugle sur métadonnées d'archive (online,
  archive_begin ≤ 2013-04-01, archive_end absent ou ≥ 2014-04-01),
  100 candidates, 80 premières par sid, calibration 40 / réservés
  neufs 40. Observable tmpf horaire UTC, semestre chaud
  2013-04-01→2013-10-01 → semestre froid 2013-10-01→2014-04-01.
- Protocole gelé SHA-256
  `273c58861670a112f9cc351dac7e1d184e85fc575a81ecf6820da45ff6e2bad6`,
  avant téléchargement des valeurs.
- Éligibilité : **0/40 et 0/40**, porte ≥ 34/40 non tenue.
  Batteries : **0**. Mixes : **aucun**.
- Observations horaires par station : de quelques dizaines à
  4 391/4 392 (chaud) et 4 363/4 368 (froid) selon la station;
  détail par station dans `meteo_meta.json` du checkpoint.
- Lecture bornée : ce bras ne dit rien sur la calibration locale,
  tenue électricité 0,867523 gain +0,064655 et parole 0,873050,
  gain WISDM non tenu, hydrologie et air Beijing non évaluables.
  Référence 4, T_log loi, régime et prédiction non démontrés.

## Provenance

Iowa Environmental Mesonet, Iowa State University,
https://mesonet.agron.iastate.edu/ ; métadonnées
https://mesonet.agron.iastate.edu/geojson/network.py?network=MN_ASOS
(SHA-256 et taille consignés dans `meteo_meta.json`), valeurs par
https://mesonet.agron.iastate.edu/cgi-bin/request/asos.py
(URL, taille et SHA-256 des 80 réponses dans `meteo_meta.json`).
Sources amont déclarées par IEM : Unidata IDD, NCEI ISD, MADIS.
Données publiques, attribution IEM/Iowa State University et sources
amont; brut non redistribué, dérivés agrégés seulement. Nature des
lignes : mesures instrumentales de température, pas des mots
humains. Ce qui manque : une grille assez longue ou assez dense
pour la règle de fenêtres; un second terrain neuf sous protocole
gelé séparé est rapporté à part, sans recycler ce bras en PASS.
