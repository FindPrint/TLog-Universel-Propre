# Protocole gelé — carte linéaire / non linéaire / mixte C1–C8
Date : 2026-12-29, avant tout calcul de la campagne. Idée apportée par Zackary (autre IA), retestée, aucune autorité.
Monolithe de départ : 2.11.0, 16 006 lignes, SHA-256 364fff8d07bf1c70125e1ace6c35340e7291a574acfe9beaa647b6fcc08cb138. Intact sauf intégration si toutes les portes tenues.

## Question
Les 29 estimateurs, seuls puis par familles C2/C3/C5/C6 (un vote par famille, jamais moyennés en verdict), plus ancres directes C1/C4 en lecture séparée, retrouvent-ils une carte à deux dimensions sans recevoir le régime en entrée ?
Axe 1, dynamique réelle : LINEAIRE / NON_LINEAIRE / MIXTE.
Axe 2, réponse observée : LINEAIRE / NON_LINEAIRE (transformation statique de l'observation).
Aucune chaîne C1→C8, aucun ordre imposé, référence 4 non déplacée, T_log non utilisé comme étiquette ni comme trait.

## Systèmes
18 systèmes connus (calibration, 4 graines neuves 20271201+) : 6 par dynamique, observation linéaire et non linéaire représentées dans chaque dynamique.
18 systèmes réservés (familles/paramètres distincts, 3 graines neuves 20271301+) : même plan. Liste exacte dans runner.py, figée avec ce protocole.
n=3200 après burn-in, standardisation par série (moyenne/écart-type) déclarée : l'échelle absolue n'est pas un trait.
Échelles : micro = série entière (3200), méso = moyennes par blocs de 4 (800), macro = moyennes par blocs de 16 (200).

## Traits
- 29 champs batterie_champs du monolithe, par échelle. Familles : C2 rugosité 7, C3 transition 5, C5 complexité 6, C6 chaos 11.
- C1 confinement et C4 ralentissement : champs directs, lecture séparée, hors des 29.
- Baselines linéaires simples : lag1, pente spectrale (réutilisée comme baseline nommée), R2 AR(5) causal, écart-type des différences / écart-type, pente de tendance normalisée.
- C8 IAAFT : 3 substituts à l'échelle méso, graine dérivée déclarée. Par champ, z robuste contre substituts ; par famille, proportion de champs |z|>2 (vote interne, pas de moyenne de champs hétérogènes en verdict). C7 lecture : permutation méso, 1 substitut, descriptif.
- Interactions : exactitude famille × échelle, accords entre familles, écart micro→macro des centroïdes.

## Classifieur gelé
Centroïde le plus proche, standardisation médiane/IQR apprise sur connus seulement, champs manquants imputés par médiane connus (comptés). Entraîné séparément pour dynamique et pour observation. Estimateur seul = centroïde 1D. Famille = centroïde multivarié de ses champs, un vote. Vote familles = majorité des 4 familles ; abstention si égalité ou marge de distance relative < 0,05. Tous-29 = comparateur nommé, pas le verdict.
Aucun réglage après lecture des réservés. Aucune substitution de système, graine ou seuil.

## Portes (toutes requises pour intégration)
1. Dynamique réservée, vote familles : exactitude équilibrée ≥ 0,60.
2. Vote familles ≥ baseline linéaire simple + 0,05 (exactitude équilibrée dynamique réservée).
3. Faux NON_LINEAIRE/MIXTE sur dynamique linéaire réservée (observation non linéaire incluse) ≤ 25 % des séries dynamiques linéaires non abstenues.
4. Abstention vote familles réservée ≤ 40 %.
5. Observation réservée, vote familles : exactitude équilibrée ≥ 0,60.
6. Carte 6 cellules (dynamique × observation), vote familles combiné : exactitude ≥ 0,45.
7. IAAFT : AUC séparation dynamique non linéaire+mixte contre linéaire (observation linéaire seulement) ≥ 0,70, score = vote familles proportion |z|>2.
Si une porte échoue : aucune intégration, monolithe intact, échecs nommés. Si toutes tiennent : intégration opt-in descriptive seulement, verdict régime null, théorie livrée ensemble.

## Limites déclarées d'avance
Systèmes simulés, vérité par construction ; observation non linéaire statique seulement ; IAAFT détecte aussi la non-linéarité statique, il ne sépare pas seul dynamique et réponse ; macro n=200, champs manquants attendus et comptés ; centroïde simple, pas un classifieur optimisé.
