# Erratum au protocole gelé — avant tout résultat (29 déc. 2026)

Le protocole gelé `PROTOCOLE_GELE.md` (SHA-256
`497ec7c640e1c9d248b22a2d30cae83c335d8c597142bdb7758e3e88a32f8642`) est
inchangé. Pendant la première génération, avant qu'aucune cellule ne soit
terminée, aucun checkpoint écrit et aucun résultat calculé, un avertissement
d'overflow a montré que certaines trajectoires de Hénon s'échappent vers
l'infini (diagnostic de validité du générateur seul : 9 échappées sur 120
avec a~U[1,30;1,42], b~U[0,27;0,33], jitter initial N(0;0,05)). Une série
non finie n'est pas le régime gelé et rendrait les estimateurs manquants
par construction.

Correction gelée par cet erratum, avant reprise et avant tout résultat :
pour la classe Hénon seulement, si |x| > 10 ou valeur non finie pendant le
burn ou l'observation, on retire une condition initiale
(0,1;0,1) + jitter N(0;0,05) avec le même flux rng de la trajectoire, au
plus 100 tentatives, jusqu'à trajectoire bornée ; le nombre de tentatives
est consigné dans les paramètres du checkpoint meta. a, b, σ, graines,
toutes les autres paires, estimateurs, représentations, architectures,
seuil, famille primaire et critère de tenue : inchangés. Le régime testé
est donc « Hénon borné », conditionnement nommé ici et dans le rapport.
Le runner assert le SHA-256 de cet erratum en plus de celui du protocole.
