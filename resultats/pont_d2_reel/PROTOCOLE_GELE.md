# Pont D2 sur données réelles — protocole gelé, 28 décembre 2026
Privé, rien publié. Écrit et haché avant tout calcul D2/flot de ce lot.
Monolithe propre 2.9.0 intact, import lecture seule de
`_d2_slope_A2(X, starts=arange(N), theiler=0, cap=N)`, aucun moyennage
d'estimateurs, aucune substitution. Aucune intégration dans ce lot ;
si le pont tient, intégration seulement sur décision ultérieure.

## Question
Le pont simulé S82 Delta = c·(d_est − d_c), d_est = CorrelationD2
primaire, tient-il sur données réelles publiques, systèmes et
échelles réservés à la calibration, contre baselines simples ?
d_c empirique = −intercept/c, jamais injecté. Aucune vérité d_c
réelle : seuls sens, force, prédiction réservée et largeur d'IC.

## Données et provenance (déjà provenancées, réutilisées telles quelles)
- ERA5 via Open-Meteo, CC BY 4.0, réanalyse ECMWF/Copernicus,
  `checkpoints/reel_tlog/donnees/grille_mensuelle.npz`
  (240 mois 2000-01..2019-12, 12 lat, 24 lon, température,
  précipitations, vent), provenance complète
  `checkpoints/reel_tlog/donnees/PROVENANCE.md`. Réanalyse, pas
  stations directes.
- Séries scalaires provenancées même dossier : solaire WDC-SILSO
  mensuel n=3335, climat NOAA Mauna Loa mensuel n=825, finance
  FRED DGS10 hebdomadaire n=1408, hydrologie USGS Mississippi
  mensuel n=1512. Nature des lignes et URL dans PROVENANCE.md.
Aucun téléchargement nouveau, aucune donnée PDAC, aucun simulé
comme preuve réelle.

## Bras G primaire — ERA5 spatial
Anomalies : par variable, point de grille et mois calendaire,
moyenne 2000–2009 retirée pour toutes les années (aucun emprunt
à la période réservée pour la climatologie).
Point = variable × année, 3 × 20 = 60 points.
- Géométrie : nuage 288 points de grille × 12 mois d'anomalies de
  l'année, colonnes standardisées ddof=0 ; d_est = CorrelationD2.
- Flot : carte annuelle moyenne d'anomalies 12×24 ; moyennes de
  blocs spatiaux non chevauchants b ∈ {1,2,3,4,6} cellules,
  u(b) = variance population des moyennes de blocs,
  T(b) = −ln[u(b)/u(1)] ; Delta = pente OLS T contre ln b
  (micro b=1,2,3 ; macro réservé b=3,4,6 ; tout b=1..6 primaire).
- Baseline simple déclarée : prédicteur linéaire log(écart-type
  spatial b=1) ajusté en calibration ; baseline moyenne :
  Delta moyen de calibration.
- Calibration : température + vent, 2000–2009 (20 points).
  Réservé temps : température + vent, 2010–2019 (20).
  Réservé système : précipitations, 2000–2019 (20).
  Test primaire : réservé poolé 40 points, jamais vu en calibration.
- Échelles réservées (secondaire) : pont ajusté sur Delta micro en
  calibration, prédiction de Delta macro sur réservé poolé.

## Bras M secondaire — séries scalaires, nuage retard
Segments non chevauchants longueur 192 (reste jeté, compté).
Nuage retard P=12, pas 1 (181 lignes), colonnes standardisées
ddof=0 ; d_est = CorrelationD2. Flot : u(b) = écart-type
population des moyennes de blocs temporels b ∈ {1,2,4,8,16},
T(b) = −ln[u(b)/u(1)], Delta pente OLS contre ln b.
Baseline simple : log(écart-type du segment) linéaire.
Calibration : solaire + climat, première moitié des segments de
chaque système. Réservé : finance + hydrologie tous segments, et
secondes moitiés solaire + climat. Aucune désaisonnalisation.
Bras secondaire descriptif : il ne peut ni ouvrir ni fermer le
verdict primaire, raisons nommées.

## Monotonie lecteur sur réel (porte nommée, bras G)
Aucune dimension vraie réelle connue. Contrôle d'ordre connu :
ajout de bruit gaussien indépendant sigma ∈ {0 ; 0,5 ; 1,0} aux
colonnes standardisées du nuage, graine 2026122810 + indice point,
même bruit rescalé par sigma. Attente : d_est non décroissant.
Porte : proportion de points monotones (tolérance −0,05 par pas)
≥ 0,70 et médiane d(sigma=1) − d(sigma=0) > 0. Si la porte
échoue, verdict global NON_DEMONTRE quelles que soient les
régressions, chiffres rapportés quand même.

## Régression, bootstrap, critères gelés
OLS Delta ~ d_est en calibration seulement. Bootstrap percentile
2000 rééchantillonnages de points de calibration, graine
2026122811, IC95 de c et de d_c (réplicats c>0). Exclusions :
d_est None/non fini ou u(b) ≤ 0, comptées ; > 25 % d'exclusions
dans un bras = NON_EVALUABLE compté non tenu.
Pont bras G TENU si toutes : porte monotonie tenue ; c > 0 et
IC95 de c exclut 0 ; R2 calibration ≥ 0,30 ; largeur IC95 d_c
≤ 4 ; sur réservé poolé, MAE pont < MAE baseline moyenne ET
MAE pont < MAE baseline simple, et Spearman(prédit, observé)
≥ 0,30. Sinon NON_DEMONTRE, raisons chiffrées une à une.
Mêmes critères chiffrés rapportés pour bras M et échelles
réservées, à titre secondaire.
Aucun seuil déplacé, aucun signe inversé, aucun estimateur
substitué après lecture.

## Livrables
`checkpoints/pont_d2_reel/` : ce protocole + SHA, script
`pont_d2_reel.py` vérifiant le SHA avant run, `resultats.json`
(points inclus), `run.log`, rejeu identique octet par octet,
`MANIFEST_SHA256.txt`. Rapport
`RAPPORT_PONT_D2_REEL.md` à la racine de l'atelier.
Limites nommées d'avance : ERA5 réanalyse anisotrope sans
pondération cos(lat), points année-variable corrélés (même champ),
N=288/P=12 hors régime S82 N=2000, anomalies climatologie
2000–2009, flot et géométrie du même champ annuel (observables
distincts, pas indépendants), séries scalaires saisonnières brutes,
segments corrélés. Référence 4, T_log loi, régime, prédiction :
ce lot ne les démontre pas même si le pont tient.
