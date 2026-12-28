# C8 IAAFT seul — rapport (27 décembre 2026)
Go Zackary 14 h 25. Privé, rien publié, original intact f89401dc...

## Verdict d'abord
C8 est redéfinie IAAFT seul et intégrée, théorie et monolithe.
La confirmation sur graines neuves montre une qualification
différente en tendance, mais le critère gelé n'est pas tenu :
définition adoptée sur le mot de Zackary, séparation non démontrée.

## Confirmation graines neuves
54 séries, 18 systèmes dev7B, seed_idx 10/11/12 jamais vus, n=2000,
14 tirages/nul, protocole checkpoints/c8_iaaft/PROTOCOLE_GELE_C8.md
SHA 28736576..., résultats checkpoints/c8_iaaft/resultats_confirmation.json.
- A médiane |D| C7-IAAFT = 0,143 (< 0,15 exigé), cohérence C7 0,071 :
  direction tenue, seuil manqué de peu.
- B 1 classe sur 6 au critère complet (C6 chaos, médiane D 0,226,
  IC95 [0,071 ; 0,399], signe 95 %). C5 médiane 0,274 mais IC touche 0.
  C1 médiane 0,000 : le fBm en C7 qualifie le confinement et annule
  l'écart moyen, limite nommée.
- C 2 classes sur 6, tenu : fraction hors nul C7-C8 médiane
  C5 0,444, C6 0,458.
Lecture : IAAFT qualifie différemment surtout complexité et chaos,
là où la dynamique non linéaire compte ; pas partout, pas au critère.

## Théorie et monolithe
- TLog_theorie_C1_C8.txt, 444 lignes, SHA ef623dcc... : C7 nulls
  simples blanc/permutation/fBm, C8 IAAFT seul, reste minimal.
- Copie c9e5be80... 23 182 lignes -> 1b884e24... 23 283 lignes,
  section 29, théorie embarquée verbatim, route
  --private-ancres-c1c8, carte mise à jour, autotest 5/5,
  autotest C1-C7 6/6.
- Exemple Ising bin200 m, n-null 3 : tension C1 0,745 / C2 1,104 /
  C3 1,818 / C4 3,475 / C5 1,500 / C6 0,845 / C7 null / C8 null,
  rangs C7 trois nuls, C8 iaaft seul
  (checkpoints/c8_iaaft/exemple_bin200_c1c8.json).
- Équivalence --private-ancres-c1c7 avant/après : identique sauf
  empreinte source dans la qualification.
Limites : critère non tenu, fBm C7 brouille C1, 14 tirages,
référence 4 et T_log non démontrés, aucun verdict de régime.
