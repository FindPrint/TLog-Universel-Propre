# Protocole gelé — bras 2, reproduction locale sans porte de gain (air)
Date: 2026-12-30 (America/Toronto), après le bras 1 autre nature
(électricité, porte complète tenue: proportion 0,868, gain +0,065).
Demande Zackary: les deux, autre nature d'abord, puis nouveau
protocole décidé d'avance sur la reproduction locale sans porte de
gain. Claim différent et nommé comme tel: reproduction locale
calibrée sur unités neuves du même domaine nommé; le gain du
conditionnement est rapporté descriptivement, non exigé, et aucune
prétention que le conditionnement apporte ne sera faite si le gain
est faible. Instrument monolithe 2.14.0, théorie C1-C8, batterie
29 champs, SpectralRegime exclu des signes, aucune moyenne.

## Terrain et partage
Beijing Multi-Site Air Quality (Chen, 2017), UCI Machine Learning
Repository dataset 501, DOI 10.24432/C5RK5G, licence CC BY 4.0,
12 stations nationales, horaire, 2013-03-01..2017-02-28, données
Beijing Municipal Environmental Monitoring Center, manquants NA.
Source officielle: https://archive.ics.uci.edu/dataset/501/beijing
Choix sur métadonnées avant téléchargement. Téléchargement après ce
gel seulement; SHA-256 et taille consignés; brut non redistribué,
dérivés agrégés seulement, attribution Chen/UCI/DOI.
Nature distincte du bras 1 et de MotionSense/WISDM: concentration
PM2.5 environnementale horaire. Terrain jamais calculé pour les
mixes dans cette lignée, aucun recyclage en PASS.
Observable: PM2.5 ug/m3 horaire de la station, ordre du fichier.
Axe déclaré: saison chaude 2016-04-01..2016-09-30 inclus (bas) ->
saison froide 2015-10-01..2016-03-31 inclus (haut).
Partage déterministe avant téléchargement: fichiers station triés
alphabétiquement par nom de fichier, 6 premiers calibration,
6 derniers réservés neufs. Aucun réservé ne sélectionne paires,
strates ou seuils.
Conditions identiques aux bras précédents: pas {1,2}, n {512,1024},
bruit ajouté relatif {0; 0,5; 1,5} = 12 cellules, 2 niveaux,
2 fenêtres par niveau/cellule; 250 premiers échantillons de chaque
période rejetés, départs 0,256,512,... dans la période, fenêtre
finie et non constante exigée (NA rejette la fenêtre), aucune
fenêtre traversant une période. Graines bruit: 2026129201 +
station_index*100000 + cellule*1000 + niveau*100 + replicat,
station_index = rang alphabétique 1..12.
Conditions mesurées, signes, réactivité |effet| >= 0,75 et strates
bruit nul/positif x périodicité <0,10 / >=0,10: définitions
identiques aux lots précédents.

## Porte d'éligibilité, avant tout mix
Longueurs/finitude/non-constance seulement: station éligible si les
12 cellules x 2 niveaux x 2 fenêtres existent. Porte tenue si
>= 5/6 calibration ET >= 5/6 réservés. Si elle échoue: arrêt,
aucun mix, verdict non évaluable, aucune intégration pour ce bras.

## Porte de reproduction locale (claim du bras 2)
Sélection calibration seulement, domaine nommé PM2.5 Beijing
saison chaude->froide horaire: paires non ordonnées des 28
estimateurs numériques x 4 strates, sélection si >= 10 cellules
évaluables en calibration (échelle 6 stations) et >= 75 % de signes
opposés en calibration. Test unique réservés neufs, mêmes strates.
Porte tenue si >= 20 sélections, >= 5 stations réservées
évaluables, >= 200 cellules-paires évaluables et proportion de
signes opposés >= 0,70. Seuil justifié avant résultats: plus strict
que la porte 0,60 des bras à gain, sous les reproductions déjà
mesurées sur d'autres domaines nommés (0,829 MotionSense, 0,837
WISDM, 0,868 électricité), sans utiliser ce terrain. Gain contre
hors strate rapporté côte à côte, descriptif seulement, non exigé.
Lecture bornée: tenue = reproduction locale calibrée sur stations
neuves de ce domaine nommé; gain non garanti; ni motif universel,
ni transfert sans recalibration, ni régime, prédiction, causalité,
clinique, référence 4/T_log.

## Intégration et publication
Bras 1 ayant tenu la porte complète avec gain, une route descriptive
opt-in mixes-locaux peut couvrir les deux claims séparément sans les
confondre: claim conditionnement (gain exigé par l'appelant selon
protocole gelé) et claim reproduction (gain descriptif non garanti),
domaine nommé obligatoire, calibration disjointe des unités jugées,
refus sans calibration/domaine/opt-in, verdict régime None,
prédiction NON_DEMONTREE. Si bras 2 non tenu, la route ne revendique
que le claim du bras 1 et nomme le bras 2 non tenu. Publication de
l'ensemble ensuite: addendum complet FR/EN, rapports, protocoles,
provenance, runners, résultats agrégés/checkpoints, manifeste
SHA256, monolithe+théorie, push texte écart 0, zip pour Release
parent navigateur. MIT code/textes originaux; données CC BY 4.0
avec attribution, dérivés agrégés seulement.
