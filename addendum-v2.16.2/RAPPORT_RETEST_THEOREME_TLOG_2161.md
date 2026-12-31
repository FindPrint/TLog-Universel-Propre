# Rapport retest théorème TLog 2.16.1 + trois pistes + solutions propres
Verdict: noyaux mathématiques vrais sous hypothèses renforcées, logiciel sain,
aucune universalité ni prédiction démontrée. Candidate 2.16.2 préparée, non intégrée,
addendum non publié. Monolithe propre 2.15.0 et théorie inchangés.

En simple: la forme est forcée si on accepte les axiomes, moyenner efface vraiment
des oppositions, et le flot Bernoulli a bien trois bassins. Mais R=4 n'est pas démontré:
sur Ising réel simulé neuf, R appris ≈1,07 et a≈0. La prédiction tension n'a rien gagné.

## Retest
Preuves: régularité D manquante (Hamel), checks code tautologiques A3 mal étiqueté,
support C2 non strict fini (0,988 / 2,008 mesurés), v2 empirique descriptif sur-étiqueté,
v3 analogie Wilson-Fisher, ancre B lue, défaut R=4 contraire agnostique. Détail AUDIT_PREUVES.md.
Logiciel: verify rc0 27 routes sceau vrai; selftest 28/28 (annoncé 26/26, écart comptage);
refus rc2; complet erreurs ≤1,78e-15 RK4 2,47e-9; séparabilité moyenne 0,081 RMS 0,344
perte 0,765 (annoncé 0,0042/0,6927/99,4% autre paire, non reproduit tel quel);
flot R4,001 R2 0,99997 confirmé, leurre R2 −0,661 rejeté, fuite rejetée;
diff 2.15.0→2.16.1 module+gouvernance seulement, ancres/rang identiques hors version/SHA.

## Trois pistes
A IC95/permutation: flot vrai IC95 R [3,982;4,023] largeur 0,041 p=0,0052;
leurre IC95 largeur 890 p=0,69. Discriminant tenu.
B Ising D2,3,4 Tc u=Var bloc, trajectoires graines: R2_B 0,922, réduction MAE 0,894,
p=0,0059, IC95 R [0,585;1,447] largeur 0,862, portes tenues; mais R=1,066 s=0,970 a≈0,
rmse A 0,341. Forme puissance tenue, référence 4 non tenue.
C Note formelle écrite après résultats: NOTE_FORMELLE_THEOREME_TLOG.md.

## Solutions propres
S1 intensivité+support empirique, S2 vecteur tension descriptif, S3 abstention,
S4 mixes locaux (déjà), S5 w signé (déjà): candidates documentées.
Test prédiction neuf: baseline AUC 1,0, +tension 1,0, gain 0 < +0,03, non tenue plafond.
Candidate 2.16.2 (ef4e83c0…, 18519 lignes, sceau a155abb5…): régularité explicite,
avertissement support, statut descriptif, --R déclaré requis sans défaut 4;
verify rc0, sans R rc2, complet --R4 THEOREME_VERIFIE, selftest 28/28.
Théorie livrée ensemble inchangée 60717262…. Intégration seulement sur mot Zackary.
