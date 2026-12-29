# Rapport — Confrontation, généralisation réservée (29 déc. 2026, privé, rien publié)

## En phrases simples d'abord

**Verdict : NON TENUE.** Sur 4 paires de régimes synthétiques nouvelles,
jamais utilisées pour choisir l'architecture, la confrontation ne bat le
meilleur estimateur seul au seuil gelé de 0,02 nat que dans **2 cas sur 12**
par paire (5 insuffisants, 5 non concluants), et en poolé 1 représentation
sur 3 (`natives` : apport ; `deltas_bruts` et `reponses_calibrees` :
insuffisants). Le critère de tenue gelé avant calcul (≥8/12 apports par
paire, ≥2/3 apports poolés, 0 insuffisant poolé) échoue sur les trois
branches. **Aucune intégration au monolithe, aucune proposition
d'intégration.** Monolithe 2.11.0 intact, SHA-256
`364fff8d07bf1c70125e1ace6c35340e7291a574acfe9beaa647b6fcc08cb138`
(16 006 lignes, vérifié avant et après par le runner).

Ce que ça veut dire, en détail simple : l'apport mesuré sur Bonn
(14/16) ne se transporte pas tel quel à ces régimes-ci. Deux lectures
coexistent et aucune n'efface l'autre. (1) En `natives` (valeurs propres
des 7 estimateurs), la confrontation apporte en poolé (−0,085 nat,
IC95 [−0,111 ; −0,062]) et fortement sur les deux paires difficiles
(confinement/bistable −0,199 ; mémoire longue/courte −0,124). Sur les
deux paires faciles (chaos/périodique, intermittence/oscillation),
l'exactitude test est déjà 1,000 pour le meilleur estimateur seul comme
pour la confrontation : il ne reste presque rien à gagner, et le seuil
de 0,02 nat ne peut pas être franchi (Δ de −0,001 à −0,018).
(2) En `deltas` (réponses aux 11 perturbations, 231 variables pour
120 trajectoires d'entraînement), la confrontation fait souvent *pire*
que le meilleur estimateur seul (poolé +0,033 et +0,024 nat) : sur Bonn
les deltas étaient la force, ici ils coûtent. L'hypothèse nommée, non
prouvée par ce lot : surajustement en haute dimension à petit
échantillon, là où Bonn avait des deltas très informatifs. Le superviseur
secondaire (empilement d'ancres) souffre moins en deltas (poolé −0,020 et
−0,025, non concluants) — constat descriptif hors Holm, pas un verdict.

Ce que ça ne veut pas dire : ni que Bonn était faux (autres données,
autre régime, fuite par patient non mesurable là-bas, aucune ici), ni que
la confrontation est inutile en `natives`, ni quoi que ce soit sur
d_null, d_ref = 4 ou T_log (absents). Analyse seulement, jamais prédiction.

## Guide de lecture

- **Logloss** : perte logarithmique moyenne sur le test, en nats. Plus bas
  = meilleures probabilités. 0,693 = hasard équilibré.
- **Δ logloss** = logloss(confrontation) − logloss(meilleur estimateur
  seul), apparié par trajectoire test. Négatif = la confrontation gagne.
- **Apport** seulement si la borne supérieure de l'IC95 du bootstrap
  apparié (2 000 tirages, graine 20261229) est < −0,02 nat ;
  **insuffisant** si borne inférieure > −0,02 ; sinon **non concluant**.
  Même seuil que Bonn.
- **p brute** = proportion des tirages où Δ ≥ −0,02 ; **p Holm** =
  correction sur la famille primaire déclarée de 15 comparaisons
  (12 par paire + 3 poolées). p = 0 veut dire 0 tirage sur 2 000.
- **Meilleur estimateur seul** : choisi par CV5 en entraînement seulement,
  par paire et représentation, jamais sur le test.
- **Confrontation non collapsante** : les 7 estimateurs entrent distincts
  dans la logistique, jamais moyennés en un scalaire avant le modèle.

## Provenance complète

- **Nature des lignes** : échantillons **synthétiques** générés pour ce
  lot par les formules du protocole gelé ; ni mesures instrumentales, ni
  mots humains. CWRU non téléchargé (préparé seulement, confondant
  d'échantillonnage) : terrain jamais vu = ces 4 paires réservées.
- **Protocole gelé avant génération** :
  `checkpoints/confrontation_generalisation/PROTOCOLE_GELE.md`, SHA-256
  `497ec7c640e1c9d248b22a2d30cae83c335d8c597142bdb7758e3e88a32f8642`.
  Deux errata gelés avant tout résultat et avant tout checkpoint terminé
  (validité du générateur Hénon : échappements vers l'infini, 9/120 ;
  retirage borné insuffisant pour certains (a,b) ; correction finale
  a~U[1,30;1,38], 0 échappée/120, tentatives consignées = 1 partout) :
  `ERRATUM_GELE.md` SHA-256
  `485cebc9e24f648f547ad7fdf23a00787fb2771e82eef3e903fb1b10c5dd6627`,
  `ERRATUM2_GELE.md` SHA-256
  `77809e394d4c75e262b683bf38236cfe4c01395a227ea050f73d286f48fc490f`.
  Seul calcul avant gel : banc de coût chronométré sur séries génériques
  pour choisir N = 1 024 (Bonn : 2 048, écart de coût déclaré au gel).
- **Paires** (120 trajectoires/classe, N = 1 024, centrées-réduites,
  paramètres tirés par trajectoire) : `chaos_periodique` (sinus bruité vs
  Hénon borné), `confinement_bistable` (Langevin un puits vs double
  puits à sauts), `intermittence_oscillation` (volatilité markovienne vs
  AR(2) oscillant), `memoire_longue_courte` (ARFIMA spectral d∈[0,18;0,32]
  vs ARMA(1,1)). Formules et intervalles exacts au protocole gelé.
  Ces générateurs ne sont ni les familles V8.40-A ni Bonn ; « jamais vu »
  vaut pour l'historique de sélection connu ici, réserve nommée au gel.
- **Graines neuves** : base 20261229 ; graine par trajectoire/perturbation
  = 4 premiers octets du SHA-256 de
  `confrontation-generalisation-20261229|<paire>|y<y>|rep<rep>` (et
  `|pert|...|<perturbation>`). Bootstrap `default_rng(20261229)`.
- **Fuite par groupe** : groupe = trajectoire indépendante entière, une
  série par trajectoire, aucune fenêtre ; réplicats 0–59 entraînement,
  60–119 test, par classe et par paire ; ids disjoints et 960 hashes de
  séries distincts assertés par le runner. Sélection, standardisation,
  imputation, calibration, superviseur : entraînement seulement.
- **Estimateurs/perturbations/modèle hérités inchangés** : batterie
  V8.37/Bonn 7 estimateurs (`campagne_v837.py` SHA-256
  `697b7c584c7e2c41b12176e2d2df524703b6c2f5d555a4ad26a13473ceada587`),
  11 perturbations V8.40-A (`v840a.py` SHA-256
  `d9fddcc0c26580e3542b1ee474805109cf599076f1e8a13155b2003c5fe86e9a`),
  logistique L2 λ=1 Bonn/V8.40-B (`v840b.py` SHA-256
  `7e85567a165d7b907f64219d1380fa547a5374a9c1e13613ff924477a69558bb`).
  Représentations `natives`, `deltas_bruts`, `reponses_calibrees` ;
  `deltas_relatifs` exclu avant calcul (doublon de `deltas_bruts` sur
  Bonn, raison au gel). 960 trajectoires × 12 conditions × 7 estimateurs
  = 80 640 lignes, checkpoints individuels par cellule (10 080 lignes
  chacun) : chaos y0 `2770de63…`, y1 `797e05f9…` ; confinement y0
  `ec8d9e78…`, y1 `10fa246d…` ; intermittence y0 `08290e1a…`, y1
  `47a5ea31…` ; mémoire y0 `524fcea4…`, y1 `08496e6b…` (complets dans
  `resultats.json` et `MANIFEST_SHA256.txt`).
- **Ce qui manque, nommé** : aucune donnée réelle dans ce lot ; régimes
  définis par les formules, bruit de mesure inclus là où gelé ; deux
  paires au plafond d'exactitude (voir limites) ; d1 quasi vide (voir
  artefacts). Double exécution GPT en pause depuis le 14 déc. :
  exécution unique ici, nommée. Reproductibilité : deuxième exécution du
  runner (checkpoints relus) donne `resultats.json` SHA-256
  `600b5df701bd2326938789a4c9c2626bbf3f129d4d913b2d29272faa29d62582`,
  `comparaisons.csv` `e607e1bd…`, `modeles.csv` `75fa6195…`, identiques.

## Résultats primaires (15, Holm sur 15)

| Portée | Représentation | Δ logloss (nat) | IC95 bootstrap | p brute | p Holm | Verdict gelé |
|---|---|---|---|---|---|---|
| chaos_periodique | natives | -0.0177 | [-0.0215 ; -0.0138] | 0.884 | 1 | non_concluant |
| chaos_periodique | deltas_bruts | -0.0153 | [-0.0309 ; -0.0046] | 0.7735 | 1 | non_concluant |
| chaos_periodique | reponses_calibrees | -0.0152 | [-0.0300 ; -0.0049] | 0.789 | 1 | non_concluant |
| confinement_bistable | natives | -0.1991 | [-0.2641 ; -0.1337] | 0.0000 | 0.0000 | apport |
| confinement_bistable | deltas_bruts | +0.1057 | [+0.0325 ; +0.1915] | 1.0000 | 1 | insuffisant |
| confinement_bistable | reponses_calibrees | +0.0692 | [+0.0033 ; +0.1517] | 0.998 | 1 | insuffisant |
| intermittence_oscillation | natives | -0.0007 | [-0.0072 ; +0.0067] | 1.0000 | 1 | insuffisant |
| intermittence_oscillation | deltas_bruts | -0.0019 | [-0.0037 ; -0.0002] | 1.0000 | 1 | insuffisant |
| intermittence_oscillation | reponses_calibrees | -0.0020 | [-0.0037 ; -0.0001] | 1.0000 | 1 | insuffisant |
| memoire_longue_courte | natives | -0.1238 | [-0.1892 ; -0.0643] | 0.0000 | 0.0000 | apport |
| memoire_longue_courte | deltas_bruts | +0.0452 | [-0.0995 ; +0.2021] | 0.8065 | 1 | non_concluant |
| memoire_longue_courte | reponses_calibrees | +0.0444 | [-0.0937 ; +0.1963] | 0.804 | 1 | non_concluant |
| POOLED | natives | -0.0853 | [-0.1106 ; -0.0619] | 0.0000 | 0.0000 | apport |
| POOLED | deltas_bruts | +0.0334 | [-0.0087 ; +0.0813] | 0.9965 | 1 | insuffisant |
| POOLED | reponses_calibrees | +0.0241 | [-0.0144 ; +0.0677] | 0.989 | 1 | insuffisant |

Lecture : les 3 apports (2 par paire + poolé `natives`) survivent à Holm
(p = 0,0000). Partout ailleurs, soit le Δ est trop petit pour le seuil
(paires faciles, plafond), soit positif (deltas sur paires difficiles).

## Logloss test par paire (le décor, pas le verdict)

| Paire | Représentation | Meilleur seul (sélection train) | Confrontation | Superviseur (secondaire) | Baseline simple_acf |
|---|---|---|---|---|---|
| chaos_periodique | natives | higuchi 0.0315 | 0.0138 | 0.0128 | 0.0142 |
| chaos_periodique | deltas_bruts | d1_m3 0.0201 | 0.0048 | 0.0111 | 0.0142 |
| chaos_periodique | reponses_calibrees | d1_m3 0.0202 | 0.0050 | 0.0109 | 0.0142 |
| confinement_bistable | natives | beta 0.5219 | 0.3228 | 0.3443 | 0.6025 |
| confinement_bistable | deltas_bruts | higuchi 0.0888 | 0.1944 | 0.0943 | 0.6025 |
| confinement_bistable | reponses_calibrees | higuchi 0.0928 | 0.1621 | 0.0891 | 0.6025 |
| intermittence_oscillation | natives | higuchi 0.0361 | 0.0354 | 0.0293 | 0.0142 |
| intermittence_oscillation | deltas_bruts | higuchi 0.0105 | 0.0086 | 0.0144 | 0.0142 |
| intermittence_oscillation | reponses_calibrees | higuchi 0.0110 | 0.0091 | 0.0144 | 0.0142 |
| memoire_longue_courte | natives | beta 0.3342 | 0.2104 | 0.1961 | 0.5063 |
| memoire_longue_courte | deltas_bruts | higuchi 0.3572 | 0.4024 | 0.2750 | 0.5063 |
| memoire_longue_courte | reponses_calibrees | higuchi 0.3632 | 0.4076 | 0.2737 | 0.5063 |

Baseline `constante` : 0,6931 partout (classes équilibrées). À noter,
descriptif : sur intermittence/oscillation, la baseline simple
(acf1 + différences, 0,0142) bat tous les estimateurs en `natives` ;
sur chaos/périodique elle égale la confrontation. Le régime y est
lisible par l'autocorrélation seule — décor facile, nommé.

## Secondaires (hors Holm, aucun verdict primaire)

- Superviseur vs meilleur seul : apports descriptifs en `natives` sur
  confinement (−0,178), mémoire (−0,138) et poolé (−0,085) ;
  non concluants en deltas poolés (−0,020 / −0,025) là où la confrontation
  complète est insuffisante (+0,033 / +0,024) ; insuffisants sur
  intermittence. L'empilement d'ancres (4 logits) résiste mieux à la
  dimension que la confrontation brute (231 variables) — hypothèse de
  lecture, pas un verdict gelé.
- Confrontation vs meilleure ancre : même dessin que le primaire
  (2 apports `natives`, reste insuffisant/non concluant).
- Estimateurs seuls (test, descriptif) : higuchi domine presque partout
  en deltas ; d1_m5 est constant (0,6931) ; lb_m3/lb_m5 souvent proches
  du hasard sur ces régimes centrés-réduits.

## Artefacts et limites à ne pas perdre

- **d1 quasi vide, comme Bonn** : d1_m5 manquant 960/960 en propre,
  d1_m3 860/960 ; 31–38 couples (estimateur, perturbation) non
  calibrables sur 77 par paire. « 7 estimateurs » = en pratique
  beta, delta_alpha, higuchi, lb_m3, lb_m5 + indicateurs de statut,
  et d1_m3 ponctuel. Ce n'est pas un écart au gel, c'est l'instrument.
- **Plafond sur 2 paires** : chaos/périodique et
  intermittence/oscillation sont séparées à exactitude 1,000 par le
  meilleur estimateur seul ; le seuil d'apport de 0,02 nat y est presque
  inatteignable par construction des régimes choisis au gel. Le verdict
  « insuffisant » y dit « pas d'apport mesurable au seuil », pas
  « confrontation moins bonne » (Δ négatifs mais petits).
- **Dimension des deltas** : 231 variables, 120 trajectoires
  d'entraînement par paire, λ=1 hérité. Le renversement deltas vs Bonn
  peut venir de là, de N = 1 024, ou de régimes où les réponses aux
  perturbations portent moins ; ce lot ne sépare pas ces causes.
  Toute correction (régularisation, réduction) serait un nouveau
  protocole sur familles réservées nouvelles — régler sur ce test-ci
  puis rejuger dessus serait une fuite de sélection.
- Synthétique seulement, étiquettes connues, séries centrées-réduites :
  rien ici ne dit la détection d'un régime inconnu sans étiquettes,
  rien de clinique, aucune prédiction.

## Fichiers

- Protocole + errata gelés, runner, checkpoints individuels par cellule
  (estimateurs + meta paramètres/graines/hashes), `resultats.json`,
  `comparaisons.csv`, `modeles.csv` :
  `checkpoints/confrontation_generalisation/`
- Manifeste : `checkpoints/confrontation_generalisation/MANIFEST_SHA256.txt`
  (vérifié par `sha256sum -c`, rapport inclus).
- Reproduction : `python3 confrontation_generalisation.py` dans ce
  dossier (reprenable, checkpoints non écrasés ; estimateurs ~643 s
  mesurées à la première exécution, analyse seule ~8 s ensuite).
