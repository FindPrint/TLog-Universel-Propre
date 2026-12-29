# PTB-XL — sensibilité âge du gain B − A (protocole déclaré avant calcul ajusté)

Date de déclaration : 2026-12-29 (avant tout calcul ajusté de ce lot ;
le SHA-256 de ce fichier est consigné dans `PROTOCOLE_SENSIBILITE.sha256`
avant l'écriture et l'exécution du runner).

## Statut — à lire d'abord

Ceci est une **analyse de sensibilité post-hoc déclarée**, pas une
confirmation. Le résultat original est déjà connu : sur le bloc réservé
(folds 9–10, 1 088 enregistrements / 1 031 patients), AUC A (`log_rms`
seul) = 0,682344, AUC B (A + résidu de structure) = 0,715924, gain
B − A = **+0,033580**, au-dessus de la porte gelée d'origine (> 0,03),
bootstrap par patient IC95 [+0,016524 ; +0,051430], nul intra-groupe
p = 0,087. L'âge n'était pas ajusté : âge médian réservé MI 68 ans
contre NORM 54 ans. La question de ce lot : **le gain survit-il, et de
combien, quand l'âge entre dans les deux modèles comparés ?**

Règles de statut, gelées ici :

- **Aucune porte recyclée.** Aucun seuil (0,03 ou autre) ne sert de
  critère de réussite/échec pour ce lot. Aucun PASS/FAIL de
  confirmation ne sera prononcé. La fraction bootstrap au-dessus de
  0,03, si rapportée, est descriptive seulement.
- **Aucune conclusion clinique.** Contraste pur MI/NORM, dérivation II,
  100 Hz, étiquettes SCP du jeu. Ajuster l'âge dans un modèle
  logistique n'établit ni causalité ni performance diagnostique.
- Le monolithe n'est pas modifié (SHA-256 attendu
  `5bf2c5033cc38e98f9c324c3fd3c585f808ca9c554a5ab958b524691fc9d7c56`,
  vérifié avant et après le calcul).
- Privé, rien publié.

## Données et provenance

- Entrée unique : `checkpoints/apport_confirmation_ptbxl/fenetres.csv`
  (3 488 lignes + en-tête), SHA-256
  `21fd9657c28c0fd1e817b4b8e8ee63c23b186f71f680baecf057c62aa1e4228e`.
  Source amont : PTB-XL v1.0.3 (Wagner et al., PhysioNet,
  DOI 10.13026/kfzx-aw45, CC BY 4.0), `records100`, dérivation II ;
  détail complet dans `RAPPORT_CONFIRMATION_PTBXL.md` et
  `checkpoints/apport_confirmation_ptbxl/PROVENANCE.md`.
- Colonnes utilisées : `bloc` (0 = calibration folds 1–8,
  2 400 enregistrements / 2 284 patients ; 1 = réservé folds 9–10,
  1 088 / 1 031), `patient_id`/`groupe`, `ecg_id`, `label`
  (1 = superclass exactement {MI}, 0 = exactement {NORM}), `fold`,
  `age`, `sex` (code 0/1 tel que dans le fichier, sans interprétation
  de quel code est quel sexe), `log_rms`, `residu`, `z_baseline`,
  `z_residu`, `score_A`, `score_B`.
- Construction gelée reprise telle quelle, **sans reconstruction** :
  `z_baseline` et `z_residu` sont les standardisations calibration
  d'origine ; `residu` est le score de structure résidualisé sur
  `log_rms` en calibration seulement. En particulier, le résidu
  n'est **pas** re-résidualisé sur l'âge : l'ajustement de ce lot se
  fait dans le modèle comparé, pas dans la construction du trait.
  C'est une borne nommée de l'interprétation.
- Vérification de reproduction (pas un nouveau résultat) : les AUC
  réservées recalculées depuis `score_A`/`score_B` doivent retrouver
  0,682344 / 0,715924 à 1e-6 près ; sinon arrêt et écart rapporté.

## Règle âge manquant (déclarée)

Âge manquant = vide, non fini, ou ≥ 300 (sentinelle PTB-XL, déjà
convertie en NaN dans `fenetres.csv`). Règle : imputation par la
**médiane des âges observés en calibration**, plus un indicateur
`age_manquant` (0/1, non standardisé) inclus dans **tous** les modèles
ajustés des deux côtés de chaque comparaison, pour que seul le résidu
diffère entre A et B. Effectifs de manquants rapportés par bloc et
par label. `z_age` = (âge imputé − moyenne calibration observée) /
écart-type calibration observé (ddof = 0, comme les standardisations
d'origine). Médiane, moyenne, écart-type : calibration seulement.

## Primaire de sensibilité (déclaré)

Modèles logistiques L2, λ = 1, appris en **calibration seulement**,
même implémentation que le runner d'origine (Newton, objectif
Σ log-vraisemblance négative + ½·λ·Σ β² hors intercept, intercept non
pénalisé, départ 0, tolérance 1e-10, max 100 itérations, recherche
linéaire par division par 2) :

- **A_age** = [z_baseline, z_age, age_manquant]
- **B_age** = [z_baseline, z_age, age_manquant, z_residu]

Estimande primaire : **gain AUC réservé B_age − A_age** (AUC de
Mann-Whitney, rangs moyens pour les égalités). Rapportés avec :
AUC A_age et B_age (réservé et, descriptif, calibration),
coefficients des deux modèles, et le rapport descriptif
gain ajusté / gain original (+0,033580) — un rapport de lecture, pas
un critère.

Incertitude : bootstrap **par patient** sur le bloc réservé,
2 000 tirages, graine fixe **20261230** (`numpy.random.default_rng`),
tirage avec remise de 1 031 patients, tous les enregistrements du
patient tiré inclus, **scores fixes** (modèles non ré-appris dans les
tirages, comme le bootstrap d'origine : incertitude du gain réservé à
modèles ajustés donnés, pas incertitude d'apprentissage). IC95
percentile [2,5 % ; 97,5 %], médiane, fraction de gains > 0.

## Secondaires déclarés (tous rapportés, aucun ne devient une porte)

Mêmes tirages bootstrap réutilisés pour les IC des gains secondaires
1, 2 et 4 (cohérence des tirages, pas de sélection après coup).

1. **+ sexe** : A_age_sexe = A_age + [sex brut 0/1, non standardisé],
   B_age_sexe = B_age + [sex]. Gain AUC réservé B_age_sexe −
   A_age_sexe + IC95 bootstrap.
2. **Âge seul** : modèle logistique λ = 1 calibration
   [z_age, age_manquant], AUC réservée + IC95 bootstrap ; plus, en
   descriptif, l'AUC de l'âge brut sur les seuls âges observés
   réservés (effectif nommé).
3. **Strates d'âge réservées** : < 55, 55–69, ≥ 70 ans (âges observés
   seulement ; manquants comptés à part). Par strate : effectifs
   (enregistrements, patients, MI, NORM), AUC A et B **originaux**
   (`score_A`, `score_B`) et gain B − A original ; en complément
   descriptif déclaré, AUC A_age/B_age et gain ajusté par strate.
   Estimations ponctuelles seulement, pas d'IC par strate (petits
   effectifs, lecture descriptive, aucune sélection de strate).
4. **Pondération par strate d'âge** (standardisation directe, simple
   et déclarée) : sur le réservé à âge observé, poids d'un
   enregistrement de classe c dans la strate s :
   w = P(s) / P(s | c), où P(s) est la part de la strate dans
   l'ensemble réservé observé et P(s | c) sa part dans la classe c —
   les deux classes sont ainsi ramenées à la même distribution
   d'âge par strate. AUC pondérée (Mann-Whitney pondéré, égalités
   comptées ½) des scores **originaux** A et B, gain pondéré
   B − A + IC95 bootstrap par patient (poids de standardisation
   recalculés dans chaque tirage). Manquants d'âge exclus, comptés.
5. **Descriptifs de confusion** : âge médian [Q1 ; Q3] par bloc ×
   label ; corrélations de Pearson (âges observés) résidu–âge et
   `log_rms`–âge, calibration et réservé. Descriptif seulement.

## Interprétation pré-déclarée

- On rapporte : gain ajusté, son IC95, l'écart absolu au gain
  original, et la part retenue. Langage autorisé : « le gain
  survit / diminue / disparaît sous ajustement âge, de tant, avec
  telle incertitude », dans ce périmètre nommé.
- Bornes à nommer dans le rapport : (a) A_age est une baseline plus
  forte que A, donc un gain plus petit peut refléter en partie un
  plafond de baseline, pas seulement de la confusion par l'âge — la
  comparaison des gains n'est pas une décomposition causale ;
  (b) le résidu n'est pas residualisé sur l'âge à la construction ;
  (c) ajustement logistique linéaire en âge seulement (pas de
  non-linéarité, pas d'interaction) ; (d) sensibilité post-hoc sur
  les mêmes données que la confirmation : elle qualifie la lecture,
  elle ne re-confirme rien ; (e) bootstrap à scores fixes.
- Aucune conclusion clinique, aucun verdict régime, aucune
  prédiction démontrée, référence 4 et T_log non concernés.

## Livrables

Dans `checkpoints/ptbxl_age_sensibilite/` : ce protocole + son SHA,
`runner.py` (autonome, relit `fenetres.csv`, revérifie le SHA du
monolithe avant/après), `resultats.json`, `evaluation_age.csv`
(scores par enregistrement : originaux et ajustés),
`dictionnaire_colonnes.csv`, `MANIFEST_SHA256.txt` (vérifié par
`sha256sum -c`, couvre les fichiers du checkpoint hors lui-même et le
rapport). Rapport : `RAPPORT_PTBXL_AGE_SENSIBILITE.md` à la racine du
projet privé, français, verdict d'abord, langage simple puis détail
complet, provenance nommée.
