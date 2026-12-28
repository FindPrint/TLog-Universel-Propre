# Protocole gelé — Verrou 1 : garde m sur Ising rampe ordonnée
28 déc. 2026, écrit et haché AVANT toute génération de ce verrou.
Privé, rien publié. Aucun réglage après lecture des résultats.

## Question
Sur les rampes Ising B (L12–L32), la garde anti-artefact m du
monolithe propre 2.3.0 (`~/workspace/tlog-prive-niveau-superieur/
monolith/TLog_Universel_Propre.py`, SHA-256
3d541225e7f79b150254e14d0223440c55221939d2e3508c5aaf49300feab5b6)
a bloqué 4/4 candidats `transition` et le T_log (garde m 10/16),
alors que les seuils cascade 2,17–2,34 encadraient Tc Onsager
2,269185 (vérité post-hoc du harnais seulement, jamais dans le
pipeline ni dans le code du monolithe). Trancher : la pente d(m)
proche de 1 sur rampe ordonnée est-elle (H_artefact) la dimension
du bruit d'échantillonnage lue par le plongement retardé — d ≈ m
par construction, garde fondée pour toute prétention dimension/
T_log/seuil-4 — ou (H_signal) une structure vraie du système que
la garde rejette à tort ?

Mécanisme gelé du monolithe (lu avant protocole, non modifié) :
`garde_m_declaration` calcule d(m), m = 2..8, retard 1, nombre de
vecteurs delay constant (n − max(m)), estimateurs TwoNN (trim
0,10) et LevinaBickel (k=10) sur le flux principal déclaré.
« Suit m » par estimateur : pente OLS d vs m dans [0,7 ; 1,3] ET
corrélation ≥ 0,9. Statut `ARTEFACT_M_SUSPECT` si ≥ 1 estimateur
suit m ; `D_NE_SUIT_PAS_M` sinon (si testable). Dans
`--evaluate-gates`, ce statut rejette le candidat et bloque T_log.

## Bras gelés (graines neuves, jamais vues ; flux principal m sauf mention)
Générateur harnais (hors monolithe, agnostique : aucun réglage
spécifique Ising dans le monolithe) : Ising 2D damier Metropolis
périodique, chauffage, départ tout +1, 20 balayages d'équilibration
par point de contrôle sauf bras D ; snapshot unique sauf bras D.
n = 200 points ordonnés sauf bras D résolution.

- A. Rampe transition : T 1,5→3,5, L ∈ {8,12,16,24,32,48},
  graines 401,402,403 (18 séries). Flux secondaires lus sur les
  mêmes séries : abs_m, energy.
- B. Rampes sans transition (même générateur) : basse T 0,1→1,9
  (ordonnée), haute T 3,0→5,0 (désordonnée), L ∈ {16,32},
  graines 411,412,413 (12 séries). Largeurs différentes de A :
  limite nommée d'avance.
- C. Stationnaires Ising (série temporelle m(step), burn-in 200
  balayages, 5 balayages entre points, départ aléatoire) :
  T ∈ {1,5 ; 2,27 ; 3,5}, L ∈ {16,32}, graines 421,422,423
  (18 séries). T=2,27 choisi par le harnais près de Tc pour le
  contraste ; le pipeline ne voit que m(step).
- D. Réduction de bruit / résolution, rampe transition L16
  (L32 pour S=16 seulement), graines 431,432,433 :
  moyenne de m sur S ∈ {1,4,16,64} snapshots séparés de
  2 balayages après équilibration (S=1 = bras A à graine
  différente) ; et résolution n ∈ {100,400,800} points
  (S=1). La courbe de transition est préservée, seul le bruit
  d'échantillonnage / le pas change.
- E. Témoins négatifs génériques n=200, graines 441,442,443 :
  bruit blanc gaussien ; AR(1) φ=0,9 ; AR(1) φ=0,5 ;
  sigmoïde lisse déterministe (centre 38 % de n, largeur 8 pts,
  amplitude 1→0) + bruit gaussien sd ∈ {0,02 ; 0,05 ; 0,10}
  (rampe sans physique) ; sigmoïde seule sans bruit.
- F. Transformations appariées de chaque série du bras A
  (décomposition tendance/bruit, même graine dérivée +10000) :
  flux permuté (marginales gardées, ordre cassé) ; tendance
  seule (moyenne mobile centrée fenêtre 11) ; résidus seuls
  (m − tendance) ; flux trié décroissant.

## Mesures gelées (monolithe importé, non modifié)
1. Primaire, toutes séries : `garde_m_declaration(x, m=2..8,
   retard=1)` — d(m) par estimateur, pentes, corrélations,
   statut, d(m=4) dans [3,5 ; 4,5] (alerte brute seuil-4).
2. Secondaire : retard ∈ {2,5} et m étendu 2..12 sur bras A
   (L16/L32), E blanc/AR0,9/sigmoïde+bruit0,05, F permuté/résidus.
3. Portes, sous-ensemble gelé (9 runs) : `--evaluate-gates`
   protocole identique au lot B (graine 20261228, n_null 99,
   alpha 0,05, Holm, nuls iaaft,blocs,residus — aucun IID
   mensonger ; permutation interdite par la route), calibration
   externe A inchangée (`checkpoints/portes_systemes/
   calibration_externe_A.json`). Runs : A L16 g401, A L32 g401,
   A L48 g401, B basse L16 g411, B haute L16 g411, D S=64 L16
   g431, E sigmoïde+bruit0,05 g441, E blanc g441, F permuté de
   A L16 g401. Seuil cascade comparé à Tc post-hoc seulement.
   Note gelée : l'alerte seuil-4 interne aux portes utilise
   blanc+IAAFT (conception monolithe) ; seul le statut de
   déclaration pilote le rejet candidat/T_log.
4. Ancres C1–C8 (`ancres_c1_c8`, n_null=0) sur le même
   sous-ensemble, lecture descriptive sans moyenne.

## Critères de décision écrits avant résultats
Endpoint primaire par bras : taux `ARTEFACT_M_SUSPECT`, pentes
médianes TwoNN et LevinaBickel séparées (jamais moyennées entre
estimateurs pour le verdict ; médianes par estimateur rapportées).
- ARTEFACT_CONFIRME si les trois tiennent :
  (i) taux artefact bras A ≥ 0,70 ET écart absolu avec le taux
  poolé des témoins sans transition (B + E blanc/AR/sigmoïde+
  bruit + F permuté/résidus) ≤ 0,25 ;
  (ii) moteur bruit : pente médiane (au moins un estimateur, et
  aucun estimateur en sens inverse ≥ +0,15) baisse de ≥ 0,30
  entre S=1 et S=64 (bras D), ou taux artefact baisse de
  ≥ 50 points ;
  (iii) le signal de transition survit hors garde : seuil
  cascade des portes A L16/L32/L48 dans ±0,20 de Tc post-hoc
  pour ≥ 2/3, ou votes/nuls des portes rejettent les nuls
  (p Holm ≤ 0,05) sur ≥ 2/3 — la transition est réelle, c'est
  d(m) qui lit le bruit.
- SIGNAL_VRAI si : taux artefact bras A ≤ 0,30 alors que témoins
  poolés ≥ 0,70, plateau stable en L (taux ≤ 0,30 pour L ≥ 24)
  et insensible à S (pente médiane S=64 à ±0,15 de S=1) :
  la garde rejetterait une structure vraie.
- MIXTE_NON_TRANCHE sinon, avec les chiffres qui empêchent de
  trancher nommés. Aucun verdict forcé.
Lecture secondaire gelée : tendance seule et sigmoïde sans bruit
attendus `D_NE_SUIT_PAS_M` (courbe 1D) ; si eux aussi suivent m,
la garde lit autre chose que le bruit et le verdict primaire est
rétrogradé en MIXTE. Stationnaires C : descriptif (dynamique
temporelle vraie vs rampe), aucun critère de succès.

## Limites déclarées d'avance
Rampe chauffante 20 balayages/point : hystérésis et ralentissement
critique possibles, snapshot m fluctuant intrinsèque ; 3 graines
par cellule (IC larges, comptes rapportés tels quels) ; largeurs
B différentes ; sigmoïde = modèle de tendance, pas un système ;
d(m) sur n=200 : ~192 vecteurs, estimateurs bruités ; aucun
changement du monolithe sauf bug démontré nommé (préférence :
aucun) ; recommandation éventuelle de découplage garde/candidat
= proposition pour protocole futur, pas appliquée ici.
T_log, référence 4, régime et prédiction : non démontrés sauf
preuve contraire au critère gelé, ce que ce verrou ne teste pas
directement. Privé, rien publié.
