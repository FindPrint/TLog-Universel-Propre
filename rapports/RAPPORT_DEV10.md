# Dev10 — au-delà du descriptif, synthèse
27 décembre 2026. Privé, rien publié, monolithe intégré inchangé
SHA 3fa71ab8…, original intact, tests hors monolithe, aucune
conclusion clinique. **Prédiction non démontrée : le prospectif
gelé n'est pas tenu, le mot prédiction n'est pas employé.**

## 1. Prospectif gelé — NON TENU
96 runs, graines neuves, règle C4 gelée avant runs. Sensibilité
39/48 = 0,813, lead médian 0,115 de la durée, mais spécificité
13/48 = 0,271, 35 fausses alertes/48. L'alarme sonne avant la
transition et presque partout sans transition : elle lit la dérive
du paramètre, pas le franchissement. Ising inverse : peu de
fausses alertes, alerte souvent à/après Tc.
Rapport : checkpoints/dev10/1_prospectif/RAPPORT_DEV10_1.md

## 2. Intervention causale — paramètre oui, seuil lu non tranché
Bascule 100 % deux directions, 0 % fausse bascule témoin/sham,
4/4 systèmes : causalité du paramètre, connue. Lecture du seuil
3/4 précise, Ising écart +0,131 FAIL. Bras discordant partagé :
Ising suit le côté lu (seuil effectif taille finie probable),
Kuramoto suit majoritairement la théorie. Rien ne teste encore
les champs C1-C8 lisant un seuil depuis une seule série.
Rapport : checkpoints/dev10/2_intervention/RAPPORT_DEV10_2.md

## 3. Utilité vs références — PARTIEL / NON CONCLUANT
48 séries, mêmes règles. Instrument AUC 0,823, détection 7/24,
lead 100 pas, fausses 1/24, coût ~24 000× les références.
CSD AUC 0,748, détection 13/24, lead 400, fausses 5/24.
Moyenne mobile AUC 0,731. Différence instrument-CSD +0,076
IC incluant 0, non établie. Critère détection ≥50 % échoué.
Rapport : checkpoints/dev10/3_utilite/RAPPORT_DEV10_3.md

## 4. Mécanisme — les ancres ne lisent pas chacune leur quantité
Tau lu à l'envers par C2/C5, C3 muette face à tau, proximité du
critique au-delà de tau+variance lue seulement par BoxCounting
(C2) et InformationD1 (C3), Lyapunov sans lecteur transportable
entre domaines, MaxLyapunov vs vrai lambda rho 0,37 seulement.
Sortir du nul C7/C8 lit le ralentissement, pas la proximité du
critique. Confusions nommées DFA/Hurst identité, Katz/lag1 -0,99.
Rapport : checkpoints/dev10/4_mecanisme/RAPPORT_DEV10_4.md

## Verdict d'ensemble
Au-delà du descriptif : pas encore. L'instrument classe mieux
que les références simples et se trompe moins, mais alerte
rarement ou trop souvent selon la règle, coûte très cher, et
ses ancres lisent surtout douceur locale et ralentissement.
Chemin nommé : calibrer le seuil d'alerte sur jeu séparé puis
prospectif sur graines neuves, retirer la composante inversée,
tester la lecture de seuil C1-C8 en design d'intervention,
garder BoxCounting et InformationD1 comme candidats mécanisme.
Référence 4 et T_log toujours non démontrés.
