# Dev22 chantier 4/4 — InformationD1 seul pour C3, protocole gelé avant résultats

Date de gel : 2026-12-28 11:51 UTC, avant toute génération de série de ce
chantier. Privé, tests hors monolithe, rien publié, monolithe non modifié.
Chantier 4/4 dev22 (les chantiers 1–3 tournent en parallèle : la copie
privée peut bouger sous eux, elle n'est ni importée ni modifiée ici ;
son SHA est seulement lu début/fin).

## Contexte et provenance

- Dev8 (`RAPPORT_DEV8.md`, SHA-256 `4e3a3d70…fae1c2`) : C3
  criticité-transition (médiane des d des 5 champs ancienne C2) AUC
  0,538 [0,326 ; 0,761] sur graines nouvelles, non tenue ; Ising 1,000,
  logistique 0,000.
- Dev9 chantier 2 (`RAPPORT_DEV9_2.md`, SHA-256 `415088ee…d08419`) :
  balayages fins, C3 médiane réagit sur Ising seulement (0,824) ;
  champs contradictoires, composition de la médiane variable ;
  InformationD1 seul réagit proprement sur deux familles (Ising AUC
  proche/loin 1,000, branchement 0,806, Kuramoto 0,648 partiel,
  logistique 0,500). Le rapport nomme explicitement : choisir
  InformationD1 après coup serait du post-hoc, piste à geler avant un
  nouveau test sur graines neuves. C'est exactement ce chantier.
- BoxCounting : meilleur marqueur critique dev7B (AUC 0,924, direction
  critique plus haut, seuil Youden ≥ 1,038), champ de l'ancienne C1,
  pas de C3. Il entre ici comme comparateur externe à la classe, même
  direction figée, pas comme membre de C3.
- Batterie : fonctions de l'original stable
  `~/workspace/tlog-archive-retest-2026-12-27/monolith/TLog_V3_2_4_Universel_Candidate.py`,
  SHA-256 `f89401dc3e894aa3c42a909b67e0fb75baa36d65d9d2024ffe09a8ec3fa70464`,
  importé en lecture seule, bytecode désactivé, mêmes appels que
  `_v25_legacy_battery` / dev9_2 pour les 5 champs C3, plus
  `box_counting_fd(x)` pour BoxCounting. Copie privée au gel :
  `a17b6068c162633587f92816f8f61c42cdc0a1a8ca2f563d466aa4e6e5b02b2f`
  (lecture seule, peut bouger sous les chantiers parallèles, nommé).

## Question

Sur graines neuves jamais utilisées, InformationD1 seul sépare-t-il
critique vs non-critique mieux que la médiane C3 actuelle, et où se
situe BoxCounting seul sur la même échelle ? Aucune moyenne entre
scores, aucun score combiné nouveau, aucune intégration au monolithe
dans ce chantier quel que soit le résultat.

## Séries (recettes dev7B/dev8/dev9_2 reprises telles quelles, n=2000)

4 familles de criticité × 3 systèmes (1 critique, 2 témoins lointains,
un par côté, exactement les systèmes dev8) × 16 graines neuves
= 192 séries. Observables scalaires uniques, comme avant.

- Ising L=48, damier, burn 2000, m(t) : T=1,9 / Tc=2,269185314
  (Onsager) / T=2,9.
- Kuramoto N=90, ω~N(0,1), dt=0,05, burn 1000, R(t) : K=0,6 /
  Kc=1,596 / K=2,6.
- Branchement Poisson + immigration 1, Z0=50, burn 500, log1p(Z)
  (bascule log si Z>1e6, recette dev7B) : m=0,65 / 1,0 / 1,35.
- Logistique, burn 500, x(t), x0=0,2+0,6·U : r=3,2 /
  r∞=3,569945672 / r=3,9.

Graines neuves : `987654000 + famille_id*100000 + i*101`, i=0..15,
famille_id dev7B (ising 4, branchement 5, kuramoto 6, logistique 7).
Base 987654000 vérifiée absente des scripts/protocoles du dépôt privé
au gel (grep, seuls des fragments décimaux 0,987654… existent) ;
aucun recouvrement avec dev7 (2027122700+), dev8 (2027122800+),
dev9 (2027122900+) ni les autres bases 2026…/2027… relevées.
Appariement conservé comme dev7B/dev8 : même graine de famille pour
les 3 systèmes d'une famille (mêmes conditions initiales/innovations
de départ ; logistique : même x0). Conséquence nommée : les séries
d'une famille ne sont pas indépendantes entre systèmes, les IC
bootstrap par série sont donc optimistes sur ce point.
Checkpoint reprenable json+npz par série dans `series/`.

## Scores et directions figées avant résultats (jamais retournées)

Trois scores en d brut, aucun percentile calibré, aucune imputation :

1. **InformationD1 seul** = `information_d1(x)`.
2. **C3 médiane** = médiane des d valides des 5 champs
   (CorrelationD2 `correlation_d2(x, method="A2")`, InformationD1,
   TwoNN `two_nn_series(x)`, VisibilityGraph
   `visibility_graph_dimension(x)`, FisherInfo
   `fisher_information_metric(x)`) ; composition/validité par champ
   rapportées, comme dev9.
3. **BoxCounting seul** = `box_counting_fd(x)`.

Direction figée pour les trois, héritée dev7B/dev8 : **critique plus
haut que non-critique** (AUC > 0,5 = dans la direction). Une AUC
< 0,5 est un échec/inversion nommé, jamais retournée après coup.
Champ invalide (None/non fini) : série exclue de l'AUC de ce score
seulement, comptes de validité rapportés par score×famille×système.
Garde de validité figée : si un score est valide sur < 80 % des
séries d'une famille, le verdict de ce score pour cette famille est
« non concluant (validité) » quelle que soit l'AUC.

## Critères AUC gelés avant résultats

Principal : AUC pooled critique (64 séries) vs non-critique (128),
toutes familles, logistique incluse (comme dev8, pas d'exclusion
après coup). Secondaires figés : AUC par famille (16 vs 32), pooled
hors logistique (48 vs 96, secondaire dev8), AUC par côté
(critique vs témoin sous seul ; critique vs témoin sur seul),
médianes critique/non-critique par score et par famille.
IC95 : bootstrap par série stratifié famille×étiquette (composition
préservée), 10 000 tirages, graine bootstrap 987654999, percentiles
2,5/97,5 ; mêmes rééchantillonnages pour les trois scores, donc
deltas appariés.

Lecture de verdict par score, reprise de dev8, sur l'AUC pooled
principale : **tenue** si AUC ≥ 0,75 et borne basse IC95 > 0,5 ;
**compatible non concluante** si AUC > 0,60 sans remplir les deux,
ou AUC ∈ [0,55 ; 0,75] avec IC excluant 0,5 ; **non tenue** si
AUC ≤ 0,55 ; **inversée** si AUC < 0,45. Cohérence par famille
rapportée à côté, jamais moyennée entre scores ni entre classes.

Critère comparatif figé (le cœur du chantier) : InformationD1 seul ne
justifie de remplacer la médiane C3 que si **les trois** tiennent :
(a) D1 tenue au critère pooled ci-dessus ; (b) avantage net
AUC(D1) − AUC(C3 médiane) ≥ 0,10 en pooled **et** IC95 bootstrap
apparié du delta excluant 0 ; (c) AUC D1 par famille ≥ 0,60 dans au
moins 3 familles sur 4 (pas un signal porté par une seule famille).
Sinon : remplacement non justifié sur ce banc, quelle que soit
l'AUC D1 isolée. Même lecture descriptive pour BoxCounting
(delta vs C3 et vs D1 rapportés, aucun remplacement de classe
proposé depuis ce chantier : BoxCounting n'est pas un champ C3).
Aucun seuil de décision (Youden ou autre) ajusté ici : la question
est la séparation, pas un seuil transportable.

## Limites connues d'avance

Étiquettes par construction ; observable scalaire unique par famille
(les verdicts portent sur m, R, log1p Z, x, pas sur les systèmes
entiers) ; Kc théorique N infini pour N=90 ; branchement m=1,35 en
log est une rampe non stationnaire parmi les non-critiques ;
logistique : point d'accumulation ≠ ralentissement critique,
contradiction connue depuis dev7B/dev8, incluse au principal et
isolée au secondaire hors-logistique ; graines appariées entre
systèmes d'une famille (IC optimistes) ; CorrelationD2 souvent
invalide, composition C3 variable (mesurée, pas corrigée) ;
16 graines/système : IC par famille encore larges. Référence 4 et
T_log non testés ici. Aucun réglage après coup : tout écart à ce
protocole sera nommé dans le rapport.
