# C8 suite — retest puissance et restriction C5/C6 (27 décembre 2026)
Go Zackary 19 h 15. Privé, rien publié, original intact f89401dc...

## Verdict d'abord
Critère gelé 0,15 inchangé, retest plus puissant : **non tenu**.
C8 reste définition de travail **non démontrée**, restreinte à
C5 complexité et C6 chaos, là où l'écart est mesuré. C7 référence
C1 à C4. Théorie et monolithe mis à jour.

## Retest puissance
Protocole checkpoints/c8_suite/PROTOCOLE_GELE_C8_SUITE.md
SHA f6f5a59f..., gelé avant runs. 180 séries neuves seed_idx 20-29,
18 systèmes, n=2000, 20 tirages/nul (avant 54 séries, 14 tirages).
Résultats checkpoints/c8_suite/resultats_retest.json.
- A médiane |D| = 0,133 (< 0,15), cohérence C7 0,050 : non tenu.
- B 2 classes sur 6 au critère complet, exactement C5 et C6 :
  C5 médiane D 0,242 IC95 [0,092 ; 0,325] signe 93 % ;
  C6 médiane D 0,200 IC95 [0,142 ; 0,275] signe 93 %.
  C3 0,138, C4 0,050, C1 0,000, C2 0,000.
- C 3 classes, tenu : D_frac C3 0,333, C5 0,444, C6 0,458.
Lecture : plus de puissance ne fait pas passer le critère général ;
elle confirme que l'écart vit en C5/C6. Restriction justifiée par
la mesure, séparation générale non démontrée.

## Théorie et monolithe
- TLog_theorie_C1_C8.txt 444 lignes SHA 60717262... : C7 référence
  C1-C4, C8 référence C5/C6 seulement, étiquette non démontrée
  écrite dans la philosophie C8.
- Copie 1b884e24... 23 283 lignes -> 7af87422... 23 289 lignes,
  théorie embarquée verbatim, route --private-ancres-c1c8 :
  reference_pour C7 [C1-C4], C8 [C5,C6], separation_c7_c8
  non démontrée, autotest 7/7.
- Exemple Ising bin200 checkpoints/c8_suite/exemple_bin200_c1c8.json.
- Équivalence --private-ancres-c1c7 avant/après : identique sauf
  canonical_sha256 de la source.
Limites : critère général non tenu deux fois, référence 4 et T_log
non démontrés, aucun verdict de régime.
