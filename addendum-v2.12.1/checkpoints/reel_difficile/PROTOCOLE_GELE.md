# Protocole gelé — Science 1, réel difficile groupé (2026-12-29)

Gelé le 2026-12-29 à 13 h 21 EST (America/Toronto), AVANT tout
téléchargement du jeu et avant tout résultat. Aucun réglage après
lecture des résultats ; tout écart sera nommé erratum, jamais
silencieux. Privé, rien publié. Monolithe non modifié :
`monolith/TLog_Universel_Propre.py`, version
`2.12.0-universel-propre-gardes-transversal`, SHA-256
`fb90a3ecbf41d1dde6a56d255700eb3637d641ed1db569967535d20e64908ffd`
(vérifié avant gel). Universel agnostique : aucun domaine, aucune
constante de domaine, aucun 4 figé dans le test ; les noms de
colonnes sont des traits génériques amplitude/forme/spectral.
Aucune conclusion clinique, aucun diagnostic, aucune prédiction
revendiquée.

## Question

Sur un jeu réel groupé d'un autre domaine que Boston (CHB-MIT),
Sienne et HAR (smartphone) — trois terrains déjà utilisés, non
recyclés — un score de forme simple, construit hors monolithe et
gelé ici, bat-il hors échantillon, sur des groupes réservés
disjoints jamais vus, une baseline simple d'amplitude déclarée,
avec un gain d'AUC strictement supérieur à 0,03, sous les gardes
du monolithe 2.12.0 (rotation anti-bord + évaluation gardée
baseline+groupe) ?

## Jeu, provenance, licence (déclarés avant téléchargement)

- Jeu : RAVDESS, parole émotionnelle actée (audio seul, parole).
  Livingstone & Russo (2018), « The Ryerson Audio-Visual Database
  of Emotional Speech and Song (RAVDESS) », PLoS ONE 13(5):
  e0196391. Dépôt Zenodo, DOI 10.5281/zenodo.1188976,
  https://zenodo.org/record/1188976
- Fichier visé : `Audio_Speech_Actors_01-24.zip` (1440 fichiers
  annoncés : 60 essais × 24 acteurs ; audio 16 bit, 48 kHz, .wav).
  MD5 annoncé par la page Zenodo avant téléchargement :
  `bc696df654c87fed845eb13823edef8a`. Le SHA-256 du zip téléchargé
  sera calculé et rapporté ; écart MD5 = arrêt et rapport, pas de
  substitution de source.
- Licence : Creative Commons Attribution-NonCommercial-ShareAlike
  4.0 International (CC BY-NC-SA 4.0). Usage ici : recherche
  privée non commerciale, attribution ci-dessus, aucune
  republication des fichiers audio ; seuls des traits agrégés par
  fichier (CSV) et le rapport sont produits localement.
- Nature des lignes : enregistrements vocaux réels d'acteurs
  professionnels (mesure instrumentale audio), étiquettes =
  émotion actée déclarée par le protocole du jeu (mot humain du
  jeu, pas une mesure d'état interne). Aucune interprétation
  clinique ou psychologique des personnes.

## Groupes, découpage, étiquette (gelés)

- Groupe = acteur (01 à 24 ; impairs hommes, pairs femmes selon le
  jeu). Calibration (bloc 0) : acteurs 01–16. Réservé hors
  échantillon (bloc 1) : acteurs 17–24. Aucun acteur commun ;
  aucun réglage, aucune direction, aucune moyenne ne lit le bloc 1.
- Étiquette binaire gelée, contraste d'activation (arousal) actée :
  label 1 = émotions 05 (angry) et 06 (fearful) ;
  label 0 = émotions 02 (calm) et 04 (sad).
  Émotions 01, 03, 07, 08 exclues a priori (neutre, valence
  positive, dégoût, surprise : contraste moins propre). Toutes
  intensités (01, 02), énoncés (01, 02), répétitions (01, 02)
  gardés.
- Effectifs attendus si le jeu est complet : 8 fichiers par
  émotion et par acteur, donc 32 fichiers par acteur,
  calibration 512 (256/256), réservé 256 (128/128). Fichier
  manquant, illisible ou non fini : exclu, compté et nommé, sans
  remplacement ni rééquilibrage.

## Traits (gelés, formules exactes)

Signal x : échantillons .wav entiers divisés par 32768, canal
unique (si multicanal : moyenne des canaux, nommé), fichier
entier, aucun rognage, aucun filtrage.

- Baseline simple déclarée : `log_rms = log(sqrt(mean(x^2)))`
  (amplitude globale). Attente a priori, écrite avant données :
  baseline non plafond, AUC réservée attendue entre 0,60 et 0,90,
  parce que l'intensité vocale se recouvre entre acteurs,
  intensités actées et énoncés ; la marge pour un gain > 0,03
  existe donc a priori, contrairement au plafond HAR
  (baseline 0,998552). Si la baseline réservée dépasse 0,97, le
  plafond sera nommé comme tel et la porte restera inchangée.
- Traits de forme, calculés sur y = x / rms(x) (amplitude globale
  retirée, donc aucun trait de score ne contient la baseline) :
  1. `log_spectral_centroid` : y décentré, fenêtre de Hann,
     spectre de puissance rFFT, bins f >= 20 Hz,
     centroïde = somme(f·P)/somme(P), log.
  2. `spectral_entropy` : p = P/somme(P) sur les mêmes bins,
     -somme(p·log(p+1e-12)) / log(nombre de bins).
  3. `band_ratio_voice` : puissance 300–3400 Hz / puissance
     20–12000 Hz (mêmes P).
  4. `hjorth_mobility` : sqrt(var(diff(y)) / var(y)).
  5. `zero_cross_rate` : fraction de changements de signe de
     y - mean(y) entre échantillons voisins.
  6. `log_mean_abs_diff` : log(mean(|diff(y)|)).

## Score (gelé, hors monolithe)

Score = moyenne des z dirigés des 6 traits de forme :
z = direction · (trait - moyenne_calibration) / écart-type
calibration (ddof=0), direction = +1 si AUC calibration du trait
>= 0,5, sinon -1. Directions, moyennes et écarts-types lus sur la
calibration seulement. Aucune pondération apprise, aucun modèle.

## Gardes du monolithe (gelées)

1. Rotation anti-bord : entrée `snapshots_calibration.csv`
   (calibration seulement, 7 colonnes traits, aucun label, aucun
   groupe, aucun score ; ordre déterministe acteur, émotion,
   intensité, énoncé, répétition). Chaque trait à tour de rôle en
   axe de contrôle : `--rotation --politique-primaire abstention
   --seed 20261229 --n-null 0 --n-boot 50`, familles déclarées
   [["log_rms"],
    ["log_spectral_centroid","spectral_entropy","band_ratio_voice"],
    ["hjorth_mobility","zero_cross_rate","log_mean_abs_diff"]].
   Porte anti-bord : la sélection primaire n'est jamais un axe
   `BORD_NON_EVALUABLE` ; abstention si le premier axe classé est
   au bord. Chaque run rapporté (primaire, statut, maxsep
   familles), aucun consensus imposé entre axes.
2. Évaluation gardée : entrée `evaluation.csv`
   (score, log_rms, label, groupe, bloc), route
   `--evaluation-gardee --enable-evaluation-gardee
   --score score --baseline log_rms --label label
   --groupe groupe --bloc bloc --gain-min 0.03
   --n-null 999 --seed 20261229`.
   Porte principale : gain AUC hors échantillon
   (score - baseline, directions calibration) strictement
   > 0,03 sur les acteurs réservés. Sinon
   `PAS_DE_GAIN_HORS_ECHANTILLON` honnête : garde tenue, signal
   non tenu sur ce terrain. Nul intra-groupe du monolithe
   rapporté avec sa portée conditionnelle ; il ne prouve ni
   régime, ni causalité, ni T_log.
3. Refus/abstentions testés, mêmes entrées : sans baseline
   (refus attendu), sans groupe (abstention de p attendue),
   fuite de groupe (moitié des lignes d'un acteur réservé passée
   en bloc 0 dans un CSV séparé : refus attendu avant mesure).

## Livrables gelés

`RAPPORT_REEL_DIFFICILE.md` à la racine du workspace ;
`checkpoints/reel_difficile/` : ce protocole et son SHA-256,
runner, CSV utilisés (`fenetres.csv`, `evaluation.csv`,
`snapshots_calibration.csv`, `evaluation_fuite.csv`),
`dictionnaire_colonnes.csv`, sorties JSON des rotations et de
l'évaluation gardée et des refus, `resultats.json`,
`PROVENANCE.md`, manifeste SHA-256 des fichiers du checkpoint
(hors zip audio source, dont le SHA-256 est rapporté ; le zip
source n'est ni modifié ni republié). Chiffres exacts rapportés :
effectifs, acteurs, directions, AUC calibration et réservée
score/baseline, gain, p intra-groupe, primaires de rotation,
statuts de refus, hachages.

## Limites écrites avant résultats

Émotions actées, deux énoncés seulement, 24 acteurs d'une même
base : généralisation hors base non démontrée par ce test, quel
que soit le gain. Score de forme artisanal gelé, pas un estimateur
C1–C8 ; ce test juge la garde baseline+groupe et le gain hors
échantillon sur terrain difficile, pas la référence 4, pas T_log
loi, pas un régime, pas une prédiction. Un gain tenu ici ne vaut
que sous ce découpage, cette baseline et cette étiquette déclarés.
