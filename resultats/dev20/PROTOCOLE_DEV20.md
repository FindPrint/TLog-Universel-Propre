# Dev20 — familles indépendantes, abstention, aiguillage (gelé avant résultats, 2026-12-27)
Go Zackary 22h49. Tests hors monolithe, privé, rien publié.
Intégration seulement si généralise aux deux familles.

## Méthode dev20 (agnostique, aucun nom de domaine)
1. Familles de flux : regroupement glouton par |corr| > 0,90 avec le
   représentant de famille (flux dérivés = un seul vote). Pic de
   famille = médiane des pics membres. Score famille = cohérence
   entre familles (noyau gaussien échelle 0,10) x stabilité
   d'échelle médiane (fenêtres 3,5,9,15), moyenne géométrique.
   Estimation pics = médiane pondérée des pics de famille.
   Anti-bord strict 15-85 %.
2. Abstention (branche pics) : pics de famille groupés par écart
   > 0,10 de l'étendue ; abstention si deux groupes d'au moins
   2 familles chacun séparés de > 0,15, ou IQR des pics de
   famille > 0,20. Abstention comptée, jamais masquée.
3. Aiguillage bruit : ratio par colonne = écart-type robuste des
   différences / écart-type de la série ; médiane sur colonnes.
   Seuil = moyenne géométrique des médianes calibration A lisse
   et bruitée. Bruité -> scan défaut ; lisse -> pics familles
   avec abstention. Ambigu si ratio dans [seuil/1,5 ; seuil*1,5]
   -> abstention.
Calibration A : TFIM L9, sigmoïde exacte 5,5 (lisse) ; Ising L14
2 graines, sigmoïde AR 2 graines (bruité). Aucun réglage après.
Test B graines/paramètres neufs : Ising L22 x5, sigmoïde AR x10
avec bruit/tendance témoins, Kuramoto x5 ; TFIM L12, Landau 1,9,
deux-niveaux 2,4, sigmoïde 9,5.
Comparateurs : scan défaut, médiane brute des pics, pics familles
sans aiguillage ni abstention.
## Critères par famille (stochastique, lisse), biais normalisé
Couverture (réponses / total) >= 0,70 ; médiane |biais| des
réponses <= 0,03 ; RMSE des réponses <= 0,06 ; RMSE dev20 <=
meilleur comparateur de la famille. Tous requis, deux familles.
