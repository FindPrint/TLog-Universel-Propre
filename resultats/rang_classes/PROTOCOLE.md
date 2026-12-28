# Rang par classe C1-C8 — protocole gelé avant résultats (2026-12-27 21h59)
Privé, rien publié, original intact, tests hors monolithe.
Question Zackary : rang individuel par classe C1-C8, des deux façons :
1 inter-domaines A->B comme rang précédent ; 2 causal même domaine,
référence passé seulement, AUC roulante, percentiles bornés.
Données : traits_positions.csv dev15-3 gelés (climat/solaire/finance,
un représentant par classe, événement volatilité par construction).
Aucune donnée nouvelle, aucun réglage après lecture.
Produit monolithe section 33 étendue : rang percentile brut 0-100
chaque classe C1-C8 à côté du composite C2/C4/C6 existant, jamais
moyenné en verdict, alarme None, régime None. Représentants monolithe :
C1 moins_log_ratio_ecart_type, C2 Higuchi, C3 TwoNN, C4 lag1,
C5 LevinaBickel, C6 SampleEn, C7 z lag1 vs permutations,
C8 z SampleEn vs IAAFT (tirages seedés, n_null_rang défaut 10/10).
Validation signes orientés seulement par calibration : AUC univariée
sur A (inter-domaines) ou première moitié (causal), >0,5 garde,
<0,5 inverse, =0,5 garde. Aucun signe appris sur test.
Composite borné : moyenne des percentiles orientés C1-C8 contre
référence (0-100 borné, pas de z saturé). Comparateur : composite
z C2/C4/C6 existant pn_rang_score_traits, même référence.
Inter-domaines : 6 paires ordonnées, référence toutes positions A,
test toutes B. Causal : test seconde moitié positions, référence
toutes positions strictement précédentes, signes première moitié.
Métriques par classe et composites : AUC événement, couverture
fraction rang<=80 et <=90 contre nominal 80/90, rang médian.
Critère produit borné tenu si, dans chaque façon séparément,
médiane AUC composite borné >=0,70. Par classe descriptif complet,
aucune sélection de classe gagnante comme verdict. Fenêtres
chevauchantes, AUC descriptifs, événement par construction.
