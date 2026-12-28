# Dev17 — généralisation coupure moyenne + pics de dérivée
Protocole gelé avant résultats : checkpoints/dev17/PROTOCOLE_DEV17.md
SHA-256 9cf9288ebfb2676a04685e47baed28c9baae18169e40a8778d52c6a3399eaa2e
Tests hors monolithe, aucune intégration, privé, rien publié.

## Verdict
**Ne généralise pas tel quel. Aucune des deux affirmations n'est tenue
au critère gelé dans notre retest indépendant. Pas d'intégration.**

## A) Ising 2D, min_group_frac=0.15, raffiné, flux peu communs
Rampes Metropolis damier T 1,5-3,5, 200 bins, 5 graines par taille,
flux peu communs = binder, susceptibilité proxy, chaleur proxy, abs_m.
Tc Onsager 2,269185.
- L=24, M2 seuils : 2,128 / 2,369 / 2,229 / 2,329 / 2,299.
  Biais médian +0,030, |biais| médian 0,060, RMSE 0,085.
  Critère |biais médian| <= 0,02 : NON TENU. Le 2,2670 annoncé
  n'est pas reproduit sous ce protocole (graines/rampe différentes,
  écart nommé, pas une réfutation de leur run précis).
- L=16 M2 RMSE 0,114 contre M1 défaut 0,040. L=32 M2 RMSE 0,093
  contre M1 0,039. M2 dégrade la robustesse aux deux autres tailles.
- Famille stochastique entière (40 lectures) : M1 |biais| médian
  0,050 RMSE 0,124 ; M2 0,078 RMSE 0,354. Sigmoïde AR : M2 RMSE
  0,674 contre M1 0,080, le flux dérivée bruitée détruit la lecture.
  Kuramoto seul favorable à M2 (RMSE 0,257 contre 0,317).

## B) TFIM 1D, médiane des pics de dérivée
Diagonalisation exacte L=10/12, h 0-2, 121 points, hc=1.
- M3 flux communs : 1,100 aux deux tailles, biais +0,100, pire que
  M1 (1,108/1,092) à peine, critère [0,95;1,05] NON TENU.
- Médiane pics toutes sondes incluses : 0,983 aux deux tailles,
  dans l'intervalle annoncé 0,9909-1,0121 à 0,008 près. Signal réel
  mais dépendant du choix des sondes : renyi2_half pic 1,033,
  zz_long 0,983, mz2 0,983, mx 0,933/0,950 ; log_gap_ratio pic 0,300
  (mauvais), E0 et gap 1,683 (mauvais). La médiane sauve parce que
  5 sondes sur 9 sont bonnes, pas parce que chaque sonde l'est.
- Généralisation lisse : sigmoïde exacte M3 excellent (-0,013),
  Landau M3 catastrophique (-0,409), deux niveaux +0,366.
  Famille lisse M3 RMSE 0,253 contre M1 0,198.

## Lecture honnête
La coupure moyenne défaut reste la plus robuste en stochastique.
0,15 + raffiné + flux peu communs peut donner un très bon chiffre
sur un run, il ne tient pas en graines ni en tailles ici.
La médiane de pics avec sondes critiques choisies fonctionne sur
TFIM, échoue ailleurs : c'est un réglage de domaine, le monolithe
agnostique ne doit pas l'adopter sans sélection de sondes validée
par domaine, hors monolithe.
Limites : rampes courtes (30 sweeps/bin), 5 graines, pooling
d'unités différentes dans le résumé famille (détail par système
ci-dessus fait foi), Kuramoto Kc approximatif.
