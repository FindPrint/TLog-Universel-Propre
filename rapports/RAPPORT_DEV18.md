# Dev18 — sélection agnostique des sondes
Protocole gelé avant résultats : checkpoints/dev18/PROTOCOLE_DEV18.md
SHA-256 b3a2b9bedd3c7f109c81bfaf739abf4031cbe81c3f704a4c0b6d721147cb54e6
Tests hors monolithe, privé, rien publié, aucune intégration.

## Verdict
**Non tenu comme généralisation. Le score qualité interne aide en lisse,
dégrade en stochastique. Pas d'intégration dans le monolithe agnostique.**

Score par colonne sans nom de domaine : hauteur, netteté, distance bord,
stabilité bootstrap perturbation, rang contre permutations ; médiane
pondérée, anti-bord strict 15-85%. Calibration A TFIM L10 + sigmoïde
exacte, aucun réglage après. Test B jamais vu : Ising L20 graines neuves,
sigmoïde AR graines neuves avec colonnes bruit/tendance témoins, Kuramoto
graines neuves, TFIM L12, Landau Tc=1,3, deux-niveaux 1,8, sigmoïde 7.
Biais normalisé par étendue x, critères |biais| médian <=0,03,
RMSE <=0,06, RMSE <= médiane brute, dans chaque famille.

## Chiffres
Stochastique n=20 : scan défaut |biais| médian 0,028 RMSE 0,051 ;
médiane brute 0,066 / 0,091 ; agnostique pondérée 0,088 / 0,140.
Critères NON TENUS, pire que les deux comparateurs. Les pics de bruit
sont hauts et nets : le score qualité récompense exactement ce que le
bruit fabrique. Ising L20 agnostique jusqu'à 2,837 contre Tc 2,269.
Lisse n=4 : scan 0,119 / 0,237 ; brute 0,046 / 0,061 ;
agnostique 0,020 / 0,045. Critères TENUS en lisse. TFIM L12 0,983,
Landau 1,230 contre 1,3 (brute 1,109), deux-niveaux 1,512 contre 1,8,
sigmoïde 7,008 contre 7. Sur TFIM les mauvaises sondes E0/gap/log_gap
reçoivent les scores les plus bas, la sélection interne fonctionne là.
Calibration A : agnostique = brute, 0,983 TFIM, 4,988 sigmoïde.

## Lecture honnête
La qualité de pic interne sépare les sondes quand le signal est lisse.
En stochastique, hauteur et netteté sont des propriétés du bruit, pas
de la transition ; il faudrait un score de cohérence entre colonnes ou
de stabilité d'échelle, autre protocole gelé, graines neuves. Le scan
défaut reste le plus robuste en stochastique, comme dev17.
Limites : 4 systèmes lisses seulement, Kuramoto Kc approximatif,
bootstrap par perturbation gaussienne simple, pooling normalisé.
