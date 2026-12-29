# PTB-XL — le gain B − A survit-il à l'ajustement de l'âge ? (sensibilité déclarée)

**Verdict d'abord : le gain survit très affaibli, et son existence au-delà
de l'âge n'est pas établie par cette sensibilité.** Quand l'âge entre
dans les deux modèles comparés (appris en calibration seulement, évalués
sur les 1 031 patients réservés), l'AUC passe de **0,762897**
(amplitude + âge) à **0,771818** (amplitude + âge + résidu de structure),
gain ajusté **+0,008921**, contre **+0,033580** sans ajustement : il ne
reste qu'environ **le quart (26,6 %)** du gain original, et l'intervalle
bootstrap par patient **IC95 [−0,001217 ; +0,018690]** inclut zéro
(96,2 % des tirages positifs). Ceci est une **sensibilité post-hoc
déclarée avant ce calcul** : aucune porte recyclée, aucun PASS/FAIL de
confirmation, aucune conclusion clinique. Le résultat gelé d'origine
(gain +0,033580 > 0,03) reste ce qu'il était au critère gelé ; ce lot
qualifie son interprétation : une grande partie du gain est compatible
avec l'écart d'âge entre les groupes (médiane réservée MI 68 ans contre
NORM 54 ans) et avec la corrélation résidu–âge (+0,262 au réservé).

## En simple

L'AUC mesure, entre 0,5 (hasard) et 1 (séparation parfaite), à quel
point un score classe les enregistrements MI au-dessus des NORM. Dans la
confirmation, ajouter la « forme » du signal (résidu de structure) à sa
« force » (amplitude `log_rms`) améliorait l'AUC de +0,0336 sur des
patients jamais vus. Mais les patients MI sont aussi nettement plus
âgés, et la forme du signal change avec l'âge : une partie de
l'amélioration pouvait donc être l'âge qui parle à travers la forme,
pas la forme elle-même. On a donc refait la comparaison en donnant
l'âge aux deux modèles : le modèle de base devient beaucoup plus fort
(l'âge seul sépare déjà mieux que l'amplitude et la forme réunies
d'origine), et ce que la forme ajoute par-dessus tombe à +0,0089, avec
une incertitude qui inclut « rien du tout ». La forme n'est pas réfutée
— le gain ajusté est positif dans presque tous les tirages et dans
chaque tranche d'âge — mais elle n'est pas démontrée au-delà de l'âge
sur ces données.

## Protocole (déclaré avant tout calcul ajusté)

- Fichier : `checkpoints/ptbxl_age_sensibilite/PROTOCOLE_SENSIBILITE.md`,
  SHA-256 `734e10aca2d618603c5dc4580686bdc6be3d63c0a271550a88aced7a8583ca59`,
  consigné dans `PROTOCOLE_SENSIBILITE.sha256` avant l'écriture du runner.
  Le résultat original était connu : sensibilité post-hoc assumée,
  jamais une nouvelle porte.
- Primaire : logistique L2 λ = 1 (même implémentation que l'origine :
  Newton, pénalité ½λΣβ² hors intercept), calibration seulement
  (folds 1–8, 2 400 enregistrements / 2 284 patients) :
  A_age = [z `log_rms`, z âge, indicateur âge manquant],
  B_age = A_age + [z résidu]. Gain AUC réservé (folds 9–10,
  1 088 / 1 031) B_age − A_age ; bootstrap par patient 2 000 tirages,
  graine 20261230, scores fixes (modèles non ré-appris dans les tirages).
- Âge manquant (vide/non fini/≥ 300) : imputation par la médiane
  calibration (59 ans) + indicateur des deux côtés. Manquants :
  calibration 13/2 400 (MI 7, NORM 6), réservé 7/1 088 (MI 6, NORM 1).
  Standardisation âge : moyenne calibration observée 57,438 ans,
  écart-type 16,254 ans (ddof = 0). `z_baseline`/`z_residu` repris tels
  quels de la construction gelée ; le résidu n'est **pas**
  re-résidualisé sur l'âge (borne nommée).
- Secondaires déclarés, tous rapportés : + sexe des deux côtés ; âge
  seul ; strates d'âge réservées (< 55, 55–69, ≥ 70) gain original
  B − A par strate ; pondération par strate d'âge des scores originaux
  (standardisation directe) ; corrélations âge descriptives.
- Reproduction vérifiée avant interprétation : AUC réservées depuis
  `score_A`/`score_B` = 0,682344 / 0,715924, gain +0,033580, exactes à
  1e-6. Monolithe non modifié : SHA-256
  `5bf2c5033cc38e98f9c324c3fd3c585f808ca9c554a5ab958b524691fc9d7c56`
  avant et après. Runner relancé une seconde fois : `resultats.json`
  et `evaluation_age.csv` bit-identiques.

## Chiffres — primaire

| Modèle (calibration → réservé) | AUC calibration | AUC réservé |
|---|---|---|
| A original (`log_rms` seul) | 0,713290 | 0,682344 |
| B original (A + résidu) | 0,735552 | 0,715924 |
| **A_age** (amplitude + âge) | 0,747590 | **0,762897** |
| **B_age** (A_age + résidu) | 0,758755 | **0,771818** |
| Âge seul (secondaire) | 0,678615 | 0,750364 |

- **Gain ajusté B_age − A_age = +0,008921** (réservé) ; gain calibration
  correspondant +0,011165 (descriptif). Écart au gain original :
  **−0,024659** ; part retenue **26,6 %**.
- Bootstrap par patient (2 000/2 000 valides) : médiane +0,008844,
  **IC95 [−0,001217 ; +0,018690]**, fraction > 0 : **96,2 %**. L'IC
  inclut zéro de justesse : le gain ajusté est probablement positif,
  pas établi au niveau 95 % dans cette sensibilité.
- Coefficients B_age (intercept, z amplitude, z âge, âge manquant,
  z résidu) : −0,026301 ; −0,758245 ; +0,566764 ; +0,108226 ;
  **+0,312236** pour le résidu, contre +0,441157 dans le modèle B
  original sans âge. A_age : −0,033721 ; −0,717763 ; +0,646976 ;
  +0,109245. Le coefficient du résidu diminue mais reste positif quand
  l'âge entre ; celui de l'âge absorbe une part du signal.
- Lecture plafond, à ne pas oublier : A_age (0,762897) est une baseline
  bien plus forte que A (0,682344). Un gain plus petit au-dessus d'une
  baseline plus forte ne se lit pas comme une décomposition causale
  « 73,4 % du gain était l'âge » ; c'est un rapport descriptif entre
  deux comparaisons différentes.

## Chiffres — secondaires déclarés

**Âge seul.** Modèle [z âge, indicateur] : AUC réservée **0,750364**,
IC95 bootstrap [0,719265 ; 0,779161] ; âge brut sur âges observés
réservés (n = 1 081) : AUC 0,751757. L'âge seul sépare donc mieux, sur
ce contraste pur, que A (0,682344) et que B (0,715924) d'origine.
Âges médians [Q1 ; Q3] : calibration MI 63 [55 ; 72], NORM 54 [39 ; 65] ;
réservé MI 68 [59 ; 77], NORM 54 [41 ; 65].

**Âge + sexe.** A_age_sexe AUC réservée 0,754048, B_age_sexe 0,764833,
gain **+0,010785**, IC95 [+0,002582 ; +0,018976], fraction > 0 : 99,45 %.
À lire sans trier : ajouter le sexe (code 0/1 brut, des deux côtés)
dégrade l'AUC réservée des deux modèles par rapport à âge seul
(calibration pourtant meilleure : 0,771424 / 0,777276) — le coefficient
sexe appris en calibration transfère mal ici — et le gain du résidu y
ressort un peu plus grand. Ce secondaire ne remplace pas le primaire.

**Strates d'âge réservées** (âges observés ; 7 manquants hors strates ;
estimations ponctuelles déclarées, pas d'IC par strate) :

| Strate | n | patients | MI / NORM | AUC A orig. | AUC B orig. | gain orig. | gain ajusté |
|---|---|---|---|---|---|---|---|
| < 55 ans | 381 | 369 | 79 / 302 | 0,687820 | 0,716112 | +0,028292 | +0,014377 |
| 55–69 ans | 383 | 360 | 190 / 193 | 0,626289 | 0,634224 | +0,007936 | +0,008836 |
| ≥ 70 ans | 317 | 296 | 214 / 103 | 0,618183 | 0,664141 | +0,045958 | +0,031531 |

Le gain original est positif dans les trois strates mais très
hétérogène : quasi nul à 55–69 ans (+0,007936, strate la plus équilibrée
en classes), fort à ≥ 70 ans (+0,045958) où les NORM sont minoritaires
(103 contre 214 MI) et où l'écart d'âge intra-strate peut encore jouer.
Le gain ajusté par strate reste positif partout (+0,008836 à +0,031531).

**Pondération par strate d'âge** (standardisation directe des scores
originaux : chaque classe ramenée à la même distribution par strate,
n = 1 081 observés, 7 exclus) : AUC pondérée A 0,645008, B 0,670634,
gain pondéré **+0,025627**, IC95 bootstrap par patient
[+0,005808 ; +0,045007], fraction > 0 : 99,3 %. Ce chiffre est plus
grand que le gain ajusté primaire, et l'écart entre méthodes est
lui-même le résultat à retenir : la pondération en 3 strates grossières
laisse subsister les écarts d'âge **dans** chaque strate et ne ré-apprend
pas les coefficients avec l'âge continu ; l'ajustement logistique
continu, lui, donne l'âge en entier aux deux modèles. Les deux lectures
bornent la réponse : le gain n'est pas entièrement un artefact des
grandes tranches d'âge, mais sous ajustement continu il devient petit
et incertain.

**Corrélations avec l'âge** (Pearson, âges observés) : résidu–âge
+0,266 (calibration, n = 2 387), **+0,262** (réservé, n = 1 081) ;
`log_rms`–âge −0,281 (calibration), −0,394 (réservé). Le résidu de
structure porte donc une composante d'âge substantielle, cohérente
entre calibration et réservé : c'est le mécanisme de confusion mesuré,
pas une spéculation.

## Ce que ça veut dire, et ne veut pas dire

- Veut dire : dans ce périmètre nommé (PTB-XL, contraste pur MI/NORM,
  dérivation II, 100 Hz, construction gelée), l'apport du résidu de
  structure au-delà de l'amplitude **ne survit que très affaibli** à
  l'ajustement de l'âge continu : +0,008921 au lieu de +0,033580,
  IC95 incluant zéro. La confirmation d'origine reste tenue à son
  critère gelé, mais la lire comme « la forme apporte +0,034 au-delà de
  l'amplitude » sans nommer l'âge serait trompeur : l'âge seul fait
  0,750 d'AUC et le résidu lui est corrélé à +0,26.
- Ne veut pas dire : que le résidu ne porte rien (gain ajusté positif
  à 96,2 % des tirages, positif dans chaque strate, coefficient
  +0,312 après ajustement, gain pondéré par strate +0,025627) ; ni un
  diagnostic, ni une performance clinique, ni une généralisation à
  d'autres dérivations/populations, ni quoi que ce soit sur la
  référence 4 ou T_log.
- Bornes : sensibilité post-hoc sur les mêmes données que la
  confirmation (elle qualifie, elle ne re-confirme pas) ; ajustement
  logistique linéaire en âge seulement, sans non-linéarité ni
  interaction ; résidu non re-résidualisé sur l'âge à la construction ;
  baseline A_age plus forte (plafond) ; bootstrap à scores fixes ;
  étiquettes SCP du jeu, pas une vérité clinique indépendante ; cas
  mixtes exclus du contraste pur.
- Suite honnête si Zackary veut trancher : un protocole gelé **avant**
  données nouvelles où l'âge (et le sexe) entrent dans la baseline
  déclarée dès le départ, ou une construction du résidu residualisée
  aussi sur l'âge en calibration — jamais un re-test du même réservé
  en cherchant un oui.

## Provenance et reproduction

- Source amont : PTB-XL v1.0.3 (Wagner et al., PhysioNet,
  DOI 10.13026/kfzx-aw45, licence CC BY 4.0), `records100`,
  dérivation II ; provenance complète dans
  `RAPPORT_CONFIRMATION_PTBXL.md` et
  `checkpoints/apport_confirmation_ptbxl/PROVENANCE.md`.
- Entrée de ce lot : `checkpoints/apport_confirmation_ptbxl/fenetres.csv`
  (3 488 enregistrements), SHA-256
  `21fd9657c28c0fd1e817b4b8e8ee63c23b186f71f680baecf057c62aa1e4228e` ;
  nature des lignes : traits dérivés d'ECG réels (mesure instrumentale),
  âge/sexe/étiquettes des métadonnées PTB-XL, scores A/B de la
  construction gelée d'origine. Aucune donnée nouvelle téléchargée.
- Livrables : `checkpoints/ptbxl_age_sensibilite/` — protocole + SHA,
  `runner.py` (autonome ; Python 3.12.3, NumPy 1.26.4 ; relancé,
  sorties bit-identiques), `resultats.json` (tous les chiffres ci-dessus
  et les 2 000 gains bootstrap primaires), `evaluation_age.csv`
  (3 488 lignes, scores originaux et ajustés par enregistrement),
  `dictionnaire_colonnes.csv`, `MANIFEST_SHA256.txt` vérifié par
  `sha256sum -c` (couvre le checkpoint et ce rapport).
- Monolithe : non modifié, SHA-256
  `5bf2c5033cc38e98f9c324c3fd3c585f808ca9c554a5ab958b524691fc9d7c56`
  avant/après (vérifié par le runner et en externe). Privé, rien publié.
