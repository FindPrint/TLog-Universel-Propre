# Erratum 2 au protocole gelé — avant tout résultat (29 déc. 2026)

Remplace la correction de l'erratum 1 (`ERRATUM_GELE.md`, SHA-256
`485cebc9e24f648f547ad7fdf23a00787fb2771e82eef3e903fb1b10c5dd6627`),
toujours avant qu'aucune cellule ne soit terminée, aucun checkpoint écrit
et aucun résultat d'estimateur calculé. Diagnostic de validité du seul
générateur Hénon : le retirage de condition initiale de l'erratum 1 échoue
pour certains couples (a,b) tirés (aucune trajectoire bornée en 100
tentatives près de (0,1;0,1)) ; avec a~U[1,30;1,38] au lieu de
U[1,30;1,42], 0 échappée sur 120 trajectoires aux graines gelées.

Correction gelée : a~U[1,30;1,38], tout le reste de la classe Hénon
inchangé (b~U[0,27;0,33], jitter initial N(0;0,05), burn 500,
σ~U[0,25;0,40], graines gelées), avec le retirage borné de l'erratum 1
conservé comme garde (tentatives consignées). Autres paires, estimateurs,
représentations, architectures, seuil, famille primaire, critère de tenue :
inchangés. Le runner assert les SHA-256 du protocole et des deux errata.
