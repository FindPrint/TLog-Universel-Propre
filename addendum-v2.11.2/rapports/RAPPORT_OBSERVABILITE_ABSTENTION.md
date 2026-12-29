# Observabilité et abstention prédictive TLog — rapport
29 décembre 2026. Privé, rien publié.

## Verdict
**Non tenue. Aucune intégration, monolithe 2.11.0 intact.**
En simple : on a demandé à l'outil de dire, avant de répondre, « cette série-là, je risque de me tromper, je m'abstiens » — en ne regardant que les conditions d'observation (longueur, bruit estimé, dépendance, réponse déclarée ou non, valeurs manquantes, stabilité entre échelles), jamais la réponse ni la vérité. Sur des systèmes entièrement nouveaux, ce tri ne fonctionne pas : les séries mises de côté se trompent autant que celles gardées (43,9 % d'erreur chez les abstenues contre 48,4 % chez les gardées). La règle semblait fonctionner sur les systèmes de calibration (AUC 0,712) et s'effondre sur les réservés (AUC 0,496, le hasard). Ce que ça veut dire : dans ce banc, l'erreur du lecteur n'est pas portée par les conditions d'observation, elle est portée par l'identité du système — certains systèmes réservés sont lus presque toujours à l'envers, quelles que soient la longueur ou le bruit — et la qualification seule ne voit pas l'identité du système. S'abstenir au hasard aurait fait aussi bien.

## Protocole et provenance
- Protocole gelé avant tout calcul : `checkpoints/observabilite_abstention/PROTOCOLE_GELE.md`, SHA-256 `834ca0a9c2e77637c779d28993e60c034d4dee9e0675764ad94781cc007cf1d9`. Runner haché avant lancement : `5b0fcbea60fdf78281c0c78a378ba6df2d6794f6cf0bcc5282385258b0e6493b` (`PROTOCOLE_ET_CODE.sha256`).
- Nature des lignes : séries synthétiques simulées, vérité LINEAIRE / NON_LINEAIRE par construction. Aucune donnée réelle. Générateurs exacts dans `runner.py` ; graines neuves base 20271601, dérivation déterministe par ensemble/système/record, graine de chaque record dans son checkpoint.
- Trois ensembles disjoints anti-fuite : A lecteur (12 systèmes connus × 12 = 144, entraîne les centroïdes du lecteur forcé), B calibration abstention (12 systèmes distincts × 12 = 144, apprend la règle logistique et le seuil, sur des erreurs hors échantillon du lecteur), C réservés (12 systèmes, familles distinctes de A et B, × 16 = 192, évaluation unique). 480 checkpoints individuels dans `checkpoints/observabilite_abstention/records/`.
- Conditions tirées par record, mêmes lois A/B/C : n ∈ {300, 800, 2000} ; bruit gaussien rapport ∈ {0 ; 0,3 ; 0,8 ; 1,5} ; réponse identité déclarée 25 %, monotone déclarée (cube/tanh) 35 %, non monotone déclarée (carré) 20 %, non déclarée 20 % ; manquants MCAR ∈ {0 ; 5 % ; 20 %}. Mono-flux : nombre effectif de flux = 1 constant, exclu de la règle, nommé limite.
- Lecteur forcé de référence (celui dont on prédit l'échec) : interpolation des NaN, gaussianisation par rangs si réponse déclarée identité/monotone, série brute sinon, 8 traits de complexité (entropies de permutation m=3/4, entropie d'échantillon, Higuchi, Katz, LZ76, entropie spectrale, DFA), centroïde le plus proche appris sur A, réponse toujours émise. Aucun trait du lecteur n'est un trait de qualification, et inversement.
- Règle d'abstention : régression logistique L2 (λ=1) sur 9 traits de qualification seulement (log10 n, bruit estimé MAD des différences, |autocorrélations lag1/lag5|, déclarée, monotone déclarée, fraction manquante, stabilité d'échelle micro/méso/macro ×2), apprise sur B, seuil = quantile 70 % des scores de B (couverture cible 70 %). Abstention = pas de réponse, jamais un régime ; aucun verdict régime émis ; familles C1–C8 ni moyennées ni remplacées par ce lecteur de référence.

## Portes gelées (réservés C, 192 records)
| Porte | Exigé | Mesuré | Tenue |
|---|---:|---:|---|
| 1a AUC score de risque pour l'erreur | ≥0,70 | 0,496 | Non |
| 1b Erreur abstenus ≥ erreur gardés + 0,15 | ≥0,634 | 0,439 (gardés 0,484) | Non |
| 2 AUC dans réponse déclarée identité/monotone (124 records, 58 erreurs) | ≥0,65 | 0,520 | Non |
| 3 Erreur gardés ≤ globale − 0,10 et ≤0,25 | ≤0,25 | 0,484 (globale 0,469) | Non |
| 4 Exactitude équilibrée gardés ≥0,75, sensibilités ≥0,65 | — | 0,516 ; linéaire 0,667, non linéaire 0,365 | Non |
| 5 Couverture entre 0,60 et 0,85 | — | 0,656 (66 abstenus / 192) | Oui |
| 6 Bat baselines (n seul −0,02 ; aléatoire −0,05) | — | 0,484 contre n seul 0,469, aléatoire simulée 0,469 | Non |

Comparaisons : sans abstention, erreur 46,9 % (90/192) — le lecteur forcé est proche du hasard sur les réservés (A 43,1 % en entraînement, B 40,3 %). Abstention prédictive : erreur gardés 48,4 %, pire que sans abstention. Aléatoire même taux (2 000 tirages, graine 20271699) : 46,9 % en moyenne, intervalle 5–95 % [42,9 % ; 50,8 %] — la règle prédictive est dans le bruit du hasard, du mauvais côté. Baseline n seul : dégénérée, voir limites.

## Lecture : pourquoi ça échoue
- L'erreur est portée par le système, pas par les conditions. Erreur par système réservé : tma 100 %, narma 93,8 %, expar 81,3 %, arma21 68,8 % (lu non linéaire), sine_map 62,5 %, contre ar1_neg2 0 %, fgn_h07 12,5 %, chua 12,5 %. Des systèmes entiers sont lus à l'envers presque toujours.
- Descriptif post-hoc (hors portes, pour comprendre) : l'erreur réservée est plate selon les conditions — n=300 : 46,6 %, n=800 : 50,0 %, n=2000 : 43,9 % ; bruit vrai 0 : 47,6 %, 1,5 : 44,6 % ; réponse non déclarée 41,4 % contre déclarée 47,9 % ; monotone déclarée 46,8 % contre non 47,1 %. Seuls les manquants montrent une pente (40,3 % à 0 % → 54,4 % à 20 %), insuffisante à elle seule. Si l'erreur ne dépend presque pas des conditions, aucune règle fondée sur les conditions ne peut la cibler : ce n'est pas un défaut de réglage de la règle, c'est l'information qui n'y est pas, pour ce lecteur et ces systèmes.
- Le contraste B/C est la leçon métrologique : AUC 0,712 sur B (en échantillon de calibration de la règle) contre 0,496 sur C. La règle a appris les idiosyncrasies des systèmes B (arch lu à l'envers 100 %, ar1_02 et ma1_neg jamais), pas une loi d'observabilité transférable. Calibrer et évaluer sur les mêmes familles aurait donné un faux PASS ; le découpage A/B/C l'a empêché.
- Le lecteur lui-même ne transfère pas : erreur 40–47 % partout. Prédire l'échec d'un lecteur proche du hasard sur systèmes nouveaux est un problème différent de prédire l'échec d'un lecteur compétent mais fragile aux conditions ; ce banc teste le premier, et la réponse est non.

## Limites nommées
- Baseline n seul dégénérée par construction discrète : n ne prend que 3 valeurs, le quantile 70 % de B tombe exactement sur la valeur n=300, donc « score > seuil » n'abstient personne sur C (couverture 1,0) et la baseline égale le sans-abstention. Défaut de conception du protocole, nommé, non réparé après lecture — la porte 6 reste jugée telle que gelée.
- Lecteur de référence à 8 traits, pas la batterie C1–C8 du monolithe : le verdict vaut pour ce lecteur, ces systèmes, ces conditions. Il ne prouve pas qu'une abstention fondée sur la qualification échouerait pour un lecteur compétent, ni l'inverse.
- Réponse statique seulement, bruit gaussien additif seulement, manquants MCAR seulement, mono-flux (nombre effectif de flux non testé), vérité simulée, pas de données réelles.
- 12 systèmes par ensemble : l'erreur « par système » domine, donc l'effectif utile est plus proche de 12 que de 192 pour la généralisation à des systèmes nouveaux ; les intervalles honnêtes sont larges.

## Suite possible, seulement sous protocole gelé neuf
1. D'abord un lecteur qui transfère (erreur réservée nettement sous le hasard) ; ensuite seulement retester l'abstention prédictive, car sans lecteur compétent il n'y a pas d'échec conditionnel à prédire.
2. Abstention fondée sur la concordance interne (familles qui se contredisent, marge du lecteur) plutôt que sur la seule qualification — autre question, autre protocole, à ne pas confondre avec celle-ci qui interdisait de voir le résultat du lecteur.
3. Si la qualification est retestée : n continu ou seuil n par quantile strict avec égalités départagées d'avance, pour une baseline n non dégénérée.
Aucune de ces voies n'est un PASS ici.

## État
Monolithe 2.11.0, 16 006 lignes, SHA-256 `364fff8d07bf1c70125e1ace6c35340e7291a574acfe9beaa647b6fcc08cb138`, inchangé avant/après. Théorie C1–C8 inchangée. Référence 4, T_log loi, régime et prédiction toujours non démontrés.
Fichiers : `checkpoints/observabilite_abstention/PROTOCOLE_GELE.md`, `runner.py`, `resultats.json`, `records/` (480), `run.log`, `MANIFEST_SHA256.txt`. Privé, rien publié.
