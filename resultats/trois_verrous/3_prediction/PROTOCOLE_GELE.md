# Protocole gelé — Verrou 3 : prédiction contre baselines (28 déc. 2026)

Écrit et haché (SHA-256 dans `PROTOCOLE_GELE.sha256`) **avant** toute
génération de série, tout score et tout résultat de ce verrou.
Aucun réglage après lecture du test B. Privé, rien publié.
Monolithe propre 2.3.0 inchangé :
`monolith/TLog_Universel_Propre.py`, SHA-256
`3d541225e7f79b150254e14d0223440c55221939d2e3508c5aaf49300feab5b6`,
11 116 lignes. Aucune intégration au monolithe dans ce verrou ;
tout score nouveau éventuel reste dehors, nommé diagnostic.

Précédent nommé (pas un résultat de ce verrou) :
`RAPPORT_PORTES_SYSTEMES.md` — prédiction supérieure 0/16
(10 `ECHEC_BASELINE`, 6 `NON_DEMONTREE`), Brier candidat toujours
au-dessus de la persistance ; rang médiane AUC 0,776 (dev15) sans
alarme démontrée, rang causal domaines nouveaux 0,561 (dev22).
Ce verrou diffère du précédent sur trois points déclarés d'avance :
(1) séries temporelles à paramètre dérivant (pas des balayages
ordonnés), (2) chaque méthode, baselines comprises, reçoit la même
calibration logistique apprise sur le seul jeu A, (3) persistance
strictement causale avec embargo (événements seulement résolus,
voir plus bas), là où le pas d'origines 2 < horizon 5 du précédent
laissait le taux passé inclure des événements non encore résolus.

## Question primaire et critère de succès gelé

Le score candidat du monolithe (composite de rang C2/C4/C6, voir
plus bas), calibré sur A seulement, prédit-il l'événement futur
défini ci-dessous, sur le test B jamais vu, mieux que chacune des
trois baselines persistance / AR1 / tendance lisse, mêmes fenêtres,
mêmes origines, même horizon, même calibration ?

Verdict primaire, un seul, sur B regroupé (toutes familles) :

- `PREDICTION_SUPERIEURE_DEMONTREE` seulement si **toutes** les
  conditions tiennent : (a) événements B regroupés >= 50 et
  >= 10 dans chaque famille de transition ; (b) Brier candidat
  strictement inférieur au Brier de chaque baseline, et IC95
  bootstrap par grappes (séries) de chaque différence
  candidat − baseline entièrement sous 0 ; (c) rappel candidat
  >= 0,50 et taux de faux positifs candidat <= 0,20 au seuil
  d'alarme calibré sur A ; (d) AUC candidat >= 0,70.
- `NON_DEMONTREE` si la condition (a) échoue (événements
  insuffisants), sans conclure à l'échec.
- Sinon `ECHEC_BASELINE` : au moins une condition (b), (c) ou (d)
  échoue avec assez d'événements. Les conditions une à une sont
  rapportées ; aucun critère de remplacement après coup.

Résultats par famille, témoins seuls, sous-ensemble d'origines non
chevauchantes et transfert leave-one-family-out (LOFO) sont
descriptifs/secondaires : ils ne changent pas le verdict primaire
et ne fondent aucune affirmation de succès par famille.

## Systèmes, générateurs exacts, graines

Séries synthétiques maison, longueur n = 1500 partout, observable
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

Graines disjointes, jamais réutilisées entre calibration et test :

- **A calibration seulement** : graine = 41000 + 1000·famille + s,
  s = 0..9 (10 séries par famille, 80 séries).
- **B test jamais vu** : graine = 52000 + 1000·famille + s,
  s = 0..19 (20 séries par famille, 160 séries).

Les familles B sont les mêmes familles qu'en A (graines nouvelles) :
le primaire teste la généralisation à des réalisations nouvelles,
pas à un domaine nouveau. Le transfert de domaine est testé en
secondaire LOFO (calibration A sans la famille testée).

## Origines, fenêtre, horizon, événement (définis avant)

Walk-forward causal strict, identique pour les quatre méthodes :

- Fenêtre passée W = 200 : P = x[t−199 .. t] (indices inclus).
- Horizon H = 75. Origines t = 199, 224, …, 1424 (pas 25,
  50 origines par série, t + H <= 1499 toujours).
- Événement (étiquette, futur seulement, jamais un trait) :
  y = 1 si |moyenne(x[t+1 .. t+75]) − moyenne(x[t−74 .. t])|
  > 0,75 · sd(P) (sd avec ddof = 1), sinon 0. Changement de
  moyenne en valeur absolue : agnostique au sens (chute fold,
  hausse Kuramoto/Ising/branchement, branche pitchfork ±).
  Les transitions d'amplitude/variance sans changement de moyenne
  (ex. Hopf) sont hors périmètre, nommé en limite.
- Chevauchement : pas 25 < horizon 75, origines voisines corrélées.
  Les IC regroupés utilisent donc un bootstrap par grappes
  (séries entières). Sensibilité secondaire : origines t = 199,
  274, … (une sur trois, horizons disjoints), mêmes métriques,
  sans effet sur le verdict.

## Scores à l'origine t (passé seulement, même fenêtre P)

**Candidat monolithe (primaire)** : traits `rang_traits(P)` du
monolithe inchangé — C2 Higuchi, C4 lag-1 (`c4_ralentissement`),
C6 SampleEn — orientés selon `RANG_TRAITS` du monolithe
(C2 +, C4 −, C6 + ; orientation héritée de dev15, non retournée
ici). Composite = moyenne des z orientés disponibles, standardisés
par moyenne/sd des traits orientés sur **toutes les origines A
regroupées** (constantes de calibration A, jamais B) ; c'est la
formule de `rang_score_traits` du monolithe, recalculée avec des
constantes A précalculées pour le coût, avec vérification
d'équivalence numérique contre `rang_score_traits` sur un
échantillon d'origines A dans le script de calibration. Si moins
de 2 traits finis : score manquant nommé, probabilité =
prévalence A, pas d'alarme, compté.

**Persistance** : taux d'événements passés **résolus** dans la même
série : origines s de la même série avec s + H <= t (embargo
strict, l'événement de s est entièrement observé à t), score =
(k + 1)/(m + 2) (Laplace ; m = 0 donne 0,5). Aucun événement non
résolu, aucun futur.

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

Étape 1 (script séparé) génère A, calcule les scores A, puis :

- constantes de standardisation des traits candidat (A regroupé) ;
- pour chaque méthode : calibration logistique de Platt
  p = sigmoïde(a + b·z), z = (score − moyenne_A)/sd_A, ajustée sur
  (scores A, y_A) par Newton avec pénalité L2 λ = 1,0 sur b seul,
  **b contraint >= 0** (direction déclarée d'avance ; si la pente
  libre est négative, b = 0 et a = logit(prévalence A bornée
  [0,001 ; 0,999]) ; la pente libre est rapportée en diagnostic) ;
- seuil d'alarme par méthode : grille 0,01..0,99 pas 0,01,
  maximiser le rappel A sous taux de faux positifs A <= 0,10 ;
  égalités départagées par faux positifs A minimal puis seuil le
  plus grand. Si aucun rappel > 0 n'est faisable, seuil = 0,99.

Le tout est écrit dans `resultats/calibration_A.json` avec le
SHA-256 de ce protocole et du monolithe, puis haché. Étape 2
(script séparé) lit cette calibration, refuse de tourner si le
SHA du protocole ne correspond pas, génère B, applique les règles
gelées sans aucun réajustement. Aucune donnée B n'existe avant la
fin de l'étape 1 dans l'exécution de ce verrou.

## Métriques B et intervalles

Par méthode, B regroupé, par famille, transitions regroupées,
témoins regroupés : n origines, n événements, prévalence, Brier,
log-loss (secondaire, p borné [1e-9, 1−1e-9]), AUC
(Mann-Whitney, égalités mi-rang ; `None` si une seule classe),
rappel, taux de faux positifs, précision, TP/FP/FN/TN au seuil A,
taux d'alarme. Avance (lead) candidat et baselines : pour chaque
origine-événement B des familles de transition, première alarme
dans les 4 origines précédentes incluse elle-même ; avance =
t_événement − t_première_alarme (pas), médiane et quartiles parmi
les détectés, fraction détectée avec avance > 0.

IC95 : bootstrap par grappes stratifié par famille (rééchantillon
des 20 séries B de chaque famille avec remplacement, 2000
réplicats, graine 20261228) pour : différences de Brier
candidat − chaque baseline (regroupé), différences d'AUC,
rappel et faux positifs du candidat. Percentiles 2,5/97,5.

## Secondaires et diagnostics (aucun verdict, aucune sélection)

- **LOFO** : pour chaque famille de transition f, constantes
  traits + Platt + seuil recalibrés sur A sans f (témoins et autres
  transitions gardés), appliqués à B famille f ; Brier/AUC/rappel/
  faux positifs candidat et baselines. Teste le transfert de
  famille, pas le primaire.
- **Par classe** : traits `rang_classes_traits(P, n_null=0)` du
  monolithe (C1..C6, C7/C8 None sans nuls, jamais simulés), AUC
  brute B regroupée et par famille, valeur brute sans orientation
  imposée. Diagnostic d'orientation notamment pour C4 (le
  composite primaire oriente C4 en −, le ralentissement critique
  attendrait lag-1 en +) : aucun retournement n'est appliqué au
  primaire, et un AUC de classe élevé ne devient pas un score.
- **Diagnostics hors monolithe nommés** : log du rapport de
  variance (50 derniers / 50 premiers points de P) et pente
  normalisée de P, AUC brute B. Exploratoires, multiplicité non
  corrigée, jamais intégrés, jamais un verdict.
- Métriques A descriptives (mêmes définitions) pour lire
  l'écart calibration/test.

## Anti-fuite, vérifications, provenance

- Scores fonction de P et d'événements résolus seulement ;
  étiquette seule utilise le futur. Vérification logicielle :
  pour un échantillon de séries A, tronquer la série après t ne
  change aucun score à l'origine t (test dans l'étape 1, résultat
  consigné).
- Graines A/B disjointes par construction ; constantes, Platt et
  seuils de A seulement ; vérités de transition post-hoc seulement
  pour nommer les familles, jamais dans un score.
- Données 100 % synthétiques maison (formules ci-dessus), aucune
  donnée externe, aucune conclusion clinique/financière/climatique.
  Python 3.12.3, numpy 1.26.4, scipy 1.11.4 (versions consignées
  aussi dans les résultats). Scripts, scores par origine (CSV),
  calibration, résultats JSON, manifeste SHA-256 et rapport dans
  `checkpoints/trois_verrous/3_prediction/`. Privé, rien publié,
  monolithe inchangé (SHA revérifié en fin de course).
