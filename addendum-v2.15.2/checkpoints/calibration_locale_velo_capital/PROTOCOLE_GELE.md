# Protocole gelé — terrain plafond bas, vélo Capital Bikeshare 2019→2020
Date: 2026-12-30 (America/Toronto). Choix Zackary 16:52 EST: bilan,
puis terrain plafond bas. Bilan écrit avant ce gel
(RAPPORT_BILAN_CALIBRATION_LOCALE.md). Instrument: monolithe 2.15.0
SHA-256 4057bcb4c8b706555cfaccbb9c88ea1dd841b1af29c7d9c54714a4c26265c9be;
théorie C1-C8 SHA-256
60717262c14c64d2602cfdd049115ec6e69c47792263891d4896682a55f03809.
Batterie 29 champs, SpectralRegime catégoriel exclu des signes,
aucune moyenne de valeurs d'estimateurs, universel, agnostique.
Aucune valeur de ce terrain lue avant ce gel: existence et tailles
des 24 fichiers mensuels vérifiées par requêtes HEAD seulement
(200, 3,0 à 8,6 Mo chacun, total ~140 Mo).

## Raison a priori du plafond bas, déclarée avant valeurs
Le bilan montre que le gain échoue quand le hors strate est déjà
haut (WISDM 0,818, crypto 0,898): les paires s'opposent presque
partout. Ce terrain est choisi parce que la direction de réaction
y varie selon le type d'unité, documenté publiquement avant ce gel:
en 2020, la pandémie a effondré les déplacements de navetteurs
(télétravail, bureaux fédéraux fermés à Washington) pendant que
l'usage de loisir et de proximité se maintenait ou croissait dans
les systèmes de vélos en libre-service nord-américains. Les stations
de navetteurs (forte périodicité hebdomadaire/diurne en 2019) et les
stations de loisir (périodicité différente, pics de fin de semaine)
doivent donc réagir en sens différents entre 2019 et 2020. Attendu
a priori: signes des estimateurs hétérogènes selon les conditions,
proportion hors strate plus basse que crypto/WISDM, et strates de
périodicité niveau 0 séparant partiellement les types de stations.
Si le hors strate ressort haut quand même, ce sera le verdict, sans
déplacement de porte ni re-choix de terrain après lecture.

## Terrain, complétude par métadonnées, partage
Capital Bikeshare (Washington DC), données publiques de trajets,
fichiers mensuels officiels
https://s3.amazonaws.com/capitalbikeshare-data/{AAAAMM}-capitalbikeshare-tripdata.zip
pour les 12 mois de 2019 et les 12 mois de 2020, existence vérifiée
par HEAD avant ce gel. Licence: données publiques Capital
Bikeshare, attribution requise, brut non redistribué.
Sélection aveugle sur présence seulement: stations présentes comme
station de départ dans le fichier de janvier 2019 ET dans celui de
décembre 2020 (présence = métadonnée d'activité, aucun comptage lu
pour sélectionner), triées par identifiant de station croissant
(numérique si possible, sinon lexicographique), 80 premières.
Calibration: 40 premières. Réservés neufs disjoints: 40 suivantes.
Aucun réservé ne sélectionne paires, strates ou seuils. Terrain
jamais calculé pour les mixes dans cette lignée; aucun recyclage
d'un terrain déjà lu en PASS. Nature différente: mobilité urbaine,
pas geste, charge, parole, marché, météo, rivière ni air. Unités
non indépendantes (même ville, même pandémie, réseau commun):
limite nommée. Tri par identifiant: regroupement géographique
possible entre calibration et réservés, limite nommée.
Observable: nombre de départs par heure et par station, grille
horaire locale America/New_York de l'année civile, zéro rempli par
construction sur la grille complète (8 760 heures en 2019, 8 784 en
2020, heures d'horloge murale; l'heure répétée du retour à l'heure
normale est fusionnée, l'heure sautée du printemps vaut zéro),
transformation ln(1+compte). Deux formats de colonnes publics
connus d'avance sont acceptés par le runner (ancien: Start date /
Start station number; nouveau dès 2020: started_at /
start_station_id); tout autre format = arrêt et amendement daté
avant valeurs de signes.
Axe déclaré: niveau 0 année 2019 -> niveau 1 année 2020.
Conditions par cellule identiques aux terrains précédents: pas
{1,2}, n {512,1024}, bruit ajouté relatif {0; 0,5; 1,5} = 12
cellules, 2 niveaux, 2 fenêtres par niveau/cellule; 250 premiers
échantillons de chaque niveau rejetés, départs 0,256,512,... dans
le niveau, fenêtre finie et non constante exigée, aucune fenêtre
traversant un niveau. Graines bruit: 2026129401 + rang*100000 +
cellule*1000 + niveau*100 + replicat (rang 1..80).
Conditions mesurées niveau 0 (médiane des réplicats): périodicité,
bruit mesuré, lag1, entropie spectrale (définitions lots
précédents). Signe par station/cellule/estimateur: médiane niveau1
- médiane niveau0, standardisé 1,4826xMAD poolé des réplicats;
réactif si |effet| >= 0,75. Strates: bruit ajouté nul/positif x
périodicité niveau 0 <0,10 / >=0,10.

## Porte d'éligibilité, avant tout mix
Éligibilité sur longueurs/finitude/non-constance seulement, avant
toute batterie: station éligible si les 12 cellules x 2 niveaux x
2 fenêtres existent selon la règle ci-dessus. Porte tenue si
>= 34/40 calibration ET >= 34/40 réservés. Si elle échoue: arrêt,
aucun mix calculé, verdict non évaluable nommé, aucune intégration.

## Calibration locale des mixes, mêmes portes complètes
Sélection sur les seules stations calibration éligibles, domaine
nommé vélo Capital Bikeshare départs horaires ln(1+compte)
2019->2020: toutes paires non ordonnées des 28 estimateurs
numériques x 4 strates; sélection si >= 60 cellules évaluables en
calibration et >= 75 % de signes opposés en calibration. Aucune
sélection sur réservés. Test unique sur stations réservées
éligibles, mêmes strates. Porte complète tenue si >= 20
sélections, >= 28 stations réservées évaluables, >= 200
cellules-paires évaluables, proportion de signes opposés >= 0,60
et gain >= +0,03 contre les mêmes paires hors strate sur réservés.
Descriptifs: par station, par strate, hors strate, détail paires,
et niveau du hors strate lu comme test de la raison plafond bas.
Lecture bornée d'avance: tenue = calibration locale reproductible
avec apport du conditionnement sur stations neuves, dans un terrain
à plafond bas déclaré a priori; ni motif universel figé, ni
transfert sans recalibration, ni régime, prédiction, causalité,
clinique, référence 4/T_log, ni conseil de mobilité. Non tenue/non
évaluable: aucune intégration, porte jamais déplacée après lecture,
monolithe 2.15.0 inchangé. Un hors strate bas avec gain tenu
soutiendrait la lecture plafond du bilan; un hors strate haut
réfuterait la raison a priori sur ce terrain, sans toucher aux
verdicts précédents.

## Publication
Rien publié dans ce choix. Après verdict: addendum préparé
(bilan + ce terrain, README FR/EN, rapports, protocole, provenance,
runner, résultats/checkpoints dérivés, manifeste SHA256, zip),
publication sur mot de Zackary seulement. Brut tiers non
redistribué et supprimé localement après agrégation (SHA-256 et
tailles des 24 fichiers consignés), attribution Capital Bikeshare.
