# Provenance — TEST 2 latéralisation sujets neufs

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
  (accès libre, sans compte). Fichiers téléchargés pour ce test :
  motif https://physionet.org/files/eegmmidb/1.0.0/Sxxx/SxxxRyy.edf,
  sujets réservés neufs S033–S052, runs R04/R08/R12 seulement
  (60 fichiers, 153 729 120 octets au total). URL, taille et
  SHA-256 de chaque fichier : `telechargements.csv` (vérifiés
  60/60 contre les bruts avant suppression).
- Licence : Open Data Commons Attribution License v1.0
  (ODC-By 1.0). Attribution : Schalk (2009), DOI ci-dessus.
- Date de téléchargement : 2026-12-29. Protocole gelé et haché
  avant téléchargement et avant tout calcul de contraste :
  `PROTOCOLE_GELE.md`, SHA-256
  7140684e6de9a104aaa7d9e9d9098e0e460d9c9f710fd4d57462b26ab37562a5
  (`PROTOCOLE_SHA256.txt`).
- Contexte : `RAPPORT_TRANSVERSAL_STRUCTURE.md` (SHA-256
  c8abac5becd580f9164f1d4ba58a348bb27f9ac43bb45acdb841971d0713426f),
  où la suite « contraste C3–C4, sujets neufs S033+ » était
  déclarée après le défaut nommé latéralisation annulée
  (score poolé même signe, AUC réservée 0,502 sur S013–S032).
  S013–S032 n'ont pas été réutilisés ici.

## Calibration réutilisée (déclarée, déjà vue)
- S001–S012, bloc 0 de
  `checkpoints/transversal_structure/fenetres.csv`
  (SHA-256 d0abb51cc33a6177906d0e34c9a306eeaec743d7367b169fc18d86843b60f544,
  vérifié par le runner avant extraction), 540 snapshots
  (266 droit / 274 gauche), traits et log_rms repris tels quels
  (égalité vérifiée colonne par colonne sur les lignes livrées).
- Rôle limité au protocole gelé : échelle z des contrastes,
  directions du score secondaire seulement, snapshots de la
  rotation. Direction primaire physiologique +, jamais apprise.
  Aucun retéléchargement calibration.

## Nature des lignes et production de chaque valeur
- Lignes sources : EEG instrumental réel, 64 canaux 10-10,
  160 Hz, EDF+ avec annotations T0 (repos, exclu), T1 (poing
  gauche), T2 (poing droit). Volontaires ; démographie,
  latéralité et statut non documentés dans la diffusion
  (ce qui manque, nommé).
- Lignes livrées (`fenetres.csv`, 1 440 snapshots : 540
  calibration + 900 réservés, 444 droit / 456 gauche réservés,
  0 exclusion) : un snapshot par essai T1/T2, fenêtre centrale
  [onset+0,5 s, onset+3,5 s), canaux C3/C4. label = annotation
  source (annotation instrumentale, pas un mot humain libre),
  groupe/sujet/run = identifiants source, onset/durée =
  annotation source.
- Traits par canal : mesures instrumentales dérivées par les
  formules gelées du test précédent (détendage linéaire,
  passe-bande FFT 4–40 Hz, entropie spectrale 4–40 Hz, ratio
  mu 8–13/4–40 Hz, mobilité de Hjorth, taux de passages par
  zéro, log RMS passe-bande). Définitions colonne par colonne :
  `dictionnaire_colonnes.csv`.
- Contrastes : D = trait_C4 − trait_C3 pour les 4 traits,
  déclarés a priori dans le protocole gelé.
- score_primaire : z calibration (moyenne/écart-type population
  calibration) de D_band_ratio, direction + physiologique
  gelée. score_secondaire : moyenne z calibration des
  4 contrastes, directions signe AUC calibration (descriptif).
  log_rms : baseline amplitude déclarée, moyenne C3/C4.
- Aucun échantillon hypothétique, aucune valeur inventée,
  aucune imputation, aucune normalisation intra-sujet.
  Exclusions gelées comptées dans `resultats.json` (0).

## Instruments
- Monolithe `monolith/TLog_Universel_Propre.py` version 2.12.0,
  SHA-256 fb90a3ecbf41d1dde6a56d255700eb3637d641ed1db569967535d20e64908ffd
  avant et après le lot, non modifié (hash après lot aussi dans
  `resultats.json`, champ `monolithe_sha256`). Routes utilisées
  en lecture/exécution seulement : --rotation (×4, calibration)
  et --evaluation-gardee --enable-evaluation-gardee (primaire
  vs baseline, groupe sujet, gain-min 0,03, nul intra-groupe
  199, graine 20261229).
- Code d'extraction/évaluation hors monolithe : `analyse.py`
  (SHA-256 e2416e51d694dd0876bf9722ab30cc9e2a094a673f92fd2dcfb3bdc216977311),
  parseur EDF+ et traits repris de
  `transversal_structure/analyse.py` (SHA-256
  9554069af5d90bc8f5ee54bbc193845105b668dac7cd17dc7eace43b61de6397),
  rejouable : télécharge les réservés si absents,
  `--skip-rotation` réutilise les JSON de rotation,
  `--keep-raw` conserve les EDF (par défaut supprimés en fin
  de run). Rejeu `--skip-rotation` vérifié : fenetres.csv,
  evaluation.csv, resultats.json, evaluation_par_sujet.csv et
  telechargements.csv bit-à-bit identiques (sha256sum -c OK).
  Recalcul indépendant des AUC depuis `fenetres.csv` : identique
  aux valeurs de `resultats.json` (primaire réservée 0,562332,
  secondaire 0,543114, baseline 0,497254).

## Fichiers bruts
EDF réservés téléchargés dans `data_raw/` pendant le lot
(60 fichiers, 153 729 120 octets), supprimés après extraction,
vérification des hashes et rejeu ; hashes, tailles et URL
conservés dans `telechargements.csv`, retéléchargeables à
l'identique depuis PhysioNet. Les CSV livrés contiennent tous
les snapshots, traits, contrastes et scores nécessaires pour
rejouer rotation et évaluation sans retélécharger (sauf
réextraction complète, qui retélécharge).

## Ce qui manque / limites de provenance
- Un seul centre, volontaires, tâche d'imagerie seulement.
- Pas de démographie, pas de latéralité, pas de statut
  clinique documentés : aucune conclusion clinique possible
  ni tentée, aucun diagnostic, aucune prédiction d'intention
  motrice au niveau personne.
- Fenêtres corrélées intra-sujet : AUC poolée descriptive,
  complétée par AUC par sujet et nul intra-groupe.
- Calibration déjà vue au test précédent (rôle limité déclaré
  ci-dessus) ; réservés S033–S052 jamais touchés avant ce test.
- Privé, rien publié. Aucune intégration au monolithe, même
  porte tenue : candidat seulement.
