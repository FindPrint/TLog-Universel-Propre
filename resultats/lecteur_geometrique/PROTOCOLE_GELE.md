# Nouveau lecteur géométrique — protocole gelé
# 28 décembre 2026, privé, rien publié

Écrit et haché avant tout run de ce lot. Aucun candidat, seuil,
graine, famille, condition ou critère ne change après lecture des
résultats. Monolithe propre 2.9.0 intact pendant les expériences ;
intégration seulement si monotonie confirmatoire ET pont réel
primaire tiennent aux critères ci-dessous. Aucune moyenne entre
estimateurs. Aucune inversion de signe après lecture.

## Contexte nommé

- CorrelationD2 multivarié : monotonie simulée 3/3 familles S82,
  pont simulé 9/9, mais pont réel ERA5 NON démontré
  (`RAPPORT_PONT_D2_REEL.md`) : porte bruit 0,633 < 0,70,
  pente c négative, R2 0,110.
- Levina-Bickel / TwoNN multivariés : monotonie non tenue.
- Question : un autre lecteur de dimension multivariée, robuste
  au bruit d'observation et à la cadence, lit-il D dans le bon
  sens, puis le pont géométrie–flot sur ERA5 réservé ?

## Candidats gelés (implémentés hors monolithe, sauf référence)

Chaque candidat rapporté séparément, aucun moyenné :

1. `CorrelationD2` — référence, `_d2_slope_A2` du monolithe
   importé en lecture seule.
2. `TakensMLE` — estimateur de Takens sur distances paires
   sous le quantile 0,10 : d = -1 / moyenne(ln(r/r_max)).
3. `LevinaBickelK20` — MLE kNN k=20 (k=10 déjà réfuté).
4. `TwoNN` — rapport r2/r1, trim 0,10, du monolithe.
5. `PCA_RatioParticipation` — (sum lambda)^2 / sum(lambda^2).
6. `PCA_RangEntropie` — exp(-sum p ln p), p = lambda/sum.
7. `PCA95` — compteur composantes à 95 % (monolithe).
8. `LocalPCA90` — médiane, sur 100 centres tirés graine fixe,
   du nombre de composantes locales (k=50 voisins) à 90 %.
9. `KnnRayonPente` — pente log(k) vs log(médiane r_k),
   k ∈ {5,10,20,40,80}.
10. `MSTPente` — longueur MST sur sous-échantillons
    n ∈ {100,200,400,800} (graines fixes), pente
    log L vs log n = (d-1)/d, donc d = 1/(1-pente) si pente<1.
11. `NN1Echelle` — médiane r1 sur mêmes sous-échantillons,
    pente log r1 vs log n = -1/d, donc d = -1/pente si pente<0.
12. `BoitesOccupation` — pente log(nombre de boîtes occupées)
    vs log(1/epsilon), epsilon = quantiles de distances
    {0,02 ; 0,05 ; 0,10 ; 0,20} de l'échelle du nuage.

Standardisation par colonne (ddof=0) avant tout candidat.
Exclusion : valeur None/non finie. Coût : temps mural par
candidat mesuré sur le banc (médiane ms/nuage), rapporté.

## Étape A — sélection (P=12, bruit et cadence)

Familles latentes D ∈ {1..6}, P=12 flux, N=800, 6 répétitions,
graines neuves 910000000 + 100000*f + 1000*D + rep :

- A `lineaire` : Z AR(1) latent rho=0,7 par coordonnée,
  X = Z Q^T, Q orthonormé P×D.
- B `tore` : angles AR(1) enveloppés, U=[cos,sin] par angle,
  X = U Q^T, Q orthonormé P×2D.
- C `sinusoidal` : X = sin(Z A^T + b), A lignes norme 1,2,
  Z AR(1) rho=0,7 tronqué [-1,1].

Conditions (même nuage latent de base par cellule, tirages
déclarés) : bruit sigma ∈ {0,01 ; 0,10 ; 0,30} ajouté avant
standardisation, cadence = pas d'échantillonnage temporel
{1 ; 4} sur la trajectoire latente longue (N*pas générés,
1 sur pas gardé). Soit 6 conditions × 3 familles × 6 D × 6 rep
= 648 nuages. Bruit : graine 920000000 + indice nuage*10 +
indice condition.

Critère MONOTONE_UTILISABLE par famille×condition (barres
héritées S82, inchangées) : exclusions ≤10 %, au moins
répétitions-1 valides par cellule D, Spearman rho(D,d_est) ≥0,85, pente OLS dans
[0,40;1,60] avec IC95 bootstrap stratifié (1000, graine
930000000+100*f+condition) borne basse >0, ≥4/5 incréments de
médianes >0 et aucun < -0,20, médiane D6-D1 ≥2,0, incrément
D5→D6 ≥0,10, médiane D6 ≤ P-2.

Score de sélection gelé par candidat, dans l'ordre :
(1) nombre de cellules famille×condition MONOTONE_UTILISABLE
sur 18 ; (2) rho médian sur les 18 ; (3) dérive médiane
|d(sigma=0,30,pas4) - d(sigma=0,01,pas1)| par cellule D×famille
(plus petit mieux) ; (4) erreur calibration médiane
|médiane par D - D| (plus petit mieux) ; (5) coût médian.
Le meilleur candidat selon ce score lexicographique devient
**primaire gelé** pour la suite. CorrelationD2 peut gagner ;
si un autre gagne, il le remplace comme primaire de ce lot,
sans substitution ultérieure.

## Étape P — nombre de flux et familles de flux

Pour les 3 premiers candidats de l'étape A plus CorrelationD2
si absent : P ∈ {3,6,12,24,48}, D ∈ {1..6}, familles A/B/C,
4 répétitions, graines neuves 940000000+..., conditions
(sigma=0,10,pas1) et (sigma=0,30,pas4). Deux constructions
de flux, rapportées séparément, jamais moyennées :

- `independants` : projections aléatoires orthonormées /
  lignes A indépendantes, comme étape A généralisée à P
  (tore : si 2D>P, Q P×2D orthonormé en lignes, nommé).
- `derives` : P flux déterministes du latent : coordonnées,
  carrés centrés, produits deux à deux, sin/cos des
  coordonnées, dans cet ordre cyclique, plus bruit sigma.
  Familles dérivées = un seul contenu latent déguisé ;
  attente nommée : saturation et votes en bloc possibles.

Même critère MONOTONE_UTILISABLE par P×famille×condition×
construction, sauf médiane D6 ≤ P-2 seulement si P≥12 ; pour
P<12 la saturation ambiante est rapportée comme limite
structurelle (D vrai > P non identifiable en plongement),
pas comptée comme échec du lecteur seul mais nommée.
Coût médian ms/nuage par P rapporté (loi d'échelle du coût).

P de fonctionnement gelé avant pont : plus petit P ∈ {12,24,48}
où le primaire est MONOTONE_UTILISABLE en construction
`independants` dans les 3 familles × 2 conditions ; sinon
P=12 et porte confirmatoire ci-dessous décide.

## Étape B — confirmatoire monotonie (graines neuves)

Primaire seul, P de fonctionnement, familles A/B/C plus famille
réservée D `sphere_produit` jamais vue en sélection : produit
de sphères S^1×... latent dimension D plongé par cos/sin et
produits croisés normalisés, Q orthonormé. Conditions
interpolées jamais vues : (sigma=0,20,pas2) et (sigma=0,05,
pas1). 8 répétitions, graines 950000000+...
Porte : MONOTONE_UTILISABLE dans les 4 familles × 2 conditions
(8/8). Sinon pont non fait, verdict NON_DEMONTRE, aucune
substitution.

## Pont réel ERA5 (seulement si porte B tenue)

Données et provenance identiques au pont D2 réel
(`checkpoints/reel_tlog/donnees/`, ERA5 Open-Meteo CC BY 4.0,
anomalies climatologie 2000–2009, aucun téléchargement).

Pont primaire (comparable) : structure d'origine, 60 points
variable×année, nuage 288 cellules × 12 mois, d_est = primaire
seul, Delta flot spatial b∈{1,2,3,4,6}, calibration
température+vent 2000–2009, réservé temps 2010–2019 et
système précipitations. Porte bruit : proportion monotone
d(sigma 0→0,5→1,0) ≥0,70 et gain médian >0, mêmes graines
que le pont D2. Critères pont inchangés : c>0 IC95 exclut 0,
R2 calibration ≥0,30, largeur IC95 d_c ≤4, MAE réservé <
moyenne et < baseline simple log-écart-type, Spearman
réservé ≥0,30, exclusions ≤25 %. Bootstrap 2000 graine
2026122811. Baselines : moyenne calibration et baseline
simple, comme avant.

Balayage flux ERA5 (secondaire, jamais verdict à la place du
primaire) : points année×quadrant spatial (4 quadrants,
72 cellules), flux = mois×variable et agrégats dérivés :
P3 moyennes annuelles 3 variables ; P6 semestrielles ;
P12 trimestrielles ; P24 bimestrielles ; P48 mensuelles 36
+ 12 dérivés (moyenne/écart/min/max par variable).
Familles de flux nommées : 3 familles variables
(température/précipitations/vent, contenu distinct) contre
flux mois/agrégats dérivés d'une même variable (corrélés).
Delta = moyenne des Delta par variable du quadrant,
baseline = moyenne log-écart-type. Calibration années
2000–2009 (40 points), réservé 2010–2019 (40). Mêmes
critères par P, rapportés séparément, coût par P rapporté.
Aucun P choisi après lecture pour le verdict ; le balayage
dit comment la lecture dépend du nombre et de la nature
des flux.

## Intégration

Seulement si porte B 8/8 ET pont primaire TENU : intégrer le
primaire comme lecteur géométrique nommé dans le monolithe
propre (module, route ou champ opt-in, autotests, sceau,
régénération, équivalence hors champ nouveau), version
incrémentée. Sinon monolithe intact, aucune intégration,
lecteur rapporté comme candidat non démontré.

## Livrables

`checkpoints/lecteur_geometrique/` : protocole gelé + SHA,
script `lecteur_geometrique.py` vérifiant le SHA avant run,
`resultats.json` points inclus, `run.log`, rejeu identique
`run2.log`, `MANIFEST_SHA256.txt`. Rapport
`RAPPORT_LECTEUR_GEOMETRIQUE.md`. Provenance : simulé
hypothétique graines ci-dessus ; réel ERA5 provenancé
reel_tlog ; monolithe SHA avant/après. Limites nommées
d'avance : familles simulées, D≤6, P≤48, ERA5 réanalyse
anisotrope, points corrélés, géométrie et flot même champ.
Référence 4, T_log loi, régime, prédiction : non démontrés
par ce lot même si le pont tient.
