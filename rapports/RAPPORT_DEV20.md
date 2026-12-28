# Dev20 — familles indépendantes, abstention, aiguillage
Protocole gelé avant résultats : checkpoints/dev20/PROTOCOLE_DEV20.md
SHA-256 7b982546b1ff04db739ee39959fa04e5e7629833417d7e7ceb71b0ae0b743c83
Privé, rien publié.

## Verdict
**TENU aux deux familles au critère gelé. Intégré au monolithe
section 35, route --private-aiguillage.**

Méthode agnostique : familles de flux |corr| > 0,90, un vote par
famille, pic de famille médiane, score cohérence entre familles x
stabilité d'échelle ; abstention si deux groupes cohérents opposés
ou IQR > 0,20 ; aiguillage par ratio bruit médian, seuil 0,0421
calibré calibration A seulement (TFIM L9 + sigmoïde exacte lisse ;
Ising L14 + sigmoïde AR bruité) : bruité -> scan défaut, lisse ->
pics familles, ambigu [seuil/1,5 ; seuil*1,5] -> abstention.
Test B graines/paramètres neufs : Ising L22 x5, sigmoïde AR x10
avec bruit/tendance témoins, Kuramoto x5 ; TFIM L12, Landau 1,9,
deux-niveaux 2,4, sigmoïde 9,5. Critères par famille : couverture
>= 0,70, médiane |biais| réponses <= 0,03, RMSE <= 0,06,
RMSE <= meilleur comparateur.

## Chiffres (biais normalisé)
Stochastique n=20 : scan 0,017 / RMSE 0,032 ; médiane brute
0,057 / 0,086 ; pics familles 0,093 / 0,153 ;
**dev20 couverture 19/20 = 0,95, 0,017 / 0,032.**
Routes : 19 bruité-scan, 1 ambigu abstention (Kuramoto graine
23000, ratio 0,054), 0 lisse. Critères TENUS. Note honnête :
dev20 = scan sur les réponses, son RMSE légèrement sous le scan
complet vient de l'abstention d'un cas ; l'aiguillage ne dégrade
pas le stochastique, il le protège des pics.
Lisse n=4 : scan 0,120 / 0,240 ; brute 0,018 / 0,095 ;
pics familles 0,008 / 0,028 ; **dev20 couverture 4/4,
0,008 / 0,028, 4 routes lisse-pics, 0 abstention.** TENUS.
Estimations lisses : TFIM 0,983 (vrai 1), Landau 1,876 (1,9),
deux-niveaux 2,400 (2,4), sigmoïde 8,622 (9,5, le plus faible).

## Lecture honnête
L'aiguillage sépare les régimes sans nom de domaine : ratios
lisses B 0,0004-0,020, bruités 0,074-0,327, un seul ambigu.
Les familles un vote corrigent la médiane brute en lisse
(0,095 -> 0,028 RMSE) ; en stochastique les pics familles seuls
restent mauvais (0,153), c'est l'aiguillage vers le scan qui
protège. Limites : 4 systèmes lisses, seuil calibré sur
6 systèmes A, Kuramoto Kc approximatif, couverture lisse sans
abstention observée (branche abstention pics non exercée en B),
sigmoïde lisse biais -0,055.
## Intégration
Section 35, route --private-aiguillage [--control COL],
qualification d'abord, anti-bord via grille scan, verdict régime
None, prédiction NON_DEMONTREE. Copie 25 927 -> 26 119 lignes,
SHA 4c7ff9c2..., original V3.2.4 intact. Autotest aiguillage
5/5, anti-bord 15/15, rang 15/15. Exemple Ising bin200 :
route lisse_pics (agrégé lissé, ratio 0,021), une seule famille
m/abs_m/energy/m2/m4, estimation 2,345.
