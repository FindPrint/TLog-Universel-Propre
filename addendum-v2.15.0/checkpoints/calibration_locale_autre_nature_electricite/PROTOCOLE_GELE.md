# Protocole gelé — bras 1, calibration locale autre nature (électricité)
Date: 2026-12-30 (America/Toronto). Demande Zackary: les deux, autre
nature d'abord. Instrument: monolithe 2.14.0 SHA-256
d74a705bf20c3abb0ff2d310751edd06f815e067f55ff0db83eb4aefabee83d5;
théorie C1-C8 SHA-256
60717262c14c64d2602cfdd049115ec6e69c47792263891d4896682a55f03809.
Batterie 29 champs, SpectralRegime catégoriel exclu des signes,
aucune moyenne de valeurs d'estimateurs, universel, agnostique.
Choix du terrain sur métadonnées/documentation seulement, avant
téléchargement des données de test.

## Terrain et partage
ElectricityLoadDiagrams20112014 (Trindade, 2015), UCI Machine
Learning Repository dataset 321, DOI 10.24432/C58C86, licence
CC BY 4.0, 370 clients portugais, consommation kW aux 15 minutes,
2011-2014, aucun manquant documenté, clients créés après 2011 à
zéro avant création. Source officielle:
https://archive.ics.uci.edu/dataset/321/electricityloaddiagrams20112014
Téléchargement après ce gel seulement; SHA-256 et taille consignés;
brut non redistribué dans l'addendum (dérivés agrégés seulement),
attribution Trindade/UCI/DOI partout. Nature différente de
MotionSense/WISDM: charge électrique de clients, pas téléphone en
poche, pas geste humain.
Observable: consommation kW du client, ordre du fichier.
Axe déclaré: été 2014-06-01..2014-08-31 inclus (bas) -> hiver
2013-12-01..2014-02-28 inclus (haut). Périodes contiguës dans le
fichier, aucun jour de changement d'heure dedans selon documentation.
Calibration locale: clients MT_001..MT_040 (40). Réservés neufs:
clients MT_041..MT_080 (40). Aucun réservé ne sélectionne paires,
strates ou seuils. Terrain jamais calculé pour les mixes dans cette
lignée, aucun recyclage en PASS.
Conditions par cellule, identiques à MotionSense/WISDM: pas {1,2},
n {512,1024}, bruit ajouté relatif {0; 0,5; 1,5} = 12 cellules,
2 niveaux, 2 fenêtres par niveau/cellule; 250 premiers échantillons
de chaque période rejetés, départs 0,256,512,... dans la période,
fenêtre finie et non constante exigée, aucune fenêtre traversant une
période. Graines bruit: 2026129101 + client*100000 + cellule*1000 +
niveau*100 + replicat (client = numéro MT).
Conditions mesurées état bas (médiane des réplicats): périodicité,
bruit mesuré, lag1, entropie spectrale (définitions des lots
précédents). Signe par client/cellule/estimateur: médiane haut -
médiane bas, standardisé 1,4826xMAD poolé des réplicats; réactif
si |effet| >= 0,75. Strates: bruit ajouté nul/positif x périodicité
état bas <0,10 / >=0,10.

## Porte d'éligibilité, avant tout mix
Éligibilité sur longueurs/finitude/non-constance seulement, avant
toute batterie: client éligible si les 12 cellules x 2 niveaux x
2 fenêtres existent selon la règle ci-dessus. Porte tenue si
>= 34/40 calibration ET >= 34/40 réservés (même fraction 85 % que
MotionSense 10/12 arrondie, WISDM 21/25 et 22/26). Si elle échoue:
arrêt, aucun mix calculé, verdict non évaluable nommé, aucune
intégration pour ce bras, publication honnête.

## Calibration locale des mixes, domaine nommé, mêmes portes complètes
Sélection sur les seuls clients calibration éligibles, domaine nommé
électricité clients portugais été->hiver kW 15 min: toutes paires non
ordonnées des 28 estimateurs numériques x 4 strates; sélection si
>= 60 cellules évaluables en calibration (échelle 40 clients, contre
>= 40 pour 25 sujets WISDM) et >= 75 % de signes opposés en
calibration. Aucune sélection sur réservés. Test unique sur clients
réservés éligibles, mêmes strates. Porte complète tenue si >= 20
sélections, >= 28 clients réservés évaluables, >= 200 cellules-paires
évaluables, proportion de signes opposés >= 0,60 et gain >= +0,03
contre les mêmes paires hors strate sur réservés. Descriptifs: par
client, par strate, hors strate, détail paires.
Lecture bornée d'avance: tenue = calibration locale reproductible
avec apport du conditionnement, sur clients neufs, dans une nature
différente (charge électrique), après MotionSense tenue et WISDM
gain non tenu; ni motif universel figé, ni transfert sans
recalibration, ni régime, prédiction, causalité, clinique,
référence 4/T_log. Non tenue: aucune intégration pour ce bras,
porte jamais déplacée après lecture.

## Suite séquentielle
Après ce bras seulement, bras 2 sous nouveau protocole gelé: claim
différent de reproduction locale sans porte de gain, terrain neuf
distinct, gain descriptif non exigé. Intégration seulement selon les
règles du bras qui tient, claims séparés jamais confondus.

## Publication
Addendum complet FR/EN dans FindPrint/TLog-Universel-Propre après les
deux bras: rapports, protocoles, provenance, runners, résultats
agrégés/checkpoints, manifeste SHA256, monolithe+théorie, push texte
écart 0, zip préparé pour Release parent navigateur. Version 2.15.0
si route intégrée, sinon addendum suivant v2.14.4 sans fausse
confirmation. MIT code/textes originaux seulement; données CC BY 4.0
avec attribution, dérivés agrégés seulement, brut non redistribué.
