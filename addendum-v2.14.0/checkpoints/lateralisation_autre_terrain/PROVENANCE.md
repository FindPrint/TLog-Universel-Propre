# Provenance — latéralisation autre terrain (BNCI2014-001)

## Source complète (branche retenue : autre jeu, pas le repli)
- Jeu : BNCI Horizon 2020 dataset 001-2014, « Four class motor
  imagery », identique au BCI Competition IV dataset 2a.
  9 sujets (A01–A09), 2 sessions par sujet (T/E, jours
  différents), 6 runs de 48 essais par session, 4 classes
  (main gauche 1, main droite 2, pieds 3, langue 4), 22 canaux
  EEG + 3 EOG, 250 Hz, passe-bande d'acquisition 0,5–100 Hz,
  notch 50 Hz, référence mastoïde gauche, masse mastoïde droite.
- Publication source : Tangermann, M., Müller, K.-R.,
  Aertsen, A., Birbaumer, N., Braun, C., Brunner, C., Leeb, R.,
  Mehring, C., Miller, K. J., Mueller-Putz, G., Nolte, G.,
  « Review of the BCI Competition IV », Frontiers in
  Neuroscience 6:55 (2012), DOI 10.3389/fnins.2012.00055.
  Données : Institute for Knowledge Discovery, Graz University
  of Technology (organisateur BCI Competition IV).
- Dépôt et URL : BNCI Horizon 2020,
  http://bnci-horizon-2020.eu/database/data-sets/001-2014/A0sX.mat
  (s = 1..9, X ∈ {T,E}, 18 fichiers), motif d'URL repris du
  chargeur MOABB bnci.py v1.0.0 (BNCI_URL + 001-2014/A{s:02d}{r}.mat,
  ordre des canaux _load_data_001_2014, convention trial
  1-indexé _convert_mi, intervalle dataset [2, 6] s).
  Accès libre sans compte confirmé : 18/18 fichiers en
  HTTP 200 à la première tentative (tentatives_acces.csv),
  779 873 919 octets au total, SHA-256 par fichier dans
  telechargements.csv. Le repli EEGMMIDB S053–S072 déclaré au
  protocole n'a donc pas été utilisé ; aucun sujet EEGMMIDB
  nouveau n'a été téléchargé dans ce lot.
- Licence : CC BY-ND 4.0 (licence déclarée du dépôt BNCI
  Horizon / MOABB pour 001-2014 ; attribution Tangermann et
  al. 2012 / Graz University of Technology, pas de
  redistribution de versions modifiées). Usage ici : privé,
  rien publié, bruts non conservés, seuls traits dérivés et
  hashes conservés localement.
- Date de téléchargement : 2026-12-29. Protocole gelé et haché
  AVANT tout téléchargement et tout résultat :
  PROTOCOLE_GELE.md, SHA-256
  6685cda9f2840c29da0736c82e03afc05e94059a9a0a2d9742638df0bed9c5cd
  (PROTOCOLE_SHA256.txt).
- Contexte : RAPPORT_LATERALISATION.md (EEGMMIDB S033–S052,
  AUC primaire 0,562332, baseline 0,497254, gain +0,065078).
  S033–S052 non réutilisés comme réservés.

## Calibration réutilisée (déclarée, déjà vue, autre jeu)
- EEGMMIDB S001–S012, bloc 0 de
  checkpoints/transversal_structure/fenetres.csv (SHA-256
  d0abb51cc33a6177906d0e34c9a306eeaec743d7367b169fc18d86843b60f544,
  vérifié par le runner), 540 snapshots (266 droit / 274
  gauche). Rôle limité au protocole gelé : échelle z des
  contrastes (D_band_ratio moyenne −0,009917712723473146,
  écart-type population 0,08045267515155659, revérifiés contre
  les valeurs gelées du test précédent), directions du score
  secondaire, bloc 0 de l'évaluation gardée. Dit au protocole :
  l'AUC est invariante à la transformation z monotone
  croissante (écart-type > 0) ; l'échelle ne crée pas le gain.
  Aucun sujet BNCI n'a servi de calibration : les 9 sont
  réservés neufs, jamais touchés avant ce lot.

## Nature des lignes et production de chaque valeur
- Lignes sources : EEG instrumental réel (.mat, champ data =
  runs ; X échantillons × canaux en µV, trial = échantillon de
  début d'essai 1-indexé, y = classe, fs = 250, classes,
  artifacts). Le champ channels est absent des fichiers :
  ordre des canaux déclaré MOABB appliqué sur les 108 runs à
  essais (C3 indice 7, C4 indice 11), compteur dans
  resultats.json. 52 runs sans essai (baseline/EOG) ignorés
  et comptés. Volontaires ; ce qui manque : démographie et
  latéralité individuelles non fournies dans les fichiers
  téléchargés, statut clinique non documenté par sujet —
  aucune conclusion clinique possible ni tentée.
- Lignes livrées (fenetres.csv, 3 132 snapshots : 540
  calibration EEGMMIDB + 2 592 réservés BNCI, 1 296 droit /
  1 296 gauche, 288 par sujet = 144 par session) : un
  snapshot par essai main gauche/droite, fenêtre
  [début d'essai+2,5 s, +5,5 s) = [indice+0,5 s, indice+3,5 s),
  750 échantillons à 250 Hz, canaux C3/C4. Classes pieds et
  langue exclues par construction déclarée : 2 592 essais
  comptés. Aucune exclusion d'artefact (miroir du test
  précédent) : 246/2 592 essais gardés portent un flag
  artifacts source, comptés, non exclus. 0 exclusion gelée.
  label = annotation source y, groupe/sujet/session/run =
  identifiants source (groupe réservé recodé 101–109, voir
  correction ci-dessous), onset_s = (trial−1)/fs.
- Traits par canal : mesures instrumentales dérivées par les
  formules gelées du test précédent généralisées à 250 Hz
  (détendage linéaire, passe-bande FFT 4–40 Hz, entropie
  spectrale 4–40 Hz, band_ratio mu 8–13/4–40 Hz, mobilité de
  Hjorth, taux de passages par zéro, log RMS passe-bande).
  Définitions : dictionnaire_colonnes.csv. hjorth_mobility et
  zero_cross_rate dépendent de fs (250 vs 160 Hz) : limite
  nommée, secondaire descriptif seulement.
- Contrastes D = trait_C4 − trait_C3 ; score_primaire = z
  échelle EEGMMIDB de D_band_ratio, direction + physiologique
  gelée jamais apprise ; score_secondaire = moyenne z des
  4 contrastes, directions du test précédent ; log_rms =
  baseline déclarée moyenne C3/C4 (unités BNCI, AUC invariante
  à l'échelle commune).
- Aucun échantillon hypothétique, aucune valeur inventée,
  aucune imputation, aucune normalisation intra-sujet.

## Correction d'encodage groupe (transparente, après 1er passage)
Premier passage : groupe réservé = numéro BNCI 1–9, qui
chevauchait la calibration EEGMMIDB 1–12 ; le monolithe a
refusé avant mesure (REFUSE_FUITE_GROUPE, conservé dans
evaluation_gardee_refus_fuite_groupe.json). Correction
d'encodage seulement : groupe réservé 101–109 (A01–A09),
partition par sujet identique, runner corrigé
(groupe = 100 + sujet). AUC réservées recalculées depuis
fenetres.csv identiques avant/après (primaire 0,5604536989407103,
secondaire 0,5423573007163542, baseline 0,5211441186556928),
évaluation gardée relancée sur evaluation.csv recodé. Aucun
score, direction, fenêtre, sujet ou porte modifié ; le
protocole gelé ne fixait pas l'encodage numérique du groupe.

## Instruments
- Monolithe monolith/TLog_Universel_Propre.py version 2.13.0,
  SHA-256 5bf2c5033cc38e98f9c324c3fd3c585f808ca9c554a5ab958b524691fc9d7c56
  avant et après le lot, non modifié (vérifié par le runner,
  échec si différent ; aussi dans resultats.json). Route
  utilisée en exécution seulement : --evaluation-gardee
  --enable-evaluation-gardee (primaire vs baseline, groupe
  sujet, gain-min 0,03, nul intra-groupe 199, graine 20261229).
  Aucune rotation dans ce lot (déclaré au protocole).
- Code hors monolithe : analyse.py (SHA-256
  1b580ab6a7ca3c4ed69d99006f0995864a48aa1970ca1eba4b648572262aec0a),
  rejouable : retélécharge les 18 fichiers si absents
  (branche auto BNCI, repli déclaré seulement si critère
  d'inaccessibilité rempli ; --branche bnci|repli force),
  --keep-raw conserve les bruts. Durée mesurée du premier
  passage complet (téléchargement 780 Mo + extraction +
  évaluation) : 8 min 05 s. Recalcul indépendant des AUC
  depuis fenetres.csv : identique à resultats.json.

## Fichiers bruts
18 fichiers .mat téléchargés dans data_raw/ pendant le lot
(779 873 919 octets), supprimés après extraction et
vérification des hashes ; URL, tailles, SHA-256 conservés
dans telechargements.csv, tentatives dans
tentatives_acces.csv, retéléchargeables à l'identique depuis
BNCI Horizon. Les CSV livrés contiennent tous les snapshots,
traits, contrastes et scores pour rejouer l'évaluation sans
retélécharger (sauf réextraction complète).

## Ce qui manque / limites de provenance
- 9 sujets seulement, un centre (Graz), volontaires, imagerie
  seulement ; deux sessions poolées sans distinction (déclaré).
- Fenêtres corrélées intra-sujet/session : AUC poolée
  descriptive, complétée par AUC par sujet et nul
  intra-groupe (p = 0,33 : la lecture par groupe ne tient
  pas au même niveau que la porte poolée, voir rapport).
- Référence mastoïde gauche BNCI vs montage EEGMMIDB
  différent ; le contraste C4−C3 soustrait la référence
  commune dans chaque jeu, montages non identiques.
- Calibration d'un autre jeu (échelle/directions/bloc 0
  seulement) ; réservés BNCI jamais touchés avant ce lot.
- Privé, rien publié, aucune intégration au monolithe :
  candidate descriptive seulement.
