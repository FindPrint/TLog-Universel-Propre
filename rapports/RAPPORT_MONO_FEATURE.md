# Mode mono-feature du monolithe privé — 27 décembre 2026

## Verdict d'abord

Oui, l'idée de Zackary est intégrée : le monolithe privé a maintenant un
mode **mono-feature**, diagnostic réduit + **1 colonne choisie**, pour voir
la **cascade individuelle** de cette colonne sans la moyenner aux autres.
Route : `--private-mono-feature` (section 32,
`3.8.0-private-mono-feature`). Privé, rien publié, original V3.2.4
intact, anciennes routes inchangées hors l'ajout de la nouvelle route.

En simple : avant, la cascade lisait plusieurs flux ensemble et donnait
un seuil commun. Maintenant, on peut demander « cette colonne seule,
elle bascule où, avec quel intervalle, et ses classes C1 à C8 disent
quoi ? » — puis, en option, refaire la même lecture pour chaque colonne,
une par une, côte à côte, **jamais moyennées**.

## Ce que fait la route

```bash
python3 monolith/TLog_Private_Next_Monolith.py --private-mono-feature \
  --input fichier.csv --column COLONNE --control CONTROLE \
  [--all-columns] [--seed 20261227] [--n-boot 200] [--n-null 0] \
  [--output sortie.json]
```

- `--column` : la colonne lue. Défaut : première colonne hors
  contrôle et hors index (`step`/`index`/`t`).
- `--control` : la colonne axe le long de laquelle la cascade cherche
  ses seuils. Le contrôle n'est jamais parmi les colonnes analysées, et
  la colonne lue ne peut pas être son propre contrôle (refus explicite).
  Sans `--control`, l'axe est l'**ordre des lignes** (0..n-1), déclaré
  comme tel dans la sortie — jamais rebaptisé temps.
- `--all-columns` : comparaison optionnelle, chaque colonne hors
  contrôle lue **une par une** avec la même procédure, résultats par
  colonne, aucune moyenne entre colonnes, aucun classement global,
  aucun consensus exigé.
- `--n-null N` : rangs contre nul C7 (blanc, permutation, fBm) et C8
  (IAAFT seul) dans les ancres, et lecture C7 de la garde m. Défaut 0 :
  pas de rang, coût minimal. Graines décalées par position de colonne,
  reproductible.
- `--n-boot N` : tirages bootstrap du seuil central. Défaut 200.

Ordre de lecture, par colonne, toujours le même :

1. **Qualification d'abord** (`pn_qualification`, section 24). Si la
   colonne n'est pas qualifiée, aucun instrument n'est calculé pour
   elle ; la sortie le dit et le code retour est 2 pour la colonne
   principale.
2. **Diagnostic réduit** : n, valeurs finies, constante ou non,
   moyenne, médiane, écart-type, min, max, IQR, lag-1 et pente dans
   l'ordre des lignes ; côté axe : contrôle, min/max, monotonie,
   fraction de valeurs uniques.
3. **Garde m + alerte seuil 4 gardée** (section 28) avant toute alerte :
   d suit m = artefact refusé ; sans lecture C7 blanc+IAAFT, refusée.
4. **Ancres C1 à C8 de la seule colonne** (section 29), vecteur de
   tension, rangs C7/C8 si `--n-null > 0`.
5. **Cascade individuelle 5 seuils** (section 30, `pn_v62_cascade`
   avec une seule colonne Y) : bord bas, avant, central, après, bord
   haut, chaque seuil avec sa valeur de contrôle, son percentile et
   son Cohen-d signé pour cette colonne. Lecture de chaîne causale
   possible, **pas un verdict**.
6. **Bootstrap CI du seuil central** (section 30), médiane et IC95 en
   valeur de contrôle et en percentile.
7. **Lecture réduite** : le résumé court (seuil central, 5 zones,
   bootstrap, tension C1-C8, statut d'alerte) à côté du détail complet.

Cas limites nommés dans la sortie : colonne constante = instruments
`NON_EVALUABLE` (aucune variation à lire) ; contrôle constant =
cascade et bootstrap `NON_EVALUABLE`, ancres de la colonne quand même
lues ; noms de colonnes dupliqués = refus (choix ambigu).

`verdict_regime: None`, `prediction: "NON_DEMONTREE"`,
`conclusion_clinique: None`, partout.

## Exemples descriptifs

Provenance des données : copies du retest du 27 décembre 2026,
`~/workspace/tlog-archive-retest-2026-12-27/data/`, manifeste
`data/MANIFEST.json`. Ising bin200 : rampe classique 32×32 agrégée en
200 bins de température, SHA-256
`a633a02951584e2f7d7921478ce5c95c69a6e9b38144d7ef0e6a23c2952b541e`.
PDAC : TCGA-PAAD, 178 tumeurs ordonnées par PROLIF, 12 flux gènes,
SHA-256 `f450113c0b70b8a168d2d311de0ec952249fdd6ac2aa1208bf113b36a5e320a5`.
Lignes PDAC = tumeurs, pas un temps ; les ancres lisent la suite des
valeurs dans l'ordre PROLIF, à interpréter comme tel.

### Ising, colonne `m`, contrôle `temperature` (n=200, n-null=5)

- Qualifié (avertissement intégrité source, comme avant).
- Diagnostic réduit : médiane m = 0,040, lag-1 ordre des lignes =
  0,983, axe température monotone 1,505 → 3,495.
- Cascade individuelle de `m` : bord bas 2,035 (26,5 %), avant 2,225
  (36,0 %), **central 2,365 (43,0 %, Cohen-d −8,90)**, après 2,515
  (50,5 %), bord haut 2,595 (54,5 %).
- Bootstrap seuil central : médiane 43,0 %, IC95 [36,0 ; 49,5] %.
- Tension C1-C8 : 0,745 / 1,104 / 1,818 / 3,475 / 1,500 / 0,845 /
  null / null — identique à la lecture `--private-ancres-c1c8` de la
  même colonne, comme attendu.
- Garde m : `ALERTE_SEUIL4_GARDEE` portée par une seule composante
  (LevinaBickel m=5, d=4,406, hors nul blanc et IAAFT) pendant que
  TwoNN m=4 est refusé comme artefact m et LevinaBickel m=4 est dans
  son nul. Une alerte gardée n'est ni un verdict de régime ni une
  preuve du seuil 4.
- Comparaison mono contre multi-flux : le seuil central de `m` seul
  (2,365) est proche du seuil multi-flux v6.2 (2,335 à 41,5 %), sans
  être le même nombre ; ce sont deux lectures différentes.

Fichier : `checkpoints/mono_feature/exemple_ising_m_mono.json`.

### Ising, toutes colonnes une par une (n-null=0)

| Colonne | Seuil central | Percentile | Cohen-d | Bootstrap pct IC95 | Garde m |
|---|---|---|---|---|---|
| m | 2,365 | 43,0 % | −8,90 | [36,0 ; 49,5] | REFUSEE_ARTEFACT_M |
| abs_m | 2,365 | 43,0 % | −8,39 | [36,0 ; 49,5] | REFUSEE_ARTEFACT_M |
| energy | 2,335 | 41,5 % | +5,03 | [36,0 ; 48,5] | AUCUNE_ALERTE |
| m2 | 2,285 | 39,0 % | −7,20 | [32,0 ; 46,0] | REFUSEE_ARTEFACT_M |
| m4 | 2,195 | 34,5 % | −6,68 | [29,0 ; 42,0] | REFUSEE_ARTEFACT_M |

Lecture : chaque flux dérivé a sa propre cascade, les seuils centraux
s'étalent de 2,195 à 2,365 — c'est exactement ce que le mode
mono-feature sert à voir, et que le seuil commun multi-flux masquait.
Ces flux sont dérivés les uns des autres (`abs_m=|m|`, `m2=m²`,
`m4=m⁴`) : cinq lectures, pas cinq preuves indépendantes. Sans
`--n-null`, aucune alerte seuil 4 ne peut passer (C7 absente), d'où
les refus là où la lecture n-null=5 de `m` laissait passer une
composante.

Fichier : `checkpoints/mono_feature/exemple_ising_toutes_colonnes_mono.json`.

### PDAC, colonne `CEACAM5`, contrôle `PROLIF` (n=178, n-null=5)

- Qualifié. Diagnostic réduit : médiane 0,818, écart-type 3,695,
  lag-1 ordre des lignes (ordre PROLIF) = 0,202.
- Cascade individuelle : bord bas et avant **non évaluables** (le
  seuil central est trop près du bord bas, sous-segments < 30),
  **central PROLIF = −1,038 (8,43 %, Cohen-d +1,85)**, après −0,572
  (17,4 %), bord haut 0,989 (91,6 %).
- Bootstrap : médiane 8,43 %, IC95 [8,43 ; 14,06] % — beaucoup plus
  étroit que l'IC multi-flux v6.2 ([8,43 ; 90,45] %) parce qu'une
  seule colonne forte ne saute pas d'un flux à l'autre au
  rééchantillonnage. Étroit ne veut pas dire vrai : bootstrap de
  lignes échangeables, sélection multiple non corrigée.
- Tension C1-C8 : 0,178 / 1,082 / 1,184 / 0,839 / 6,396 / 0,700 /
  null / null. C5 élevée sur cette suite ordonnée par PROLIF :
  complexité de la suite, pas chaos, pas régime.
- Garde m : `REFUSEE_ARTEFACT_M` (LevinaBickel m=4, d=3,994 suit m).
- **Descriptif seulement, aucune conclusion clinique**, registre
  8/21 inchangé, le seuil ne prédit pas la réponse au traitement.

Fichier : `checkpoints/mono_feature/exemple_pdac_ceacam5_mono.json`.

Coût mesuré : environ 27 s par exemple mono n-null=5 (ancres +
garde avec nuls), environ 16 s pour les 5 colonnes Ising n-null=0.

## Équivalence et autotests

- Copie privée : 24 373 lignes `b9ac2546…` → **24 740 lignes
  `b3935ab78f7322ee2b70ca8ec656cf9515ae13ee1f4abb082386077ff159b965`**,
  section 32 ajoutée avant le garde final, carte des routes en tête
  mise à jour. Original V3.2.4 intact :
  `f89401dc3e894aa3c42a909b67e0fb75baa36d65d9d2024ffe09a8ec3fa70464`.
- Équivalence `--private-ancres-c1c8` Ising colonne `m` avant/après :
  **identique sauf l'empreinte canonique source** dans le check
  d'intégrité de la qualification (le fichier a changé, c'est le
  comportement attendu de ce check, avertissement non bloquant).
- `--capabilities` avant/après : seule différence = insertion de
  `--private-mono-feature` dans les routes (24 → 25) et de
  `private_mono_feature` dans les autotests d'extension (22 → 23).
- Autotests logiciels : mono-feature **14/14** (qualification,
  diagnostic, cascade 5 zones, seuil central, bootstrap, ancres
  C1-C8, garde m, toutes colonnes une par une, signes individuels
  opposés, constante non évaluable, sans contrôle = ordre des
  lignes, court non qualifié sans instruments, propre contrôle
  refusé, pas de verdict) ; qualification 5/5, C1-C8 7/7, garde m
  9/9, v6.2 11/11, hybride 10/10. Compilation OK.
- Dev15 en cours pendant l'intégration : tests hors monolithe, aucune
  route existante modifiée ; seuls ajouts = section 32, enregistrement
  de la route et de l'autotest, ligne de carte en tête.

Fichiers de contrôle : `checkpoints/mono_feature/avant_ancres_ising_m.json`,
`apres_ancres_ising_m.json`, `avant_capabilities.json`,
`apres_capabilities.json`, et les trois exemples ci-dessus.

## Limites nommées

- Cascade = sélection multiple de seuils, non corrigée ; lecture de
  chaîne causale possible, pas verdict, pas prédiction.
- Bootstrap par lignes échangeables : si l'ordre porte une corrélation
  (rampe, série temporelle), l'IC est optimiste.
- Ancres C1-C8 lisent la suite dans l'ordre fourni ; sur des lignes
  qui ne sont pas un temps (tumeurs triées par PROLIF), c'est une
  lecture de suite ordonnée, pas de dynamique temporelle.
- `--all-columns` multiplie le coût par le nombre de colonnes, surtout
  avec `--n-null > 0` (batteries de nuls par colonne).
- Référence 4 et T_log toujours non démontrés ; séparation C7/C8 non
  démontrée au critère gelé ; prédiction non démontrée ; aucune
  conclusion clinique. Privé, rien publié.
