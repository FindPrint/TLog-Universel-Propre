# Protocole gelé — Réparation 1 : découplage garde m / candidat transition
28 déc. 2026, écrit et haché AVANT toute génération de cette réparation.
Privé, rien publié. Aucun réglage après lecture des résultats.
Monolithe propre 2.3.0 NON modifié (intégration par le coordinateur
seulement si ça tient) : `monolith/TLog_Universel_Propre.py`,
SHA-256 `3d541225e7f79b150254e14d0223440c55221939d2e3508c5aaf49300feab5b6`,
importé en lecture pour `cascade_nulls`, `_cascade_scan`,
`garde_m_declaration`. Toute la réparation vit dans le harnais.

## Point de départ (verrou 1, rapport lu avant protocole)
d(m) sur rampe ordonnée bruitée = artefact (d ≈ m, 17/18 Ising,
sigmoïde+bruit 9/9) : garde fondée pour dimension/seuil-4/T_log.
Mais son branchement bloque aussi le candidat `transition` alors
que cascade+nuls portent une évidence séparée (seuils 2,20–2,32,
p Holm 0,03). Point dur : la sigmoïde+bruit rejette les 3 nuls,
seule la garde la bloque — découpler sans protection laisserait
passer les rampes lisses. Deux défauts de garde démontrés :
(1) TwoNN seul déclenche sur tendance lisse (pente 1,17, 12/18,
contre LevinaBickel plateau 0,20, 0/18) ; (2) échappatoire par le
haut à bruit bas (S=64 : pente TwoNN 1,39 > 1,3 sort de la fenêtre
[0,7 ; 1,3], alerte seuil-4 gardée alors que d suit m).

## Réparation testée (harnais seulement, candidat ≠ régime démontré)
### A. Candidat transition découplé
`CANDIDAT_TRANSITION_DECOUPLE` si et seulement si les trois tiennent :
(a) Cascade+nuls : `cascade_nulls` du monolithe, statut `LECTURE`
    (anti-bord strict), nuls `iaaft,blocs,residus` (aucun IID),
    n_null = 99, graine 20261229 (neuve), p empiriques du score
    maxsep corrigées Holm sur les 3 nuls, p ajustée max ≤ 0,05.
(b) Protection rampe lisse — pic de fluctuation au seuil : une
    transition vraie fluctue davantage près du seuil
    (susceptibilité), une rampe lisse à bruit homogène non.
    Résidus = x − tendance Savitzky-Golay fenêtre 15, polynôme 3,
    bord reflect ; v(i) = moyenne mobile centrée fenêtre 21 des
    résidus² (bord edge) ; k = round(threshold_pct × n / 100) ;
    central = {i : |i−k| ≤ 0,10 n} ; flancs =
    {k−0,35n ≤ i ≤ k−0,20n} ∪ {k+0,20n ≤ i ≤ k+0,35n} ∩ [0, n),
    au moins 10 points de chaque côté sinon protection échouée ;
    R = médiane(v central) / médiane(v flancs poolés).
    Protection tenue si R ≥ 2,0 ET argmax(v) à ≤ 0,15 n de k.
(c) Stabilité échelles : seuils pct du scan cascade aux pas 1/2/5
    (`_cascade_scan` monolithe), au moins 2 échelles valides,
    dispersion max−min ≤ 20 points.
La garde m (ancienne et réparée) est lue et rapportée mais ne
bloque PAS le candidat. Elle bloque seulement les prétentions
dimension / seuil-4 / T_log : si artefact réparé, ces prétentions
sont `REFUSEES` (comptées) ; aucun T_log n'est accordé comme
démontré dans ce test, dans aucun cas. Pas de votes d'ancres
(verrou 2 : les votes ferment la porte, la cascade sépare) :
le candidat ne prétend ni saturation ni surge, seulement
« cassure + pic de fluctuation compatibles transition ».
Comparaison appariée descriptive : candidat ancien couplé =
candidat découplé ET ancienne garde ≠ ARTEFACT (isole l'effet
garde, sans votes).

### B. Garde m réparée (candidate harnais, pas dans le monolithe)
Depuis les mêmes d(m), m = 2..8, retard 1, pentes/corrélations
du monolithe (`garde_m_declaration`) :
- suit_est réparé : pente ≥ 0,7 (AUCUNE borne haute) ET
  corrélation ≥ 0,9. Ferme l'échappatoire S=64 (pente 1,39).
- `ARTEFACT_M_REPARE` si LevinaBickel suit, OU (TwoNN suit ET
  pente LevinaBickel ≥ 0,5 ET corrélation LevinaBickel ≥ 0,9).
  TwoNN seul sur lisse (LB plateau ~0,2) ne déclenche plus ;
  TwoNN + LB modérément croissante (S=64 : LB 0,69) déclenche.
- Sinon `D_NE_SUIT_PAS_M_REPARE` si testable, `NON_TESTABLE` sinon.
Ancienne garde lue en parallèle sur chaque série (apparié).

## Bras gelés (graines neuves, jamais utilisées aux trois verrous :
401–443 et 20261228 là-bas ; ici 7101–7536 et 20261229)
n = 200 points ordonnés sauf mention. Générateurs harnais,
formules dans `scripts/` ; vérités (Tc Onsager 2,269185, Kc
Kuramoto gaussienne 1,5958, pc percolation site 0,592746)
jugement post-hoc du harnais seulement, jamais dans la règle.
- T1 Ising transition : rampe T 1,5→3,5, damier Metropolis
  périodique, départ tout +1, 20 balayages/point, snapshot,
  flux m, contrôle T. L16 graines 7101–7106, L32 7111–7116 (12).
- T2 Kuramoto : N=256, ω ~ N(0,1) par graine, K 0,2→3,2,
  continuation θ, Euler dt=0,05, 1000 pas au premier K puis
  200 pas/K, flux r moyen des 20 derniers pas, contrôle K.
  Graines 7201–7206 (6).
- T3 Percolation site 2D : L=64, p 0,30→0,75, réseau frais par
  point, flux fraction du plus grand amas (4-connexité, non
  périodique), contrôle p. Graines 7301–7306 (6).
- F témoins SANS transition, faux positifs primaires (40) :
  F1 sigmoïde centre 38 % n, largeur 8, amplitude 1→0 + bruit
  gaussien sd 0,02/0,05/0,10, graines 7401–7404 chacune (12) ;
  F2 sigmoïde centre 50 %, largeur 15, sd 0,05, 7411–7414 (4) ;
  F3 rampe linéaire 1→0 + bruit sd 0,05, 7421–7424 (4) ;
  F4 exponentielle saturante exp(−t/40) + bruit sd 0,05,
  7431–7434 (4) ; F5 Ising sans transition L16 : basse
  T 0,1→1,9 graines 7441–7444, haute T 3,0→5,0 graines
  7451–7454 (8) ; F6 blanc gaussien 7461–7464, AR(1) φ=0,9
  7471–7474 (8). Contrôle = T pour F5, pas sinon.
- A adversarial secondaire, DESCRIPTIF hors FP primaire, limite
  de mimétisme nommée d'avance (8) : A1 sigmoïde F1 + bruit
  hétéroscédastique sd(t) = 0,02 + 0,13·exp(−((t−76)/15)²),
  graines 7481–7484 ; A2 sigmoïde F1 + bruit AR(1) φ=0,9
  d'écart-type marginal 0,05, graines 7491–7494. Un passage A1
  ne réfute pas la protection primaire : il borne ce qu'elle
  lit (un pic de fluctuation construit passe ; candidat ≠ preuve).
- G bras garde réparée en plus des séries ci-dessus :
  G1 Ising rampe transition L16 bruit réduit, moyenne de m sur
  S snapshots séparés de 2 balayages : S=64 graines 7501–7506,
  S=16 graines 7511–7516 (12) ; G2 transformations appariées des
  12 séries T1 : tendance seule (moyenne mobile 11) et trié
  décroissant (24 lectures) ; G3 sigmoïde pure déterministe,
  (centre, largeur) ∈ {(76,8), (100,15), (60,5)} (3) ;
  G4 logistique r=3,9, n=512, 500 transitoires jetés,
  graines 7521–7526 (6) ; G5 Lorenz x, σ=10 ρ=28 β=8/3, RK4
  dt=0,01, échantillonné chaque 5 pas, n=512, conditions
  initiales perturbées par graine 7531–7536 (6).
Garde ancienne + réparée lues sur T, F, A, G (toutes séries).

## Critères de décision écrits avant résultats
`REPARATION_TIENT` si les quatre tiennent :
1. Sensibilité : candidats Ising T1 ≥ 9/12 ET transition poolée
   T1+T2+T3 ≥ 17/24.
2. Faux positifs : FP primaires F ≤ 2/40 ET sigmoïde+bruit
   F1+F2 = 0/16.
3. Garde réparée : artefact S=64 ≥ 5/6 (échappatoire fermée) ET
   non-artefact sur lisses G2+G3 ≥ 24/27 (TwoNN lisse réparé) ET
   non-artefact logistique+Lorenz G4+G5 ≥ 10/12 (vraie basse
   dimension non bloquée) ET artefact sur F1+F2+blanc ≥ 16/20
   (la garde bloque toujours le bruit/rampes bruitées).
4. Découplage effectif : ≥ 1 candidat transition que l'ancienne
   garde aurait bloqué (gain démontré) ET 0 prétention
   seuil-4/T_log accordée sous artefact réparé (vérifié compté).
`ECHEC` si FP primaires ≥ 6/40, ou sensibilité poolée ≤ 12/24,
ou artefact S=64 ≤ 2/6. `MIXTE` sinon, chiffres qui empêchent
de trancher nommés. Aucun verdict forcé.
Secondaire descriptif, sans critère : taux candidat A1/A2, R et
p Holm médians par bras, seuils cascade vs vérités post-hoc,
ancienne vs réparée appariées par bras, candidats anciens
couplés, dispersion échelles.

## Limites déclarées d'avance
6 graines par cellule système (comptes bruts) ; protection =
pic de fluctuation, mimétisable par construction (A1) et
absente si le système transite sans pic de variance du flux
déclaré ; Kuramoto continuation (hystérésis possible), r moyenné
20 pas ; percolation réseau frais (fluctuations d'ensemble, pas
temporelles) ; rampe Ising chauffante 20 balayages (hystérésis
près Tc) ; Holm intra-run seulement, taux FP empirique = endpoint
(72 runs cascade, multiplicité inter-runs non corrigée, nommée) ;
garde réparée = candidate harnais, seuils 0,7/0,5/0,9 hérités/
posés avant données neuves, pas une calibration ; n=200,
estimateurs d bruités. Référence 4, T_log universel, régime
démontré, prédiction : non démontrés, ce test ne les accorde pas.
Provenance : 100 % synthétique maison, formules/graines ici et
dans les scripts, données CSV + résultats JSON + manifeste
SHA256. Privé, rien publié.
