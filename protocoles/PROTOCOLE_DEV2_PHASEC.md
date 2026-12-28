# Dev2 + S70 phase C — protocole (2026-12-27, avant runs)
Correction de Zackary acceptée : les sorties saturation/divergence/
criticité ne sont PAS fondées sur C3 seule. Théorie de Zackary
(fichier TLog_0_ffby.txt, SHA a9cf6880...) :
- C1 saturation d<4 : plancher, structure stable bornée 1-2
  (Higuchi, Katz, Petrosian, Sevcik, BoxCounting, DFA, PermEntropy).
- C2 criticité d≈4 : transition, complexité des interactions
  (CorrelationD2, InformationD1, TwoNN, VisibilityGraph, FisherInfo).
- C3 divergence d>4 : degrés de liberté cachés, potentiel d'explosion
  (LevinaBickel, PCAIntrinsic95, LocalPCA, GraphDimension, MFA, LZ76).
- C4 null : ancre spectrale indépendante, pas un d pour T_log,
  calibration/validation, d_null jugé sur invariance d'échelle,
  monotonie, interprétabilité, robustesse.
Chaque classe est jugée sur SON rôle, pas sur la tâche des autres :
C1 sur saturation/confinement et stabilité du plancher, C2 sur distance
au point critique et convergence d≈4, C3 sur divergence, C4 sur
indépendance et validation. Triangulation sans moyenner, non-convergence
= signal, vecteur de tension (d_sat, d_crit, d_div, d_null).

## Dev2 dans la copie monolithe privée seulement
1. Cassure : pente de référence de souplesse calibrée selon n
   (spline df croissant avec n, choix par BIC entre df 4/6/8/12 avant
   marche/charnière), nuls par blocs circulaires pour bruit corrélé en
   plus de la permutation. Recalibration mêmes 34 cellules, mêmes
   portes : fausses cassures ≤5 % none+sigmoid, puissance marche 1
   sigma ≥80 %. Échec rapporté tel quel.
2. Seuil Ising : définitions candidates centre de plateau width90 et
   pic de susceptibilité, jugées sur les 28 rampes du chantier 2 contre
   Tc et Binder, biais et extrapolation rapportés par définition.
3. Sortie trois ancres + null : route privée rendant par classe
   médiane/dispersion des champs, champs individuels, vecteur de
   tension, T_log par ancre (d-4)ln(n), aucune moyenne globale,
   famille partagée si contradiction forte.
Original intact, copie reste un monolithe, rien publié.

## S70 phase C réserves + rôles des classes
Réserves Chua, Duffing, Mackey-Glass, graines nouvelles, mêmes quatre
mesures + criticité, batterie 29 champs depuis l'original en lecture
seule. Réévaluation atlas+réserves par rôle de classe ci-dessus,
matrice saturation x divergence x criticité, référence 4 : d par classe
vs dimension vraie, signe (d-4) selon n/fenêtre/cadence, dépendance
ln(n) à système fixe. Aucun choix de méthode après lecture des réserves.
