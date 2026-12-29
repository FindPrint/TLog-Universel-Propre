# Provenance — transversal structure hors amplitude

## Source complète
- Ouvrage/jeu : EEG Motor Movement/Imagery Dataset (EEGMMIDB)
  v1.0.0, Schalk, G. (2009), PhysioNet, DOI 10.13026/C28G6P.
- Publication source : Schalk, G., McFarland, D. J., Hinterberger,
  T., Birbaumer, N., Wolpaw, J. R., « BCI2000: A General-Purpose
  Brain-Computer Interface (BCI) System », IEEE Transactions on
  Biomedical Engineering, 2004. Données contribuées par les
  développeurs de BCI2000, Wadsworth Center, New York State
  Department of Health.
- Dépôt : PhysioNet, https://physionet.org/content/eegmmidb/1.0.0/
  (accès libre, sans compte). Fichiers utilisés : motif
  https://physionet.org/files/eegmmidb/1.0.0/Sxxx/SxxxRyy.edf,
  sujets S001–S032, runs R04/R08/R12 seulement (96 fichiers).
  URL, taille et SHA-256 de chaque fichier téléchargé :
  `telechargements.csv`.
- Licence : Open Data Commons Attribution License v1.0
  (ODC-By 1.0). Attribution : Schalk (2009), DOI ci-dessus.
- Date de téléchargement : 2026-12-29. Protocole gelé et haché
  avant téléchargement : `PROTOCOLE_GELE.md`, SHA-256
  d49c50e1c2c9e6653c3b100861a1a395860bb427d4502a03deda1410c9076378.
  Seul un en-tête HTTP d'accès a été vérifié avant le gel, aucun
  contenu de données lu.

## Nature des lignes et production de chaque valeur
- Lignes sources : EEG instrumental réel, 64 canaux 10-10, 160 Hz,
  EDF+ avec annotations T0 (repos), T1 (poing gauche en runs
  unilatéraux), T2 (poing droit). Volontaires ; démographie et
  statut non documentés dans la diffusion (ce qui manque, nommé).
- Lignes livrées (`fenetres.csv`) : un snapshot par essai T1/T2,
  fenêtre centrale [onset+0,5 s, onset+3,5 s), canaux C3/C4.
  label = annotation source (mesure/annotation instrumentale, pas
  un mot humain libre), groupe/sujet/run = identifiants source,
  onset/durée = annotation source.
- Traits : mesures instrumentales dérivées par les formules gelées
  du protocole (détendage linéaire, passe-bande FFT 4–40 Hz,
  entropie spectrale 4–40 Hz, ratio mu 8–13/4–40 Hz, mobilité de
  Hjorth, taux de passages par zéro, log RMS passe-bande).
  Définitions colonne par colonne : `dictionnaire_colonnes.csv`.
- score : moyenne z calibration des 8 traits structure, directions
  signe AUC calibration seulement (formule gelée).
- Aucun échantillon hypothétique, aucune valeur inventée, aucune
  imputation. Exclusions gelées comptées dans `resultats.json`.

## Instruments
- Monolithe `monolith/TLog_Universel_Propre.py` version
  2.12.0-universel-propre-gardes-transversal, SHA-256
  fb90a3ecbf41d1dde6a56d255700eb3637d641ed1db569967535d20e64908ffd
  avant le lot ; hash après lot dans `resultats.json`
  (`monolithe_sha256`), non modifié.
- Code d'extraction/évaluation hors monolithe : `analyse.py`
  (parseur EDF+ maison, numpy), rejouable ; `--skip-rotation`
  réutilise les JSON de rotation.
- Boston CHB-MIT, Sienne, UCI HAR : non utilisés, non recyclés.

## Fichiers bruts
EDF téléchargés dans `data_raw/` pendant le lot, supprimés après
extraction (96 fichiers, ~250 Mo) ; hashes, tailles et URL
conservés dans `telechargements.csv`, retéléchargeables à
l'identique depuis PhysioNet. Les CSV livrés contiennent tous les
snapshots et traits nécessaires pour rejouer rotation et
évaluation sans retélécharger.

## Ce qui manque / limites de provenance
- Un seul centre, volontaires, tâche d'imagerie seulement.
- Pas de démographie, pas de latéralité, pas de statut clinique
  documentés : aucune conclusion clinique possible ni tentée.
- Fenêtres corrélées intra-sujet : AUC poolée descriptive,
  complétée par AUC par sujet et nul intra-groupe.
