# Dev18 — sélection agnostique des sondes (gelé avant résultats, 2026-12-27)
Question : un score qualité interne remplace-t-il le choix de sondes par domaine ?
Score par colonne, sans nom de domaine : hauteur pic dérivée / médiane,
netteté pic / moyenne voisinage ±10% n, distance au bord normalisée,
stabilité bootstrap par perturbation bruit MAD-diff (30 tirages, graine fixe),
rang du pic contre 50 permutations de la colonne. Composantes plafonnées,
moyenne géométrique. Anti-bord strict : pic hors [15%,85%] exclu.
Estimateur : médiane pondérée des pics par score.
Calibration A : TFIM L=10 + sigmoïde exacte (vérifier formule, aucun réglage après).
Test B jamais vu pour régler : Ising L=20 graines neuves, sigmoïde/marche AR
graines neuves, Kuramoto graines neuves, TFIM L=12, Landau et deux-niveaux
paramètres changés. Comparateurs : scan défaut min_frac 0,08, médiane brute
toutes sondes fournies.
Critères gelés, biais normalisé par étendue x : médiane |biais| <= 0,03 et
RMSE <= 0,06 dans chaque famille (stochastique, lisse), et RMSE agnostique
<= médiane brute dans chaque famille. Intégration seulement si les deux
familles tiennent. Tests hors monolithe, privé, rien publié.
