# S82 — Calibration dimensionnelle indépendante et falsification de la référence 4

28 décembre 2026. Protocoles gelés avant runs, graines neuves, privé, rien publié.
Monolithe propre 2.9.0 intact pendant les expériences (`8b81ee19…` avant/après, trois lots).
Aucune intégration : les critères d'intégration universelle ne sont pas tous satisfaits (voir limites).

## Verdict d'ensemble

**La calibration séparée tient, le pont D2 tient en simulé, la référence 4 universelle est falsifiée une fois de plus, et les estimateurs ne battent pas les baselines simples sur observables réservées.**
Géométrie et dynamique se relient par une calibration affine mesurable dans la famille du modèle simulé ; sur réel et contre baselines, ce n'est pas démontré. Les désaccords révèlent des conditions distinctes : lecteur géométrique, bruit d'observation, cadence, distorsion d'échelle.

## Lot A — D2 primaire et pont géométrie-flot

Rapport : `checkpoints/s82_d2/RAPPORT_LOT_A_D2.md`. Protocole gelé `4ab99c7f…`.

- Monotonie CorrelationD2 primaire : **3/3 familles**, rho 0,980–0,986, exclusions 0/60. LevinaBickel 0/3, TwoNN 0/3, PCA95 2/3 en secondaires descriptifs.
- Pont Delta = c·(d_est − d_c), d_est = CorrelationD2 seul : **tenu 3/3 familles, 9/9 mécanismes avec référence, leurre sans référence rejeté 3/3** (R2 ≤ 0,047).
  - Quartique d_c 4 : d_c empirique 4,051 / 4,459 / 3,675 selon famille.
  - Sextique d_c 3 : 3,088 / 3,234 / 2,814. Leurre 2,5 : 2,605 / 2,623 / 2,383.
- Limites : flot simulé dans la famille du modèle (Delta construit = s·(D−d_c)), aucune donnée réelle ; d_c empirique dépend de la famille (étalement 0,785 pour d_c 4) ; c ≈ s/pente_D2, pas constante universelle ; régime unique P=12, N=2000, sigma=0,01, D≤6. Rejeu identique octet par octet.

## Lot B — Calibration séparée D dynamique / d géométrique / d_c, références

Rapport : `RAPPORT_LOT_B_CALIBRATION.md`. Protocole gelé `aa733e82…`.

- d_c référence, mécanisme inconnu de la route, calibration A : 2→2,001 ; 3→2,999 ; 4→4,002 ; 5→5,003 ; 8→8,008 ; libre 3,7→3,699 ; multi-couplage résultante 4,25→4,249. Erreur max 0,008, IC95 contenant la vérité 7/7. **Aucune attraction vers 4.**
- D dynamique inversion B jamais vu : MAE 0,003–0,018. d géométrique CorrelationD2 monotone 3/3 (rho 0,986), LevinaBickel 0/3 séparé.
- Refus non identifiables 3/3 (s≈0, s faible, couplages opposés) : d_c et D_dyn null.
- Non-linéaire lu en linéaire rejeté, tenu sous conditions déclarées + correction ; multi+non-linéaire rejeté ; seule la résultante multi-couplage identifiable.
- Deux échecs de signalement nommés : extrapolation d_c=8 hors plage D sort VALIDEE sans drapeau ; distorsion d'échelle indépendante de D sort VALIDEE avec d_c apparent biaisé −0,368, IC95 excluant la vérité. Couverture IC95 9/12, manqués = mal spécifiés.
- Verrous 22/22 : verdict_regime null, prediction NON_DEMONTREE.

## Lot C — 29 estimateurs C1–C8, cartes, validation réservée

Rapport : `RAPPORT_LOT_C_ESTIMATEURS.md`. Protocole gelé `417b99a7…`, 1 078 batteries, 5 figures.

- Estimateurs : contrastes saturés, Higuchi/Katz/Sevcik/C4_lag1 parfaits 8/8 en AUC moyenne, C1 derniers. Disponibilité CorrelationD2 20 %, SpectralDimension 18 % sur séries scalaires. Familles à peine cohérentes (|rho| intra 0,296 vs inter 0,220), 18 doublons |rho|≥0,90 dont Katz↔lag-1 −0,995. **Le bruit d'observation tue le signal** (8,8 % médian à bruit 2), pas la taille n.
- Cartes micro/méso/macro : contradictions de signe 0,30–0,54 à toutes échelles, niveau nul inclus ; structure par famille, moyenner les ancres annulerait le signal, règle « sans moyenne » confirmée. **La cadence est le point fragile** (invariance décimée ×4 : 7/37). Dérives InformationD1 +2,70 avec n, CorrelationD2 +2,95 en cadence.
- Validation réservée vs baselines simples : **au-delà des baselines 0/111 paires**. Ising L=32, 19/37 suivent chi, baseline écart-type rho 0,998, localisation Tc erreur médiane estimateurs 0,19–0,23 vs 0,06 baseline. Kuramoto 0/37 suit r. Lorenz-96, LZ76 égale la baseline sans la dépasser. Limite : observables sur même trajectoire, canal indépendant reste à faire.

## Ce qui est démontré, ce qui ne l'est pas

Démontré dans ces protocoles : calibration séparée D/d/d_c avec refus non identifiable ; monotonie D2 multivariée ; pont affine géométrie-flot en simulé famille du modèle ; références 2/3/4/5/8/libre retrouvées sans attraction vers 4 ; règle sans moyenne des ancres ; fragilité cadence et bruit d'observation.

Non démontré : référence 4 universelle (falsifiée, sextique 3 et leurre 2,5 retrouvés aussi bien), T_log loi générale, régime, prédiction, pont sur flot physique indépendant ou réel, supériorité des estimateurs sur baselines simples, signalement extrapolation et distorsion d'échelle.

## Suites nommées, aucune décision prise

Drapeau extrapolation d_c hors plage D et garde distorsion d'échelle, nouveau protocole gelé ; pont D2 sur flot physique indépendant et réel ; observable indépendante contre baselines ; contrastes plus durs ; sort de CorrelationD2/SpectralDimension en série scalaire et asymétrie VisibilityGraph. Intégration universelle seulement si critères satisfaits sur ces suites, décision Zackary.
