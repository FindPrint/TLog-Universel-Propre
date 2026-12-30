# Rapport — calibration locale des mixes, confirmation WISDM 25/26

**Verdict: éligibilité tenue (calibration 23/25, réservés 26/26);
proportion de signes opposés forte sur sujets neufs
(10 226/12 212 = 0,837), mais gain contre hors strate
+0,019, sous la porte gelée +0,03 : confirmation NON tenue
au protocole gelé, aucune intégration, monolithe 2.14.0 et
théorie C1-C8 inchangés.**

En simple: les paires choisies sur 25 sujets WISDM se
reproduisent très bien sur 26 autres sujets jamais vus
(0,837, par sujet 0,704 à 0,914). Mais les mêmes paires,
sans tenir compte de la strate de conditions, donnent déjà
0,818 : le conditionnement par strate n'ajoute que +0,019
ici, moins que les +0,03 exigés avant de voir les résultats.
La porte ne se déplace pas après coup. Donc : la calibration
locale reproduit fort dans un second domaine nommé, mais la
confirmation complète, telle que gelée, n'est pas tenue, et
aucune route n'entre dans le monolithe.

Protocole gelé avant téléchargement/calcul
`77907d30dd97b12c7d1ee9108322d1081fc2b540ca380fc49776817c3432aa91`.
Terrain WISDM (Weiss, Fordham WISDM Lab, 2019; UCI Machine
Learning Repository dataset 507; DOI 10.24432/C5HK59;
licence CC BY 4.0), téléphone en poche, accéléromètre 20 Hz
nominal, assis (code D) -> jogging (code B), magnitude 3 axes.
Calibration sujets 1600-1624, réservés neufs 1625-1650,
2 352 batteries, aucune moyenne de valeurs d'estimateurs.
Archive officielle `wisdm-dataset.zip`, 309 713 877 octets,
SHA-256
`1cf32e8d3a0ecc101bd299fba22545273dcb7de1c9565e0b7844abdfbc6b1695`,
brut non redistribué, dérivés agrégés seulement.

## 1 — Porte d'éligibilité, avant tout mix: tenue
Éligibilité sur longueurs/finitude seulement, avant toute
batterie: calibration 23/25 (porte >= 21/25), réservés
26/26 (porte >= 22/26). Sujets calibration exclus: 1609 et
1616, aucun essai jogging (code B) dans leur fichier
téléphone-accéléromètre; assis présent (3 577 et 3 574
échantillons). Contrairement à USC-HAD (calibration 0/7),
ce terrain pouvait confirmer ou réfuter.

## 2 — Calibration locale des mixes, domaine nommé
Sélection sur les 23 sujets calibration éligibles seulement
(>= 40 cellules évaluables, >= 75 % de signes opposés en
calibration): 115 paires x strates sélectionnées, toutes en
périodicité basse. Test unique sur les 26 sujets réservés
neufs: 10 226/12 212 = 0,837 (porte 0,60 tenue);
26 sujets évaluables (porte >= 18); 12 212 cellules-paires
(porte >= 200); par sujet 0,704 à 0,914; bruit nul 0,851
(4 524/5 313), bruit positif 0,826 (5 702/6 899).
Hors strate, mêmes paires: 0,818 (24 523 cellules-paires).
Gain +0,019, porte +0,03 NON tenue.

Lecture bornée: après MotionSense (0,829, gain +0,056),
WISDM montre encore une reproduction forte des paires
calibrées localement sur sujets neufs du même domaine
nommé (0,837). Ce qui n'est pas confirmé ici, c'est
l'apport du conditionnement par strate au niveau gelé :
dans ce domaine, les paires opposées le sont presque autant
hors strate. Ni motif universel figé, ni transfert sans
recalibration, ni régime, prédiction, causalité, clinique,
référence 4 / T_log loi ne sont démontrés. Même famille de
geste que MotionSense (téléphone en poche, assis ->
jogging), appareil, taux (20 Hz contre 50 Hz) et population
différents : second domaine nommé, pas une autre nature.

## Intégration et limites
Intégration exigeait éligibilité ET porte de confirmation
complète : gain non tenu, donc aucune intégration, aucune
route ajoutée, pas de monolithe 2.15.0. Suite honnête si
Zackary veut continuer : décider d'avance, sous nouveau
protocole gelé, si la porte de gain contre hors strate est
la bonne exigence pour une route descriptive, ou tester un
domaine d'une autre nature ; jamais relâcher la porte après
lecture sur le même terrain. Limites: activités scriptées,
un capteur/position, bruit ajouté expérimental, cellules
corrélées par sujet, 2 réplicats, taux réel variable
possible (polling), 2 sujets calibration sans jogging.

Provenance: checkpoints/calibration_locale_wisdm/
PROVENANCE.md; records.csv 2 352 batteries, cellules.csv,
resultats.json, manifeste vérifié.
