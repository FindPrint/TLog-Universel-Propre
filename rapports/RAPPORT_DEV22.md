# Dev22 — quatre chantiers (28 déc. 2026)
Protocoles gelés avant résultats, privé, tests hors monolithe,
rien publié, monolithe inchangé a17b6068, aucune intégration.

## 1 Branche lisse dehors — fonctionne, dépend du pas
3/4 primaires lisse_pics contre 0/10 dev21. Équinoxes JPL biais
-1,88 j et +2,24 j vs USNO, critère 7 j compatible. NIST
thermocouples 329 C descriptif. EOP IERS journalier lu bruité.
Même courbe NIST pas 10 C : route bruité, estimation 200 vs 329.
La route dépend du pas autant que de la nature.
Rapport : checkpoints/dev22/1_lisse/RAPPORT.md

## 2 Stabilité scan fenêtre — NON_STABLE_ZONE 3/3 réels
Zones 80 % : climat 45,9 pts, solaire 59,1, finance 58,1,
contre 15 exigés. Point non rapportable sans zone. Synthétique
rupture bruitée zone calibrée tenue, transition lisse zone
largeur 0 couverture 0/20, plancher de largeur manquant.
Rapport : checkpoints/dev22/2_stabilite/RAPPORT.md

## 3 Rang causal plus domaines — NON TENU
4 domaines nouveaux hydrologie/niveau marin/géomagnétique/
sismique : médiane AUC composite 0,561 contre 0,70 exigé et
0,765 avant. Aucune classe tient partout, C4 effondré.
Dérive décennale, référence passée non échangeable.
Rapport : checkpoints/dev22/3_rang/RAPPORT.md

## 4 InformationD1 seul C3 — bat médiane, remplacement non justifié
D1 AUC 0,703 contre C3 médiane 0,505, delta +0,198, mais
critère gelé non rempli : parfait Ising/branchement, inversé
Kuramoto 0,309, hasard logistique. BoxCounting seul tenu
pooled 0,927, muet Kuramoto.
Rapport : checkpoints/dev22/4_d1/RAPPORT.md

## Lecture d'ensemble
Branche lisse réelle mais sensible au pas. Scan réel = zone
large, pas point. Rang causal ne généralise pas aux domaines
nouveaux. D1 meilleur que médiane C3 sans la remplacer.
Prédiction, référence 4, T_log toujours non démontrés.
