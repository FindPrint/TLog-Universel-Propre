# Rapport dev2 privé (2026-12-27)
Original intact SHA f89401dc... début/fin. Copie monolithe
79c2bbc8... -> 26b719621421e2dbcd6442648c010f05e258bb78d2cfe069cab6424e4b3d9ad6,
21126 lignes, section 21. Rien publié.

## Cassure v2 recalibration 34 cellules, 200 reps, 793 s
df spline BIC parmi 4/6/8/12, blocs circulaires longueur
max(5,round(n^(1/3))), décision deltaBIC>10 et p_bloc<0,05.
- Fausses cassures iid none+sigmoid : toutes cellules ≤5 %
  (max sigmoid10 n178 4,5 %, n200 3,5 %, n2000 0 % contre 100 % v1).
  Porte iid TENUE, correction du défaut principal démontrée.
- Puissance marche 1 sigma : n121 65 % (v1 100 %) PORTE ÉCHOUÉE à
  petite taille, n178 86 %, n200 90 %, n2000 100 %. Compromis mesuré :
  spline souple absorbe une partie des marches à petit n.
- AR(1) rho=0,5 : fausses 10 %/12 % n178, 6,5 %/21,5 % n2000
  (v1 18/21/8/40,5 %). Amélioré, porte toujours ÉCHOUÉE en corrélé.
- Charnière pure : 0 % partout, inchangé.
Détail cellule par cellule : checkpoints/calibration_dev2/RESUME.json
contre checkpoints/calibration/RESUME.json.

## Seuils Ising 28 rampes
Scan extrapolé 2,223 biais -0,046 ; centre plateau width90 extrapolé
2,234 biais -0,035 IC [-0,054;-0,014] ; pic chi extrapolé 2,308 biais
+0,039 IC [-0,020;+0,108] contient Tc mais |biais|>0,02. Aucune
définition ne passe les deux portes ; plateau centre meilleur que scan,
chi retardé par la rampe. Binder 2,263-2,268 reste la référence.
chi=L^2(m2-m^2)/T variance intra-bin approx, pic lissé 5 bins.
Détail : checkpoints/seuils_ising_dev2.json.

## Route --private-ancres
C1 saturation/C2 criticité/C3 divergence/C4 null, champs individuels,
médiane/IQR, T_log par ancre C1-C3 seulement, vecteur de tension,
contradictions vs 4 nommées, aucune moyenne globale. Autotest dev2
5/5, autotest dev1 4/4. Exemple Ising bin200 m : tension
d_sat=1,104 d_crit=1,818 d_div=1,500 d_null=0,845, C2/C3 partagées.
