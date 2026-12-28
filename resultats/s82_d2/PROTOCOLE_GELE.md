# Lot A S82/D2 — CorrelationD2 primaire, monotonie seule puis pont conditionnel
# Protocole gelé avant runs, 28 décembre 2026
Privé, rien publié. Écrit et haché (SHA-256) avant tout run du
lot A S82/D2. Aucun seuil, générateur, graine, estimateur ou
critère ne change après lecture des résultats. Le monolithe
propre 2.9.0 `monolith/TLog_Universel_Propre.py` (SHA-256 relevé
avant/après dans `resultats.json`) et les modules ne sont pas
modifiés ; les estimateurs sont importés du monolithe par chemin,
en lecture seule. Aucune intégration, quel que soit le résultat.

## Contexte nommé (résultats antérieurs, pas des runs de ce lot)

- Pont scalaire précédent (`RAPPORT_PONT_DEST_FLOT.md`) :
  falsifié en l'état, d_est Levina-Bickel garde m décroissant en
  D sur séries quasi-périodiques scalaires, c négatif partout.
- Chantier A multivarié (`RAPPORT_D_MULTIVARIE_STATUT.md`) :
  Levina-Bickel primaire MONOTONE_UTILISABLE 0/3 familles, porte
  fermée, pont non fait, aucune substitution. CorrelationD2
  secondaire tenu 3/3 (rho 0,969/0,986/0,986 ; pentes
  0,862/1,216/0,856 ; surestimation tore D6 nommée) : piste
  nommée sous nouveau protocole gelé, pas un pont démontré.
- Ce lot est ce nouveau protocole : CorrelationD2 passe
  **primaire gelé avant runs**, graines neuves partout, mêmes
  seuils de monotonie et mêmes critères de pont que le chantier
  A (aucune barre déplacée, ni resserrée ni relâchée, en
  connaissant le secondaire).

## Question, en deux temps strictement ordonnés

1. **Monotonie seule** : CorrelationD2 multivarié (matrice de
   flux, lignes = observations, colonnes = flux ; aucun
   plongement retard, aucune série scalaire) lit-il la dimension
   vraie D dans le bon sens, de façon monotone et utilisable,
   sur graines neuves, dans les 3 familles ?
2. **Pont géométrie–flot conditionnel** : si et seulement si
   CorrelationD2 est MONOTONE_UTILISABLE dans les **trois**
   familles au critère gelé ci-dessous, le pont
   Delta = c·(d_est − d_c), d_est = CorrelationD2 seul, est
   testé sur nuages frais et mécanismes simulés connus
   (quartique d_c 4, sextique d_c 3, leurre 2,5, leurre sans
   référence). Sinon le pont n'est pas fait (`pont: null` avec
   raison dans `resultats.json`), et le rapport nomme les
   conditions échouées avec leurs chiffres.

Aucune inversion de signe, aucune substitution d'estimateur
après lecture : LevinaBickel, TwoNN et PCA95 sont rapportés en
secondaires descriptifs seulement ; tenus ou non, ils ne peuvent
ni ouvrir la porte ni remplacer CorrelationD2 dans le pont sous
ce protocole. Aucun moyennage entre estimateurs, jamais.

## Banc de monotonie — dimension vraie multivariée, familles

Dimension vraie D ∈ {1,2,3,4,5,6}. Nombre de flux observés
P = 12, **fixe pour tout D**. N = 2000 observations par nuage,
10 répétitions par cellule (D × famille), 3 familles, soit
180 nuages. Échantillons hypothétiques simulés, aucune donnée
réelle. Bruit de mesure gaussien sigma = 0,01 par flux ajouté
avant standardisation ; D est la dimension latente du manifold,
le bruit ambiant étant nommé. Chaque colonne flux est ensuite
standardisée (moyenne retirée, division par l'écart-type
population, ddof = 0) ; pipeline d'estimation déclaré,
identique pour les quatre estimateurs.

Familles (ordre des tirages RNG = ordre écrit ; Q = facteur
orthonormé de la décomposition QR d'une matrice gaussienne,
E = bruit gaussien N×P) :

- A `lineaire_gaussien` : Q (P×D) tirée d'abord, Z ~ N(0, I_D)
  (N×D), X = Z·Q^T + 0,01·E. Manifold plat de dimension D.
- B `tore` : Q (P×2D) tirée d'abord, angles theta ~ U[0, 2pi)^D,
  U = [cos theta_1, sin theta_1, …, cos theta_D, sin theta_D]
  (N×2D), X = U·Q^T + 0,01·E. Tore T^D, dimension D, courbure
  compacte. Pour D = 6, 2D = P = 12.
- C `sinusoidal_non_lineaire` : A gaussienne (P×D) tirée
  d'abord, chaque ligne renormalisée à norme 1,2 ; phases
  b ~ U[−pi, pi)^P ; Z ~ U[−1, 1)^D (N×D) ;
  X = sin(Z·A^T + b) + 0,01·E. Plongement non linéaire lisse,
  rang jacobien D génériquement, repliements globaux possibles
  et nommés comme limite.

Graines neuves (aucune reprise du chantier A 74x–79x M ni du
pont scalaire) : graine banc =
840 000 000 + 100 000·f + 1 000·D + rep,
f = 0,1,2 pour A,B,C ; rep = 0..9.

## Estimateurs (monolithe importé, aucun moyennage entre eux)

Appliqués au nuage standardisé N×P, chacun rapporté séparément :

- **Primaire `CorrelationD2`** : pente Grassberger-Procaccia
  interne du monolithe `_d2_slope_A2(X, starts=arange(N),
  theiler=0, cap=N)` — fonction interne importée et nommée
  comme telle ; aucun sous-échantillonnage (cap = N), aucune
  fenêtre de Theiler (observations non ordonnées en retard).
  Aucune réimplémentation.
- Secondaire descriptif `LevinaBickel` :
  `levina_bickel_cloud_detail(X, k=10)["value"]`.
- Secondaire descriptif `TwoNN` :
  `two_nn_points_detail(X, trim=0.10)["value"]`.
- Secondaire descriptif `PCA95` :
  `pca95_nuage_detail(X, 0.95)["value"]` (compteur entier de
  composantes à 95 % de variance, colonnes déjà standardisées).

Exclusion d'un point pour un estimateur : valeur None, non
finie, ou statut non estimable. Aucun retrait d'outlier, aucun
trim autre que celui interne à TwoNN. Exclusions comptées par
cellule et par famille. La vérité D ne sert qu'au jugement ;
elle n'entre dans aucun estimateur.

## Garde ambiante et nul — descriptifs seulement

Sur les représentants rep = 0, D ∈ {2,4,6}, chaque famille
(9 nuages, régénérés à graine banc identique) :

- Nul permutation-colonnes : chaque colonne flux permutée
  indépendamment (graine 870 000 000 + 100·f + D), marginales
  conservées, structure jointe détruite. Attente nommée :
  d_nul > d_réel pour un estimateur qui lit la dimension jointe.
  Compté par estimateur sur les paires valides, descriptif.
- Garde ambiante : ajout de 12 colonnes de bruit pur
  N(0, 0,01^2) dans les coordonnées déjà standardisées, sans
  re-standardisation (graine 871 000 000 + 100·f + D) ; la
  dimension ambiante passe de 12 à 24 à contenu latent égal.
  Écart |d_garde − d_réel| rapporté (médiane et max par
  estimateur), descriptif.

Ces deux qualifications ne changent pas la porte ci-dessous,
dans un sens ni dans l'autre ; elles qualifient la lecture.

## Critères gelés de monotonie utilisable (par famille, par estimateur)

Identiques au chantier A, appliqués tels quels aux quatre
estimateurs ; la porte du pont ne dépend que du primaire
CorrelationD2. Une famille-estimateur est dite
MONOTONE_UTILISABLE si **toutes** les conditions tiennent :

1. Exclusions ≤ 10 % des 60 points de la famille, et ≥ 8 points
   valides dans chaque cellule D (sinon NON_EVALUABLE, compté
   comme non tenu pour la porte).
2. Spearman rho(D, d_est) ≥ 0,85 sur les points individuels
   valides (rangs moyens en cas d'égalité).
3. Pente OLS de d_est sur D (points individuels) dans
   [0,40 ; 1,60], et borne basse de l'IC95 bootstrap > 0.
   Bootstrap percentile, 2000 rééchantillonnages stratifiés par
   D (tailles de cellule conservées), graine
   880 000 000 + 100·f + e (e = 0 LevinaBickel, 1 TwoNN,
   2 PCA95, 3 CorrelationD2).
4. Médianes par D : au moins 4 des 5 incréments adjacents
   > 0, et aucun incrément < −0,20 (pas de renversement net).
5. Saturation / dynamique : médiane(D=6) − médiane(D=1) ≥ 2,0 ;
   incrément médian D=5 → D=6 ≥ 0,10 (pas de plateau au sommet
   de la plage testée) ; médiane(D=6) ≤ P − 2 = 10 (pas de
   saturation sur la dimension ambiante).

Rapports par famille-estimateur : n valide, exclusions,
médiane et écart interquartile par D, rho, pente et IC95,
incréments, verdict au critère, raisons nommées si non tenu.

## Porte du pont (gelée)

Le pont n'est exécuté que si CorrelationD2 est
MONOTONE_UTILISABLE dans les **trois** familles. Si une famille
échoue, ou si le primaire est non évaluable quelque part, le
pont n'est pas fait : `pont: null` avec raison chiffrée, aucune
substitution par un secondaire sous ce protocole.

## Pont géométrie–flot conditionnel (critères gelés ici, avant runs)

Seulement si la porte passe. Nuages **frais** (pas de recyclage
du banc) : mêmes trois générateurs, D = 1..6, 10 répétitions,
graine nuage = 850 000 000 + 100 000·f + 1 000·D + rep ;
d_est = CorrelationD2 multivarié seul, même pipeline déclaré.
Mécanismes (d_c vrai, s vrai) : quartique (4, 1), sextique
(3, 2), leurre 2,5 (2,5 ; 1), leurre sans référence (—, 0).
Flot simulé comme aux ponts précédents : échelles
b ∈ {1 ; 1,5 ; 2 ; 3 ; 4 ; 6 ; 8 ; 12 ; 16},
ln u(b) = c0 − s·(D − d_c)·ln b + bruit N(0, 0,01^2),
T_obs(b) = −ln[u(b)/u(1)], Delta = pente OLS de T_obs contre
ln b. Tirages c0 ~ N(0, 0,5^2) puis bruit, graine
860 000 000 + 10 000·f + 1 000·mécanisme + 10·D + rep
(mécanisme = 0..3 dans l'ordre écrit). Pour le leurre sans
référence, s = 0 donc Delta ne dépend pas de D par
construction. La vérité d_c ne sert qu'au jugement post-hoc,
jamais dans la régression ; d_c empirique = −intercept/c de la
régression Delta ~ d_est, jamais injecté.

Lecture nommée avant runs : la régression teste à la fois le
sens (c > 0), la force (R2) et l'identité de calibration de
d_est (|d_c empirique − d_c vrai| ≤ 0,50 suppose d_est ≈ D en
échelle et en origine, pas seulement monotone). Un échec sur
ce dernier point seul sera rapporté comme tel, sans relâcher
le critère après lecture.

Régression par famille × mécanisme : OLS Delta ~ d_est
(60 points avant exclusions), bootstrap percentile 2000
rééchantillonnages de points, graine
890 000 000 + 100·f + mécanisme, IC95 de c et de d_c empirique
(réplicats c > 0 seulement). R2 et Spearman rapportés.

Pont TENU par famille si : les 3 mécanismes avec référence
passent chacun (c > 0, IC95 de c exclut 0, R2 ≥ 0,50,
|d_c empirique − d_c vrai| ≤ 0,50, exclusions ≤ 25 %,
n valide ≥ 30) **et** le leurre sans référence est rejeté
(non (c > 0 et IC95 exclut 0 et R2 ≥ 0,50)).
Pont TENU global seulement si tenu dans les 3 familles.
Sinon NON_DEMONTRE, raisons chiffrées par famille-mécanisme.
Aucune intégration au monolithe dans ce lot, quel que soit le
résultat ; toute suite exigerait un nouveau protocole gelé.

## Livrables et provenance

Dans `checkpoints/s82_d2/` : ce protocole gelé et son SHA-256,
script reproductible `lot_a_d2.py` (vérifie le SHA du protocole
avant tout run, enforce l'ordre banc → porte → pont
conditionnel), `resultats.json` (points individuels inclus),
`run.log`, rejeu de contrôle (`run2.log`, `resultats.json`
identique octet par octet exigé), `RAPPORT_LOT_A_D2.md`,
`MANIFEST_SHA256.txt`. Provenance : données 100 % simulées
hypothétiques générées par le script aux graines ci-dessus,
aucune donnée réelle ; estimateurs importés du monolithe 2.9.0
sans modification (SHA avant/après dans `resultats.json`) ;
versions Python/numpy/scipy relevées dans `resultats.json`.
Limites nommées d'avance : régime gelé P=12, N=2000,
sigma=0,01, standardisation, 3 familles simulées, D latent
1..6, flot simulé dans la famille du modèle. Référence 4
universelle, T_log, régime, prédiction : ce lot ne les
démontre pas, même si monotonie et pont simulé tiennent ; il
teste seulement le sens de lecture de CorrelationD2
multivarié en primaire et, sous condition, l'algèbre du pont
Delta = c·(d_est − d_c) sur mécanismes simulés connus.
