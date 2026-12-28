# Score de rang comme produit — section 33 (2026-12-27, go Zackary 21h51)

## Verdict

**Produit implémenté dans le monolithe privé, validation
inter-domaines NON TENUE au critère gelé : médiane AUC_B 0,585
pour 0,70 exigé, 2/6 paires >= 0,70 pour 4/6 exigées. Le rang
contre un autre domaine sature (0 ou 100) quand les distributions
de traits sont décalées, surtout finance contre climat/solaire.
Ce n'est ni une alarme ni un régime ; prédiction toujours non
démontrée. Privé, rien publié, original V3.2.4 intact.**

En langage simple : l'outil sait maintenant dire « cette période
est plus haute que X % des périodes de référence ». Mais si la
référence vient d'un autre domaine, presque toutes les périodes
tombent à 0 ou à 100 : l'échelle de référence ne ressemble pas
assez au domaine lu. Le rang reste lisible contre le passé du
même domaine (fenêtre causale) ; cette lecture-là est implémentée
et illustrée, pas encore validée en AUC roulante.

## Ce qui a été ajouté au monolithe

Copie privée `monolith/TLog_Private_Next_Monolith.py` :
24 740 lignes `b3935ab7…` → **25 199 lignes `1f75adfe…`**,
section 33, route `--private-rang`, carte en tête mise à jour.
Original `../tlog-archive-retest-2026-12-27/monolith/
TLog_V3_2_4_Universel_Candidate.py` intact,
SHA-256 `f89401dc3e894aa3c42a909b67e0fb75baa36d65d9d2024ffe09a8ec3fa70464`.
Source de section gardée à côté : `section33_rang.py`.
Tests et validation hors monolithe, dans `checkpoints/rang/`.

Route :

```text
--private-rang --input F [--column COL]
  [--reference-input F2] [--reference-column COL2]
  [--window 240] [--step N] [--seed 0] [--n-null 0] [--output F]
```

- **Qualification d'abord** (`pn_qualification`) sur la série lue
  et, si fournie, sur la référence. Non qualifié : aucun score,
  aucune ancre, statut `NON_QUALIFIE`, code retour 2.
- Période courante : dernière fenêtre de la série (240 demandée
  par défaut ; réduite et nommée si nécessaire pour obtenir au
  moins 10 fenêtres de référence).
- Référence au choix : domaine fourni (`--reference-input`,
  fenêtres glissantes de même longueur), sinon **fenêtre passée
  causale** : fenêtres entièrement avant la période courante,
  aucun point courant ou futur dans la référence.
- Traits représentants gelés, ceux qui transféraient en dev15 :
  C2 saturation-rugosité = Higuchi (sens +), C4
  criticité-ralentissement = lag-1 (sens -, lag-1 bas monte),
  C6 chaos = SampleEn (sens +). Mêmes estimateurs natifs que la
  batterie des ancres, aucun deuxième moteur.
- **Ancres C1-C8 de la période courante** à côté du score
  (`--n-null` pour les rangs C7/C8), traits relus dans les ancres.
- Score : traits orientés standardisés par moyenne/écart-type de
  la référence seulement, composite = moyenne des z orientés
  disponibles (trait exclu nommé si référence insuffisante ou
  écart-type nul), **rang = percentile midrank 0-100 du composite
  courant parmi les composites de référence**. Percentiles
  orientés par trait et bande descriptive [0,50)/[50,80)/[80,90)/
  [90,100] à côté, sans seuil d'action.
- Interprétation unique écrite dans la sortie : « période
  courante plus haute que X % des N périodes de référence sur le
  composite orienté C2/C4/C6 (plus risquée au sens de l'événement
  de volatilité dev15, par construction) ; ce n'est ni une alarme
  ni un régime ». Toujours `alarme: None`,
  `verdict_regime: None`, `prediction: "NON_DEMONTREE"`,
  `conclusion_clinique: None`.
- Période constante ou moins de 10 composites de référence :
  `NON_EVALUABLE` nommé, pas de rang fabriqué.

## Validation domaines dev15, calibration quantile A -> test B

Protocole gelé avant résultats : `checkpoints/rang/PROTOCOLE.md`,
SHA-256 `700dca5d18d5b2e1593bf8a68a7eb631a2aa8d7fa96f06f2f56f805e5faf7f66`.
Données gelées dev15-3 `traits_positions.csv` (887 positions ;
climat NOAA Mauna Loa CO2 94 positions/6 événements, solaire
WDC-SILSO 512/33, finance FRED DGS10 281/31 ; provenance complète
au RAPPORT_DEV12.md). Référence = toutes les positions du domaine
A, rang de chaque position de B contre A, aucun réglage sur B.
Formule validée = `pn_rang_score_traits` de la section 33,
appelée telle quelle par `checkpoints/rang/run_validation.py` ;
résultats `checkpoints/rang/resultats.json`
(SHA-256 `dffe3f76…`). Critère écrit avant : médiane AUC_B
>= 0,70 et au moins 4/6 paires >= 0,70. Couverture quantile
rapportée sans critère d'alarme.

| A -> B | AUC rang B | rang médian B | couverture rang<=80 (cible 80 %) | couverture rang<=90 (cible 90 %) |
|---|---:|---:|---:|---:|
| climat -> solaire | 0,780 | 50,0 | 75,8 % (écart -4,2 pts) | 87,1 % (-2,9) |
| climat -> finance | 0,579 | 0,0 | 100 % (+20,0) | 100 % (+10,0) |
| solaire -> climat | 0,872 | 57,0 | 77,7 % (-2,3) | 90,4 % (+0,4) |
| solaire -> finance | 0,592 | 0,0 | 100 % (+20,0) | 100 % (+10,0) |
| finance -> climat | 0,540 | 100,0 | 0 % (-80,0) | 0 % (-90,0) |
| finance -> solaire | 0,509 | 100,0 | 0 % (-80,0) | 0 % (-90,0) |

Médiane AUC_B **0,585**, paires >= 0,70 : **2/6** (les deux entre
climat et solaire). Couverture, écart absolu médian : q50 50 pts,
q80 20 pts, q90 10 pts, q95 5 pts — dominée par la saturation.

Taux d'événement par bande de rang, là où les bandes existent :
climat->solaire 1,2 % / 9,6 % / 8,6 % / 18,2 % ;
solaire->climat 0 % / 5,4 % / 8,3 % / 33,3 %. Les quatre paires
impliquant finance comme référence ou comme test mettent toutes
les positions B dans une seule bande extrême : aucun gradient
lisible.

Mécanisme mesuré : les traits finance sont décalés en bloc
(moyennes C2 Higuchi 1,489 finance contre 1,707 climat et 1,778
solaire ; C4 lag-1 0,970 contre 0,904 et 0,888 ; C6 SampleEn
0,749 contre 1,238 et 0,930), avec de petits écarts-types
internes. Standardiser par A transforme ce décalage en z
énormes, le composite sature, le rang colle à 0 ou 100 et
l'ordre interne de B se dégrade (AUC 0,509-0,592). Le rang
logistique dev15 (médiane 0,776) tenait parce que les
coefficients appris sur A rééquilibraient les traits ; la moyenne
de z à poids égaux ne le fait pas. Aucun recyclage après lecture :
ni trait, ni sens, ni formule, ni critère changés ici.

## Exemples de la route (séries brutes, descriptifs)

Séries dev12 telles quelles, **sans détendance ni
désaisonnalisation** — contrairement aux traits dev15, calculés
sur résidus causaux. Les exemples montrent le produit, pas un
risque validé ; sur série brute tendancielle, le rang lit aussi
la tendance.

| Exemple | Référence | Fenêtre | Rang | Lecture |
|---|---|---:|---:|---|
| Climat CO2, dernière période | passé causal, 58 fenêtres | 240 | 0,0 | traits bruts extrêmes bas orientés (lag-1 0,996, SampleEn 0,367) : tendance/saisonnalité dominent |
| Finance DGS10, dernière période | passé causal, 149 fenêtres | 260 | 36,2 | plus haute que 36,2 % de son passé causal |
| Ising bin200, colonne m | passé causal, 10 fenêtres | 91 (adaptée de 240) | 100,0 | résolution grossière, 10 références seulement, nommé |
| Finance contre référence solaire fournie | solaire, 258 fenêtres | 240 | 2,7 | décalage inter-domaines visible, cohérent avec la validation |

Fichiers : `checkpoints/rang/exemple_climat_causal.json`,
`exemple_finance_causal.json`, `exemple_ising_causal.json`,
`exemple_finance_reference_solaire.json`.

## Équivalence et autotests

Avant/après (`checkpoints/rang/avant_*.json`, `apres_*.json`) :
`--capabilities` ne diffère que par la route `--private-rang`
(25 -> 26) et l'autotest `private_rang` (23 -> 24) ;
`--private-ancres-c1c8` Ising colonne m identique sauf
l'empreinte canonique source dans la qualification.
Autotests : rang **11/11**, qualification 5/5, C1-C8 7/7,
mono-feature 14/14, garde m 9/9, intégration v6.2 11/11,
hybride 10/10. Compilation OK.

## Limites et suite nommée, non lancée

- Validation inter-domaines non tenue ; le produit n'est pas
  démontré comme rang transférable entre domaines différents.
- Lecture causale même domaine implémentée et illustrée, pas
  validée : il faudrait un protocole gelé roulant (référence =
  passé causal de B seulement, rang de la position courante, AUC
  et couverture sur positions futures) avant toute affirmation.
- Préparation des séries à déclarer par l'appelant : la route ne
  détend pas ; comparer une période brute à une référence de
  résidus, ou l'inverse, n'a pas de sens et n'est pas gardé par
  le code au-delà de la qualification.
- Fenêtres de référence chevauchantes : rang descriptif, pas
  d'intervalle de confiance ; résolution du rang limitée par le
  nombre de fenêtres (10 références = pas de 10 points).
- Événement dev15 par construction (ratio de volatilité), pas
  vérité terrain ; climat 6 événements ; un représentant par
  classe ; variante d'estimateur nommée au protocole (dev15 :
  Higuchi kmax=10 et SampleEn lissée sur résidus ; route :
  estimateurs natifs sur la période fournie).
- Pistes seulement sous nouveau protocole gelé : composite en
  percentiles bornés par trait au lieu de z, coefficients appris
  sur calibration étiquetée comme en dev15, référence causale
  même domaine en validation roulante. Rien de tout cela n'est
  fait ni revendiqué ici.
- Ne démontre ni régime, ni référence 4, ni T_log, ni prédiction
  clinique, financière ou climatique. Aucune conclusion de ce
  type. Privé, rien publié.
