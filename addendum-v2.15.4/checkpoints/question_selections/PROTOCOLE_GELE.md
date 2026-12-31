# Protocole gelé — question sélections
Date: 2026-12-30 (America/Toronto), après choix Zackary 19:36 EST
(publier v2.15.3, puis question sélections). Publication texte
v2.15.3 faite et vérifiée 16/16 écart 0 avant ce gel (tête
395c3b37340ac6ffc0bba288acd5e97991173646). Monolithe 2.15.0 et
théorie C1–C8 inchangés; aucune intégration visée par ce lot.

## Question
Pourquoi si peu de paires passent le seuil de sélection en
calibration (vélo 19, aéroports 15) quand la reproduction réservée
est forte (0,848; 0,868), contre électricité 69, parole 30,
WISDM 115, crypto 26, MotionSense 111?

## Règle de sélection historique, lue dans les runners gelés
Paires d'estimateurs (28 champs numériques, 378 paires) × 4 strates
(bruit ajouté 0/positif × périodicité <0,10 / ≥0,10) = 1 512
candidates. Sélection si, en calibration seulement: cellules où les
deux estimateurs sont réactifs (|effet| ≥ 0,75) et de signe non nul
au nombre de n_cal ≥ N_min, et proportion de signes opposés ≥ 0,75.
N_min gelé par protocole: MotionSense 20, WISDM 40, électricité /
parole / crypto / vélo / aéroports 60. Les comptes bruts ne sont
donc pas directement comparables entre protocoles.

## Interdits
Aucun déplacement de porte (≥20 sélections, ≥0,60, ≥+0,03) sur les
terrains déjà lus; aucun terrain lu recyclé en PASS; aucune
sélection refaite sur réservés; les sensibilités au seuil ci-dessous
sont descriptives et ne créent aucune porte nouvelle. Aucune
intégration sans porte tenue sur terrain neuf ultérieur.

## Terrains et données (records existants, descriptif)
cellules.csv des 7 terrains évalués: MotionSense
(eligibilite_calibration_locale_abstention), WISDM, électricité,
parole, crypto, vélo, aéroports. Provenance: chaque checkpoint
d'origine, protocoles gelés et manifestes publiés dans les addenda
v2.14.3 à v2.15.3; brut tiers non redistribué, seuls dérivés
cellules/records déjà publiés sont relus.

## Hypothèses mesurables, déclarées avant analyse nouvelle
H1 N_min et taille calibration: nombre de candidates passant
n_cal ≥ N_min, et sélections recalculées descriptivement à
N_min commun 20/40/60 pour les 7 terrains (comparaison à règle
égale, pas une porte).
H2 Seuil 0,75: distribution des proportions_cal des candidates
éligibles; comptes descriptifs à seuils 0,65/0,70/0,75/0,80;
masse juste sous 0,75 (0,70–0,75).
H3 Strates: cellules calibration par strate, candidates éligibles
et sélections par strate; strates vides ou déséquilibrées.
H4 Réactivité: fraction de cellules réactives par estimateur et
par terrain; candidates perdues par réactivité (n_cal < N_min).
H5 Hétérogénéité sujets: pour les candidates éligibles, dispersion
entre sujets de la proportion opposée; bootstrap sujets calibration
seulement (1 000 tirages, graine 20261230): distribution du nombre
de sélections quand on rééchantillonne les sujets de calibration.
H6 Corrélation unités / cellules par sujet: cellules par sujet,
sujets calibration éligibles; variance bootstrap du compte de
sélections contre variance binomiale naïve à cellules indépendantes.
H7 Distributions bruit/périodicité: médianes et fractions perhaut
par terrain, lien descriptif avec strates peuplées.
H8 Mécanisme synthétique: pour une candidate de vraie proportion
opposée p et n cellules, probabilité de passer ≥0,75 par loi
binomiale exacte, n ∈ {20,40,60,100,150}, p ∈ {0,50..0,90};
montrer l'effet de n sur le passage des p intermédiaires et le
conditionnement: la reproduction réservée ne porte que sur les
paires sélectionnées, pas sur les 1 512 candidates.

## Critères de lecture, déclarés avant calcul
- Si à N_min commun les écarts de sélections entre terrains se
  resserrent fortement, H1 est le facteur dominant nommé.
- Si la masse 0,70–0,75 est grande sur vélo/aéroports, H2 contribue.
- Si une strate concentre l'essentiel des candidates perdues, H3.
- Bootstrap: si l'écart-type du compte dépasse largement le
  binomial naïf, corrélation/hétérogénéité (H5/H6) nommée.
- Aucun verdict de porte; sortie = explication chiffrée et, si une
  règle future est proposée, elle devra être gelée puis testée sur
  terrain neuf, jamais appliquée rétroactivement.

## Sorties
resultats.json, tables CSV dérivées, rapport FR verdict d'abord.
Addendum suivant préparé non publié; publication sur mot de Zackary.
Référence 4, T_log loi, régime, prédiction non démontrés.
