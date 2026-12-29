# Réel difficile groupé — gardes 2.12.0 sur RAVDESS, gain non tenu

29 décembre 2026. Privé, rien publié. Monolithe non modifié.

## Verdict

**Porte de gain NON tenue, gardes tenues, aucune intégration.**
En simple : sur un terrain réel difficile d'un autre domaine que
Boston, Sienne et HAR — la parole émotionnelle actée, acteurs
réservés jamais vus — le score de forme sépare bien en absolu
(AUC 0,771118), mais l'amplitude seule sépare mieux
(AUC 0,906250). Le gain hors échantillon vaut **−0,135132**,
loin sous la porte gelée « gain > 0,03 » : le monolithe dit
honnêtement `PAS_DE_GAIN_HORS_ECHANTILLON` au lieu de vendre le
score. C'est exactement le travail de la garde baseline+groupe,
cette fois sans l'excuse du plafond : la baseline n'était pas
plafonnée (0,906250, marge de 0,093750 sous 1), la marge existait,
le score de forme gelé ne l'a pas prise.

- Monolithe : `monolith/TLog_Universel_Propre.py`,
  `2.12.0-universel-propre-gardes-transversal`, SHA-256
  `fb90a3ecbf41d1dde6a56d255700eb3637d641ed1db569967535d20e64908ffd`,
  inchangé avant/après, `--verify` code 0 après les runs.
- Protocole gelé AVANT téléchargement et résultats, le
  2026-12-29 à 13 h 21 EST :
  `checkpoints/reel_difficile/PROTOCOLE_GELE.md`, SHA-256
  `465af2932b8b0bdf8968d8daab4f125deaf19c8f7a2750a7d0422104b8c15afb`.
  Aucun écart au protocole, aucun réglage après résultats.

## Guide de lecture

- **AUC** : probabilité qu'un fichier label 1 tiré au hasard ait
  un score plus haut qu'un fichier label 0. 0,5 = hasard,
  1 = séparation parfaite. Ce n'est ni une précision, ni une
  probabilité d'émotion réelle.
- **Baseline** : le comparateur simple déclaré avant données, ici
  l'amplitude globale `log_rms`. Un score ne vaut que contre elle.
- **Hors échantillon / réservé** : acteurs 17–24, jamais lus pour
  construire le score (directions, moyennes, écarts-types lus sur
  les acteurs 01–16 seulement).
- **Gain** : AUC score − AUC baseline sur le réservé. Porte gelée :
  strictement > 0,03.
- **Anti-bord** : un axe dont le seuil tombe au bord de la
  distribution n'est jamais choisi comme primaire ; il est
  écarté et nommé `BORD_NON_EVALUABLE`.
- **p intra-groupe** : permutation des étiquettes à l'intérieur de
  chaque acteur réservé (999 tirages) ; il qualifie le gain moyen
  par acteur, conditionnellement à la composition des acteurs.
  Il ne prouve ni régime, ni causalité, ni T_log.

## Provenance (complète dans `checkpoints/reel_difficile/PROVENANCE.md`)

RAVDESS (Livingstone & Russo, PLoS ONE 2018), Zenodo
DOI 10.5281/zenodo.1188976, licence **CC BY-NC-SA 4.0**.
Fichier `Audio_Speech_Actors_01-24.zip` téléchargé après le gel :
208 468 073 octets, 1440 .wav, MD5
`bc696df654c87fed845eb13823edef8a` identique au MD5 annoncé et
gelé, SHA-256
`5d208e01632cc3e5242106fa2af3273e6dc5239fb8143131979ac74c4aa40657`.
Lignes = enregistrements réels d'acteurs ; étiquettes = émotions
actées déclarées par le jeu (mot humain du jeu, pas une mesure
d'état interne). Aucune conclusion clinique, aucun diagnostic.
Universel agnostique : aucun domaine ni constante de domaine dans
le test, traits génériques amplitude/forme/spectral, aucun 4 figé.

## Construction gelée

- Groupe = acteur. Calibration bloc 0 : acteurs 01–16,
  **512 fichiers (256 label 1 / 256 label 0)**. Réservé bloc 1 :
  acteurs 17–24, **256 fichiers (128/128)**. Aucun acteur commun,
  aucun fichier exclu (0 exclusion), effectifs exactement ceux
  attendus au protocole.
- Label 1 = émotions actées 05 (angry) + 06 (fearful) ;
  label 0 = 02 (calm) + 04 (sad). Autres émotions exclues a priori.
- Baseline déclarée : `log_rms`. Attente a priori gelée : AUC
  réservée entre 0,60 et 0,90, non plafond. Observé : calibration
  0,890274 (dans la fourchette), réservé **0,906250** (légèrement
  au-dessus de la fourchette, loin du plafond 0,97 nommé au
  protocole). La marge pour un gain > 0,03 existait donc.
- Score gelé, hors monolithe : moyenne des z dirigés de 6 traits
  de forme calculés sur signal normalisé RMS = 1 (amplitude
  retirée) : `log_spectral_centroid`, `spectral_entropy`,
  `band_ratio_voice`, `hjorth_mobility`, `zero_cross_rate`,
  `log_mean_abs_diff`. Directions calibration toutes +1.
  AUC calibration par trait : centroïde 0,709854 ; entropie
  spectrale 0,744553 ; band_ratio 0,806900 ; mobilité 0,576126 ;
  zero-cross 0,684456 ; log_mean_abs_diff 0,680130.

## Chiffres exacts — évaluation gardée du monolithe

Route `--evaluation-gardee --enable-evaluation-gardee`,
baseline `log_rms`, groupe acteur, gain-min 0,03, n-null 999,
graine 20261229. Qualification avant mesure : 16 groupes
calibration, 8 groupes réservés à deux classes, groupes à cheval
= aucun.

| Lecture | AUC score | AUC baseline | Gain |
|---|---|---|---|
| Calibration (acteurs 01–16, n=512) | 0,764511 | 0,890274 | −0,125763 |
| **Réservé (acteurs 17–24, n=256)** | **0,771118** | **0,906250** | **−0,135132** |

- Statut : **`PAS_DE_GAIN_HORS_ECHANTILLON`** (porte > 0,03 non
  tenue ; il aurait fallu AUC score > 0,936250).
- Nul intra-groupe : gain moyen par acteur réservé **−0,156250**,
  **p = 1,0** (999 permutations). Le score fait moins bien que la
  baseline en moyenne par acteur ; aucun p favorable à rapporter.
- Le déficit n'est pas une surprise du réservé : il était déjà là
  en calibration (−0,125763). Le score de forme transfère
  (0,764511 → 0,771118), la baseline aussi (0,890274 → 0,906250) ;
  c'est l'écart forme-vs-amplitude qui est stable, pas un effondrement.
- Détail descriptif par acteur réservé (n=32 chacun, jamais une
  porte ni un réglage) : gains positifs chez 3 acteurs sur 8
  (17 : +0,011719, AUC 0,882813 vs 0,871094 ; 18 : +0,062500,
  0,921875 vs 0,859375 ; 19 : +0,042969, 0,992188 vs 0,949219),
  négatifs chez 5 (20 : −0,261719 ; 21 : −0,117188 ;
  22 : −0,363281, baseline 1,0 ; 23 : −0,285156 ;
  24 : −0,339844, baseline 1,0). Hétérogénéité réelle entre
  acteurs : le score de forme tient chez certains, s'effondre
  chez d'autres ; l'amplitude, elle, ne descend jamais sous
  0,859375 par acteur.

## Chiffres exacts — rotation anti-bord du monolithe

Entrée calibration seule (512 lignes, 7 traits, sans label, sans
groupe, sans score), chaque trait à tour de rôle en axe de
contrôle, `--politique-primaire abstention`, graine 20261229,
n-boot 50, familles amplitude / spectrale / forme déclarées au
protocole. **7 runs sur 7 : `PRIMAIRE_EVALUABLE`, primaire jamais
au bord.** Le primaire est la famille spectrale dans les 7 runs
(maxsep primaire de 1,639564 à 2,093971 selon le run).

L'anti-bord a réellement travaillé dans 2 runs : un axe
`BORD_NON_EVALUABLE` classé 2e a été rendu non éligible et écarté
du primaire — run contrôle `log_spectral_centroid` : axe
`log_spectral_centroid` maxsep 1,825756 au bord, écarté, primaire
`spectral_entropy+band_ratio_voice` maxsep 1,970800 ; run contrôle
`band_ratio_voice` : axe `log_rms` maxsep 1,436137 au bord,
écarté, primaire `log_spectral_centroid+spectral_entropy`
maxsep 1,639564. Aucun consensus imposé entre axes ; chaque
classement complet est dans les JSON du checkpoint.

## Refus et abstention (gelés, mêmes entrées)

- Sans baseline : **`REFUSE_BASELINE_ABSENTE`**, code 2. Aucun
  score rapporté seul.
- Sans groupe : gain calculé, mais nul en
  **`ABSTENTION_SANS_GROUPE`**, p = null. Aucun p sans groupe.
- Fuite de groupe (moitié des lignes de l'acteur 17 passée en
  bloc 0) : **`REFUSE_FUITE_GROUPE`**, code 2, avant toute mesure
  de gain ; qualification nomme le groupe à cheval [17].

## Ce que ça veut dire, ce que ça ne veut pas dire

- Veut dire : sous ce découpage, cette étiquette et cette baseline
  déclarés, un score de forme simple à 6 traits ne bat pas
  l'amplitude pour séparer ces émotions actées chez des acteurs
  jamais vus ; les trois gardes 2.12.0 (anti-bord, baseline
  obligatoire, qualification groupe) fonctionnent sur réel
  difficile comme sur synthétique et sur HAR.
- Ne veut pas dire : que la forme ne porte rien (AUC 0,771118,
  transfert stable, 3 acteurs sur 8 en gain positif), ni qu'un
  autre score de forme échouerait, ni quoi que ce soit sur les
  émotions réelles des personnes. Émotions actées, deux énoncés,
  24 acteurs d'une seule base : généralisation hors base non
  démontrée, quel qu'ait été le gain.
- Référence 4, T_log loi, régime et prédiction : toujours non
  démontrés ; ce test juge la garde et le gain, pas la théorie.
  Aucune intégration au monolithe, aucune conclusion clinique.

## Fichiers

`checkpoints/reel_difficile/` : `PROTOCOLE_GELE.md` + `.sha256`,
`PROVENANCE.md`, `runner.py`, CSV utilisés (`fenetres.csv`
768 lignes, `evaluation.csv` 768, `snapshots_calibration.csv`
512, `evaluation_fuite.csv` 768), `dictionnaire_colonnes.csv`,
7 JSON de rotation, `evaluation_gardee.json`, `refus_*.json`,
`sans_groupe.json`, `resultats.json`, `MANIFEST_SHA256.txt`
(zip source exclu du manifeste, SHA-256 dans `PROVENANCE.md`).
Durée runner mesurée : 5 min 25 s (7 rotations + évaluations).
Rien publié ; publication seulement sur le mot de Zackary.
