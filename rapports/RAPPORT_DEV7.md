# Dev7 — trois chantiers, synthèse (27 décembre 2026)
Protocole gelé PROTOCOLE_DEV7_TROIS_CHANTIERS.md, go Zackary 12h19.
Privé, rien publié. Original f89401dc... intact début/fin.
Copie 3ee8cb15... 22 015 lignes -> 49e600b6... 22 471 lignes
(section 25 cassure v4, section 26 scores F3). Équivalence routes
existantes vérifiée à chaque chantier, JSON identiques hors durées.

## A. Cassure deux étages — portes échouées en bruit corrélé
Route --private-cassure-v4, autotest 5/5. Recalibration 16 cellules,
200 reps, mêmes graines. Fausses ≤5 % : échouée sigmoid5 AR n178
5,5 % et n2000 8,5 %, tenue ailleurs. Puissance marche ≥80 % n≥178 :
échouée step AR n178 44 %, tenue iid 86/90 % et AR n2000 98 %.
v4 entre v2 et v3 à n178 AR, aucune version ne tient les deux portes.
Rapport : checkpoints/dev7/RAPPORT_DEV7_A.md

## B. Réserves fuite/criticité — C1 inversée, C2 non concluant
54 séries nouvelles, 3 graines. C1 confiné/fuite : AUC orientée d
0,358, percentile 0,000 (séparation parfaite inversée, brute 1,000) ;
plancher tenu, C1 lit la rugosité, signe dépend des témoins.
C2 critique/non : AUC d 0,646 IC incluant 0,5, percentile 0,444 ;
tous d < 2,18, référence 4 non démontrée. BoxCounting meilleur
marqueur critique 0,924, comme en phase C.
Rapport : checkpoints/dev7/RAPPORT_DEV7_B.md

## C. Scores F3 reliés — route faite, F3 reste témoin
Route --private-f3-scores section 26, autotest 10/10, dormance
vérifiée, aucun verdict régime. Confrontation 192 séries : scores
non redondants mais ne lisent pas leurs noms (d_crit ne lit pas la
criticité, early warning alerte presque partout, TDCNW n_null=5
62/64 non qualifié). Rien ne justifie de brancher F3 dans un verdict.
Rapport : checkpoints/dev7/RAPPORT_DEV7_C.md

## Limites communes
3 graines, AUC descriptifs, rho AR unique, seuils ajustés sur
réserves mêmes en B, TDCNW petit n_null en C. Suites sur le mot de
Zackary seulement, aucun réglage après coup.
