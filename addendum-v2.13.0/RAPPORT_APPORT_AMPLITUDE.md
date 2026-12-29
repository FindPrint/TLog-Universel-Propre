# Apport structure au-delà de l'amplitude — EmoDB, porte tenue

29 décembre 2026. Privé, rien publié. Monolithe non modifié,
aucune intégration : candidat seulement, le parent décide.

## Verdict

**Porte primaire TENUE, et largement.** En simple : sur un
terrain neuf (EmoDB, parole émotionnelle actée allemande,
acteurs réservés jamais vus), ajouter la structure — la forme
du signal, amplitude retirée puis résidualisée — à un modèle
d'amplitude seule fait passer l'AUC réservée de **0,727243**
(modèle A, amplitude seule) à **0,947891** (modèle B,
amplitude + résidu de structure), soit un gain de
**+0,220648**, très au-dessus de la porte gelée « gain > 0,03 ».
Le monolithe dit `GAIN_HORS_ECHANTILLON_TENU`, nul intra-groupe
**p = 0,001** (999 permutations, plancher de résolution).
C'est le premier terrain où cette construction d'apport tient :
RAVDESS gain −0,135132 et EEGMMIDB gain −0,009, non recyclés,
restent non tenus ; ce PASS ne les efface pas, il borne où la
construction fonctionne et où elle ne fonctionne pas.

Trois honnêtetés immédiates, avant tout enthousiasme :
1. Le gain vient de la structure, pas de l'assemblage : le score
   structure seul vaut AUC réservée 0,948054, un cheveu au-dessus
   de B (0,947891) ; le résidu seul vaut 0,929979. B ne bat pas
   S, il bat A — c'est exactement la question posée, pas plus.
2. L'amplitude, ici, pointe à l'envers : direction calibration
   −1 (colère+peur actées moins fortes en RMS que
   ennui+tristesse dans ce jeu ; log_rms moyen calibration
   W −2,2747 contre L −1,9125). Une éventuelle normalisation
   d'enregistrement du jeu n'est pas documentée dans le zip :
   hypothèse post-hoc nommée, non vérifiée. La baseline dirigée
   vaut quand même 0,727243 réservée, ce n'est pas un homme de
   paille au hasard.
3. **n = 4 acteurs réservés.** Le gain est énorme et positif
   chez les 4, mais 4 acteurs d'une seule base, émotions
   actées, phrases lues : généralisation hors base non
   démontrée, aucune conclusion clinique.

- Monolithe : `monolith/TLog_Universel_Propre.py`, 2.12.0,
  SHA-256
  `fb90a3ecbf41d1dde6a56d255700eb3637d641ed1db569967535d20e64908ffd`,
  inchangé avant/après (hash revérifié).
- Protocole gelé AVANT téléchargement et résultats, le
  2026-12-29 à 13 h 41 EST :
  `checkpoints/apport_amplitude/PROTOCOLE_GELE.md`, SHA-256
  `318c062182203c50c7c7f474213e6f1359dbddb20c193b38909d7c4a2a323226`.
  Aucun écart, aucun réglage après résultats.
- AUC recalculées indépendamment par paires depuis
  `fenetres.csv` : identiques aux valeurs du runner.

## Guide de lecture

- **AUC** : probabilité qu'un fichier label 1 tiré au hasard ait
  un score plus haut qu'un fichier label 0. 0,5 = hasard,
  1 = séparation parfaite. Ni une précision, ni une probabilité
  d'émotion réelle.
- **Baseline / modèle A** : logistique sur la seule amplitude
  `log_rms` standardisée, entraînée en calibration.
- **Score structure S** : moyenne des z dirigés de 6 traits de
  forme calculés sur signal normalisé RMS = 1 (amplitude
  globale retirée).
- **Résidu R** : S moins sa régression linéaire sur `log_rms`
  en calibration ; par construction orthogonal à l'amplitude
  en calibration, pas garanti dehors (corrélation réservée
  R/log_rms = −0,192637, rapportée).
- **Modèle B** : logistique [z_baseline, z_résidu]. **Modèle C**
  (secondaire déclaré, jamais une porte) : logistique
  [z_baseline + 6 z traits].
- **Gain** : AUC B − AUC A sur les acteurs réservés. Porte
  gelée : strictement > 0,03.
- **p intra-groupe** : permutation des étiquettes à l'intérieur
  de chaque acteur réservé (999 tirages, monolithe) ; qualifie
  le gain moyen par acteur, conditionnellement à la composition
  des acteurs. Ne prouve ni régime, ni causalité, ni T_log.

## Provenance (complète dans `checkpoints/apport_amplitude/PROVENANCE.md`)

EmoDB, Berlin Emotional Speech Database (Burkhardt et al.,
Interspeech 2005), 10 acteurs, émotions actées allemandes.
Téléchargé après le gel depuis
`http://emodb.bilderbar.info/download/download.zip` :
40 567 066 octets, 535 .wav, SHA-256
`259383ffa7cf08b26043b652600a5e4ef3d945aa21c4e631f82563886b7f32c7`
(premier transfert coupé à ~86 %, repris par Range, archive
vérifiée membre par membre). **Aucune licence explicite dans le
zip** (seuls `erklaerung.txt`/`erkennung.txt`) : aucune licence
revendiquée, aucune redistribution, zip supprimé après
extraction, hachages conservés (zip + chaque .wav utilisé).
Lignes = enregistrements réels d'acteurs ; étiquettes = émotions
actées déclarées par le jeu. Aucune conclusion clinique.
Universel agnostique : traits génériques, aucun 4 figé.

## Construction gelée

- Groupe = acteur. Calibration bloc 0 : acteurs 03, 08, 09, 10,
  11, 12 — **181 fichiers (107 label 1 / 74 label 0)**. Réservé
  bloc 1 : acteurs 13, 14, 15, 16 — **158 fichiers (89/69)**.
  Disjoints, 0 exclusion. Déséquilibre nommé : label 1 dominé
  par W (calibration W 72 / A 35 ; réservé W 55 / A 34),
  label 0 L 40 / T 34 en calibration, L 41 / T 28 en réservé.
- Label 1 = W (colère) + A (peur) ; label 0 = L (ennui) +
  T (tristesse). E, F, N exclues a priori.
- 6 traits de forme (définitions du runner RAVDESS, signal
  RMS = 1, sr observé 16000 Hz, borne haute de `band_ratio_voice`
  effective au Nyquist 8000 Hz, formule inchangée) : directions
  calibration toutes +1, AUC calibration par trait déjà très
  hautes — centroïde spectral 0,982319 ; entropie spectrale
  0,941526 ; band_ratio 0,924728 ; mobilité Hjorth 0,956302 ;
  zero-cross 0,958197 ; log_mean_abs_diff 0,977141. Contraste
  net avec RAVDESS (0,576–0,807) : sur EmoDB, la forme sépare
  massivement dès la calibration.
- Résidualisation OLS calibration : S ~ −3,780347 −
  1,798397·log_rms ; corrélation S/log_rms calibration
  −0,537686, réservée −0,627443.
- Logistiques propres (Newton amorti, L2 lambda = 1 hors
  intercept, calibration seulement, gradients finaux < 1e-11) :
  A = [0,489114 ; −1,294576] ; B = [1,113393 ; −2,105066 ;
  +3,261849] ; C coefficients dans `resultats.json`. Le signe
  négatif du coefficient baseline confirme la direction −1 :
  AUC A = AUC baseline dirigée exactement, donc le gain du
  monolithe (B − baseline dirigée) coïncide avec la porte
  primaire B − A, comme prévu au protocole.

## Chiffres exacts

| Lecture | AUC A | AUC B | AUC C (secondaire) | Gain B−A | Gain C−A |
|---|---|---|---|---|---|
| Calibration (6 acteurs, n=181) | 0,784415 | 0,990654 | 0,993054 | +0,206239 | +0,208639 |
| **Réservé (4 acteurs, n=158)** | **0,727243** | **0,947891** | **0,946589** | **+0,220648** | **+0,219345** |

- **Porte primaire B−A réservé = +0,220648 > 0,03 : TENUE**
  (marge +0,190648 au-dessus de la porte). Le gain réservé est
  du même ordre que le gain calibration (+0,206239) : pas
  d'effondrement hors échantillon, pas de surprise de réservé.
- Secondaire C : gain réservé +0,219345, légèrement sous B.
  Les pondérations apprises trait par trait n'ajoutent rien sur
  la moyenne z résidualisée, ici.
- Descriptifs réservés : AUC structure seule 0,948054, résidu
  seul 0,929979, baseline dirigée 0,727243. En calibration,
  AUC B = AUC structure = 0,990654 (rangs identiques : le poids
  net de l'amplitude dans B y est quasi nul une fois le résidu
  déplié).
- Évaluation gardée du monolithe (`--evaluation-gardee
  --enable-evaluation-gardee`, score B, baseline `log_rms`,
  groupe acteur, gain-min 0,03, n-null 999, graine 20261229) :
  qualification avant mesure 6 groupes calibration, 4 groupes
  réservés à deux classes, groupes à cheval = aucun ; statut
  **`GAIN_HORS_ECHANTILLON_TENU`**, gain 0,220648, gain moyen
  par acteur réservé **0,218239**, **p = 0,001**.
- Détail par acteur réservé (descriptif, jamais une porte) :
  gain B−A positif chez les 4 — 13 : +0,105263 (B 0,877193 vs
  A 0,771930, n=34) ; 14 : +0,460317 (0,956349 vs 0,496032,
  n=46 ; l'amplitude y est au hasard) ; 15 : +0,183150
  (1,000000 vs 0,816850, n=34) ; 16 : +0,124224 (0,993789 vs
  0,869565, n=44). Aucun acteur ne porte seul le résultat,
  mais 4 acteurs restent 4 acteurs.

## Rotation anti-bord du monolithe (calibration seule)

Entrée `snapshots_calibration.csv` (181 lignes, 7 traits, sans
label, sans groupe, sans score), chaque trait à tour de rôle en
axe de contrôle, `--politique-primaire abstention`, graine
20261229, n-boot 50, familles amplitude / spectrale / forme un
vote. **7 runs sur 7 : `PRIMAIRE_EVALUABLE`, primaire jamais au
bord.**

| Contrôle | Primaire | maxsep primaire |
|---|---|---|
| log_rms | log_rms | 2,099340 |
| log_spectral_centroid | log_spectral_centroid | 2,319990 |
| spectral_entropy | spectral_entropy | 2,829959 |
| band_ratio_voice | log_spectral_centroid+spectral_entropy | 2,379324 |
| hjorth_mobility | hjorth_mobility | 2,430114 |
| zero_cross_rate | zero_cross_rate | 2,291686 |
| log_mean_abs_diff | hjorth_mobility+zero_cross_rate | 2,366014 |

L'anti-bord a travaillé dans 1 run : contrôle
`log_spectral_centroid`, l'axe famille
`spectral_entropy+band_ratio_voice` (maxsep 2,286849, classé 2e)
est `BORD_NON_EVALUABLE`, rendu non éligible et écarté du
primaire. Aucun consensus imposé entre axes ; classements
complets dans les JSON du checkpoint. Lecture honnête : maxsep
sépare des flux le long d'un axe, il ne discrimine pas les
émotions ; la rotation ne choisit ni score ni modèle.

## Ce que ça veut dire, ce que ça ne veut pas dire

- Veut dire : sous ce découpage, cette étiquette et cette
  baseline déclarés, sur ce terrain neuf, la structure
  forme/spectral apporte un gain massif et stable au-delà de
  l'amplitude chez des acteurs jamais vus (+0,220648, 4/4
  acteurs en gain positif, p intra-groupe 0,001). La
  construction « amplitude + résidu de structure » est donc un
  candidat réel, pas seulement une garde qui refuse.
- Ne veut pas dire : que la construction gagne partout —
  RAVDESS (−0,135132, structure seule contre amplitude) et
  EEGMMIDB (−0,009) restent non tenus, et aucun de ces réservés
  n'a été recyclé. La différence de terrain est nommée, pas
  expliquée : sur EmoDB les traits de forme séparent à
  0,92–0,98 dès la calibration et l'amplitude pointe à
  l'envers ; sur RAVDESS la forme plafonnait à 0,81 et
  l'amplitude dominait. Pourquoi (langue, phrases, jeu
  d'acteurs, normalisation d'enregistrement, contraste
  d'étiquettes) n'est pas tranché par ce test.
- Ne veut pas dire non plus : quoi que ce soit sur les émotions
  réelles des personnes, un diagnostic, ou une généralisation
  hors EmoDB. Émotions actées, phrases allemandes lues, 10
  acteurs, 4 réservés, label 1 dominé par la colère.
- Référence 4, T_log loi, régime et prédiction : toujours non
  démontrés ; ce test juge l'apport d'une construction, pas la
  théorie. **Aucune intégration au monolithe même si tenu :
  candidat seulement, le parent décide.** Suite honnête si le
  parent le veut : même construction gelée sur un autre terrain
  neuf (pas EmoDB recyclé, pas RAVDESS/EEGMMIDB réservés
  rejugés), avec plus de groupes réservés.

## Fichiers

`checkpoints/apport_amplitude/` : `PROTOCOLE_GELE.md` +
`.sha256`, `PROVENANCE.md`, `runner.py` rejouable (retélécharge
le zip s'il est absent, supprime le zip après extraction), CSV
utilisés (`fenetres.csv` 339 lignes, `evaluation.csv` 339,
`snapshots_calibration.csv` 181), `dictionnaire_colonnes.csv`,
7 JSON de rotation, `evaluation_gardee.json`, `resultats.json`,
`MANIFEST_SHA256.txt` vérifié par `sha256sum -c` (zip source
exclu et supprimé, SHA-256 dans `PROVENANCE.md`). Durée runner
mesurée : 2 min 09 s (traits + modèles + 7 rotations +
évaluation gardée). Rien publié ; publication seulement sur le
mot de Zackary, licence du jeu à vérifier avant toute
publication.
