# Protocole gelé — apport avec confondants obligatoires, terrain neuf

Gelé le 2026-12-29 avant tout téléchargement du jeu (seules les
métadonnées UCI ont servi au choix du terrain). Privé, rien publié.
Sur le mot de Zackary : « Baseline confondants obligatoire ».

## Question

La route `--apport-structure` du monolithe 2.14.0
(SHA-256 `d74a705bf20c3abb0ff2d310751edd06f815e067f55ff0db83eb4aefabee83d5`,
17 184 lignes), qui refuse désormais sans confondants déclarés ni
déclaration explicite aucun confondu connu, tient-elle sa porte sur
un terrain neuf quand les confondants connus sont déclarés et que la
porte se juge sur le gain avec confondants ?

## Terrain neuf

- Parkinsons Telemonitoring, Tsanas et al., UCI Machine Learning
  Repository id 189, DOI 10.24432/C58C8W, licence CC BY 4.0
  (page UCI consultée avant gel). 42 sujets, 5 875 enregistrements
  vocaux, mesures biomédicales de dysphonie, âge, sexe, test_time,
  motor_UPDRS interpolé linéairement par les auteurs du jeu.
- Jamais utilisé dans les lots précédents (EmoDB, PTB-XL, WISDM,
  RAVDESS, EEGMMIDB, BNCI, HAR, Boston, Sienne exclus de fait).
- Fichier : `parkinsons_updrs.data` depuis
  https://archive.ics.uci.edu/ml/machine-learning-databases/parkinsons/telemonitoring/parkinsons_updrs.data
  Hash consigné après téléchargement dans `resultats.json`.
- Nature des lignes : mesures instrumentales vocales dérivées,
  étiquette motor_UPDRS interpolée (pas une mesure à chaque ligne).
  Aucune conclusion clinique, aucun diagnostic : binarisation
  descriptive seulement.

## Construction gelée

- Groupe : `subject#`. Découpage sujets par hash :
  tri par SHA-256 de `20261229-parkinsons-<subject#>`, 28 premiers
  calibration (bloc 0), 14 restants réservés (bloc 1). Aucun sujet
  dans les deux blocs.
- Plafond 50 lignes par sujet : tri des lignes du sujet par
  SHA-256 de `20261229-parkinsons-<subject#>-<rang fichier>`,
  50 premières. Équilibre les sujets, règle avant résultats.
- Label : 1 si `motor_UPDRS` > médiane des lignes calibration
  plafonnées, 0 sinon. Seuil appris en calibration seulement,
  valeur consignée. Binarisation arbitraire nommée.
- Baseline simple déclarée : `HNR` (rapport harmoniques/bruit,
  mesure tonale simple).
- Traits de structure déclarés (6) : `log10_jitter_ppq5`
  (log10 de Jitter:PPQ5), `log10_shimmer_apq11`
  (log10 de Shimmer:APQ11), `log10_nhr` (log10 de NHR), `RPDE`,
  `DFA`, `PPE`. Valeurs <= 0 avant log : ligne exclue et comptée.
- Confondants déclarés obligatoires : `age`, `sex`, `test_time`.
- Modèles route 2.14.0, L2 lambda = 1, tout appris en calibration :
  A baseline, B baseline + résidu, C secondaire baseline + traits ;
  A_conf baseline + confondants, B_conf baseline + confondants +
  résidu ajusté (structure résidualisée sur baseline + confondants),
  C_conf secondaire. Gains sans (B-A) et avec (B_conf-A_conf)
  côte à côte.
- Porte primaire gelée : gain réservé avec confondants > 0,03
  strictement. Le gain sans confondants n'est jamais la porte.
- Gardes vérifiées sur le même fichier : sans déclaration de
  confondants -> refus ; déclaration aucun confondu connu ->
  acceptée comme déclaration (contrôle logiciel seulement, faux
  sur ce terrain où des confondants existent, jamais une lecture
  scientifique) avec gains sans/avec égaux.
- Bootstrap descriptif par sujet réservé (2 000 tirages, graine
  20261229, scores fixés A_conf/B_conf répliqués par le runner et
  gain vérifié égal à celui de la route) : jamais une porte.
- Rotation axe/contrôle/cible/flux : non appliquée ici, les lignes
  sont des enregistrements répétés corrélés dans un sujet et les
  colonnes sont des mesures dérivées, pas des flux ; l'indépendance
  est au sujet, nommée. Aucun score choisi par rotation.

## Lecture gelée

- Porte tenue : gain avec > 0,03 sur ce terrain nommé seulement.
- Porte non tenue : nommée telle, aucune retouche de traits,
  baseline, confondants, découpage ni seuil après résultats.
- Dans les deux cas : référence 4, T_log loi, régime, prédiction,
  causalité et clinique non démontrés. Confondance résiduelle
  (centre, médicament, appareil, sévérité de base) possible.
