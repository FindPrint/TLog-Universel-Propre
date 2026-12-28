# Dev8 — C1 à C7 (2026-12-27)
Privé, rien publié. Protocole gelé PROTOCOLE_DEV8_C1_C7.md.
Original intact f89401dc..., copie inchangée 49e600b6... 22471 lignes
(aucune route nouvelle, tests hors monolithe).
Classes : C1 confinement, C2 saturation-rugosité,
C3 criticité-transition, C4 criticité-ralentissement,
C5 dynamique-complexité, C6 chaos, C7 nulls.
Théorie : TLog_theorie_C1_C7.txt SHA 342d4c5f..., même style minimal.

## Verdict d'ensemble
Séparer saturation et criticité fonctionne pour C1/C2, pas encore
pour C3/C4. L'artefact de reconstruction est reproduit et C7 le
démasque en tendance. La géométrie C1-C7 est un réseau à fort
recouvrement, criticité multi-chemins, C3 et C4 quasi indépendantes.

## 1 Artefact reconstruction (A_artefact/RAPPORT_DEV8_A.md)
Blanc m=4 TwoNN 3,977 LB 4,165, 16/16 dans [3,5;4,5], d suit m
2..8 ; AR(1) même artefact ; logistique d 1,02-1,45 tout m.
Pipeline qualification+ancres+C7, 8 graines/système : alertes
brutes seuil4 blanc 8/8 AR 8/8 logistique 0/8, qualifiées C7
blanc 2/8 AR 4/8 logistique 0/8. Toutes les alertes viennent de
m=4 forcé, aucun d_median C3/C5 dans l'intervalle. Blanc rangs
centraux, logistique hors nul 8/8 mais d~1 : C7 sépare, seuil 4
ne déclenche pas sur ce chaos. Limite n_null=5.

## 2 Géométrie ancres (B_geometrie/RAPPORT_DEV8_B.md)
237 séries, positions C1-C7 CSV. Plus proche centroïde 29,3 %,
recouvrement fort, critique reconnu 11 %, chaos confiné 7 %.
Coexistence >0,66 : paires C1+C2 24, C1+C5 18, C1+C3 16.
Chemins courbes sauf branchement droit ; boucles/retours
Kuramoto/logistique/cercle. C3 vs C4 Spearman -0,02 dev7,
aucune série critique C3+C4 hauts ensemble : transition et
ralentissement sont deux lectures distinctes. C4 couverture
54/237, C7 12/237, limites nommées.

## 3 Validation séparations (C_validation/RAPPORT_DEV8_C.md)
Directions figées avant runs, 54 nouvelles graines + dev7B.
C1 confinement AUC 0,815 [0,556;1] tenue.
C2 rugosité AUC 0,917 [0,667;1] tenue, BoxCounting inversé nommé.
C3 transition AUC 0,538 [0,326;0,761] non tenue, logistique 0,000,
Ising 1,000.
C4 ralentissement AUC 0,648 [0,437;0,849] compatible non concluant,
Ising/Kuramoto 1,000 nouvelles, branchement/logistique 0,500.

## Limites
3 graines/système, IC larges, étiquettes par construction,
C4/C7 couverture partielle, n_null=5 chantier1, référence 4 et
T_log toujours non démontrés, aucun verdict régime nouveau.
Suite sur mot de Zackary : intégrer C1/C4 en instrument copie,
C3 champs à re-trier, C7 n_null plus grand.
