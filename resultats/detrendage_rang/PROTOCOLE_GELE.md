# Détrendage contrôlé + rang effectif débruité — protocole gelé
# 28 décembre 2026, privé, rien publié

Écrit et haché avant tout run de ce lot. Aucun candidat, seuil,
graine, famille, condition, méthode ou critère ne change après
lecture des résultats. Monolithe propre 2.9.0
(`8b81ee19790f1f13dce0c11519c2e51f4a778591aaa10325a626537add18d406`)
intact pendant les expériences ; intégration en option seulement
si porte confirmatoire ET pont ERA5 primaire tiennent aux
critères ci-dessous. Aucune moyenne entre lecteurs ni entre
méthodes. Aucune inversion de signe après lecture. Avant/après
détrendage toujours rapportés côte à côte, jamais remplacés en
silence.

## Contexte nommé

- Rang effectif de participation brut : meilleur candidat du lot
  lecteur géométrique (10/18 cellules, rho médian 0,949) mais
  porte confirmatoire 5/8, échecs par saturation ambiante
  (médiane D6 > P-2=10, tore et sphère-produit, sigma 0,20).
  Pont ERA5 non exécuté pour ce lecteur.
- Plus de flux ne répare pas la saturation ; le bruit
  d'observation standardisé remplit les directions ajoutées.
- Question de Zackary : un module de détrendage de flux contrôlé
  en option, plus un rang effectif débruité type
  Marchenko-Pastur, cassent-ils l'échec de monotonie sans
  fuiter le futur ni effacer le signal ?

## Lecteurs gelés (valeurs propres de la covariance, colonnes
## standardisées ddof=0, P=12, N=800 avant détrendage)

lambda triées décroissantes, q = P/N_effectif, tau_med =
médiane(lambda), tau_edge = tau_med * (1+sqrt(q))^2 (bord
Marchenko-Pastur, niveau de bruit estimé par la médiane,
approximation nommée). Participation(lam') =
(sum lam')^2 / sum(lam'^2), None si somme nulle.

1. `RangBrut` — participation(lambda). Référence du lot précédent.
2. `RangMPMediane` — lam' = max(lambda - tau_med, 0).
3. `RangMPBord` — lam' = max(lambda - tau_edge, 0).
4. `RangMPDoux` — lam' = lambda^2 / (lambda + tau_edge).
5. `RangMPCompte` — nombre de lambda > tau_edge (entier).

## Méthodes de détrendage gelées (axe temps = lignes, par flux)

1. `sans` — aucun détrendage (avant).
2. `causal_lineaire_W200` — pour t >= 200 : droite ajustée sur
   les 200 points strictement passés [t-200, t), prédite en t,
   résidu = x_t - prédiction. Premières 200 lignes retirées
   (N_effectif = 600). Aucun point futur n'entre dans un résidu.
3. `causal_moyenne_W100` — pour t >= 100 : résidu = x_t -
   moyenne des 100 points strictement passés. Premières 100
   lignes retirées (N_effectif = 700).

Combinaisons lecteur x méthode = 15, rapportées séparément,
jamais moyennées. Le détrendage est une option déclarée :
méthode et fenêtre nommées dans chaque sortie ; méthode non
déclarée ou fenêtre >= N = refus (testé en causalité/fuite).

## Contamination tendance gelée

Ajoutée avant bruit, sur l'indice temporel échantillonné :
pente par flux ~ N(0,1) * amp * (2t/(N-1) - 1) plus sinusoïde
lente commune période 400, chargements ~ N(0,1) * amp * 0,7,
phase uniforme. amp ∈ {0 ; 1 ; 2} selon condition. Tirages :
graine 965000000 + indice nuage.

## Étape A — sélection (bruit, cadence, tendance)

Familles latentes D ∈ {1..6}, P=12, N=800, 6 répétitions,
graines neuves 960000000 + 100000*f + 1000*D + rep (familles
lineaire/tore/sinusoidal définies comme au lot lecteur
géométrique). Conditions : sigma ∈ {0,05 ; 0,20},
pas ∈ {1 ; 4}, amp ∈ {0 ; 2} : 8 conditions x 3 familles
= 24 cellules par combinaison, 864 nuages. Bruit graine
961000000 + indice nuage*10 + indice condition.

Critère MONOTONE_UTILISABLE par famille x condition, barres
héritées inchangées : exclusions <= 10 %, au moins reps-1
valides par cellule D, Spearman rho(D, d_est) >= 0,85, pente
OLS dans [0,40 ; 1,60] avec IC95 bootstrap stratifié (1000,
graine 962000000 + 100*f + condition) borne basse > 0,
>= 4/5 incréments de médianes > 0 et aucun < -0,20,
médiane D6-D1 >= 2,0, incrément D5->D6 >= 0,10,
médiane D6 <= P-2 = 10.

Score de sélection gelé par combinaison, dans l'ordre :
(1) cellules MONOTONE_UTILISABLE sur 24 ; (2) rho médian ;
(3) dérive médiane |d(sigma0,20,pas4,amp2) -
d(sigma0,05,pas1,amp0)| par D x famille (plus petit mieux) ;
(4) erreur calibration médiane |médiane par D - D| ;
(5) coût médian ms/nuage. La meilleure combinaison devient
primaire gelée, sans substitution ultérieure. Le tableau
avant/après (sans contre causal, même lecteur) est rapporté
pour les 5 lecteurs.

## Causalité et fuite (avant confirmatoire, critères durs)

- Invariance préfixe : résidus détrendés des 400 premières
  lignes conservées identiques (écart max <= 1e-9) quand toutes
  les lignes futures sont remplacées par du bruit, pour les
  deux méthodes causales. Échec = lot arrêté, verdict
  NON_DEMONTRE, aucune intégration.
- Refus : méthode inconnue, fenêtre >= N, fenêtre < 20 :
  refus nommé, aucune sortie numérique.
- Préservation descriptive (rapportée, pas une porte) : marche
  commune amplitude 2 à t=400, rétention du saut dans les
  résidus 50 points après contre avant, par méthode.

## Étape B — confirmatoire monotonie (graines neuves)

Primaire seule, P=12, familles lineaire/tore/sinusoidal plus
deux familles réservées jamais vues en sélection :
`sphere_produit` (définition lot lecteur) et `student_lourd`
(latent AR(1) rho=0,7 innovations Laplace échelle 1/sqrt(2),
projection linéaire orthonormée). Conditions interpolées
jamais vues : (sigma=0,12, pas=2, amp=1) et
(sigma=0,30, pas=1, amp=2). 8 répétitions, graines
970000000 + 100000*f + 1000*D + rep, bruit 971000000 + ...,
tendance 975000000 + indice. Porte : MONOTONE_UTILISABLE dans
les 5 familles x 2 conditions (10/10). Sinon pont non fait,
verdict NON_DEMONTRE, aucune substitution, aucune intégration.

## Pont réel ERA5 (seulement si porte B tenue)

Données et provenance identiques au pont D2 réel
(`checkpoints/reel_tlog/donnees/`, ERA5 Open-Meteo CC BY 4.0,
anomalies climatologie 2000-2009, aucun téléchargement).
Structure comparable : 60 points variable x année, nuage
288 cellules x 12 mois, Delta flot spatial b ∈ {1,2,3,4,6},
calibration température+vent 2000-2009, réservé temps
2010-2019 et système précipitations, baseline log-écart-type.
d_est = lecteur primaire seul : le nuage ERA5 est spatial
(lignes = cellules, pas un temps), le détrendage causal est
donc NON_APPLICABLE nommé sur ce pont ; la partie détrendage
de l'intégration repose sur le banc temporel et la causalité,
pas sur ERA5. Porte bruit : proportion monotone
d(sigma 0 -> 0,5 -> 1,0) >= 0,70 et gain médian > 0, graines
2026122810 + indice point comme le pont D2. Critères pont
inchangés : c > 0 IC95 exclut 0, R2 calibration >= 0,30,
largeur IC95 d_c <= 4, MAE réservé < moyenne et < baseline
simple, Spearman réservé >= 0,30, exclusions <= 25 %.
Bootstrap 2000 graine 2026122811.

## Intégration

Seulement si causalité tenue ET porte B 10/10 ET pont ERA5
TENU : intégrer en option explicite dans le monolithe propre
(module `23_detrendage_rang.py`, route `--detrendage-rang`
avec `--enable-detrendage-rang`, méthode et fenêtre déclarées
obligatoires, avant/après côte à côte, refus méthode non
déclarée/fenêtre invalide/opt-in absent, contrat exhaustif,
autotests, capabilities, version incrémentée, sceau,
régénération modules_propre identique, équivalence hors route
nouvelle). Sinon monolithe intact, aucune intégration,
candidat rapporté non démontré.

## Livrables

`checkpoints/detrendage_rang/` : protocole gelé + SHA, script
`detrendage_rang.py` vérifiant le SHA avant run,
`resultats.json` points inclus, `run.log`, rejeu identique
`run2.log`, `MANIFEST_SHA256.txt`. Rapport
`RAPPORT_DETRENDAGE_RANG.md`. Provenance : simulé hypothétique
graines ci-dessus ; réel ERA5 provenancé reel_tlog ;
monolithe SHA avant/après. Limites nommées d'avance : familles
simulées, D <= 6, P=12, tendance linéaire+sinusoïde lente
seulement, tau MP estimé par médiane (approximation), ERA5
réanalyse anisotrope, détrendage non applicable au nuage
spatial ERA5. Référence 4, T_log loi, régime, prédiction :
non démontrés par ce lot même si le pont tient.
