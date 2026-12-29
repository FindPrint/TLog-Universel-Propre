# Protocole gelé — Confirmation apport au-delà amplitude (PTB-XL, 2026-12-29)

Gelé le 2026-12-29 à 13 h 51 EST (America/Toronto), AVANT tout
téléchargement PTB-XL et avant tout résultat sur ce terrain.
Aucun réglage après lecture des résultats ; tout écart sera nommé
erratum, jamais silencieux.

Contexte : EmoDB, même construction, gain réservé +0,220648 mais
4 acteurs réservés seulement. RAVDESS (−0,135132) et EEGMMIDB
(−0,009) restent non tenus et ne sont pas recyclés. Question :
la construction « amplitude + résidu de structure » confirme-t-elle
sur un autre domaine, avec beaucoup plus de groupes réservés ?

Monolithe de mesure : 2.12.0, SHA-256
`fb90a3ecbf41d1dde6a56d255700eb3637d641ed1db569967535d20e64908ffd`.
Universel agnostique : aucun domaine codé dans la construction,
aucun 4 figé. Référence 4, T_log loi, régime, prédiction : non
démontrés, inchangés. Aucune conclusion clinique, aucun diagnostic :
contraste d'étiquettes déclarées du jeu, lecture descriptive gardée.

## Jeu, source, licence

- PTB-XL v1.0.3, Wagner et al., PhysioNet, DOI
  10.13026/kfzx-aw45, licence CC BY 4.0 déclarée par PhysioNet.
- Source : `https://physionet.org/files/ptb-xl/1.0.3/`
  (`ptbxl_database.csv`, `scp_statements.csv`, `records100/`).
- Enregistrements ECG 12 dérivations, 10 s, version 100 Hz.
  Dérivation II seulement (index 1), déclarée ici.
- Nature des lignes : ECG instrumentaux réels anonymisés ;
  étiquettes = statements SCP annotés du jeu, agrégés en
  superclasses diagnostiques via `scp_statements.csv`
  (`diagnostic=1`, colonne `diagnostic_class`).
- Bruts téléchargés seulement pour extraction ; SHA-256 de chaque
  `.hea`/`.dat` utilisé et des deux CSV de métadonnées conservés ;
  bruts supprimés après extraction. Aucune redistribution des bruts
  dans l'addendum malgré CC BY 4.0 ; traits dérivés et provenance
  publiés avec attribution.

## Étiquette, groupes, découpage, échantillon (gelés)

- Superclasses diagnostiques d'un enregistrement = ensemble des
  `diagnostic_class` de ses codes SCP diagnostiques.
- Label 1 : superclasses exactement `{MI}`.
  Label 0 : superclasses exactement `{NORM}`.
  Tout autre enregistrement (autre superclass, multi-superclass,
  aucun diagnostic) exclu a priori, compté.
- Groupe = `patient_id`. Découpage officiel patient-wise
  `strat_fold` : calibration folds 1–8 (bloc 0), réservé folds
  9–10 (bloc 1). Aucun patient ne doit apparaître dans les deux
  blocs ; vérifié, fuite = arrêt nommé.
- Échantillon déterministe pour borner le téléchargement : dans
  chaque cellule bloc × label, trier les enregistrements éligibles
  par SHA-256 hexadécimal de `20261229|patient_id|ecg_id`
  croissant, garder les 1 200 premiers en calibration par label
  et les 600 premiers en réservé par label (tous si moins).
  Aucune autre sélection. Âge (300 = sentinelle, traité manquant)
  et sexe rapportés en descriptif par bloc × label, jamais en
  entrée des modèles : confondants possibles nommés.
- Fichier manquant/illisible, en-tête incohérent, signal non fini,
  RMS nul, trait non fini : exclu, compté, nommé, sans remplacement.

## Traits (gelés)

Signal x : dérivation II convertie en mV depuis WFDB format 16
(physique = (numérique − baseline d'en-tête) / gain d'en-tête),
1 000 échantillons attendus à 100 Hz ; autre longueur acceptée si
≥ 500 et nommée dans les résultats. Centrage : xc = x − mean(x).

- Baseline déclarée : `log_rms = log(sqrt(mean(xc^2)))`.
- 6 traits de forme sur y = xc / rms(xc) (RMS = 1) :
  1. `log_spectral_centroid` : y décentré, Hann, puissance rFFT,
     bins f ≥ 0,5 Hz, log(Σ f·P / Σ P).
  2. `spectral_entropy` : −Σ p·log(p+1e-12) / log(n_bins),
     mêmes bins.
  3. `band_ratio_ecg` : puissance 5–15 Hz / puissance
     0,5–45 Hz, mêmes P.
  4. `hjorth_mobility` : sqrt(var(diff(y)) / var(y)).
  5. `zero_cross_rate` : fraction de changements de signe de
     y − mean(y).
  6. `log_mean_abs_diff` : log(mean(|diff(y)|)).

Les bandes diffèrent du test EmoDB parce que la fréquence
d'échantillonnage et le signal diffèrent ; l'architecture testée
est la même : baseline amplitude, score de forme normalisée,
résidualisation, modèles A/B.

## Score, résidu, modèles (gelés, identiques à EmoDB)

- S = moyenne des z dirigés des 6 traits ; direction, moyenne,
  écart-type (ddof=0) de calibration seulement ; direction +1 si
  AUC calibration ≥ 0,5 sinon −1.
- R = S − (a + b·log_rms), OLS calibration seulement.
- z_baseline, z_résidu, z_trait standardisés calibration ddof=0.
- Logistiques propres Newton amorti, L2 λ=1 hors intercept,
  calibration seulement : A [z_baseline] ; B [z_baseline,
  z_résidu] primaire ; C [z_baseline + 6 z_trait] secondaire,
  jamais une porte.
- Scores = logits. AUC par rangs, égalités moyennées.

## Porte et lectures

- **Porte primaire : AUC réservée B − AUC réservée A > 0,03,
  strictement.** Tenue ou non, rapportée telle quelle.
- Descriptifs : AUC calibration/réservée A/B/C, baseline dirigée,
  S, R ; gains ; coefficients ; directions/AUC traits ; effectifs
  patients/enregistrements par bloc × label × fold ; gain par fold
  réservé 9 et 10 séparément ; corrélations S/R avec log_rms ;
  âge/sexe descriptifs.
- Incertitude descriptive : bootstrap par patient réservé
  (rééchantillonner les patient_id réservés avec remise, tous leurs
  enregistrements, 2 000 tirages, graine 20261229), IC95 percentile
  du gain B−A. Jamais une porte.
- Rotation calibration complète : snapshots traits calibration
  seulement, chaque trait contrôle à tour de rôle,
  `--politique-primaire abstention --seed 20261229 --n-null 0
  --n-boot 50`, familles [[log_rms], [log_spectral_centroid,
  spectral_entropy, band_ratio_ecg], [hjorth_mobility,
  zero_cross_rate, log_mean_abs_diff]], un vote par famille,
  primaire jamais bord. La rotation ne choisit ni score ni modèle.
- Évaluation gardée monolithe : score_B vs log_rms, groupe
  patient_id, bloc, gain-min 0,03, n-null 999, graine 20261229.
  Les patients à un seul enregistrement ne forment pas de groupe
  à deux classes : abstention de p attendue et nommée si < 3 tels
  groupes ; le gain poolé reste la porte.

## Intégration (décision gelée avant résultat)

- Si porte tenue : candidate propre opt-in générique
  `--apport-structure --enable-apport-structure` (baseline et
  traits déclarés par l'appelant, bloc/groupe déclarés, refus sans
  opt-in/baseline/groupe, fuite de groupe refusée, verdict régime
  null, prédiction NON_DEMONTREE), module séparé, version 2.13.0,
  autotests signal/amplitude-seule/fuite/refus, équivalence routes
  existantes sur échantillon, `--verify`, `--selftest`,
  régénération modules identique, théorie C1–C8 inchangée livrée
  avec le monolithe. Aucun domaine, aucun 4 figé.
- Si porte non tenue : aucune intégration, monolithe 2.12.0
  inchangé, échec publié au même niveau.

## Publication

Addendum v2.12.2 (ou v2.13.0 si intégration tenue) : trois portes
EmoDB/latéralisation/amplitude-faible + cette confirmation,
rapports, protocoles gelés, runners, résultats, CSV dérivés,
dictionnaires, manifestes, README/PROVENANCE FR-EN, limites et
bornes honnêtes. EmoDB : licence originale non explicite dans le
zip source ; aucune redistribution brute ni ligne-à-ligne dérivée
EmoDB dans l'addendum, seulement agrégats, protocole, runner
(retélécharge à la source) et hachages. EEGMMIDB ODC-By et PTB-XL
CC BY 4.0 : attribution, bruts exclus hachés. Texte poussé et relu
à distance écart 0 ; zip Release préparé pour le parent navigateur.

## Limites écrites avant résultats

Contraste pur MI vs NORM seulement : pas les autres superclasses,
pas le multi-label, pas une performance clinique. Dérivation II
seule, 100 Hz, traits génériques artisanaux, âge/sexe non ajustés.
Échantillon hashé borné des folds officiels. Un gain tenu confirme
la construction sur ce terrain et EmoDB, pas partout : RAVDESS et
EEGMMIDB restent non tenus.
