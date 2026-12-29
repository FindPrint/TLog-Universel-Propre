# Provenance — Science 1, réel difficile groupé

- Jeu : RAVDESS, parole émotionnelle actée, audio seul (parole).
  Livingstone SR, Russo FA (2018), « The Ryerson Audio-Visual
  Database of Emotional Speech and Song (RAVDESS): A dynamic,
  multimodal set of facial and vocal expressions in North American
  English », PLoS ONE 13(5): e0196391,
  https://doi.org/10.1371/journal.pone.0196391
- Dépôt : Zenodo, DOI 10.5281/zenodo.1188976,
  https://zenodo.org/record/1188976
- Fichier téléchargé le 2026-12-29 (après gel du protocole à
  13 h 21 EST) : `Audio_Speech_Actors_01-24.zip`,
  208 468 073 octets, 1440 fichiers .wav dans le zip.
  MD5 `bc696df654c87fed845eb13823edef8a` (identique au MD5 annoncé
  par Zenodo et gelé dans le protocole avant téléchargement).
  SHA-256
  `5d208e01632cc3e5242106fa2af3273e6dc5239fb8143131979ac74c4aa40657`.
  Le zip source est conservé tel quel dans ce checkpoint, non
  modifié, non republié ; il est exclu du manifeste (son SHA-256
  ci-dessus fait foi).
- Licence : Creative Commons Attribution-NonCommercial-ShareAlike
  4.0 International (CC BY-NC-SA 4.0),
  https://creativecommons.org/licenses/by-nc-sa/4.0/
  Usage : recherche privée non commerciale, attribution ci-dessus.
  Aucun fichier audio republié ; seuls des traits numériques par
  fichier (CSV) sont produits localement.
- Nature des lignes : une ligne = un enregistrement vocal réel
  d'acteur professionnel (mesure instrumentale, 48 kHz, 16 bit,
  lu dans chaque .wav). Étiquette = émotion actée déclarée par le
  protocole du jeu (mot humain du jeu), pas une mesure d'état
  interne, pas un diagnostic. Aucune conclusion clinique.
- Production des valeurs : traits calculés par `runner.py` selon
  les formules gelées dans `PROTOCOLE_GELE.md`
  (SHA-256
  `465af2932b8b0bdf8968d8daab4f125deaf19c8f7a2750a7d0422104b8c15afb`,
  gelé avant téléchargement). Score construit hors monolithe,
  directions/moyennes/écarts-types sur calibration seulement.
  Rotations et évaluation gardée produites par le monolithe
  `monolith/TLog_Universel_Propre.py` 2.12.0, SHA-256
  `fb90a3ecbf41d1dde6a56d255700eb3637d641ed1db569967535d20e64908ffd`,
  non modifié (`--verify` code 0 après les runs).
- Ce qui manque / limites de provenance : émotions actées, deux
  énoncés, 24 acteurs d'une seule base, accent nord-américain
  neutre déclaré par le jeu ; aucune généralisation hors base
  démontrée. Les noms de fichiers dans `fenetres.csv` renvoient au
  zip source ci-dessus.
