# Rapport — question sélections : pourquoi si peu de paires passent en calibration ?

**Verdict d'abord.** Ce n'est pas un paradoxe et ce n'est pas la
reproduction qui est faible : le nombre de sélections mesure la
**queue** de la distribution des proportions opposées en calibration,
alors que la reproduction réservée ne porte que sur les paires déjà
sélectionnées. Vélo (19) et aéroports (15) ont simplement moins de
paires dont la proportion opposée en calibration dépasse 0,75. Deux
facteurs dominants, chiffrés : (1) le minimum de cellules par paire
gelé a changé selon les protocoles (20 MotionSense, 40 WISDM,
60 ensuite), ce qui gonfle les comptes anciens ; (2) à règle égale,
la queue au-dessus de 0,75 est réellement plus mince sur vélo et
aéroports. Aucune porte déplacée, aucun terrain recyclé en PASS,
aucune intégration. Monolithe 2.15.0 et théorie C1–C8 inchangés.
Référence 4, T_log loi, régime et prédiction non démontrés.

Protocole gelé avant analyse : `checkpoints/question_selections/PROTOCOLE_GELE.md`,
SHA-256 `102e621656171c8b867a2e0c8a991b2b61549cfc28665163ed6ad63e302a9b98`.
Validation : les 7 comptes historiques sont reproduits à l'unité
depuis les `cellules.csv` publiés (111, 115, 69, 30, 26, 19, 15).

## La règle, en simple

378 paires d'estimateurs × 4 strates = 1 512 candidates. Une
candidate est sélectionnée si, en calibration seulement, au moins
N_min cellules ont les deux estimateurs réactifs et de signe non
nul, et au moins 75 % de ces cellules sont en signes opposés.
La reproduction réservée (0,83 à 0,90) est calculée **seulement**
sur les candidates sélectionnées : leur proportion opposée pondérée
en calibration vaut déjà 0,85 à 0,89 selon le terrain. Une
reproduction forte avec peu de sélections veut donc dire : peu de
paires sont fortement opposées, mais celles qui le sont en
calibration le restent sur unités neuves.

## Chiffres par terrain

| Terrain | N_min gelé | Sélections | À N_min commun 20 / 40 / 60 | Candidates éligibles (N_min hist.) | q95 proportion_cal | Masse 0,70–0,75 |
|---|---|---|---|---|---|---|
| MotionSense | 20 | 111 | 111 / 71 / 20 | 611 | 0,900 | 27 |
| WISDM | 40 | 115 | 118 / 115 / 100 | 608 | 0,944 | 42 |
| Électricité | 60 | 69 | 75 / 74 / 69 | 665 | 0,835 | 23 |
| Parole | 60 | 30 | 53 / 34 / 30 | 757 | 0,718 | 20 |
| Crypto | 60 | 26 | 26 / 26 / 26 | 501 | 0,753 | 12 |
| Vélo | 60 | 19 | 19 / 19 / 19 | 513 | 0,688 | 4 |
| Aéroports | 60 | 15 | 29 / 18 / 15 | 443 | 0,681 | 1 |

Médiane des proportions_cal des candidates éligibles : 0,43 à 0,50
partout. Tout se joue dans la queue : le 95e percentile vaut 0,94
(WISDM) et 0,90 (MotionSense) contre 0,69 (vélo) et 0,68
(aéroports). À seuil descriptif 0,70 au lieu de 0,75 (pas une porte),
vélo passerait à 23 et aéroports à 16 seulement : ce n'est pas une
falaise juste sous le seuil, la masse 0,70–0,75 y est de 4 et 1
candidate, contre 42 (WISDM) et 27 (MotionSense).

## Facteur 1 — N_min historique différent (H1, tenu)

MotionSense à N_min 60 tomberait de 111 à 20 sélections ; WISDM de
115 à 100 ; parole de 53 (à 20) à 30 (à 60) ; aéroports de 29 (à 20)
à 15 (à 60). Vélo et crypto ne bougent pas (19 et 26 à tout N_min :
leurs cellules sont abondantes). Les comptes anciens ne sont donc
pas comparables bruts aux comptes récents. Le mécanisme est
binomial exact : une candidate de vraie proportion opposée 0,65
passe le seuil 0,75 avec probabilité 0,245 à n = 20 cellules,
0,066 à n = 60, 0,004 à n = 150 ; à vraie proportion 0,70 :
0,416 / 0,244 / 0,089. Peu de cellules = plus de passages par bruit
pour les proportions intermédiaires.

## Facteur 2 — strates effectivement peuplées (H3, tenu)

Sur 4 strates déclarées, 2 sont mortes ou quasi sur la plupart des
terrains : périodicité haute vide sur MotionSense, WISDM, crypto et
vélo (fraction perhaut calibration 0,00 à 0,05) ; périodicité basse
morte sur aéroports (fraction perhaut 0,81) et quasi sur électricité.
Les candidates éligibles au N_min historique ne sont que 443 à 757
sur 1 512. Le plafond de sélections possibles est donc structurellement
réduit, indépendamment du signal.

## Facteurs secondaires

- Réactivité (H4) : médiane par estimateur 0,64 à 0,79 selon le
  terrain, sans lien monotone avec les sélections (vélo 0,644,
  aéroports 0,674, électricité 0,669 pour 69 sélections). Non dominant.
- Hétérogénéité sujets et corrélation (H5/H6) : bootstrap sujets
  calibration (1 000 tirages) — écart-type du compte : vélo ±2,9
  (moyenne 20,2), aéroports ±2,8 (moyenne 15,8), WISDM ±22,0.
  Variance bootstrap 2,6 à 24 fois la variance binomiale naïve :
  les cellules d'un même sujet ne sont pas indépendantes, le compte
  de sélections est lui-même bruité. Vélo à 19 est à moins d'un
  écart-type bootstrap de la porte 20 ; aéroports à 15 en est à
  environ 1,5. Cela ne déplace aucune porte : cela dit que le compte
  est une statistique instable à cette taille de calibration.
- Dispersion entre sujets des proportions opposées (médiane des
  candidates) : 0,23 à 0,31 partout, sans séparer les terrains.

## Ce que ça veut dire, et ne veut pas dire

La porte « ≥ 20 sélections » mélange trois choses : la richesse
réelle de la queue des paires opposées dans le domaine, le N_min
gelé du protocole, et le bruit du compte à taille de calibration
donnée. Elle ne mesure pas la qualité de la reproduction, qui reste
forte partout où elle a été testée (0,83 à 0,90). Échouer cette
porte sur vélo et aéroports ne réfute ni la calibration locale ni
le gain ; la passer sur MotionSense à N_min 20 ne prouve pas un
signal plus riche qu'ailleurs.

Aucune règle nouvelle n'est adoptée ici. Si une règle future est
proposée (par exemple N_min commun déclaré, ou porte sur la
proportion de candidates éligibles sélectionnées plutôt qu'un compte
brut), elle devra être gelée avant, puis testée sur un terrain neuf,
jamais appliquée rétroactivement aux terrains lus.

## Provenance

`cellules.csv` des 7 checkpoints d'origine (MotionSense
`eligibilite_calibration_locale_abstention`, WISDM, électricité,
parole, crypto, vélo, aéroports), dérivés déjà publiés dans les
addenda v2.14.3 à v2.15.3, protocoles gelés et manifestes SHA-256
dans chaque checkpoint. Brut tiers non redistribué. Analyse
descriptive sur terrains déjà lus : aucune porte jugée, aucun PASS.
Script `run_selections.py`, résultats `resultats.json`,
`synthese_terrains.csv` dans `checkpoints/question_selections/`.
