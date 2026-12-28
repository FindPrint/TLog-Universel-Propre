# Protocole gelé — Réparation 3 : orientation C4 apprise sur A seulement (28 déc. 2026)

Écrit et haché (SHA-256 dans `PROTOCOLE_GELE.sha256`) **avant** toute
génération de série à graines neuves, tout score et tout résultat de
cette réparation. Aucun réglage après lecture du test B. Privé, rien
publié. Monolithe propre 2.3.0 **inchangé, jamais modifié ici** :
`monolith/TLog_Universel_Propre.py`, SHA-256
`3d541225e7f79b150254e14d0223440c55221939d2e3508c5aaf49300feab5b6`
(revérifié avant/après). Aucune intégration au monolithe ; toutes les
variantes ci-dessous vivent dehors, dans ce checkpoint.

## Précédent nommé (pas un résultat de cette réparation)

`RAPPORT_TROIS_VERROUS.md` et
`checkpoints/trois_verrous/3_prediction/RAPPORT.md`
(protocole SHA-256
`3d99e0393e8c666fd1f1842be39aa52cfbdc7843a1b07f73935bc51f7ead698f`) :
verdict `ECHEC_BASELINE`. Le composite hérité C2/C4/C6
(C2 +, C4 −, C6 +, orientation `RANG_TRAITS` du monolithe) était
anti-orienté dès la calibration A d'alors (pente Platt libre −0,949,
AUC brute A 0,275 regroupée), réduit à une probabilité constante ;
Brier B 0,1972 contre persistance 0,1776, AR1 0,1892, tendance
0,1927 ; AUC 0,500 contre 0,716/0,697/0,636 ; rappel 0.
Diagnostic B d'alors (exploratoire, multiplicité non corrigée,
aucun score sélectionné) : AUC brute regroupée C4 (lag-1) 0,738
mais par famille de transition 0,380–0,694 ; log-rapport de
variance 0,589 regroupée, 0,567–0,675 par transition. L'orientation
C4 − héritée est opposée au ralentissement critique classique
(lag-1 qui monte) : explication candidate nommée, aucun
retournement appliqué alors. **Cette réparation teste exactement
ce chemin, sous gel, sur graines entièrement neuves** : le signe de
C4 est appris sur la calibration A neuve seulement, jamais sur B,
jamais repris du diagnostic B précédent (qui ne sert qu'à motiver
la question, pas à fixer le signe).

## Question primaire et critère de succès gelé

Question : si le signe de C4 (lag-1) dans le composite C2/C4/C6 est
appris sur A seulement (règle ci-dessous), la variante primaire V1
ainsi orientée, calibrée sur A seulement, prédit-elle l'événement
futur défini ci-dessous, sur le test B neuf jamais vu, mieux que
chacune des trois baselines persistance / AR1 / tendance lisse,
mêmes fenêtres, mêmes origines, même horizon, même calibration ?

Verdict primaire, un seul, sur B regroupé (toutes familles),
**mêmes conditions (a)–(d) que le verrou 3** (pas de déplacement
des poteaux) :

- `PREDICTION_SUPERIEURE_DEMONTREE` seulement si **toutes** les
  conditions tiennent pour **V1 seule** : (a) événements B
  regroupés >= 50 et >= 10 dans chaque famille de transition ;
  (b) Brier V1 strictement inférieur au Brier de chaque baseline,
  et IC95 bootstrap par grappes (séries) de chaque différence
  V1 − baseline entièrement sous 0 ; (c) rappel V1 >= 0,50 et taux
  de faux positifs V1 <= 0,20 au seuil d'alarme calibré sur A ;
  (d) AUC V1 >= 0,70.
- `NON_DEMONTREE` si la condition (a) échoue, sans conclure à
  l'échec.
- Sinon `ECHEC_BASELINE`. Les conditions une à une sont
  rapportées ; aucun critère de remplacement après coup.

Effet de la réparation (descriptif gelé, **pas** un critère de
succès) : signe C4 appris sur A, et comparaison V1 contre V0
héritée sur B (différences Brier/AUC avec IC95 par grappes).
V1 meilleure que V0 sans battre les baselines = orientation
réparée mais prédiction toujours non démontrée, dit tel quel.

Toutes les autres variantes (V0, V2–V6), résultats par famille,
témoins seuls, transitions regroupées, origines non
chevauchantes et transfert leave-one-family-out (LOFO) sont
descriptifs/secondaires : ils ne changent pas le verdict primaire
et ne fondent aucune affirmation de succès. Si seule une variante
secondaire passait les conditions (b)–(d), ce serait un signal à
retester sous nouveau protocole gelé, pas une démonstration.

## Variantes gelées (déclarées avant A et B)

Traits par fenêtre passée P (voir plus bas), estimateurs du
monolithe importés en lecture seule : C2 = `higuchi_fd(P)`
(Higuchi), C6 = `sample_entropy(P)` (SampleEn), et le bloc C4 =
`c4_ralentissement(P)` qui rend `lag1`, `tau_integre`,
`log_tau_integre`, `susceptibilite_variance` (= variance de P).
Représentations C4 gelées : `lag1` brut ; `log_tau` =
`log_tau_integre` ; `log_var` = log(`susceptibilite_variance`)
(transformation monotone déclarée d'avance, la variance brute
ayant des échelles incomparables entre familles ; le signe appris
est le même que pour la variance brute). Série/fenêtre constante
ou trait non fini : trait `None` nommé, jamais imputé.

**Règle d'apprentissage du signe, A seulement, gelée** : pour
chaque trait concerné, AUC sur A **stratifiée par famille** :
pour chaque famille f ayant au moins un événement et un
non-événement parmi les origines A à trait fini, AUC_f
(Mann-Whitney, égalités mi-rang), poids w_f = n_pos,f · n_neg,f ;
AUC_strat = Σ w_f·AUC_f / Σ w_f. Signe appris s = +1 si
AUC_strat >= 0,5, sinon −1. Si AUC_strat est indéfinie (aucune
famille à deux classes), repli nommé : signe hérité du trait
(C2 +, C4 −, C6 +). La stratification vise le timing
intra-famille, pas la discrimination de prévalence entre familles
(limite nommée du verrou 3 : AUC regroupées surtout
entre-familles) ; l'AUC regroupée A et les AUC par famille A sont
rapportées en descriptif, elles ne fixent pas le signe.
Signes appris séparément pour : lag1, log_tau, log_var, et (pour
V6 seulement) C2 et C6.

Standardisation : chaque trait orienté (signe × trait) est
standardisé par moyenne/sd des valeurs orientées sur **toutes les
origines A regroupées** (constantes A, jamais B), comme au verrou
3. Composite = moyenne des z orientés disponibles ; score
manquant nommé si moins de 2 composantes finies (probabilité =
prévalence A, pas d'alarme, compté), sauf V5 (1 composante).

- **V0 `v0_heritee`** (référence) : C2 +, C4 lag1 −, C6 +
  (orientation `RANG_TRAITS` inchangée ; reproduit le candidat du
  verrou 3 sur graines neuves).
- **V1 `v1_lag1_appris`** (**primaire**) : C2 +, C4 lag1 au signe
  s_lag1 appris sur A, C6 +. Seul le signe C4 change par rapport
  à V0, et il vient de A neuf.
- **V2 `v2_tau_appris`** : C2 +, C4 log_tau au signe s_tau appris
  sur A, C6 +.
- **V3 `v3_variance_apprise`** : C2 +, C4 log_var au signe s_var
  appris sur A, C6 +.
- **V4 `v4_c4_triple_appris`** : trois blocs — z C2 (+), z C6 (+),
  bloc C4 = moyenne des z orientés de lag1, log_tau, log_var
  (chaque signe appris séparément sur A, chaque z standardisé sur
  A ; bloc fini si >= 2 des 3 représentations finies) ; composite
  = moyenne des blocs finis, manquant si < 2 blocs.
- **V5 `v5_c4_lag1_seul`** : score = s_lag1 · lag1 seul (isole
  l'apport C4, sans C2/C6).
- **V6 `v6_tous_signes_appris`** : C2, C4 lag1, C6 chacun au signe
  appris sur A par la même règle stratifiée (teste si C2/C6 sont
  aussi anti-orientés ; secondaire, multiplicité nommée).

## Systèmes, générateurs exacts, graines neuves

Mêmes générateurs que le verrou 3 (comparabilité déclarée),
séries synthétiques maison, longueur n = 1500 partout, observable
unique par série. Le paramètre de contrôle dérive avec l'indice i
(fraction f = i/(n−1)) ; cette dérive et les vérités de transition
ne sont jamais données aux scores, qui ne voient que l'observable
passé. RNG `numpy.random.default_rng(graine)` par série.

Familles de transition (indice de famille 0..4) :

0. **Fold (double puits)** : dt = 0,05, x0 = 1,0,
   a(f) = 0,2 − 0,9 f (pli à a = −2/(3√3) ≈ −0,385, f ≈ 0,65),
   dx = (x − x³ + a) dt + 0,25 √dt · N(0,1). Observable x.
1. **Pitchfork** : dt = 0,05, x0 = 0,1, μ(f) = −0,6 + 1,2 f
   (bifurcation μ = 0, f = 0,5),
   dx = (μ x − x³) dt + 0,30 √dt · N(0,1). Observable x.
2. **Kuramoto** : N = 80 oscillateurs, ω ~ N(0,1) tirés d'abord,
   θ initiaux uniformes [0, 2π), K(f) = 0,5 + 2,5 f (Kc ≈ 1,6 pour
   ω ~ N(0,1), f ≈ 0,44), dt = 0,05,
   dθ_j = (ω_j + K R sin(ψ − θ_j)) dt + 0,10 √dt · N(0,1),
   observable R (paramètre d'ordre, après chaque pas).
3. **Ising 2D refroidissement** : L = 16, spins initiaux ±1
   uniformes, T(f) = 3,5 − 2,0 f (Tc = 2,269185, f ≈ 0,615),
   un balayage Metropolis damier (sous-réseaux noir/blanc, voisins
   périodiques) par pas, observable |m| après chaque balayage.
4. **Branchement avec immigration** : population P0 = 10,
   m(f) = 0,6 + 0,8 f (critique m = 1, f = 0,5),
   P ← min(Poisson(m·P) + Poisson(5), 100000),
   observable log1p(P). Le plafond 100000 est nommé : après
   explosion, l'observable sature.

Familles témoins sans transition (indices 5..7) :

5. **Blanc** : N(0,1) i.i.d.
6. **AR1 stationnaire** : φ = 0,9, innovation N(0, √(1−φ²)),
   x0 ~ N(0,1), variance stationnaire 1.
7. **Sinus + bruit** : sin(2π i/50) + 0,3 N(0,1).

Graines **neuves**, disjointes entre A et B et disjointes des
graines du verrou 3 (A 41000…, B 52000…) :

- **A calibration seulement** : graine = 71000 + 1000·famille + s,
  s = 0..9 (10 séries par famille, 80 séries, 4 000 origines).
- **B test jamais vu** : graine = 83000 + 1000·famille + s,
  s = 0..19 (20 séries par famille, 160 séries, 8 000 origines).

Les familles B sont les mêmes familles qu'en A (graines nouvelles) :
le primaire teste la généralisation à des réalisations nouvelles,
pas à un domaine nouveau. Le transfert de domaine est testé en
secondaire LOFO (signe + constantes + calibration réappris sur A
sans la famille testée).

## Origines, fenêtre, horizon, événement (définis avant)

Walk-forward causal strict, identique pour toutes les méthodes
(variantes et baselines), comme au verrou 3 :

- Fenêtre passée W = 200 : P = x[t−199 .. t] (indices inclus).
- Horizon H = 75. Origines t = 199, 224, …, 1424 (pas 25,
  50 origines par série, t + H <= 1499 toujours).
- Événement (étiquette, futur seulement, jamais un trait) :
  y = 1 si |moyenne(x[t+1 .. t+75]) − moyenne(x[t−74 .. t])|
  > 0,75 · sd(P) (sd avec ddof = 1), sinon 0. Changement de
  moyenne en valeur absolue : agnostique au sens. Les transitions
  d'amplitude/variance sans changement de moyenne (ex. Hopf) sont
  hors périmètre, nommé en limite.
- Chevauchement : pas 25 < horizon 75, origines voisines
  corrélées. Les IC regroupés utilisent donc un bootstrap par
  grappes (séries entières). Sensibilité secondaire : origines
  t = 199, 274, … (une sur trois, horizons disjoints), mêmes
  métriques, sans effet sur le verdict.

## Scores à l'origine t (passé seulement, même fenêtre P)

**Variantes V0–V6** : traits ci-dessus sur P seulement.
Équivalence vérifiée dans l'étape 1 sur un échantillon d'origines
A : C2/C4 lag1/C6 calculés par `higuchi_fd` /
`c4_ralentissement` / `sample_entropy` égaux à `rang_traits(P)` du
monolithe (écart rapporté) ; composite V0 égal à la formule
`rang_score_traits` à la règle « >= 2 traits » près (le monolithe
accepte >= 1, le verrou 3 et cette réparation exigent >= 2,
déclaré).

**Persistance** : taux d'événements passés **résolus** dans la même
série : origines s de la même série avec s + H <= t (embargo
strict), score = (k + 1)/(m + 2) (Laplace ; m = 0 donne 0,5).

**AR1** : ajusté sur P seulement : φ = corrélation lag-1 de P,
borné [−0,99 ; 0,99], μ = moyenne(P), σ_e = sd des résidus
P[1:] − (μ + φ(P[:−1] − μ)). Distribution gaussienne de la moyenne
future sur H pas sous ce AR1 (moyenne et variance exactes par les
coefficients des innovations), score = probabilité gaussienne de
l'événement défini ci-dessus sous cette distribution.

**Tendance lisse** : droite des moindres carrés sur P (temps
0..199), extrapolation lisse : moyenne future prédite = valeur de
la droite au centre des indices futurs (237 en coordonnées de
fenêtre), écart-type de la moyenne future = sd des résidus / √H,
score = probabilité gaussienne du même événement.

## Calibration sur A seulement, puis gel

Étape 1 (script séparé) génère A, calcule les traits/scores bruts
A, puis, **sur A seulement** :

- signes appris (règle stratifiée ci-dessus) pour lag1, log_tau,
  log_var, C2, C6, avec AUC_strat, AUC regroupée et AUC par
  famille rapportées ;
- constantes de standardisation des traits orientés (A regroupé)
  pour chaque variante ;
- pour chaque méthode (V0–V6, persistance, AR1, tendance) :
  calibration logistique de Platt p = sigmoïde(a + b·z),
  z = (score − moyenne_A)/sd_A, ajustée sur (scores A, y_A) par
  Newton avec pénalité L2 λ = 1,0 sur b seul, **b contraint >= 0**
  (direction déclarée après orientation ; si la pente libre est
  négative, b = 0 et a = logit(prévalence A bornée
  [0,001 ; 0,999]) ; la pente libre est rapportée en diagnostic) ;
- seuil d'alarme par méthode : grille 0,01..0,99 pas 0,01,
  maximiser le rappel A sous taux de faux positifs A <= 0,10 ;
  égalités départagées par faux positifs A minimal puis seuil le
  plus grand. Si aucun rappel > 0 n'est faisable, seuil = 0,99.

Double usage de A nommé : le signe et la calibration Platt/seuil
sont tous deux appris sur A ; les métriques A sont donc
descriptives et optimistes, seul B juge. Le tout est écrit dans
`results/calibration_A.json` avec le SHA-256 de ce protocole et du
monolithe, puis haché (`results/calibration_A.sha256`). Étape 2
(script séparé) lit cette calibration, refuse de tourner si le
SHA du protocole ne correspond pas, génère B, applique les règles
gelées sans aucun réajustement (ni signe, ni constantes, ni
Platt, ni seuil). Aucune donnée B n'existe avant la fin de
l'étape 1 dans l'exécution de cette réparation.

## Métriques B et intervalles

Par méthode, B regroupé, par famille, transitions regroupées,
témoins regroupés : n origines, n événements, prévalence, Brier,
log-loss (secondaire, p borné [1e-9, 1−1e-9]), AUC
(Mann-Whitney, égalités mi-rang ; `None` si une seule classe),
rappel, taux de faux positifs (FP), précision, TP/FP/FN/TN au
seuil A, taux d'alarme. Avance (lead) : pour chaque
origine-événement B des familles de transition, première alarme
dans les 4 origines précédentes incluse elle-même ; avance =
t_événement − t_première_alarme (pas), médiane et quartiles parmi
les détectés, fraction détectée avec avance > 0. Lecture
prudente : horizons chevauchants, l'avance compte des
origines-événements corrélées, pas des transitions distinctes.

IC95 : bootstrap par grappes stratifié par famille
(rééchantillon des 20 séries B de chaque famille avec
remplacement, 2 000 réplicats, graine 20261229) pour : différences
de Brier et d'AUC de chaque variante contre chaque baseline et
V1 − V0 (regroupé), rappel et faux positifs de chaque méthode.
Percentiles 2,5/97,5. Multiplicité des variantes secondaires non
corrigée, nommée : leurs IC sont descriptifs.

## Secondaires et diagnostics (aucun verdict, aucune sélection)

- **LOFO V1** : pour chaque famille de transition f, signe lag1 +
  constantes + Platt + seuil réappris sur A sans f (témoins et
  autres transitions gardés), appliqués à B famille f ; signe
  appris par pli rapporté (stabilité du signe), Brier/AUC/rappel/
  faux positifs V1 et baselines recalibrées de même. Teste le
  transfert de famille, pas le primaire.
- **Stabilité du signe sur A** : AUC_strat, AUC par famille et
  signe LOFO ci-dessus ; un signe qui bascule selon le pli est dit
  instable, pas moyenné.
- **Sensibilité origines non chevauchantes** (une sur trois) :
  mêmes métriques regroupées, sans effet sur le verdict.
- Métriques A descriptives (mêmes définitions) pour lire l'écart
  calibration/test, optimisme du double usage de A nommé.

## Anti-fuite, vérifications, provenance

- Scores fonction de P et d'événements résolus seulement ;
  étiquette seule utilise le futur. Vérification logicielle :
  pour un échantillon de séries A (une par famille), remplacer la
  série après t par 999 ne change aucun trait/score brut à
  l'origine t (test dans l'étape 1, résultat consigné).
- Graines A/B neuves disjointes par construction et disjointes du
  verrou 3 ; signe, constantes, Platt et seuils de A seulement ;
  vérités de transition post-hoc seulement pour nommer les
  familles, jamais dans un score.
- Données 100 % synthétiques maison (formules ci-dessus), aucune
  donnée externe, aucune conclusion clinique/financière/climatique.
  Python 3.12.3, numpy 1.26.4, scipy 1.11.4 (versions consignées
  aussi dans les résultats). Scripts, scores par origine (CSV),
  calibration, résultats JSON, manifeste SHA-256 et rapport dans
  `checkpoints/reparations/3_orientation/` (`PROTOCOLE_GELE.md`,
  `scripts/`, `results/`, `RAPPORT.md`, `MANIFEST_SHA256.txt`).
  Reproduction : `python3 scripts/etape1_calibration_A.py` puis
  `python3 scripts/etape2_test_B.py` depuis ce dossier (graines
  fixes, déterministe). Privé, rien publié, monolithe inchangé
  (SHA revérifié en fin de course).
