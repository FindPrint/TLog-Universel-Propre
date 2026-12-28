# Dev3 bras B — cassure v3 nuls IAAFT (2026-12-27)
Privé, rien publié. Original intact f89401dc... début/fin. Copie
26b71962... -> 66484d2169cab71ee7694bacdd04de6d3d37997951e0429716b1bc6c79ea012c,
21394 lignes, un monolithe, section 22. Anciennes cassures intactes.

## En simple
IAAFT corrige complètement les fausses cassures en bruit corrélé, mais
il est trop conservateur : il absorbe une partie des vraies marches,
surtout à petite taille et en bruit corrélé à n=178. Porte fausses
cassures tenue partout, porte puissance échouée à n=121/178/200.

## Méthode
pn_cassure_v3 = v2 spline df BIC + IAAFT résidus multivariés phases
conjointes, distribution exacte par rangs, 20 itérations, + blocs
circulaires. Décision deltaBIC>10 et p_iaaft<0,05 et p_bloc<0,05,
n_perm=99. Permutations sautées si deltaBIC<=10. Autotest 4/4 :
distribution exacte, autocorrélation préservée, marche détectée,
AR pur refusé. Route --private-cassure-v3.
Constantes bras A intégrées section 22 : percentiles atlas 28 champs,
route --private-ancres-calibrees testée.

## Recalibration 16 cellules, 200 reps, mêmes graines
| cellule | v1 | v2 | v3 |
| none AR n178 | 0,18 | 0,10 | 0,0 |
| sigmoid5 AR n178 | 0,21 | 0,12 | 0,0 |
| step1 AR n178 | 1,0 | 0,80 | 0,13 |
| none AR n2000 | 0,08 | 0,065 | 0,0 |
| sigmoid5 AR n2000 | 0,405 | 0,215 | 0,01 |
| step1 AR n2000 | 1,0 | 1,0 | 0,82 |
| sigmoid10 n178 | 0,10 | 0,045 | 0,005 |
| sigmoid10 n200 | 0,10 | 0,035 | 0,015 |
| sigmoid10 n2000 | 1,0 | 0,0 | 0,0 |
| step1 n121 | 1,0 | 0,65 | 0,395 |
| step1 n178 | 1,0 | 0,86 | 0,73 |
| step1 n200 | 1,0 | 0,90 | 0,765 |
| none/sigmoid5 iid n178 | 0 | 0 | 0 |
| none iid n2000 | 0 | 0 | 0 |
| sigmoid5 iid n2000 | 0,04 | 0,02 | 0,02 |

Portes : fausses ≤5 % tenue toutes cellules. Puissance ≥80 % n>=178
ÉCHOUÉE n178 73 %, n200 76,5 %, tenue step AR n2000 82 %.
Temps cellules cumulé 3241 s, cellule step AR n2000 1741 s à elle
seule : coût IAAFT n_perm99 x 20 itérations nommé, optimisation
argsort possible en dev4 sans changer la statistique.
Lecture : IAAFT sur résidus du modèle lisse préserve le spectre
contenant la marche, donc surrogats trop semblables au signal.
Piste dev4 : IAAFT sur résidus du modèle avec marche retirée, ou
décision en deux étages v2 puis IAAFT seulement si corrélation
résiduelle détectée, à protocole gelé.
Fichiers : checkpoints/calibration_dev3/RESUME.json + cellules,
calibration_dev3.py, section22_dev3.py, section22_constantes.py.
