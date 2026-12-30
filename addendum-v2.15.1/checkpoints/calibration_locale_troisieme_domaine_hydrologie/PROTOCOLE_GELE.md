# Protocole gelé — confirmation calibration locale, troisième domaine neuf (hydrologie)
Date: 2026-12-30 (America/Toronto). Demande Zackary 13:44 EST: les deux,
confirmation d'abord. Instrument: monolithe 2.15.0 SHA-256
4057bcb4c8b706555cfaccbb9c88ea1dd841b1af29c7d9c54714a4c26265c9be;
théorie C1-C8 SHA-256
60717262c14c64d2602cfdd049115ec6e69c47792263891d4896682a55f03809,
inchangés. Batterie 29 champs, SpectralRegime catégoriel exclu des
signes, aucune moyenne de valeurs d'estimateurs, universel, agnostique.
Choix du terrain sur métadonnées/documentation seulement, avant
téléchargement des données de test. Aucun domaine déjà lu recyclé:
ni MotionSense, WISDM, USC-HAD, MHEALTH, PAMAP2, EmoDB, PTB-XL,
EEGMMIDB, BNCI, Parkinsons, multi-capteurs, RAVDESS, Boston, Sienne,
HAR, électricité, air Beijing, parole.

## Terrain et partage
Débit de cours d'eau (streamflow, paramètre USGS 00060, ft3/s),
stations de jaugeage de l'État de Washington, U.S. Geological Survey
National Water Information System (NWIS), données publiques du
gouvernement fédéral des États-Unis, sans restriction de licence
connue, attribution USGS partout. Source officielle:
https://waterservices.usgs.gov/ (services site et valeurs
instantanées iv). Nature différente des domaines tenus: hydrologie
de bassin versant, ni téléphone, ni charge électrique, ni parole.
Sélection aveugle sur métadonnées seulement, règle gelée ici avant
téléchargement: service site NWIS, stateCd=WA, siteType=ST,
hasDataTypeCd=iv, parameterCd=00060, seriesCatalogOutput=true;
garder les stations dont le catalogue iv/00060 couvre
begin_date <= 2013-12-01 et end_date >= 2014-08-31; trier par
site_no croissant; prendre les 80 premières. Calibration locale:
stations 1..40 de cette liste. Réservés neufs: stations 41..80.
Aucun réservé ne sélectionne paires, strates ou seuils. Liste des
stations, URLs, tailles et SHA-256 des réponses consignés; brut non
redistribué dans un éventuel addendum (dérivés agrégés seulement).
Observable: débit instantané ft3/s, grille régulière 15 minutes
construite sur les horodatages retournés, trous = NaN, aucune
interpolation, valeur -999999 = manquante.
Axe déclaré: été 2014-06-01..2014-08-31 inclus (bas, étiage) ->
hiver 2013-12-01..2014-02-28 inclus (haut, crues pluviales du
Pacifique Nord-Ouest). Mêmes dates que le bras électricité.
Conditions par cellule, identiques à MotionSense/WISDM/électricité:
pas {1,2}, n {512,1024}, bruit ajouté relatif {0; 0,5; 1,5} =
12 cellules, 2 niveaux, 2 fenêtres par niveau/cellule; 250 premiers
échantillons de chaque période rejetés, départs 0,256,512,... dans
la période, fenêtre finie et non constante exigée, aucune fenêtre
traversant une période. Graines bruit: 2026130101 + rang_station*
100000 + cellule*1000 + niveau*100 + replicat (rang 1..80 dans la
liste gelée).
Conditions mesurées état bas (médiane des réplicats): périodicité,
bruit mesuré, lag1, entropie spectrale (définitions des lots
précédents). Signe par station/cellule/estimateur: médiane haut -
médiane bas, standardisé 1,4826xMAD poolé des réplicats; réactif
si |effet| >= 0,75. Strates: bruit ajouté nul/positif x périodicité
état bas <0,10 / >=0,10.

## Porte d'éligibilité, avant tout mix
Éligibilité sur longueurs/finitude/non-constance seulement, avant
toute batterie: station éligible si les 12 cellules x 2 niveaux x
2 fenêtres existent selon la règle ci-dessus. Porte tenue si
>= 34/40 calibration ET >= 34/40 réservés (même fraction 85 % que
les bras précédents). Si elle échoue: arrêt, aucun mix calculé,
verdict non évaluable nommé, aucune intégration, puis bras 2.

## Calibration locale des mixes, domaine nommé, mêmes portes complètes
Sélection sur les seules stations calibration éligibles, domaine
nommé hydrologie Washington été->hiver débit 15 min: toutes paires
non ordonnées des 28 estimateurs numériques x 4 strates; sélection
si >= 60 cellules évaluables en calibration et >= 75 % de signes
opposés en calibration. Aucune sélection sur réservés. Test unique
sur stations réservées éligibles, mêmes strates. Porte complète
tenue si >= 20 sélections, >= 28 stations réservées évaluables,
>= 200 cellules-paires évaluables, proportion de signes opposés
>= 0,60 et gain >= +0,03 contre les mêmes paires hors strate sur
réservés. Descriptifs: par station, par strate, hors strate,
détail paires.
Lecture bornée d'avance: tenue = confirmation de la calibration
locale reproductible avec apport du conditionnement, sur unités
neuves, dans une troisième nature (hydrologie), après électricité
tenue, parole reproduction tenue, MotionSense tenue et WISDM gain
non tenu; ni motif universel figé, ni transfert sans recalibration,
ni régime, prédiction, causalité, clinique, référence 4/T_log.
Non tenue: aucune intégration nouvelle, porte jamais déplacée après
lecture, route 2.15.0 inchangée.

## Suite séquentielle
Après ce bras seulement, bras 2 observabilité de d(w) sous protocole
gelé séparé, avant tout nouveau banc T_log(w). Claims séparés jamais
confondus. Rien publié sans mot de Zackary.
