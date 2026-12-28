# Audit Pipeline v6.2 vs monolithe C1-C8 — 27 décembre 2026
Lecture seule, aucun code exécuté. v6.2 : 13 033 lignes,
SHA f07567c4... Monolithe C1-C8 : 23 289 lignes.

## Ce que v6.2 fait que C1-C8 ne fait pas
- Cascade 5 seuils (bord bas, avant, central, après, bord haut),
  escalier, multi-seuils avant/après le central.
- Horizons L1-L7 : direction, magnitude, régime, risque, complexité,
  prochain seuil, cohérence, multi-horizons 1..12, vote par domaine.
- Monte Carlo harmonique guidé, axe de progression MC, bootstrap CI
  du seuil, permutation, walk-forward et adaptatif.
- Scan Cohen-d rapide, dual zscore, télémétrie JSONL, budget workers
  mémoire, numba SampleEn, CSD consensus, diagnostics bruit,
  redondance estimateurs, figures et dashboard, exemples Ising/
  Lorenz/Kuramoto/logistique, FSS Ising, attracteur de régime.
- Estimateurs absents ou témoins chez nous : DANCo, homologie
  persistante, Kolmogorov LZ, MF-DFA, Grassberger-Procaccia explicite.

## Ce que C1-C8 fait que v6.2 ne fait pas
- Classes séparées mesurées : confinement, rugosité, transition,
  ralentissement, complexité, chaos, nulls C7/C8 IAAFT restreint.
- Qualification unique avant mesure, garde anti-artefact m qui
  refuse les alertes seuil 4 fabriquées par le plongement.
- Trois verdicts lien/cassure/régime, cassure contre pente spline,
  familles de flux, rotations honnêtes, rang contre nul.
- Réseau non linéaire, coexistence, boucles, mémoire, échelle.
- Référence 4 et T_log étiquetés non démontrés partout.

## Candidats à prendre, classés bénéfice/risque
1. Bootstrap CI du seuil + walk-forward, bénéfice élevé, risque
   faible : incertitude et validation temporelle, sous garde m/C7/C8.
2. Cascade multi-seuils comme lecture, pas verdict : chaîne causale
   de seuils, bénéfice élevé, risque moyen sélection multiple.
3. Télémétrie et budget workers : bénéfice moyen, risque faible.
4. Dual zscore en diagnostic nommé : bénéfice moyen, risque moyen.
5. CSD consensus et redondance estimateurs : bénéfice moyen.
6. Horizons L1-L7 prédictifs : bénéfice incertain, risque élevé,
   prédiction non démontrée, seulement protocole gelé prospectif.
7. Poids de domaine et saillance hérités : ne pas prendre sans
   revalidation, risque élevé.

## Valeur humaine, honnête
Découvertes possibles : transitions dans systèmes complexes,
santé (stratification PDAC, registre 8/21, aucun remède, seuil ne
prédit pas la réponse PRINCE), climat, réseaux, finance, biologie,
à condition validation externe prospective. L'instrument analyse
des régimes et des ruptures, il ne prédit pas démontré. Sa valeur
est la falsification : nulls, gardes, témoins, limites nommées.
