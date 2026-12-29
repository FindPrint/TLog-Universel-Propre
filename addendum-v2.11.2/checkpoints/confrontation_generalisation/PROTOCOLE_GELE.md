# Protocole gelé — Confrontation, généralisation réservée (29 déc. 2026, privé, rien publié)

Gel écrit AVANT toute génération des familles réservées et avant tout calcul
de résultat de ce lot. Seul calcul antérieur au gel : un banc de coût
chronométré sur séries génériques (bruit blanc, sinus bruité, Hénon,
marches) pour choisir N ; aucune paire du lot, aucun Δ, aucune sélection
d'architecture n'en vient. Toute modification après ce gel = écart nommé,
jamais silencieuse. Le SHA-256 de ce fichier est dans
`PROTOCOLE_GELE.sha256` à côté et revérifié par le runner.

## Question

Sur Bonn (analyse gelée, rapport `RAPPORT_BONN_ANALYSE_GELEE.md`,
SHA-256 `c33fc713c981f93a38829165e17e0aba68772e0d5e90b2e2659474b0b57e1511` ;
runner SHA-256 `f47660ff6115643e3ace809ba7182f5324460d51256875200bd25ccdb70ff089`) :
14 apports / 16 comparaisons primaires de la confrontation contre le
meilleur estimateur seul, seuil 0,02 nat. CWRU non téléchargé (préparé
seulement, confondant d'échantillonnage nommé) : le terrain jamais vu de ce
lot est donc synthétique réservé — 4 paires de régimes nouvelles, jamais
utilisées pour sélectionner l'architecture, les estimateurs, les
représentations ni le seuil (tous hérités de Bonn/V8.40). Question : l'apport
de la confrontation contre le meilleur estimateur seul se généralise-t-il à
ces paires réservées, au même seuil ?

## Familles réservées (synthétiques, graines neuves)

Nature des lignes : échantillons synthétiques générés par les formules
ci-dessous, pas des mesures instrumentales, pas des mots humains.
N = 1 024 points par trajectoire (Bonn : 2 048 ; écart de coût déclaré :
~0,11 s/extraction mesurée à N=1 024 contre ~0,25–0,32 s à N=2 048 sur
séries génériques ; la batterie d'estimateurs, elle, est inchangée).
120 trajectoires par classe et par paire (960 au total), réplicats 0–119.
Chaque trajectoire tire ses paramètres (jitter) et son bruit avec sa propre
graine : graine = 4 premiers octets (little-endian) du SHA-256 de
`confrontation-generalisation-20261229|<paire>|y<y>|rep<rep>` ;
perturbations : `...|pert|<paire>|y<y>|rep<rep>|<perturbation>`.
Base de graines neuve 20261229, jamais utilisée avant ce lot.
Chaque série finale est centrée-réduite (moyenne 0, écart-type 1) avant
estimateurs : l'échelle triviale est retirée par construction, nommée.

1. `chaos_periodique` — y=0 périodique bruité :
   sin(2πt/P+φ) + 0,45·sin(2πt/(P/2,7)+φ₂) + ε, P~U[34,44],
   φ,φ₂~U[0,2π), ε~N(0,σ), σ~U[0,35;0,55].
   y=1 chaos de Hénon : x' = 1−a·x²+y, y' = b·x, a~U[1,30;1,42],
   b~U[0,27;0,33], départ (0,1;0,1) + jitter N(0;0,05), burn 500,
   observable x + ε, σ~U[0,25;0,40].
2. `confinement_bistable` — y=0 confinement simple (Langevin un puits) :
   dx = −k·x + √(2k)·ξ, k~U[0,08;0,15], ξ~N(0,1), burn 1 000.
   y=1 bistable (double puits, sauts) : dx = (a·x−a·x³) + σ·ξ,
   a~U[0,06;0,10], σ~U[0,35;0,50], départ ±1 au hasard, burn 1 000.
   Bruit de mesure commun : ε~N(0,σ_m), σ_m~U[0,15;0,30], les deux classes.
3. `intermittence_oscillation` — y=0 intermittence à volatilité
   markovienne : état s∈{bas,haut}, probabilité de rester ~U[0,97;0,99]
   (même pour les deux états, tirée par trajectoire), volatilité 0,45 / 1,9,
   x_t = 0,35·x_{t−1} + vol(s_t)·ε_t, burn 500.
   y=1 oscillation AR(2) : x_t = 2r·cos(2π/P)·x_{t−1} − r²·x_{t−2} + ε_t,
   r~U[0,82;0,92], P~U[18,30], ε~N(0,1), burn 500.
4. `memoire_longue_courte` — y=0 mémoire longue ARFIMA(0,d,0) par synthèse
   spectrale : d~U[0,18;0,32], amplitudes ∝ f^(−d) (f fréquences de Fourier
   positives, f=0 mis à 0), phases uniformes, FFT inverse réelle.
   y=1 mémoire courte ARMA(1,1) : x_t = φ·x_{t−1} + ε_t + θ·ε_{t−1},
   φ~U[0,55;0,75], θ~U[−0,35;−0,10], burn 500.
   Bruit de mesure commun : σ_m~U[0,25;0,45] × écart-type de la série propre,
   les deux classes.

Ces 4 générateurs (Hénon, Langevin double puits, volatilité markovienne,
ARFIMA spectral/ARMA) ne sont ni les familles V8.40-A (ar1, fgn, periodic,
garch, fbm, ode Lorenz/Rössler, ising, cascade) ni Bonn. Réserve nommée :
« jamais vu » vaut pour l'historique de sélection de la confrontation connu
ici ; ce n'est pas une preuve qu'aucun humain n'a jamais simulé ces systèmes.

## Fuite par groupe — règle et nom

Le groupe est la trajectoire indépendante entière (graine + paramètres
propres). Une seule série par trajectoire, aucune fenêtre découpée.
Split par groupe : réplicats 0–59 = entraînement, 60–119 = test, par classe
et par paire. Aucune trajectoire, aucun paramètre tiré, aucune graine des
deux côtés ; le runner l'assert (ensembles d'ids disjoints, hashes de séries
distincts). Sélection du meilleur estimateur, standardisation, imputation,
calibration des réponses, superviseur : entraînement seulement.
Le test ne sert qu'à évaluer, une fois, les modèles figés.

## Estimateurs et représentations (hérités, inchangés)

Batterie Bonn/V8.37 complète, 7 estimateurs distincts importés sans copie :
`beta, delta_alpha, higuchi, d1_m3, d1_m5, lb_m3, lb_m5`
(`campagne_v837.py` SHA-256
`697b7c584c7e2c41b12176e2d2df524703b6c2f5d555a4ad26a13473ceada587`,
via `Estimators.extract`). Perturbations V8.40-A inchangées, 11 :
scale_x10, affine, asinh, noise10, noise25, drop10, drop25, permutation,
reversal, trend, rupture (`v840a.py` SHA-256
`d9fddcc0c26580e3542b1ee474805109cf599076f1e8a13155b2003c5fe86e9a`,
fonction `perturb` importée). 12 conditions × 7 estimateurs × 960
trajectoires = 80 640 lignes, checkpoints CSV par cellule (paire×classe).

Représentations : `natives` (valeur propre + indicateur manquant),
`deltas_bruts` (réponse à chaque perturbation − valeur propre, +
indicateurs manquant et changement de statut), `reponses_calibrees`
(deltas divisés par 1,4826×MAD entraînement du couple
estimateur×perturbation, clip [−10,10], non calibrable si n fini < 30 ou
dénominateur < 0,01×IQR propre entraînement — règle Bonn exacte).
`deltas_relatifs` exclu avant calcul, raison nommée : sur Bonn il donne les
mêmes logloss que `deltas_bruts` (division par constante annulée par la
standardisation) — ce n'est pas une preuve indépendante de plus.

## Architectures comparées

Modèle hérité Bonn/V8.40-B (`v840b.py` SHA-256
`7e85567a165d7b907f64219d1380fa547a5374a9c1e13613ff924477a69558bb`) :
logistique L2 λ=1, standardisation et imputation médiane en entraînement,
indicateurs manquant/statut inclus.

- `meilleur_individuel` (référence) : le seul estimateur de plus faible
  logloss CV5 en entraînement (plis déterministes : entraînement trié par
  (y, réplicat), pli = position mod 5), par paire et représentation.
  Jamais choisi sur le test.
- `confrontation_non_collapsante` : les 7 estimateurs distincts entrent
  séparément dans la logistique ; jamais moyennés ni réduits en un scalaire
  avant le modèle.
- `superviseur_adaptatif` (secondaire) : empilement logistique sur logits
  hors-plis des 4 ancres Bonn (reference_null=[beta,delta_alpha],
  saturation=[higuchi], criticite=[d1_m3,d1_m5], divergence=[lb_m3,lb_m5]).
- Secondaires descriptifs : `meilleure_ancre` (CV5 entraînement), chaque
  estimateur seul (logloss test rapportée, aucune sélection dessus),
  baselines simples : `constante` (prévalence entraînement),
  `simple_acf` (logistique sur acf1, écart-type des différences,
  moyenne |différence| de la série centrée-réduite).

## Critères gelés

Δ logloss = logloss(test, confrontation) − logloss(test, référence),
apparié par trajectoire test, en nats. Bootstrap apparié 2 000 tirages,
un seul flux `default_rng(20261229)`, ordre d'itération gelé :
primaires par paire (ordre des 4 paires ci-dessus) × représentation
(natives, deltas_bruts, reponses_calibrees), puis primaires poolées par
représentation, puis secondaires dans le même ordre (superviseur par paire,
superviseur poolé, meilleure_ancre par paire).
Poolée = concaténation des pertes test des 4 paires (chaque paire son propre
modèle et sa propre sélection ; 480 trajectoires test, aucune réutilisée
entre paires).

- **Famille primaire déclarée : 15 comparaisons** = 12 par paire
  (4 paires × 3 représentations, confrontation vs meilleur_individuel)
  + 3 poolées (3 représentations). Correction de Holm sur ces 15.
  p brute = proportion des tirages bootstrap où Δ ≥ −0,02 (définition Bonn).
- **Apport** si borne supérieure de l'IC95 bootstrap < −0,02 nat ;
  **insuffisant** si borne inférieure > −0,02 ; sinon **non concluant**.
  Même seuil que Bonn, inchangé.
- **Tenue globale de la généralisation** (déclarée avant calcul) : au moins
  8 apports sur les 12 par paire, ET apport poolé dans au moins 2 des 3
  représentations, ET aucun insuffisant poolé. Sinon : non tenue (les
  apports partiels restent rapportés tels quels, sans requalification).
- Superviseur, meilleure_ancre, estimateurs seuls, baselines : secondaires
  hors Holm, aucun verdict primaire n'en vient.

## Limites et interdits

Synthétique seulement : aucun verdict clinique, aucune prédiction, aucun
d_null, d_ref=4, résultante ni T_log (absents). Les régimes sont ceux des
formules ci-dessus, bruit de mesure inclus là où nommé ; un apport dit que
la confrontation classe mieux ces régimes-ci que le meilleur estimateur
seul, pas qu'elle détecte un régime inconnu sans étiquettes.
Aucune intégration au monolithe dans ce lot. Si tenue globale : proposer
seulement, décision au parent/Zackary. Monolithe 2.11.0 intact :
SHA-256 `364fff8d07bf1c70125e1ace6c35340e7291a574acfe9beaa647b6fcc08cb138`
(16 006 lignes), vérifié avant et après, le runner l'assert en fin.
Checkpoints individuels par cellule + manifeste SHA-256 vérifié.
