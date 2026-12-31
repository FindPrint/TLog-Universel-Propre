# Rapport trois suites — après 2.16.3 (2026-12-30)
Verdict: suite 1 v primaire à L constant, TOUTES les portes gelées tenues
(première fois pour le flot complet avec saturation identifiable et
permutation atteignable, sur simulations Ising déclarées); suite 2 prédiction
baseline forte NON tenue, gain négatif; suite 3 publication v2.16.3 texte
écart 0, Releases navigateur parent. Aucune intégration nouvelle (route
théorème déjà opt-in en 2.16.2), monolithe 2.16.2 et théorie C1-C8
inchangés, aucun 4 figé: R appris 2,362, pas 4.
Protocole gelé avant valeurs: 55df7af03fd9c700d5ddc458f6cc1d0f6e7afc36147a4753eebc29fa3da160d6.

En simple: quand l'observable est la magnétisation absolue moyenne des blocs
et que la taille linéaire est la même pour toutes les dimensions, le flot
Bernoulli prédit les trajectoires neuves, la dimension compte vraiment
(permutation), et la saturation est mesurable. Quand la baseline voit déjà
le couplage entre canaux, la tension n'ajoute rien en prédiction.

## Suite 1 — v primaire, L=12 constant, D=2,3,4,5
Ising Tc approché déclaré, 300 balayages, graines neuves A701-706 B801-806
par D, b=1,2,3,4, permutation trajectoire 499, bootstrap stratifié 200.
Primaire v=<|m_b|>: R appris 2,362303, s 0,622520, a 0,587524;
R2_B 0,941242 (>0,5), réduction MAE 0,861443 (>=0,30), p=0,002 (<0,05,
0 permutation aussi bonne), IC95 R [1,772605;2,710473] largeur 0,938 (<2),
IC95 a [0,217323;0,881198] borne basse >0,01. Portes 5/5 TENUES.
Secondaire descriptif u=<m_b^2>, aucun verdict: R 1,726351, a 0,132735,
R2_B 0,957748, p=0,002, IC95 a [0,000045;0,546375], saturation non
identifiable sur u, cohérent avec les deux pistes restantes.
Limites: simulations seulement, Tc approché, L=12 petit en D=2, N=L^D varie
avec D par construction, R=2,362 != 4: forme de flot tenue dans ce périmètre
déclaré, référence 4 et universalité non démontrées, aucun réel testé ici.
Incident consigné: redémarrage machine pendant l'analyse du premier run
(suite 2 déjà imprimée, traj écrite, aucun résultat suite 1 lu), relance
identique du même runner/protocole, résultats déterministes reproduits.

## Suite 2 — prédiction, baseline voit le couplage
Train 400 / test neuf 400, positifs 84/76. Baseline forte RMS+lag1+crosscorr
lag0,1,5: AUC 0,870208 (<0,97 sans plafond). +tension sans crosscorr:
AUC 0,869883, gain -0,000325 sous porte +0,03: NON tenue.
Lecture bornée: le trait fort de couplage porte la prédiction; les traits
d'opposition/rho n'ajoutent rien au-delà ici. Prédiction tension toujours
non démontrée, aucune intégration.

## Suite 3 — publication
Addendum v2.16.3 texte publié tête 122014d92d80b30b4c800c7c2ba1ace90c23fdb7,
relecture distante 15/15 écart 0; zip final reconstruit avec README FR/EN
SHA be2589b677bbe89d04ec5b4c8eeecf79e578ee293f95b714e7e63e6011dd09b7
(remplace le zip préparé e7fb2810... sans README addendum, nommé).
Addendum v2.16.4 (cette science) assemblé, texte écart 0 visé, Releases
v2.16.3 et v2.16.4 navigateur parent requises.
Provenance: simulations propres, graines du protocole gelé, aucun brut tiers.
Détail: checkpoints/trois_suites_2163/.
