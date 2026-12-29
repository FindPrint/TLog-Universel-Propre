# Protocole gelé TLog v2.3 — quatre bras, critères écrits avant les runs

Gel : 29 décembre 2026, sur le mot de Zackary (« les trois, dans cet ordre »,
lot 3), à partir de la proposition du 22 décembre 2026
(`protocole-tlog-suite-proposition-2026-12-22.md`, SHA-256
`076c90d163440b8cad362f9ddbe5b5d02af63a9a66f26753f0fe7f14cceeb6a0`).
Aucun run v2.3 n'a été lancé avant ce gel ; seuls des smokes hors protocole
(graine 9999, étiquetés smoke, jamais des résultats) ont servi au
dimensionnement et à la concordance du bootstrap cube optimisé.

## En simple

Le pilote v2.2 a prouvé que le critère ne fabrique pas de régime sur du
bruit (k = 0/120) et a nommé quatre limites. Chaque bras pose une question
falsifiable sur une limite, avec témoin, critère de succès et d'échec écrits
ici, avant les calculs. Aucun bras ne peut en sauver un autre après coup.
Même un succès complet établirait la performance du critère sur ces
systèmes, pas l'universalité de d_ref = 4 ni la loi T_log. Aucun
branchement au pipeline PDAC. Verdicts en analyse, jamais en prédiction.

## Instrument gelé

- Code pilote `pilote_tlog_v22.py` SHA-256
  `8c7d229f89e0bb20b86ec8fc7b1d9ccd8654e17240eb27762820cdb55a566802`,
  monolithe V1.3.0 SHA-256
  `880cfb6dc377c8730554f52b5d78bdfda2fa789ba2b56e66158cfff3afbc8d0e`,
  repris tels quels (plateau D2(m) tolérances 0,15/0,10, bande [3,5 ; 4,5],
  porte fréquence bootstrap ≥ 0,80, domaine d'échelles quantiles 3 %–35 %,
  Theiler, grille ε cube 24 points 0,02–0,7, recherche ε ≤ 0,5).
- Runner v2.3 `run_v23.py` (hash consigné dans `GEL_SHA256.txt` à côté) :
  extensions déclarées — sinus à période paramétrable, cube5, bras C/D en
  point seulement (pas de bootstrap, le critère porte sur d_plateau /
  d_null), bootstrap cube optimisé exact par comptes pondérés
  (`cube_hist.c`, noyau C) avec **porte de concordance** : sur cube4
  n = 2 000 graine 9999, B = 20, même flux rng, fréquence et valeurs
  identiques à l'original à 1e-12 (vérifiée avant gel : 0,85 = 0,85).
- Comptes gelés : bootstrap série B = 200 (sensibilité L : 100/100,
  sens_B = 50), bootstrap cube B = 100, substituts B_sub = 19 par
  trajectoire témoin, bootstrap dans substitut B = 100. Ces comptes sont
  inférieurs à ceux du pilote (B = 1000) : la résolution de la fréquence
  est 0,005 (série) / 0,01 (cube), nommée limite ; les portes (≥ 0,80,
  ≥ 16/20) sont celles de la proposition, inchangées.
- Reprenable : un checkpoint JSON par cellule dans `checkpoints/`, jamais
  écrasé ; 2 travailleurs locaux, cellules entrelacées.

## Bras A — Lorenz : longueur ou estimateur ?

- Cellules : Lorenz RK4 (σ = 10, ρ = 28, β = 8/3, dt = 0,01, warmup 2 000,
  génération du pilote inchangée), n = 8 000 et 20 000, graines 1000–1019.
  Le plongement du moteur plafonne à 260 vecteurs (stride documenté dans
  chaque checkpoint : `stride`, `n_vectors`, `theiler_idx` par m) — c'est
  la configuration du pilote, conservée pour comparer.
- Témoins : bruit blanc, AR(1) φ = 0,5 / 0,9, mêmes n et graines ;
  substituts IAAFT Lorenz, graines 1000–1004, B_sub = 19.
- **Succès** : à n = 20 000, au moins 16/20 graines avec fréquence
  bootstrap de plateau ≥ 0,80 **et** d_plateau ∈ [1,3 ; 2,8], **et**
  k = 0 faux régimes sur les 120 cellules nulles longues.
- **Échec** : sinon. Lecture : estimateur D2 du moteur V1 qui ne sature
  pas sur Lorenz dans cette configuration ; ne démontre pas que Lorenz n'a
  pas de dimension finie (≈ 2,05 littérature).
- Rapporté aussi, hors verdict : n = 8 000, fréquences continues,
  proportions de régimes des substituts IAAFT.

## Bras B — Cube4 et la porte de stabilité de 80 %

- Cellules : cube3, cube4, cube5 (nouveau témoin, dimension vraie 5),
  n = 8 000, graines 1000–1019, grille ε et règle de plateau inchangées.
- Témoin : permutation par coordonnée du cube4, graines 1000–1004,
  B_sub = 19 (11,66 % de criticité à n = 2 000 dans le pilote).
- **Succès** : criticité prononcée sur au moins 16/20 graines cube4,
  **et** 0 criticité sur cube3 (saturation attendue) et cube5 (divergence
  ou indéterminé/pas de plateau, jamais criticité).
- **Échec** : fréquences cube4 toujours sous la porte (criticité < 16/20)
  ou criticité aussi sur cube3/cube5. Lecture : sélection de plateau en ε
  structurellement instable à D = 4 avec cette grille.
- Sensibilité descriptive hors verdict : fréquences de plateau continues,
  d_plateau par graine ; la porte de 80 % ne bouge pas.

## Bras C — d_null / C4 : les 4 tests en confirmatoire

- Cellules : bruit blanc, AR(1) 0,5/0,9 (nuls), sinus période 50, Lorenz
  (signaux), n = 800 et 2 000, graines **nouvelles 2000–2019** jamais
  utilisées. Signature V1 et bras C4 du pilote, sans bootstrap.
- Définition gelée : références d_Hurst = 2 − H, d_beta = (5 − β)/2 si
  β ∈ [1, 3] ; **d_null = médiane des références disponibles**.
- Test 1 **séparation** : à n = 2 000, AUC bilatérale
  max(AUC, 1 − AUC) de d_null signaux vs nuls ≥ 0,80, direction rapportée.
- Test 2 **invariance** : sur les nuls, pente de d_null par doublement de
  n (800 → 2 000) |pente| ≤ 0,10 et IC95 (bootstrap graines, 2 000
  tirages, graine 20261229) contenant 0.
- Test 3 **calibration** : sur sinus (vérité 1,0) et Lorenz (2,05),
  n = 2 000, erreur absolue moyenne de la moyenne pondérée par cohérence
  C4 (σ_w = 0,5, formule du pilote) inférieure d'au moins 10 % en relatif
  à celle de la médiane non pondérée des dimensions C1–C3, IC95 bootstrap
  apparié de la différence d'erreur entièrement < 0.
- Test 4 **non-circularité** : audit statique du chemin d_null
  (`d_null_from_refs` et références) : aucune constante de bande, aucun
  d_ref = 4 ; plus test d'invariance : changer la bande dans le harnais ne
  change aucune valeur d_null recalculée.
- **Succès** : les 4 tests passent. **Échec** : un test tombe, il est
  nommé ; C4 reste témoin descriptif, T_log toujours non démontré.

## Bras D — Biais sinus croissant avec n

- Cellules : sinus périodes **37, 50, 61**, n = 800 / 2 000 / 8 000,
  graines 1000–1019, point d_plateau seulement (pas de bootstrap).
  Secondaire : sinus + bruit gaussien σ = 0,1 (rapport de variances
  signal/bruit = 50), périodes 37/61, n = 2 000, mêmes graines.
- Biais = d_plateau − 1,0 par cellule (graines sans plateau comptées et
  nommées, jamais imputées).
- **Artefact de commensurabilité** si à n = 8 000 le biais moyen des
  périodes 37 et 61 est au moins 0,10 plus petit en valeur absolue que
  celui de la période 50, ou de signe opposé.
- **Biais d'estimateur** si le biais moyen croît avec n aux trois périodes
  (pente par doublement > 0,05 à chaque période).
- Sinon : **non concluant**, chiffres rapportés tels quels. Dans tous les
  cas d_plateau ne se lit en mesure absolue qu'après cette calibration ;
  le régime saturation n'est pas en danger (loin du bord 3,5).

## Provenance et limites

Données 100 % synthétiques simulées, vérité par construction ; générateurs
exacts dans le code gelé, graine de chaque cellule dans son checkpoint,
SHA-256 de chaque série/nuage dans son checkpoint. Ce qui manque, nommé :
pas de données réelles dans ce protocole ; B réduits par rapport au pilote
(résolution de fréquence ci-dessus) ; exécution locale 2 travailleurs au
lieu de GitHub Actions (même code, mêmes graines, checkpoints individuels
rejouables) ; double exécution GPT en pause depuis le 14 décembre.
Monolithe propre 2.11.0 intact, aucune intégration sur la base de ce lot.
