# Rapport — nul paramétrique régime persistant (pré-période déclarée)

## En simple
Le nul paramétrique estimé sur la pré-période déclarée réveille l'outil en longue série : la puissance passe de ~0,5 % (blocs n/4, silence acheté) à 54,8 % (F) et 46,2 % (C), avec des fausses alertes longues tenues à 5,7 %. Mais la porte gelée exigeait 50 % pour F **et** C, et des fausses courtes <= 7,5 % : C échoue la puissance, le court échoue les fausses (11,1 % F, 13,3 % C). **Non tenue, aucune intégration, monolithe 2.11.0 intact.** Le mécanisme fonctionne là où la pré-période est assez longue pour estimer le régime ; il ne fonctionne pas encore comme route générale.

## Protocole et provenance
- Protocole gelé AVANT calcul : `checkpoints/nul_parametrique_persistant/PROTOCOLE_GELE.md`, SHA-256 `5318743d50e5b7a4a109e338b06519216e3483ee9ba40d385d023a8981a507b0`. Privé, rien publié.
- Suite de la classe régime persistant non tenue (blocs n/4 : fausses longues 0,5-2,4 %, puissance 1,9-2,4 % contre porte 50 % ; `RAPPORT_REGIME_PERSISTANT.md`).
- Banc simulé seulement, graines neuves (séries 2026123101, nuls 2027010101), systèmes réservés à paramètres jamais utilisés aux lots précédents : témoins markov_dwell40, markov_var2, regime_ar2 ; transitions regime_mean_shift2, dwell_change2, level_shift_persist2 à 0,50. n=80/320 (reps 60), 1280/5120 (reps 40/30) ; 1140 séries, 3420 records A/F/C, 827 s.
- Route testée : classe + pré-période déclarées (fraction 0,40 du début), modèle Markov-switching AR(1) à 2 états (moyennes, rho par état, covariances, matrice de transition) estimé par EM sur la pré-période **seule**, B=49 séries nulles simulées du modèle estimé, dérivés recalculés. Score et ensembles A/F/C identiques aux lots précédents. Alerte p <= 0,05, rang z séparé.
- Audit anti-fuite : permuter le segment post ne change pas les paramètres estimés (vérifié dans le run, le code d'estimation ne reçoit que `base[:pre_len]`) ; abstentions unitaires non déclaré / pré courte / pré constante vérifiées.
- Limite nommée : dans ce banc la pré-période est propre par construction (transition à 0,50, pré à 0,40). En usage réel, déclarer une pré-période antérieure à toute transition est la responsabilité de l'utilisateur ; si la transition est dans la pré-période, le nul l'absorbe. Aucune donnée réelle testée dans ce lot.

## Portes gelées — puissance d'abord
1. **Puissance longue >= 50 % F et C : ÉCHOUÉE.** F 54,8 % (115/210) tenue, C 46,2 % (97/210) non tenue. Par transition (F/C) : regime_mean_shift2 44,3/27,1 %, dwell_change2 52,9/68,6 %, level_shift_persist2 67,1/42,9 %. Contre blocs n/4 mêmes séries : 0,5 % F et C. Le silence est rompu, la porte n'est pas franchie pour C.
2. **Fausses <= 7,5 % court et long F/C : ÉCHOUÉE au court.** Long tenues : 5,7 % F et C (12/210 chacun), aucun témoin long > 15 % (max markov_dwell40 10,0 % F/C ; markov_var2 2,9/1,4 % ; regime_ar2 4,3/5,7 %). Court (n=320 seul non abstenu) : 11,1 % F (20/180), 13,3 % C (24/180). La pré-période de 128 points ne suffit pas à estimer un régime de séjour ~40 : le nul simulé est moins persistant que la série témoin, d'où fausses alertes.
3. **Abstention et couverture : TENUE.** Non déclaré 100 %, n=80 (pré=32 < 100) 100 % abstenu, couverture longue 100 %, couverture court 50 % par construction (min_pre=100). 780 séries estimées, 360 abstenues, toutes pour pré insuffisante ; aucun échec EM, aucune occupation faible.
4. **Localisation médiane longue <= 0,25 : TENUE.** F 0,205, C 0,200, A 0,175 (court 0,250). La localisation vient du scan, pas du nul : elle ne s'améliore pas avec la route, elle ne se dégrade pas.

## Comparateurs mêmes séries (sans porte)
- Blocs n/4 : long fausses 5,2 % F/C, puissance 0,5 % F/C ; court fausses 5,3/3,9 %, puissance 2,8/2,2 %. Silence confirmé sur systèmes réservés.
- Blocs courte : long fausses 53,8/56,2 %, puissance 60,5/62,9 % ; court fausses 17,5/22,5 %, puissance 8,1/11,4 %. Puissance achetée par les fausses alertes en long.
- Paramétrique : seul des trois à tenir fausses longues et puissance longue du même ordre. Rang z AUC long 0,872 F / 0,819 C / 0,764 A (court 0,589/0,567) : le rang classe enfin les transitions au-dessus des témoins en long, contre 0,38-0,41 pour les blocs n/4 au lot précédent (systèmes et graines différents, comparaison indicative seulement).

## Lecture par longueur (descriptif, pas une porte)
Le gradient est monotone et lisible : n=320 fausses 11,1/13,3 %, puissance 21,1/21,7 % ; n=1280 fausses 6,7/7,5 %, puissance 48,3/35,8 % ; n=5120 fausses 4,4/3,3 %, puissance 63,3/60,0 % (F/C). C'est la longueur de pré-période (128 / 512 / 2048) qui gouverne, pas un seuil magique. Lire le sous-ensemble n=5120 comme une tenue serait post-hoc : interdit par le gel, seulement une piste pour un prochain protocole (par exemple min_pre relevé avec abstention en dessous, porte puissance d'abord, systèmes réservés neufs).

## Verdict et suite
- **Non tenue : aucune intégration.** Monolithe 2.11.0 intact, SHA-256 `364fff8d07bf1c70125e1ace6c35340e7291a574acfe9beaa647b6fcc08cb138` vérifié après run, théorie inchangée.
- Ce qui est acquis : le mécanisme pré-période déclarée + nul paramétrique régime rompt le silence des blocs n/4 sans rouvrir les fausses longues, sur systèmes réservés. Ce qui manque : puissance C, tenue au court, données réelles, pré-période déclarée par un humain sur série réelle.
- Suite candidate seulement, nouveau protocole gelé : abstention relevée (pré minimale plus longue, couverture assumée plus basse), ou estimation régularisée pour pré courte ; jamais régler sur ces graines.
- Référence 4, T_log loi, régime, prédiction toujours non démontrés.

## Fichiers
`checkpoints/nul_parametrique_persistant/` : PROTOCOLE_GELE.md (+ .sha256), run_nul_parametrique.py, resultats.json, records.json (3420), diagnostics.json (1140 séries : pstay/rho estimés, occupation, itérations EM), run.log, MANIFEST_SHA256.txt. Privé, rien publié.
