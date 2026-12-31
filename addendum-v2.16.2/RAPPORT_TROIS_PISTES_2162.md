# Rapport trois pistes après retest théorème — 2.16.2
Verdict: candidate 2.16.2 intégrée opt-in, prédiction non tenue sans plafond,
saturation du flot identifiable sur observable bornée mais porte permutation
non tenue par conception. Aucune universalité, référence 4, régime ni prédiction démontrés.
Ordre: science pistes 2-3 avant publication, addendum unique v2.16.2 cohérent.

En simple: l'outil gagne la route théorème gardée (--R déclaré requis, aucun 4 figé),
la tension ne prédit pas mieux que lag1+RMS ici, et <m_b^2> montre une vraie saturation
a>0 sans prouver le flot complet.

## Piste 1 intégration
Monolithe 2.16.2, 18499 lignes, SHA-256 c0602ed7073664f5644068a5bc08fa7b1ccde97979b4764accc807b7a8122796,
sceau 6faf8591…, verify PROPRE_VERIFIE 27 routes, selftest 28/28, sans --R rc2,
--R 2,5 THEOREME_VERIFIE. Théorie C1-C8 inchangée 60717262… livrée ensemble.
Module 28_theoreme_tlog.py ajouté, régénération build_propre.

## Piste 2 prédiction sans plafond (protocole gelé 98b57dad…)
AR phi dérivant, train 400 / test neuf 400, positifs 106/117.
AUC baseline RMS+lag1 0,893963 (<0,97 sans plafond), +tension 0,896167,
gain +0,002205 sous porte +0,03: NON TENUE.

## Piste 3 flot observable bornée u=<m_b^2> (même protocole gelé)
Ising D2,3,4 Tc, graines A301-308 B401-408. R appris 2,430609, s 1,242419,
a 1,121360, IC95 a [0,428770;2,097229] borne basse >0,01: saturation identifiable.
R2_B 0,890049, réduction MAE 0,841464, IC95 R [1,927757;2,895720] largeur 0,968.
Permutation exacte D: seulement 6 permutations, p minimal 1/6=0,166667,
porte p<0,05 impossible par conception: NON TENUE, nommée, porte non déplacée.
Lecture: forme avec saturation compatible, flot complet non démontré, R≠4.
Provenance: simulations propres graines du protocole, aucun brut tiers.
