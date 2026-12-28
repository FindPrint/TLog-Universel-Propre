# Chantier A — d multivarié, statut et pont conditionnel
# Protocole gelé avant runs, 28 décembre 2026
Privé, rien publié. Écrit et haché (SHA-256) avant tout run du
chantier A. Aucun seuil, générateur, graine ou critère ne change
après lecture des résultats. Le monolithe et les modules ne sont
pas modifiés ; les estimateurs sont importés du monolithe v2.8.0
`monolith/TLog_Universel_Propre.py` par chemin, en lecture seule.

## Question, en deux temps strictement ordonnés

Le pont précédent (`RAPPORT_PONT_DEST_FLOT.md`) est falsifié en
l'état parce que, sur séries scalaires quasi-périodiques plongées
retard 1, d_est (Levina-Bickel, garde m) décroît quand la
dimension vraie D croît. Chantier A teste d'abord, seul, si un
d_est **multivarié** (matrice de flux : lignes = observations,
colonnes = flux ; aucun plongement retard 1, aucune série
scalaire) lit D dans le bon sens, de façon monotone et utilisable.
Si et seulement si cette monotonie tient au critère gelé
ci-dessous, le pont flot Delta = c·(d_est − d_c) est retesté,
graines neuves, sur les mécanismes quartique (d_c 4), sextique
(d_c 3), leurre 2,5 et leurre sans référence. Sinon le pont
n'est pas fait, et le rapport dit pourquoi. Aucune inversion de
signe, aucune substitution d'estimateur après lecture : le
primaire du pont reste Levina-Bickel, comme au pont précédent.

## Banc de monotonie — données multivariées, D vrai connu

Dimension vraie D ∈ {1,2,3,4,5,6}. Nombre de flux observés
P = 12, **fixe pour tout D** (l'estimateur ne peut donc pas
« suivre m » par construction du banc ; voir garde ambiante
ci-dessous). N = 2000 observations par nuage, 10 répétitions
par cellule (D × famille), 3 familles, soit 180 nuages.
Échantillons hypothétiques simulés, aucune donnée réelle.
Bruit de mesure gaussien σ = 0,01 par flux ajouté avant
standardisation (même ordre que le pont précédent) ; D est donc
la dimension latente du manifold, le bruit ambiant étant nommé.
Chaque colonne flux est ensuite standardisée (moyenne retirée,
division par l'écart-type population, ddof = 0) ; cette
standardisation fait partie du pipeline d'estimation déclaré,
identique pour les quatre estimateurs.

Familles (ordre des tirages RNG = ordre écrit, graine par nuage
ci-dessous ; Q = facteur orthonormé de la décomposition QR d'une
matrice gaussienne, E = bruit gaussien N×P) :

- A `lineaire_gaussien` : Q (P×D) tirée d'abord, Z ~ N(0, I_D)
  (N×D), X = Z·Qᵀ + 0,01·E. Manifold plat de dimension D.
- B `tore` : Q (P×2D) tirée d'abord, angles θ ~ U[0, 2π)^D,
  U = [cos θ₁, sin θ₁, …, cos θ_D, sin θ_D] (N×2D),
  X = U·Qᵀ + 0,01·E. Tore T^D, dimension D, courbure compacte.
  Pour D = 6, 2D = P = 12.
- C `sinusoidal_non_lineaire` : A gaussienne (P×D) tirée
  d'abord, chaque ligne renormalisée à norme 1,2 ; phases
  b ~ U[−π, π)^P ; Z ~ U[−1, 1)^D (N×D) ;
  X = sin(Z·Aᵀ + b) + 0,01·E. Plongement non linéaire lisse,
  rang jacobien D génériquement, repliements globaux possibles
  et nommés comme limite.

Graines neuves (aucune reprise du pont précédent) :
graine banc = 740 000 000 + 100 000·f + 1 000·D + rep,
f = 0,1,2 pour A,B,C ; rep = 0..9.

## Estimateurs (monolithe importé, aucun moyennage entre eux)

Appliqués au nuage standardisé N×P, chacun rapporté séparément,
jamais moyennés ni fusionnés :

- Primaire `LevinaBickel` : `levina_bickel_cloud(P, k=10)`.
- Secondaire `TwoNN` : `two_nn_points(P, trim=0.10)`.
- Secondaire `PCA95` : `pca95_nuage_detail(P, 0.95)["value"]`
  (compteur entier de composantes à 95 % de variance, sur
  colonnes déjà standardisées par le pipeline déclaré).
- Secondaire `CorrelationD2` : pente Grassberger-Procaccia
  interne du monolithe `_d2_slope_A2(P, starts=arange(N),
  theiler=0, cap=N)` — fonction interne importée et nommée
  comme telle ; aucun sous-échantillonnage (cap = N), aucune
  fenêtre de Theiler (observations non ordonnées en retard).
  C'est le seul appel à une fonction privée ; les trois autres
  sont l'API nuage du monolithe. Aucune réimplémentation.

Exclusion d'un point pour un estimateur : valeur None, non
finie, ou statut non estimable. Aucun retrait d'outlier, aucun
trim autre que celui interne à TwoNN. Les exclusions sont
comptées par cellule et par famille.

## Garde ambiante (analogue garde m) et nul — descriptifs

Sur les représentants rep = 0, D ∈ {2,4,6}, chaque famille
(9 nuages, régénérés à graine identique) :

- Nul permutation-colonnes : chaque colonne flux permutée
  indépendamment (graine 770 000 000 + 100·f + D), marginales
  conservées, structure jointe détruite. Attente nommée :
  d_nul > d_réel pour un estimateur qui lit la dimension jointe.
  Compté par estimateur sur les paires valides, descriptif.
- Garde ambiante : ajout de 12 colonnes de bruit pur
  N(0, 0,01²) dans les coordonnées déjà standardisées, sans
  re-standardisation (graine 771 000 000 + 100·f + D) ; la
  dimension ambiante passe de 12 à 24 à contenu latent égal.
  Écart |d_garde − d_réel| rapporté (médiane par estimateur),
  descriptif : un estimateur qui suit l'ambiant sauterait.

Ces deux qualifications ne changent pas la porte ci-dessous,
dans un sens ni dans l'autre ; elles qualifient la lecture.

## Critères gelés de monotonie utilisable (par famille, par estimateur)

Appliqués tels quels aux quatre estimateurs ; la porte du pont
ne dépend que du primaire Levina-Bickel (voir plus bas).
Une famille-estimateur est dite MONOTONE_UTILISABLE si **toutes**
les conditions tiennent :

1. Exclusions ≤ 10 % des 60 points de la famille, et ≥ 8 points
   valides dans chaque cellule D (sinon NON_EVALUABLE, compté
   comme non tenu pour la porte).
2. Spearman ρ(D, d_est) ≥ 0,85 sur les points individuels
   valides (rangs moyens en cas d'égalité, pertinent pour PCA95).
3. Pente OLS de d_est sur D (points individuels) dans
   [0,40 ; 1,60], et borne basse de l'IC95 bootstrap > 0.
   Bootstrap percentile, 2000 rééchantillonnages stratifiés par
   D (tailles de cellule conservées), graine
   780 000 000 + 100·f + e (e = 0 LB, 1 TwoNN, 2 PCA95, 3 D2).
4. Médianes par D : au moins 4 des 5 incréments adjacents
   > 0, et aucun incrément < −0,20 (pas de renversement net).
5. Saturation / dynamique : médiane(D=6) − médiane(D=1) ≥ 2,0 ;
   incrément médian D=5 → D=6 ≥ 0,10 (pas de plateau au sommet
   de la plage testée) ; médiane(D=6) ≤ P − 2 = 10 (pas de
   saturation sur la dimension ambiante).

Rapports par famille-estimateur : n valide, exclusions, médiane
et écart interquartile par D, ρ, pente et IC95, incréments,
verdict au critère. La vérité D ne sert qu'au jugement ; elle
n'entre dans aucun estimateur.

## Porte du pont (gelée)

Le pont n'est exécuté que si Levina-Bickel est
MONOTONE_UTILISABLE dans les **trois** familles. Si une famille
échoue, ou si le primaire est non évaluable quelque part, le
pont n'est pas fait : le rapport nomme la ou les conditions
échouées avec leurs chiffres, et les secondaires, même tenus,
ne se substituent pas au primaire sous ce protocole.

## Pont flot conditionnel (critères gelés ici, avant runs)

Seulement si la porte passe. Nuages **frais** (pas de recyclage
du banc) : mêmes trois générateurs, D = 1..6, 10 répétitions,
graine nuage = 750 000 000 + 100 000·f + 1 000·D + rep ;
d_est = Levina-Bickel multivarié seul, même pipeline.
Mécanismes (d_c vrai, s vrai) : quartique (4, 1), sextique
(3, 2), leurre 2,5 (2,5 ; 1), leurre sans référence (—, 0).
Flot simulé comme au pont précédent : échelles
b ∈ {1 ; 1,5 ; 2 ; 3 ; 4 ; 6 ; 8 ; 12 ; 16},
ln u(b) = c₀ − s·(D − d_c)·ln b + bruit N(0, 0,01²),
T_obs(b) = −ln[u(b)/u(1)], Delta = pente OLS de T_obs contre
ln b. Tirages c₀ ~ N(0, 0,5²) puis bruit, graine
760 000 000 + 10 000·f + 1 000·mécanisme + 10·D + rep
(mécanisme = 0..3 dans l'ordre écrit). La vérité d_c ne sert
qu'au jugement post-hoc, jamais dans la régression.

Régression par famille × mécanisme : OLS Delta ~ d_est
(60 points avant exclusions), bootstrap percentile 2000
rééchantillonnages de points, graine 790 000 000 + 100·f +
mécanisme, IC95 de c et de d_c empirique = −intercept/c
(réplicats c > 0 seulement). R² et Spearman rapportés.

Pont TENU par famille si : les 3 mécanismes avec référence
passent chacun (c > 0, IC95 de c exclut 0, R² ≥ 0,50,
|d_c empirique − d_c vrai| ≤ 0,50, exclusions ≤ 25 %,
n valide ≥ 30) **et** le leurre sans référence est rejeté
(non (c > 0 et IC95 exclut 0 et R² ≥ 0,50)).
Pont TENU global seulement si tenu dans les 3 familles.
Sinon NON_DEMONTRE, raisons chiffrées par famille-mécanisme.
Aucune intégration au monolithe dans ce chantier, quel que
soit le résultat ; toute suite exigerait un nouveau protocole.

## Livrables et provenance

Dans `checkpoints/d_multivarie_statut/` : ce protocole gelé et
son SHA-256, script reproductible `chantier_a.py` (enforce
l'ordre banc → porte → pont conditionnel), `resultats.json`
(points individuels inclus), `RAPPORT_A.md`,
`MANIFEST_SHA256.txt`. Provenance : données 100 % simulées
hypothétiques générées par le script aux graines ci-dessus,
estimateurs importés du monolithe v2.8.0 sans modification
(SHA du monolithe relevé avant/après dans le rapport),
Python/numpy/scipy versions relevées dans `resultats.json`.
Référence 4 universelle, T_log, régime, prédiction : ce chantier
ne les démontre pas, même si le pont simulé tient ; il teste
seulement le sens de lecture de d_est multivarié et, sous
condition, l'algèbre du pont sur mécanismes simulés connus.
