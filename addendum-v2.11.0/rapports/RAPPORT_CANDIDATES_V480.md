# Candidates V4.8.0 — 29 décembre 2026

## Verdict
**Une candidate tenue et intégrée proprement, deux non tenues.**
Direction d_erank/d_pr tenue et intégrée en route opt-in descriptive
`--direction-rang --enable-direction-rang`, monolithe **2.11.0**,
16 006 lignes, SHA-256
`364fff8d07bf1c70125e1ace6c35340e7291a574acfe9beaa647b6fcc08cb138`,
selftest 24/24, verify code 0, régénération modules identique,
équivalence sans flag hors gouvernance sur qualification,
archive section 37 intacte `a17b6068…`. Théorie C1–C8 inchangée
SHA `60717262…`, livrée avec le monolithe.
Bell-peak non tenu, nuls VAR1 non tenus : aucune intégration des deux.
Privé, rien publié.

En simple : la direction du rang lit correctement compression contre
expansion sur les systèmes réservés. Le pic transitoire, calibré pour
ne presque jamais crier sur témoins, devient trop sourd. Les nuls VAR1
crient presque une fois sur deux sur régimes persistants.

## Provenance
- Candidate : upload Zackary
  `workspace/user/files/Tlog_V4_8_0_Universel_Candidate__1.py`,
  SHA-256 `18a532162b77c2615aa4015c85d5338f215f1565358db28cbedb2b2c8b60267f`.
- Base : monolithe propre 2.10.0 SHA `9e542869…465c2` (copie avant
  intégration dans `checkpoints/candidates_v480/`).
- Protocole gelé avant tout calcul :
  `checkpoints/candidates_v480/PROTOCOLE_GELE.md`, SHA-256
  `aa18d806c9a1073a17cbf8e8ce0f143c74f09d7059225af4ff64308ed054ee78`.
  Graines neuves 202701xx, systèmes réservés distincts de l'audit.
- Runner `checkpoints/candidates_v480/run_candidates.py`, résultats
  `resultats.json` (+ par candidate), manifeste SHA-256.
- Incident nommé : un redémarrage machine a tué le premier run bell
  avant tout fichier résultat ; relancé à graines identiques, aucun
  résultat partiel utilisé.

## 1. Bell-peak — NON TENU
Calibration témoins seulement (blanc, AR1 0.6, AR2, GARCH doux,
40 séries) : seuils choisis par la règle gelée bump ≥ 1.5,
amplitude ≥ 4.0, fausses calibration 5 % (seuils d'origine : 10 %).
Test réservé 12 graines/type :
- Fausses témoins réservés poolées **6,25 %** (porte ≤ 7,5 % tenue),
  mais Markov persistant 25 % (3/12) ; AR1 0.9, GARCH fort, mémoire
  longue 0 %.
- Puissance transitoire poolée **30,6 %** (porte ≥ 80 % échouée) :
  burst moyenne 83,3 % (10/12), cloche variance 8,3 % (1/12),
  burst fréquence 0 % (0/12). Même aux seuils d'origine : 12/12,
  4/12, 0/12.
- Durable classé bell 0 % : séparation tenue.
- Zone du pic contient le centre vrai dans **18,2 %** des détectés
  (porte ≥ 80 % échouée) : la fenêtre du pic ne localise pas.
Lecture : calibrer les fausses alertes achète le silence, comme les
blocs longs du régime persistant. Le bell ne lit qu'un burst de
moyenne fort, pas le transitoire en général. Aucune intégration.

## 2. Direction d_erank / d_pr — TENUE, INTÉGRÉE
Nuages p=6, n=600, 6 fenêtres, delta dernier tiers − premier tiers,
6 systèmes réservés × 12 graines, familles jamais moyennées :
- d_erank : signe correct **72/72**, confinement 36/36,
  divergence 36/36.
- d_pr : signe correct **72/72**, confinement 36/36,
  divergence 36/36.
- Deltas médians ±1,94 à ±3,54 selon système, loin de la bande
  neutre 0.15.
Limite nommée : systèmes forts et propres par construction
(chargement/couplage/concentration balayant large) ; systèmes
faibles, bruit d'observation, données réelles et transfert non
démontrés. Le signe est tenu, pas une échelle universelle.
Intégration propre : module `24_direction_rang.py`, réécriture des
formules spectrales publiques, aucun code V4.8.0 copié. Route opt-in
explicite, refus sans opt-in code 2, refus < 3 colonnes, support
< 30 lignes/fenêtre, constante, non-finis, fenêtres hors 3–12.
Sortie : deux familles séparées avec trajectoires, étiquettes
EXPANSION/COMPRESSION/NEUTRE par famille, accord rapporté,
`jamais_moyennees: true`, verdict régime null, prédiction
NON_DEMONTREE. Lien théorie : C1 confinement contre C5
dynamique-complexité en mouvement ; aucun lien démontré avec la
référence 4 ni T_log loi. Théorie C1–C8 non modifiée.

## 3. Nuls VAR1 — NON TENUS
Scan séparation moyenne multivariée p=4, n=800, B=49 nuls/série,
16 graines/type, alerte p < 0,05 :
- VAR1 : fausses poolées **45,8 %** (porte ≤ 7,5 % échouée
  massivement) — Markov persistant 68,8 %, mémoire longue 62,5 %,
  volatilité stochastique 6,3 %. Puissance poolée 50 % : shift
  moyenne 100 %, shift volatilité 0 %.
- Comparateurs : blocs n/4 fausses 4,2 %, puissance 50 % ;
  phases communes fausses 8,3 %, puissance 53,1 %.
Lecture : le VAR1 linéaire ne préserve ni la persistance de régime
ni la mémoire longue ; il sous-estime la variabilité du scan et
crie. Les blocs longs restent meilleurs sur ce banc. VAR1 n'entre
même pas comme témoin dormant. Aucune intégration.

## Ce qui reste ouvert
Bell seulement sous nouveau protocole (lecteur transitoire repensé,
localisation par zone d'abord) ; direction sur systèmes faibles et
réel avant toute lecture plus forte ; nuls régime persistant déjà
connus : silence acheté ou fausses alertes. Référence 4, T_log loi,
régime et prédiction toujours non démontrés.
