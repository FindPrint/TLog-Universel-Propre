# Note formelle — théorème TLog : prouvé, empirique, non démontré
30 décembre 2026. Provenance: apport externe monolithes 2.16.0 (e229967d…) / 2.16.1 (42bcf32d…),
théorie C1–C8 60717262…, retest indépendant protocoles gelés 0ce0857b… et eb5cb4d5…

## Prouvé (sous hypothèses explicites)
1. Unicité axiomatique: F continue en b, additive par composition d'échelles, affine en D
   AVEC régularité en D, nulle en R, normalisée F(e,R+1)=s ⇒ F(b,D)=s(D−R)ln b.
   Sans régularité en D, contre-exemples additifs pathologiques existent.
   Intensivité tau=s(D−R). Support: si estimateur borné strictement hors R, signe figé;
   bornes C2 typiques non strictes en échantillon fini (BoxCounting 0,988, Higuchi 2,008 mesurés).
2. Non-convergence: moyenne scalaire sur k classes, noyau dimension k−1, Pythagore.
   Trianguler n'est pas moyenner, algébriquement exact. Mesure empirique descriptive seulement.
3. Flot local: du/dlnb=s(R−D)u−a u², s>0,a>0,u0>0,b>b0 ⇒ bassins gaussien (D>R),
   logarithmique (D=R), non trivial s(R−D)/a (D<R). R=4 seulement classe phi4 déclarée.

## Empirique mesuré ici
- Logiciel 2.16.1: verify sceau vrai 27 routes, selftest 28/28, refus opt-in rc2,
  ancres/rang identiques à 2.15.0 hors version/SHA, théorie verbatim.
- Flot synthétique Bernoulli: R 4,001, IC95 bootstrap grappes R [3,982;4,023],
  permutation D p=0,0052; leurre rejeté, IC95 R largeur 890, p=0,69; fuite rejetée.
- Ising D=2,3,4 à Tc, u=Var bloc: portes tenues (R2_B 0,922, réduction MAE 0,894,
  permutation p=0,0059, IC95 R [0,585;1,447]) mais R≈1,07 et a≈0: loi de puissance,
  pas référence 4, saturation Bernoulli non identifiée.
- Prédiction tension: AUC baseline 1,0, +tension 1,0, gain 0, porte +0,03 non tenue
  (plafond). Aucune prédiction revendiquée.

## Non démontré
Référence 4 universelle, T_log loi universelle, régime physique, prédiction supérieure,
séparabilité canonique C1–C8, transfert sans recalibration. Candidate 2.16.2 opt-in
(régularité explicite, support empirique, statut descriptif, R déclaré sans défaut)
selftest 28/28, non intégrée au monolithe propre sans mot de Zackary.
