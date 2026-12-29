# Apport de structure, troisième terrain — WISDM (activité, accéléromètre)

**Verdict d'abord : porte gelée tenue sur ce troisième terrain nommé,
avec une incertitude large.** Sur des sujets jamais vus pendant
l'apprentissage (17 sujets réservés, marche contre escaliers), ajouter
le résidu de structure à la seule amplitude fait passer l'AUC de
**0,600625** à **0,683640**, gain **+0,083015**, au-dessus de la porte
gelée **> 0,03** strict. La route `--apport-structure` du monolithe
2.13.0 reproduit exactement ce gain (écart runner/route = 0,0) et rend
`GAIN_HORS_ECHANTILLON_TENU`. Mais l'intervalle bootstrap par sujet
**[−0,026481 ; +0,198042]** inclut zéro et des gains négatifs : le
point estimé tient la porte, la précision par sujet est faible.
Ce n'est ni un diagnostic, ni une loi, ni une preuve de TLog : c'est un
gain descriptif hors échantillon, sur un contraste, un flux, un jeu.
Rien publié, lot privé, monolithe inchangé.

## En simple

On a pris l'accéléromètre du téléphone en poche de personnes que le
modèle n'avait jamais vues, pendant qu'elles marchaient ou montaient /
descendaient des escaliers. Avec la seule « force » du mouvement
(amplitude), on sépare modestement les deux activités. En ajoutant la
« forme » du mouvement, nettoyée de ce que l'amplitude explique déjà
chez d'autres personnes, la séparation s'améliore davantage que le
seuil décidé avant de regarder les données. Mais d'une personne à
l'autre, l'amélioration varie beaucoup : chez 4 sujets réservés sur 16
évaluables, elle est négative. La généralisation tient au critère
gelé ; elle n'est pas uniforme.

## Chiffres

- Jeu : WISDM Smartphone and Smartwatch Activity and Biometrics
  Dataset, Weiss (2019), UCI Machine Learning Repository id 507,
  DOI 10.24432/C5HK59, licence CC BY 4.0, téléchargement libre sans
  compte. Choisi avant résultats sur accès/licence/groupes : 51 sujets,
  contre DSADS (8 sujets), capteurs gaz (10 batches), vibration
  machine (peu de machines indépendantes). Domaine activité /
  accélérométrie, autre que parole/EEG/ECG ; aucun jeu interdit recyclé.
- Flux unique gelé : accéléromètre smartphone (poche), norme
  `sqrt(x²+y²+z²)` en m/s², fréquence nominale 20 Hz, aucun
  rééchantillonnage. Étiquettes : code A marche = 0, code C escaliers
  (montée/descente confondues par le jeu) = 1 ; les 16 autres codes
  exclus et comptés ligne à ligne dans `resultats.json`
  (4 268 941 lignes exclues sur 4 804 403 lignes phone/accel lues,
  0 ligne illisible).
- Fenêtres : segments contigus A/C (103 segments, 2 ruptures
  temporelles selon la règle gelée), garde de transition 200/200
  échantillons, fenêtres non chevauchantes de 200 échantillons (10 s
  nominales), 2 399 candidates, plafond 10 par sujet × étiquette par
  hash gelé (1 389 écartées par le plafond).
- Découpage sujets par hash gelé sur les id 1600–1650 : calibration
  34 sujets / 680 fenêtres (340 marche, 340 escaliers) ; réservé
  **17 sujets / 330 fenêtres** (170 marche, 160 escaliers). Aucun sujet
  dans les deux blocs (vérifié, la route refuse la fuite). Le sujet
  réservé 1642 n'a que la marche (10 fenêtres, aucun segment escaliers
  éligible) : compté, jamais remplacé ; 16 sujets réservés portent les
  deux étiquettes.
- Baseline déclarée : `log_rms` (log du RMS centré de la norme).
  Direction calibration −1 : les escaliers ont une amplitude plus
  faible que la marche dans ce flux (AUC brute réservée de `log_rms`
  0,399375, dirigée 0,600625).
- Six traits de forme sur signal normalisé RMS = 1 :
  `log_spectral_centroid`, `spectral_entropy`, `band_ratio_gait`
  (1–3 Hz / 0,3–9 Hz, bande adaptée au pas et gelée avant résultats),
  `hjorth_mobility`, `zero_cross_rate`, `log_mean_abs_diff`.
  Directions calibration : −, +, +, −, −, − respectivement.
  Directions, standardisations, résidualisation OLS
  (a = 0,466032, b = −0,346987) : calibration seulement.
- Modèles logistiques L2 λ = 1 (intercept non pénalisé), calibration
  seulement : A baseline seule, B baseline + résidu, C secondaire
  baseline + six traits (jamais une porte).

| AUC | Calibration | Réservé |
|---|---|---|
| A baseline seule | 0,680640 | 0,600625 |
| B baseline + résidu | 0,743478 | **0,683640** |
| C baseline + traits (secondaire) | 0,887742 | 0,896949 |
| Structure seule | 0,701955 | 0,634559 |
| Résidu seul | 0,681246 | 0,612205 |
| **Gain B − A** | +0,062837 | **+0,083015** |

- Porte primaire gelée avant téléchargement : gain réservé **> 0,03**
  strictement → **tenue** (+0,08301470588235293). Protocole :
  `checkpoints/apport_troisieme_terrain/PROTOCOLE_GELE.md`, SHA-256
  `9cfbe16ab033b533a911bac801deea16e9d9e3a790ae7b2dd4b50375eed32347`,
  gelé le 2026-12-29 à 14 h 41 EST, avant tout téléchargement WISDM
  (seules les métadonnées UCI ont servi au choix du terrain).
- Bootstrap descriptif par sujet réservé (2 000 tirages, graine
  20261229, scores fixés, jamais une porte) : médiane +0,091500,
  IC95 percentile **[−0,026481 ; +0,198042]**, fraction gain > 0 :
  94,2 %, fraction gain > 0,03 : **85,5 %**. Le dépassement de la
  porte est probable sous ce bootstrap, pas certain, et l'intervalle
  est très large parce que l'effectif indépendant est 17 sujets.
- Gain par sujet réservé (16 sujets à deux étiquettes, 10 + 10
  fenêtres chacun sauf 1642 exclu de ce calcul) : médiane +0,125,
  quartiles [+0,0125 ; +0,4025], 12/16 positifs (75 %), extrêmes
  −0,21 (sujet 1608) à +0,69 (sujet 1634). Hétérogénéité forte,
  nommée : le gain poolé ne décrit pas chaque sujet.
- Corrélations : structure–`log_rms` −0,181839 (calibration),
  +0,035051 (réservé) ; résidu–`log_rms` réservé +0,184185 : la
  résidualisation apprise en calibration ne rend pas le résidu
  orthogonal à l'amplitude chez les sujets réservés. Le gain B−A
  reste le critère gelé, mais « nettoyé de l'amplitude » vaut en
  calibration, pas exactement en réservé.
- Traits seuls en réservé : `spectral_entropy` AUC 0,752647 dépasse à
  lui seul le modèle B (0,683640) ; `band_ratio_gait` 0,593713, les
  quatre autres entre 0,403 et 0,492 en brut. Le modèle C (traits
  directs, gain +0,296324) écrase B : la moyenne de z dirigés dilue
  le trait fort. La construction résidu n'est pas optimale ; elle est
  la construction testée, gelée d'avance, et elle tient sa porte.
- Rotation calibration complète (chaque colonne contrôle à tour de
  rôle, familles amplitude/spectrale/forme un vote, abstention
  premier bord anti-bord, primaire jamais bord) : abstention pour
  6 contrôles sur 7 ; seul le contrôle `zero_cross_rate` rend un
  primaire évaluable, la famille spectrale
  (`log_spectral_centroid+spectral_entropy+band_ratio_gait`).
  Lecture descriptive seulement : les lignes sont des fenêtres
  corrélées dans un sujet, la rotation ne choisit ni score ni modèle.
  Détail dans `resultats.json` et `rotation_*.json`.

## Ce que ça veut dire, et ne veut pas dire

- Veut dire : la même construction « amplitude + résidu de structure »
  tient au critère gelé sur un troisième domaine (activité /
  accélérométrie), après EmoDB (parole, +0,220648, 4 acteurs réservés)
  et PTB-XL (ECG, +0,033580, 1 031 patients réservés). Ici le gain
  ponctuel est plus grand (+0,083015) mais l'effectif indépendant
  réservé est intermédiaire (17 sujets) et l'intervalle bootstrap est
  le plus large des trois lectures. La généralité de la route
  `--apport-structure` comme instrument d'évaluation gardée est
  étendue à ce périmètre nommé, sans modification du monolithe.
- Ne veut pas dire : reconnaissance d'activité en général, autres
  activités/flux (montre, gyroscope non testés), montée contre
  descente, performance chez un sujet donné, référence 4, `T_log`
  loi, régime démontré, prédiction supérieure en général, aucune
  conclusion clinique ni diagnostique. RAVDESS et EEGMMIDB restent
  non tenus : la construction ne tient pas partout.
- Bornes : activités scriptées de 3 minutes ; un seul flux, norme
  seulement (axes et orientation perdus) ; fréquence nominale 20 Hz
  possiblement irrégulière, non rééchantillonnée ; fenêtres corrélées
  dans un sujet (l'AUC poolée compte des fenêtres, l'indépendance est
  au sujet) ; démographie des sujets non fournie ; sujet 1642 sans
  escaliers ; traits artisanaux, score moyen diluant le trait fort.

## Provenance et reproduction

- Source complète : Weiss, G. (2019), WISDM Smartphone and Smartwatch
  Activity and Biometrics Dataset, UCI id 507, DOI 10.24432/C5HK59,
  licence CC BY 4.0, page
  https://archive.ics.uci.edu/dataset/507/wisdm+smartphone+and+smartwatch+activity+and+biometrics+dataset
  Archive téléchargée :
  https://archive.ics.uci.edu/ml/machine-learning-databases/00507/wisdm-dataset.zip
  (309 713 877 octets, SHA-256
  `1cf32e8d3a0ecc101bd299fba22545273dcb7de1c9565e0b7844abdfbc6b1695`,
  486 entrées, 51 fichiers `raw/phone/accel/data_<sujet>_accel_phone.txt`
  utilisés, hachés dans `resultats.json` et par fenêtre dans
  `fenetres.csv`). Archive brute non conservée dans le checkpoint,
  retéléchargeable à la source. Nature des lignes : mesures
  instrumentales réelles, étiquettes d'activité du protocole.
  Détail : `checkpoints/apport_troisieme_terrain/PROVENANCE.md`.
- Runner rejouable :
  `checkpoints/apport_troisieme_terrain/runner.py` (retélécharge,
  recalcule, relance route et rotations). Livrables dans le même
  dossier : protocole gelé + SHA, provenance, `fenetres.csv`
  (1 010 fenêtres), `evaluation.csv` (scores), `evaluation_apport.csv`
  (entrée de la route), `snapshots_calibration.csv`,
  `dictionnaire_colonnes.csv`, `resultats.json`, `rotation_*.json`
  (7), `apport_structure_monolithe.json`, `MANIFEST_SHA256.txt` vérifié.
- Monolithe 2.13.0 SHA-256
  `5bf2c5033cc38e98f9c324c3fd3c585f808ca9c554a5ab958b524691fc9d7c56`
  avant et après le lot : inchangé, aucune intégration dans ce lot.
  Écart runner/route sur le gain : 0,0 exactement.
