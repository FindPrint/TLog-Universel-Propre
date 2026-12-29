# Protocole gelé — classe régime persistant
Date: 2026-12-29, avant tout calcul du lot. Après publication addendum v2.10.1 vérifiée (commit 784e4b91). Privé pour ce lot, rien publié avant verdict.
Décision Zackary 29 déc: publie addendum puis classe régime persistant.

## Question
Le témoin Markov persistant du lot nuls-dépendance (fausses longues 38,8/50,0 % déclaré `courte`) se règle-t-il par une classe déclarée `regime_persistant` avec nuls adaptés à la persistance, abstention si non déclaré, alerte par p de nul séparée du rang ?

## Méthode gelée
- Utilisateur fournit 2 flux et déclare la classe. Non déclaré -> abstention, aucun score.
- Ensembles A base 2, F exemples 9/5 familles, C dérivés 20/5 familles un vote, recettes étiquetées lots précédents, jamais créées par pipeline.
- Score cassure au-delà du lisse identique lots précédents.
- Nul persistant Np: bootstrap circulaire par blocs joints, L=max(25, n//4), B=49, dérivés recalculés.
- Comparateur Nold: blocs courte L=max(4,round(n^(1/3))).
- Alerte: p=(1+#{nul>=obs})/(B+1) <=0,05, séparée du rang.
- Rang: z=(obs-médiane nuls)/IQR nuls (pas ratio, qui pénalisait les dérivés).
- Garde effectif avertissement seulement.

## Banc graines neuves 2026122901
n=80,320 court reps 60; n=1280,5120 long reps 40/30.
Témoins stationnaires régime persistant: markov_dwell98 (séjour moyen 50), markov_var (variance par régime), regime_ar (AR par régime).
Transitions régime persistant: regime_mean_shift (moyennes régimes décalées post), dwell_change (séjour 10 -> 80 post), level_shift_persist (niveau +1 post sous régimes).
Abstention non déclaré évaluée chaque série.

## Portes toutes requises
1. Fausses Np <=7,5% court ET long poolés F et C; aucun témoin long >15% F/C.
2. Gain AUC rang z F ou C contre A >=+0,03 court ou long, et >=-0,03 autre bande.
3. Localisation médiane F ou C améliore A >=10% dans au moins une bande, dégrade <=10% autre.
4. Puissance longue Np F ou C >=0,50 poolée transitions.
5. Abstention 100%, couverture déclarée >=95%.
Échec: aucune intégration, monolithe 2.10.0 intact. Référence 4, T_log loi, régime, prédiction non démontrés.
