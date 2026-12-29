# Amendement rotation — après tentative 1 non qualifiée, avant tentative 2

Date : 2026-12-29. Le protocole gelé (`PROTOCOLE_GELE.md`, SHA-256
`5629bcb183e6e1bb99190298b879189ae888cb4043566a2492100a2738aae75c`)
déclarait la rotation avec `--n-null 39`. Première exécution conforme au
protocole : la gouvernance du monolithe a refusé avant mesure,
statut `NON_QUALIFIE`, raison : « nul permutation brute effectif
(permutation_rotations_brutes, permutation_rotations_familles, n=39)
sans echangeabilite IID declaree : declarer --exchangeability iid si les
lignes sont echangeables, ou --n-null 0 ». Sortie conservée :
`rotation_tentative1_non_qualifie.json`.

Les lignes de calibration sont groupées par sujet et appariées par paire :
elles ne sont pas IID échangeables. Déclarer `--exchangeability iid`
serait faux, donc refusé ici. Amendement minimal, seule voie honnête
offerte par la route : rotation relancée avec `--n-null 0`, tout le reste
identique au protocole gelé (même fichier traits calibration sans
label/groupe/score, même contrôle `env_autocorr_lag250`, mêmes familles
déclarées, graine 20261229, `--n-boot 100`, politique primaire
abstention, anti-bord strict, pas de descriptif bord). Conséquence nommée :
aucun p/q de permutation dans la rotation ; maxsep, seuils, anti-bord,
cascades mono et sélection primaire restent calculés. Aucun autre
paramètre du test (générateur, traits, score, portes, évaluation gardée)
n'est touché par cet amendement.
