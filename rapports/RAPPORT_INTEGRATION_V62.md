# Intégration Pipeline v6.2 dans monolithe C1-C8 — 27 décembre 2026
Sur le mot de Zackary. Privé, rien publié. Original V3.2.4 intact
f89401dc... Copie 23 289 lignes 7af87422... -> 23 840 lignes
3fa71ab8..., section 30, route --private-v62, carte tête mise à jour.
Instruments seulement, tests hors monolithe.

## Intégré
- Cascade 5 seuils, lecture chaîne causale, pas verdict, aucun
  consensus exigé, sélection multiple nommée.
- Bootstrap CI du seuil par lignes appariées, walk-forward axe ordonné
  sans fuite, effet futur signé descriptif.
- Télémétrie JSONL optionnelle, budget workers CPU/RAM sans pool lancé.
- Dual zscore diagnostic, unités compatibles exigées pour interprétation.
- CSD consensus fenêtres variance/lag1/skew + redondance flux,
  rang effectif, descriptifs qualifiés C7/C8.
- Horizons L1-L7 route prospective explicite, prédiction NON_DEMONTREE,
  poids de domaine hérités dormants non actifs.
- Estimateurs témoins réels adaptés : DANCo m=4, homologie H0 m=3,
  Kolmogorov LZ76, MF-DFA delta-alpha ; jamais moyennés aux classes.
- Qualification unique d'abord, garde m + C7/C8 avant alerte seuil 4,
  ancres C1-C8 à côté, verdict régime toujours None.

## Tests
Autotest section 30 : 11/11. Équivalence --private-ancres-c1c8 Ising
bin200 avant/après : identique sauf empreinte canonique source dans
la qualification. Compilation OK.

## Exemples descriptifs
- Ising bin200, contrôle temperature : qualifié, seuil central
  cascade 2,335 à 41,5 %, bootstrap pct médiane 41,5 IC95
  [35,5 ; 47,8], walk-forward effet futur médian 2,71, témoins
  DANCo 3,978, homologie 1,068, LZ 47, MF-DFA 1,477.
- PDAC TCGA, contrôle PROLIF : qualifié, seuil central -1,038 à
  8,43 %, bootstrap pct médiane 8,43 IC95 [8,43 ; 90,45] très large,
  walk-forward effet 0,167. Descriptif seulement, aucune conclusion
  clinique, registre 8/21 inchangé, seuil ne prédit pas la réponse.

## Limites
Adaptations propres, pas copie des 13 033 lignes v6.2 ; horizons
descriptifs, prédiction non démontrée ; cascade sélection multiple ;
bootstrap lignes échangeables ; référence 4 et T_log non démontrés ;
séparation C7/C8 non démontrée au critère gelé.
