# Protocole v2 gelé avant nouveaux résultats
Après v1: Ising NON_CONFIRME effectifs (9 lignes A <12), bootstrap 3 trajectoires dégénéré,
prédiction plafond AUC 1,0/1,0 gain 0. Portes inchangées, design corrigé:
- Ising trajectoires par graine (6 A + 6 B par D=2,3,4), évaluation B par (D,graine) ancre exclue,
  bootstrap grappes trajectoires A (100), permutation D B (200).
  Portes piste B: R2_B>0,5, réduction MAE>=30% vs constante, permutation p<0,05, IC95 R largeur<2.
- Prédiction tâche dure graines neuves: AR0,85 vs logistique r3,9 vs sinus bruit0,8 n=200,
  baseline lag1+std, +tension rho/opp, porte gain AUC>=+0,03 hors échantillon.
- Candidate propre: route flot améliorée (trajectoire id, IC95, permutation, R déclaré sans défaut 4,
  support empirique) seulement si pistes tenues; sinon candidate dormante documentée, aucune intégration.
Bug traj id non unique par D corrigé avant résultat v2.
