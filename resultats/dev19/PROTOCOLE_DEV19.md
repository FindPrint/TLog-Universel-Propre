# Dev19 — cohérence entre colonnes et stabilité d'échelle (gelé avant résultats, 2026-12-27)
Question : remplacer la qualité de pic dev18 par cohérence + stabilité
rend-il la sélection des sondes agnostique dans les deux familles ?
Score par colonne, sans nom de domaine, anti-bord strict pics dans [15%,85%] :
- pic de base : dérivée absolue, lissage fenêtre 5 (comme dev18).
- cohérence : moyenne sur les autres colonnes de exp(-(d/0,10)^2),
  d = distance entre pics de base normalisée par l'étendue x.
- stabilité d'échelle : pics aux fenêtres de lissage 3,5,9,15 ;
  score exp(-IQR(positions normalisées)/0,05).
- score dev19 = moyenne géométrique(cohérence, stabilité).
Estimateur : médiane pondérée des pics de base par score dev19.
Comparateurs : scan défaut min_frac 0,08 ; médiane brute des pics ;
qualité dev18 recalculée telle quelle (hauteur, netteté, bord,
stabilité bootstrap, rang permutations, médiane pondérée).
Calibration A, vérification formule seulement, aucun réglage après :
TFIM L=11 et sigmoïde exacte centre 6.
Test B graines/paramètres neufs : Ising L=18 graines 15000-15004,
sigmoïde AR graines 16000-16009 avec bruit/tendance témoins,
Kuramoto graines 17000-17004 ; TFIM L=12, Landau Tc=1,6,
deux-niveaux 2,1, sigmoïde exacte centre 8,5.
Critères gelés, biais normalisé par étendue x, chaque famille
(stochastique, lisse) : médiane |biais| <= 0,03, RMSE <= 0,06,
RMSE dev19 <= médiane brute. Intégration seulement si les deux
familles tiennent. Tests hors monolithe, privé, rien publié.
