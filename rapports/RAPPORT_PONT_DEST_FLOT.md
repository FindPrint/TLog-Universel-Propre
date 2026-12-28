# Pont d_est–flot — rapport, 28 décembre 2026
# Privé, rien publié, protocole gelé avant runs

## Verdict d'abord

**Pont NON démontré, falsifié en l'état sur le simulé, non tenu
sur le réel. Aucune intégration.** La calibration D elle-même
fonctionne proprement (verify, selftest, 6 fuites refusées
rejouées), mais le pont entre les deux observables ne tient
pas : sur les mécanismes simulés où d_c est connu, la pente
c de Delta = c·(d_est − d_c) est **négative** partout
(quartique c = −1,31, sextique −3,05, leurre 2,5 −2,00),
parce que d_est géométrique (Levina-Bickel, balayage garde m)
**décroît** quand la dimension vraie D croît sur ces séries
quasi-périodiques scalaires. Le leurre sans référence est
correctement rejeté. Sur le réel, pente positive mais
R2 = 0,229 sous la barre gelée 0,30, 9 points seulement après
exclusions garde m, d_c empirique 2,87 IC95 [2,24 ; 4,37] :
non tenu. Référence 4 universelle, régime, prédiction :
toujours non démontrés.

En langage simple : l'idée était belle — mesurer la dimension
par la géométrie d'un côté, par le flot d'échelle de l'autre,
et voir si les deux se rejoignent sur une même référence sans
jamais l'injecter. Le test dit non, pour une raison nommée :
sur une série scalaire, l'estimateur géométrique ne monte pas
avec la vraie dimension, il descend ou sature. Le pont ne
peut pas porter tant que d_est ne lit pas D dans le bon sens.
Ce n'est pas un verrou de code, c'est une mesure.

## Protocole gelé

`checkpoints/pont_dest_flot/PROTOCOLE_GELE.md`, SHA-256
`7f1361d5…`, écrit et haché avant les runs. Estimateur
primaire gelé : médiane Levina-Bickel du balayage garde m
(m = 4..8), exclu si l'estimateur suit m ; secondaire TwoNN ;
batterie complète rapportée par point, aucune moyenne de
champs hétérogènes ; nuls C7 (blanc, permutation, fbm_h05)
et C8 (IAAFT), n_null = 5, sur représentants.
Delta_flot = pente de T_obs(b) = −ln[u(b)/u(1)] contre ln b,
micro/méso/macro. Régression OLS + bootstrap 2000, graine
20261228. Critères : simulé c > 0 IC exclut 0, R2 ≥ 0,50,
|d_c empirique − vrai| ≤ 0,50, exclusions ≤ 25 % ; réel
c > 0 IC exclut 0, R2 ≥ 0,30, IC d_c largeur ≤ 4.
Intégration seulement si 3/3 + leurre rejeté + réel tenu.

## Résultats simulés

Mécanismes quartique (d_c 4, s 1), sextique (3, s 2), leurre
2,5 (s 1), leurre sans référence (s 0) ; D entier 1..6,
4 graines, série quasi-périodique somme de D sinusoïdes,
n = 1500 ; flot u(b) sur b = 1..16. 24 points par mécanisme,
0 exclusion garde m sur le primaire.

| Mécanisme | c | IC95 c | R2 | Spearman | d_c empirique | Tenu |
|---|---|---|---|---|---|---|
| Quartique | −1,309 | [−2,063 ; −0,851] | 0,448 | −0,749 | null (c<0) | NON |
| Sextique | −3,050 | [−4,118 ; −2,193] | 0,591 | −0,698 | null | NON |
| Leurre 2,5 | −2,005 | [−2,992 ; −1,596] | 0,705 | −0,892 | null | NON |
| Sans référence | +0,001 | [−0,001 ; +0,002] | 0,023 | +0,203 | — | rejeté, correct |

Secondaire TwoNN : même signe négatif partout (c −0,43 à
−1,80), 15–19 points après exclusions. Diagnostic : d_est LB
médian par D (quartique) ≈ 4,2 (D=1), 2,7 (D=2), 3,5 (D=3),
2,5 (D=4), 2,4 (D=5), 2,4 (D=6) pendant que Delta monte
−3 → +2. L'estimateur sature/décroît ; la relation existe
(R2 jusqu'à 0,71) mais dans le mauvais sens pour la forme
Delta = c·(d_est − d_c) avec c > 0. Inverser le signe après
lecture serait recycler : non fait, nommé comme piste sous
nouveau protocole seulement si une raison théorique le fonde.

## Résultats réels

Séries publiques provenancées `checkpoints/reel_tlog`
(climat NOAA, solaire SILSO, finance FRED, hydrologie),
segments non chevauchants de 384, 16 points, flot par
écart-type des moyennes de blocs b = 1..16.
Primaire : 9 points après 7 exclusions garde m (43,8 %,
solaire surtout), c = +0,079 IC95 [0,009 ; 0,316],
R2 = 0,229 < 0,30 gelé, Spearman 0,817, d_c empirique 2,87
IC95 [2,24 ; 4,37] largeur 2,13. **Non tenu** au critère
gelé, malgré pente positive. TwoNN : 2 points, non évaluable.
Limite nommée : segments d'un même domaine non indépendants
au sens fort, poolé multi-domaines sans calibration par
domaine, d_est réel ≈ 2,7–5,2 sans vérité D.

## Nuls C7/C8 représentants

Rangs contre nul calculés (n_null = 5) sur 6 représentants
simulés D = 1..6 et 4 séries réelles tronquées 1500,
détail dans `resultats.json`. Ils qualifient les champs,
ils ne changent pas le verdict : le signe négatif simulé
est dans la relation d_est–Delta, pas un artefact de nul.

## Calibration D — propreté rejouée

- `--verify` code 0, `PROPRE_VERIFIE`, SHA monolithe
  `1baf0c36…` inchangé avant/après ce chantier.
- `--selftest` code 0 (22/22 à la livraison 2.8.0).
- Fuites rejouées en CLI : S5a blocs recouvrants, S5b lignes
  dupliquées, S5c temporel inverse, S5d découpage absent,
  S5e référence fournie, S5f sans opt-in : **6/6 refus
  code 2**. Équivalence qualification/ancres : baseline
  `checkpoints/calibration_d/baseline/equivalence.json`
  déjà vérifiée à la livraison, monolithe inchangé depuis.

## Limites et suite nommée

- Séries simulées quasi-périodiques scalaires, retard 1 :
  d_est y est un mauvais lecteur de D ; un autre générateur
  (multivarié, retard déclaré par système) est un autre test,
  pas une réparation après coup de celui-ci.
- Le flot simulé est dans la famille du modèle ; la
  falsification porte sur d_est, pas sur l'algèbre du flot,
  déjà tenue en calibration D et conditions T_log.
- Réel : peu de points, exclusions élevées, pas de vérité.
- Aucune intégration, monolithe 2.8.0 inchangé, archive
  intacte. Piste seulement sous nouveau protocole gelé :
  d_est multivarié ou estimateur dont le sens croissant en D
  est d'abord démontré seul, puis pont retesté graines neuves.

## Provenance

Protocole, script `pont.py`, points, résultats, journal,
manifeste SHA-256 : `checkpoints/pont_dest_flot/`.
Simulé = échantillons hypothétiques, graines dans le script ;
réel = séries `checkpoints/reel_tlog/donnees/`, provenance
complète là-bas. Rien publié.
