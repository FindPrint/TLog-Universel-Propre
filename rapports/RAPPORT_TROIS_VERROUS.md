# Trois verrous — 28 décembre 2026

Verdict d'ensemble : **aucun des trois verrous n'est surpassé en l'état. La garde m a raison sur le fond (artefact), la calibration honnête des trois régimes ferme la porte partout (0/66), la prédiction échoue contre les baselines (ECHEC_BASELINE).** Privé, rien publié, monolithe 2.3.0 inchangé (SHA-256 `3d541225e7f79b150254e14d0223440c55221939d2e3508c5aaf49300feab5b6` avant/après). Protocoles gelés et hachés avant résultats dans chaque verrou. Candidat ≠ régime démontré ; référence 4, T_log universel, régime et prédiction restent non démontrés.

En simple : l'instrument refuse proprement, et maintenant on sait pourquoi chaque porte reste fermée. Ce n'est plus un verrou codé en dur, ce sont trois mesures qui disent non, chacune pour une raison nommée et réparable ou falsifiante.

## Verrou 1 — garde m sur Ising : MIXTE_NON_TRANCHE, fond = artefact
Rapport : `checkpoints/trois_verrous/1_garde_m/RAPPORT.md` (protocole SHA `672b21cd…`, 165 séries, m=2..8, L8–48 ×3 graines, témoins, 9 runs portes).
- Rampe transition : artefact 17/18, d(m) ≈ m point par point, 3/3 de L12 à L48, toutes résolutions. Témoins poolés 48/66, résidus 18/18, blanc/AR 9/9, sigmoïde+bruit 9/9. Permuté 3/18 : l'artefact naît de l'ordre local + bruit.
- Donc la garde a raison de bloquer dimension/seuil-4/T_log sur rampe ordonnée. Clause de rétrogradation gelée déclenchée (TwoNN pathologique sur tendance lisse, logique OU) → verdict formel MIXTE.
- Deux défauts de garde démontrés : TwoNN seul sur lisse ; échappatoire par le haut quand le bruit baisse (S=64, pente 1,39, alerte gardée alors que d suit m).
- Portes Ising seuils cascade 2,204/2,284/2,324 vs Tc 2,269 post-hoc, p Holm 0,03 ×3 nuls ; abstention 9/9 ; prédiction 0/9 ; T_log 0/9. Point dur : sigmoïde+bruit rejette les 3 nuls, seule la garde la bloque — découpler sans protection laisserait passer les rampes lisses.
- Proposition non appliquée : découpler garde m (dimension/seuil-4/T_log seulement) du candidat transition, réparer la garde, retester gelé graines neuves avec témoins sigmoïde/rampes sans transition.

## Verrou 2 — calibration élargie : porte fermée partout, 0/66
Rapport : `checkpoints/trois_verrous/2_calibration/RAPPORT.md` (A 99 séries 6 familles ×3 régimes, B neuf 78 séries, n_null=99, plancher Holm 0,03).
- Candidat correct 0/66 (saturation 0/22, transition 0/22, surge 0/22), abstention 66/66, témoins 12/12 abstention, aucun faux candidat. Prédiction supérieure 0/78. T_log évalué 6/78, non démontré 72/78.
- Cause mesurée : bandes q05–q95 des trois régimes apprises honnêtement sur A se recouvrent presque partout ; 1 vote médian, il en faut 3 ; votes insuffisants 70/78, garde m 44/78, anti-bord 28/78. Le 6/12 précédent tenait en partie à des bandes posées par construction.
- Ce qui sépare : rejet Holm transition 21/22 vs témoins 0/12 — la cascade lit la cassure, les votes d'ancres ferment la porte. C1 sépare saturation/surge, C2/C3/C5/C6 quasi identiques entre régimes.
- Limites : étiquettes surge/logistique souvent non confirmées, porte structurellement défavorable saturation/surge, TFIM déterministe, multiplicité 78 runs non corrigée.

## Verrou 3 — prédiction : ECHEC_BASELINE
Rapport : `checkpoints/trois_verrous/3_prediction/RAPPORT.md` (protocole SHA `3d99e039…`, A 4 000 origines, B neuf 8 000 origines, 2 157 événements, walk-forward causal W=200 H=75).
- Composite rang C2/C4/C6 anti-orienté dès A (AUC brute 0,275), réduit à probabilité constante. Brier B candidat 0,1972 vs persistance 0,1776, AR1 0,1892, tendance 0,1927 ; IC95 différences entièrement >0. AUC 0,500 vs 0,716/0,697/0,636 ; rappel 0.
- Aucune méthode ne démontre une alarme intra-série au rappel exigé ; AUC baselines surtout entre familles. Orientation C4− héritée opposée au ralentissement classique : explication candidate, aucun retournement appliqué sans nouveau protocole gelé.
- Anti-fuite vérifiée 8/8, équivalence composite écart 0,0, monolithe inchangé.

## Ce que ça veut dire pour la théorie
- Saturation/transition/surge comme bandes d'ancres C1–C6 apprises : non séparables en l'état. La cassure (cascade+nuls) sépare, les votes non.
- d(m) sur série ordonnée bruitée = artefact de reconstruction, pas une dimension : seuil 4 et T_log ne peuvent pas s'y appuyer.
- Rang ≠ prédiction : le composite hérité est même anti-orienté sur ce banc causal.
- Chemins réparables nommés, rien appliqué : découplage garde/candidat + réparation garde ; votes repensés (C1, cascade) sous nouveau gel ; orientation C4 retestée graines neuves. Chaque chemin exige protocole gelé avant données nouvelles.

## Provenance
100 % synthétique maison, formules/graines/protocoles dans chaque checkpoint, manifestes SHA256 par verrou (213 + 695 fichiers + manifeste prédiction), scripts reproductibles. Aucune donnée externe, aucune conclusion clinique/financière/climatique. Privé, rien publié.
