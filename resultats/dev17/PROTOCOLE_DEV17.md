# Dev17 — généralisation coupure moyenne + pics de dérivée (gelé avant résultats, 2026-12-27 22h35)
Affirmations à retester, aucune acceptation sans mesure :
A) Ising 2D stochastique bruité : coupure de moyenne, min_group_frac=0.15,
   fenêtre/grille raffinée, flux peu communs, seuil 2.2670 à L=24 vs Tc=2.269185.
B) TFIM 1D lisse/exact : médiane des pics de dérivée individuels élimine le
   biais asymétrique, 0.9909-1.0121 vs hc=1, sondes log_gap_ratio,
   renyi2_half, zz_long complémentaires.
Monolithe agnostique : tester généralisation avant toute intégration.
## Systèmes
Stochastiques bruités, vérité connue : Ising 2D L=16/24/32 rampes
Metropolis damier, 5 graines, Tc Onsager ; Kuramoto Kc mesuré R ;
branchement m=1 ; sigmoïde+ bruit iid/AR seuil connu ; marche+AR.
Lisses/exacts : TFIM 1D diagonalisation exacte L=10/12, h 0-2 121 pts,
hc=1, flux E0,gap,log_gap_ratio,mx,mz2,binder,renyi2_half,zz_long ;
sigmoïde exacte ; champ moyen Landau Tc=1 ; système 2 niveaux.
## Méthodes comparées, mêmes données
M1 scan coupure moyenne Cohen-d maxsep multi-flux, min_group_frac=0.08 défaut.
M2 idem min_group_frac=0.15, grille raffinée centrée seuil M2 uniforme,
   flux peu communs (Ising: binder, susceptibilité proxy, chaleur proxy,
   abs_m ; autres: flux dérivés nommés au script avant résultats).
M3 médiane des pics |dérivée| individuels par flux.
M4 couplage scan M1 + médiane pics M3 (moyenne des deux lectures).
## Anti-bord strict
Seuil rapporté seulement si fraction dans [0.15,0.85] et groupes >=15 ;
sinon BORD_NON_EVALUABLE compté échec, jamais remplacé.
## Critères gelés
Généralise si, par famille stochastique et lisse séparément :
biais médian absolu méthode revendiquée < comparateur défaut,
et RMSE inférieur, et >=70% lectures évaluables.
A tenu si Ising L24 M2 biais médian <=0.02.
B tenu si TFIM M3 lectures dans [0.95,1.05] et biais < M1.
Coût temps mesuré. Aucune intégration avant verdict, tests hors monolithe.
