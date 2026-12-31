# Protocole gelé trois pistes 2.16.2 — 2026-12-30 avant valeurs
Ordre: science (pistes 2,3) avant publication finale, addendum unique cohérent.
## Piste2 prédiction sans plafond
Trajectoires indépendantes AR(1) phi marche aléatoire réfléchie [0,1;0,97], pas N(0,0,01)
par pas, fenêtre 512, label max phi 500 pas futurs >0,92. Train graines 31001..31400,
test neuf 32001..32400. Baseline logistique RMS+lag1. Tension: +lag2,lag5,
ratio diff, perm-entropie m3, rho perte moyenne, opposition signes profil.
Porte: gain AUC test >=+0,03 ET AUC baseline <0,97 (sans plafond). Sinon non tenue.
## Piste3 flot autre observable
Ising D=2,3,4 à Tc (2,269185;4,5115;6,680), L=32,16,8, u=<m_b^2> borné [0,1],
b=1,2,4, graines A 301..308, B neuves 401..408 par D. Calibration Bernoulli A,
évaluation B log u, bootstrap trajectoires A 200, permutation D.
Portes: R2_B>0,5, réduction MAE>=0,30, p<0,05, largeur IC95 R<2,
ET saturation identifiable: borne basse IC95 a >0,01. Sinon forme puissance seulement.
Aucun 4 figé, R appris/déclaré, provenance: simulation propre, graines ci-dessus.
