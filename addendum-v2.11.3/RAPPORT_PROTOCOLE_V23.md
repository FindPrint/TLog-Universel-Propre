# Rapport — Protocole v2.3, quatre bras (29 déc. 2026, privé, rien publié)

## En phrases simples d'abord

**Verdict : un bras tenu sur quatre. B oui, A non, C non, D non concluant.**
Le critère sait certifier la criticité sur le cube 4D quand on lui donne
8 000 points : 20 graines sur 20 en criticité, fréquences bootstrap
0,96–1,00, cube3 en saturation 20/20, cube5 jamais en criticité. C'était
exactement la limite nommée du pilote (0/40, porte de stabilité jamais
franchie à n = 2 000) : c'était un effet de taille, pas de logique.
En revanche, allonger Lorenz ne répare rien : à n = 20 000, 0 graine sur 20
a même un plateau, alors que les nuls longs restent propres (k = 0/120).
La classe nulle C4 sépare parfaitement signaux et nuls sur graines neuves
(AUC bilatérale 1,0) mais dérive avec n et sa pondération par cohérence
dégrade l'erreur au lieu de l'améliorer. Le biais sinus existe aux trois
périodes (+0,13 à +0,34), culmine à période 50 et n = 2 000, puis redescend :
ni l'artefact de commensurabilité ni le biais croissant simple ne sont
démontrés selon les critères gelés.

Ce que ça veut dire : une pièce du critère est validée sur son cas positif
central (criticité cube4 à n = 8 000, sans fausse criticité cube3/cube5).
Ce que ça ne veut pas dire : ni l'universalité de d_ref = 4, ni la loi
T_log, ni un régime physique nouveau, ni une prédiction. Lorenz reste non
lu par cet estimateur dans cette configuration. Aucune intégration au
monolithe 2.11.0 (intact, SHA-256 `364fff8d...`), aucun branchement PDAC.

## Protocole et provenance

- Gel avant tout run : `checkpoints/protocole_v23/PROTOCOLE_GELE_V23.md`
  SHA-256 `955778d12048d5931c2f76259e67bc9f7b0e03fb8fba9fef613fbddb5225d962`,
  à partir de la proposition du 22 déc. 2026 (`076c90d1...`). Erratum gelé
  avant la première cellule (chemins absolus runner, 0 checkpoint produit
  au premier lancement échoué) : `ERRATUM_GELE_V23.md`.
- Instrument : code pilote v2.2 `8c7d229f...` et monolithe V1.3.0
  `880cfb6d...` inchangés ; runner `run_v23.py`, analyse `analyse_v23.py`,
  hashes dans `GEL_SHA256.txt`. Bootstrap cube optimisé exact (noyau C
  `cube_hist.c`), concordance vérifiée contre l'original avant gel
  (cube4 n = 2 000, B = 20 : fréquence 0,85 = 0,85, valeurs à 1e-12).
- Données 100 % synthétiques, vérité par construction, 655 cellules,
  un checkpoint JSON par cellule avec graine et SHA-256 de la série/nuage.
  Comptes gelés : bootstrap série B = 200, cube B = 100, substituts
  B_sub = 19 (résolution de fréquence 0,005/0,01, limite nommée, portes
  inchangées). Exécution locale 2 travailleurs reprenables, ~25 min mural
  mesurées ; double exécution GPT en pause depuis le 14 décembre.

## Bras A — Lorenz : échec, la longueur ne répare pas

| n | Plateau | Succès graines (fréq ≥ 0,80 et d ∈ [1,3 ; 2,8]) | Verdicts |
|---|---|---|---|
| 8 000 | 2/20 | 0/20 | 18 pas de plateau, 2 indéterminés (fréq 0,465 / 0,480, d ≈ 1,87 / 1,82) |
| 20 000 | 0/20 | 0/20 | 20 pas de plateau |

Critère gelé ≥ 16/20 à n = 20 000 : **échoué massivement**. Témoins longs
propres : **k = 0 faux régime sur 120** cellules nulles (bruit blanc,
AR 0,5/0,9, n = 8 000/20 000), substituts IAAFT Lorenz 100 % pas de
plateau (10 trajectoires × 19). Lecture gelée : c'est l'estimateur D2 du
moteur V1 dans cette configuration (plongement plafonné à 260 vecteurs,
stride croissant avec n, domaine d'échelles quantiles 3 %–35 %) qui ne
sature pas sur Lorenz ; plus de points bruts n'ajoute pas de vecteurs de
plongement, il étire le stride. Ne démontre pas que Lorenz n'a pas de
dimension finie (≈ 2,05).

## Bras B — Cube4 : succès, la porte de stabilité franchie à n = 8 000

| Système | Verdicts (20 graines) | Fréquence plateau | d_plateau |
|---|---|---|---|
| cube3 | saturation 20/20 | 1,00 partout | 2,91–3,04 |
| cube4 | **criticité 20/20** | 0,96–1,00 | 3,81–4,15 |
| cube5 | 0 criticité (2 divergence, 16 indéterminés, 2 pas de plateau) | 0,35–0,93 | 4,64–4,92 |

Critère gelé (criticité ≥ 16/20 cube4, 0 criticité cube3/cube5) : **tenu**.
Au pilote à n = 2 000, le maximum de fréquence cube4 était 0,785 ; à
n = 8 000, minimum 0,96. L'échec criticité du pilote était un effet de
taille d'échantillon en ε. Témoin permutation par coordonnée du cube4 :
criticité 100 % des substituts (5 graines × 19) — attendu et nommé : permuter
les coordonnées d'un cube uniforme indépendant ne change pas la loi, ce
témoin ne discrimine pas ici ; il ne contredit pas le verdict, il borne ce
que « criticité » veut dire sur un nuage uniforme 4D. Cube5 : d_plateau
≈ 4,75 lu, mais verdicts surtout indéterminés car la fréquence bootstrap
ne tient pas la porte — la porte protège, au prix de l'abstention.

## Bras C — d_null / C4 : 2 tests sur 4, échec nommé

Graines neuves 2000–2019, d_null = médiane des références C4
(d_Hurst = 2 − H, d_beta = (5 − β)/2 si β ∈ [1, 3]).

| Test gelé | Mesuré | Passe |
|---|---|---|
| 1 Séparation AUC bilatérale ≥ 0,80 (n = 2 000) | **1,000** (signaux plus bas, 40 vs 60) | Oui |
| 2 Invariance pente ≤ 0,10/doublement et IC95 ∋ 0 | pente +0,036, IC95 [+0,027 ; +0,045] | Non (dérive réelle, petite) |
| 3 Calibration pondération C4 ≥ 10 % mieux que médiane | MAE 0,592 contre 0,171, **−246 %** | Non (dégrade fortement) |
| 4 Non-circularité audit statique | aucune bande, aucun d_ref dans le chemin | Oui |

Lecture : d_null sépare, mais il n'est pas invariant en n et la pondération
par cohérence attire vers les références C4 au détriment de la vérité
(sinus 1,0, Lorenz 2,05) sur graines neuves. C4 reste un témoin descriptif ;
d_null n'est pas validé comme contrepoids décisionnel. T_log toujours non
démontré.

## Bras D — Biais sinus : non concluant, biais réel aux trois périodes

Biais moyen d_plateau − 1,0, 20/20 plateaux partout :

| Période | n = 800 | n = 2 000 | n = 8 000 | Pente/doublement |
|---|---|---|---|---|
| 37 | +0,202 | +0,228 | +0,221 | +0,005 |
| 50 | +0,152 | **+0,343** | +0,196 | +0,006 |
| 61 | +0,127 | +0,157 | +0,162 | +0,010 |

Secondaire sinus + bruit σ = 0,1 à n = 2 000 : biais +0,374 (p37),
+0,361 (p61). Critères gelés : artefact de commensurabilité exigeait à
n = 8 000 des biais 37/61 au moins 0,10 sous celui de la période 50 —
non (37 est au-dessus, 61 seulement 0,034 dessous) ; biais d'estimateur
exigeait une pente > 0,05/doublement aux trois périodes — non (pentes
≤ 0,010, car le pic période 50 à n = 2 000 redescend à n = 8 000).
Verdict gelé : **non concluant**. Constat descriptif : le biais +0,13 à
+0,23 existe partout, avec un pic spécifique période 50 × n = 2 000
(+0,34, reproduit du pilote) qui ne persiste pas à n = 8 000.
d_plateau sinus ne se lit pas en mesure absolue sans calibration ;
le régime saturation n'est pas menacé.

## Limites et suite possible

- B réduits vs pilote (fréquence cube résolution 0,01 ; les fréquences
  cube4 ≥ 0,96 sont loin de la porte, la conclusion B n'en dépend pas ;
  Lorenz échoue au plateau point, avant bootstrap).
- Lorenz : la configuration à tester ensuite, si Zackary le demande, est
  le plafond de 260 vecteurs / stride, pas encore plus de n — nouveau
  protocole gelé, jamais un réglage après lecture sur les mêmes graines
  en confirmatoire.
- C4 : pondération par cohérence réfutée comme amélioration sur graines
  neuves ; d_null séparation seule ne suffit pas.
- Rien ici ne démontre d_ref = 4 universel ni T_log loi ; le succès B
  valide le critère de plateau sur le cas positif cube4 à n = 8 000,
  dans cette configuration exacte.

## Fichiers

- `checkpoints/protocole_v23/PROTOCOLE_GELE_V23.md`, `ERRATUM_GELE_V23.md`,
  `GEL_SHA256.txt`, `run_v23.py`, `analyse_v23.py`, `cube_hist.c`,
  `resultats.json`, `checkpoints/` (655 checkpoints individuels),
  `MANIFEST_SHA256.txt`.
- Reproduction : `gcc -O3 -shared -fPIC -o cube_hist.so cube_hist.c`,
  `python3 run_v23.py --concordance`, puis deux travailleurs
  `--worker 0/1 --nworkers 2` (reprenable), `python3 analyse_v23.py`.
