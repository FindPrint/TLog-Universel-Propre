# Protocole gelé — règle future de sélection, terrain neuf vent NDBC 2019→2020
Date: 2026-12-30 (America/Toronto). Choix Zackary 19:47 EST: publier
v2.15.4, puis règle future terrain neuf. Publication texte v2.15.4
faite et vérifiée 11/11 écart 0 avant ce gel (tête
520e2cfe0f027d1f303d8dec95f10e92d5efcab3, Release navigateur parent).
Instrument: monolithe 2.15.0 SHA-256
4057bcb4c8b706555cfaccbb9c88ea1dd841b1af29c7d9c54714a4c26265c9be;
théorie C1-C8 SHA-256
60717262c14c64d2602cfdd049115ec6e69c47792263891d4896682a55f03809.
Batterie 29 champs, SpectralRegime catégoriel exclu des signes,
aucune moyenne de valeurs d'estimateurs, universel, agnostique.
Aucune valeur de ce terrain lue avant ce gel: existence et tailles
vérifiées par requêtes HEAD seulement (station_table.txt 366 646
octets; exemple stdmet 41001h2019 349 999 octets, 41001h2020
478 234 octets, tous 200). Aucun contenu de station ni de série lu.

## Règle future à tester, gelée avant terrain, sans rétroactivité
Motif (question sélections v2.15.4, terrains déjà lus, descriptif):
le compte brut de sélections mélange richesse de queue, N_min gelé
différent selon les protocoles (20/40/60) et nombre de candidates
éligibles (443 à 757 sur 1 512, strates mortes). Règle future
candidate, primaire et seule jugée ici:
- N_min commun déclaré = 60 cellules évaluables en calibration
  (même valeur que les protocoles récents; justification a priori:
  à vraie proportion 0,65, passage du seuil 0,75 par bruit =
  0,245 à n=20 contre 0,066 à n=60, binomial exact v2.15.4).
- Sélection inchangée sinon: paire x strate, >= 75 % de signes
  opposés en calibration seulement.
- Porte sélections en proportion: sélections >= 3 % des candidates
  éligibles (candidates paire x strate avec >= 60 cellules
  évaluables en calibration, avant seuil 0,75) ET >= 10 sélections
  absolues (plancher de stabilité déclaré). Justification a priori:
  l'ancienne porte 20 représentait 2,6 % à 4,5 % des candidates
  éligibles observées (443 à 757); 3 % est dans cette fourchette,
  déclaré avant ce terrain, jamais appliqué aux terrains lus.
- Portes reproduction/gain inchangées: >= 28 unités réservées
  évaluables, >= 200 cellules-paires évaluables réservées,
  proportion signes opposés réservée >= 0,60, gain >= +0,03 contre
  mêmes paires hors strate sur réservés.
- Ancienne règle (>= 20 sélections, mêmes autres portes) calculée
  en descriptif secondaire seulement, jamais verdict, jamais
  substitution si la règle future échoue.
Aucune intégration automatique si tenue: candidate seulement,
version nouvelle seulement sur justification explicite ultérieure
et mot de Zackary. Si non tenue/non évaluable: aucune intégration,
règle non adoptée, porte jamais déplacée après lecture.

## Terrain neuf, raison a priori, sélection aveugle métadonnées
Nature neuve: vent marin côtier et au large (NOAA NDBC), jamais
calculé pour les mixes dans cette lignée; aucun recyclage des
terrains lus (MotionSense, WISDM, électricité, air Beijing, parole,
hydrologie WA, météo Minnesota, crypto, vélo, aéroports, PAMAP2,
USC-HAD, MHEALTH et autres terrains mixes exclus). Raison a priori
périodicité déclarée avant valeurs: les stations côtières C-MAN
subissent la brise diurne (cycle jour/nuit régulier), périodicité
spectrale niveau 0 attendue plus haute; les bouées au large sont
dominées par les systèmes synoptiques de quelques jours,
périodicité attendue plus basse. Attendu: deux strates de
périodicité peuplées selon le type, signes hétérogènes selon les
conditions entre 2019 et 2020 (régimes de vent hivernaux différents
d'une année à l'autre), gain de conditionnement ayant de la place.
Si une strate ressort vide, l'éligibilité échoue ou le gain
échoue, ce sera le verdict, sans re-choix de terrain après lecture.
Métadonnées: https://www.ndbc.noaa.gov/data/stations/station_table.txt
Sélection aveugle sur métadonnée seulement, aucun comptage ni série
lu pour sélectionner: stations dont le type déclaré contient
« Buoy » triées par identifiant croissant, 40 premières; stations
dont le type déclaré contient « C-MAN » triées par identifiant
croissant, 40 premières. Calibration: 20 premières Buoy + 20
premières C-MAN (40). Réservés neufs disjoints: 20 suivantes Buoy
+ 20 suivantes C-MAN (40). Aucun réservé ne sélectionne paires,
strates, seuils ou règle. Si la table ne donne pas au moins 40
Buoy et 40 C-MAN parsables avec identifiants utilisables dans
l'URL historique ci-dessous, arrêt et amendement daté avant toute
valeur de série.
Données: NDBC Historical Standard Meteorological Data,
https://www.ndbc.noaa.gov/data/historical/stdmet/{station}h{AAAA}.txt.gz
années 2019 et 2020 par station sélectionnée. Licence: données
publiques fédérales US (NOAA), attribution requise, brut non
redistribué, supprimé localement après agrégation (SHA-256 et
tailles consignés par fichier).
Observable: vitesse du vent WSPD (m/s) horaire, grille horaire de
l'année civile UTC (8 760 heures en 2019, 8 784 en 2020),
transformation ln(1+WSPD). Valeurs manquantes codées 99/99.00 ou
MM, lignes absentes et doublons d'horodatage: heure = NaN (doublon:
première valeur finie gardée, doublons comptés). Aucune imputation.
Unités non indépendantes (mêmes systèmes météo régionaux): limite
nommée.
Axe déclaré: niveau 0 année 2019 -> niveau 1 année 2020.
Conditions par cellule identiques aux terrains précédents: pas
{1,2}, n {512,1024}, bruit ajouté relatif {0; 0,5; 1,5} = 12
cellules, 2 niveaux, 2 fenêtres par niveau/cellule; 250 premiers
échantillons de chaque niveau rejetés, départs 0,256,512,... dans
le niveau, fenêtre finie et non constante exigée, aucune fenêtre
traversant un niveau. Graines bruit: 2026129601 + rang*100000 +
cellule*1000 + niveau*100 + replicat (rang 1..80, ordre:
calibration Buoy, calibration C-MAN, réservés Buoy, réservés
C-MAN, identifiant croissant dans chaque bloc).
Conditions mesurées niveau 0 (médiane des réplicats): périodicité,
bruit mesuré, lag1, entropie spectrale (définitions lots
précédents). Signe par station/cellule/estimateur: médiane
niveau1 - médiane niveau0, standardisé 1,4826xMAD poolé des
réplicats; réactif si |effet| >= 0,75. Strates: bruit ajouté
nul/positif x périodicité niveau 0 <0,10 / >=0,10.

## Porte d'éligibilité, avant tout mix
Éligibilité sur longueurs/finitude/non-constance seulement, avant
toute batterie: station éligible si les 12 cellules x 2 niveaux x
2 fenêtres existent selon la règle ci-dessus. Fichier historique
absent ou illisible pour une station sélectionnée = station
inéligible, comptée, jamais remplacée après lecture. Porte tenue
si >= 34/40 calibration ET >= 34/40 réservés. Si elle échoue:
arrêt, aucun mix calculé, verdict non évaluable nommé, règle
future non testée sur ce terrain, aucune intégration.

## Jugement règle future, terrain neuf
Sélection sur les seules stations calibration éligibles, domaine
nommé vent NDBC WSPD horaire ln(1+WSPD) 2019->2020: toutes paires
non ordonnées des 28 estimateurs numériques x 4 strates;
candidates éligibles = paires x strates avec >= 60 cellules
évaluables en calibration; sélection si candidate éligible et
>= 75 % de signes opposés en calibration. Test unique sur
stations réservées éligibles, mêmes strates. Porte complète
règle future tenue si sélections >= 3 % des candidates éligibles
ET >= 10, >= 28 stations réservées évaluables, >= 200
cellules-paires évaluables, proportion >= 0,60 et gain >= +0,03.
Descriptifs: ancienne règle >= 20, par station, par strate, hors
strate, détail paires, périodicité niveau 0 par type (Buoy contre
C-MAN) lue comme test de la raison périodicité, sélections par
strate, candidates éligibles par strate.
Lecture bornée d'avance: tenue = règle future (N_min commun 60 +
porte proportion 3 % + plancher 10) compatible avec reproduction
et gain sur terrain neuf nommé, candidate seulement; ni motif
universel figé, ni transfert sans recalibration, ni régime,
prédiction, causalité, clinique, référence 4/T_log, ni conseil
météo/maritime. Non tenue/non évaluable: règle non adoptée,
aucune intégration, monolithe 2.15.0 et théorie inchangés.

## Publication
Rien publié pour ce terrain dans ce choix. Après verdict: addendum
suivant préparé (README FR/EN, rapport, protocole, provenance,
runner, résultats/checkpoints dérivés, manifeste SHA256, zip),
publication proposée sur mot de Zackary seulement. Brut tiers non
redistribué, attribution NOAA/NDBC.
