# Protocole gelé — confirmation calibration locale, météo Minnesota ASOS
Date: 2026-12-30 (America/Toronto). Choix Zackary 15:45 EST: autre
domaine neuf, puis publier. Instrument: monolithe 2.15.0 SHA-256
4057bcb4c8b706555cfaccbb9c88ea1dd841b1af29c7d9c54714a4c26265c9be;
théorie C1-C8 SHA-256
60717262c14c64d2602cfdd049115ec6e69c47792263891d4896682a55f03809.
Batterie 29 champs, SpectralRegime catégoriel exclu des signes,
aucune moyenne de valeurs d'estimateurs, universel, agnostique.
Terrain choisi sur métadonnées seulement, avant téléchargement des
valeurs: aucun résultat de ce terrain lu avant ce gel.

## Terrain, complétude par métadonnées, partage
Iowa Environmental Mesonet (IEM), Iowa State University, archive
ASOS/AWOS/METAR, réseau MN_ASOS (Minnesota). Métadonnées réseau
GeoJSON consultées avant valeurs:
https://mesonet.agron.iastate.edu/geojson/network.py?network=MN_ASOS
(105 stations au contrôle; SHA-256 et taille de la réponse
consignés par le runner avant valeurs). Sources amont déclarées par
IEM: Unidata IDD, NCEI ISD, MADIS; données publiques, attribution
IEM/Iowa State University et sources amont partout; brut non
redistribué, dérivés agrégés seulement.
Sélection aveugle sur métadonnées d'activité/complétude seulement:
station online=true, archive_begin <= 2013-04-01, archive_end absent
ou >= 2014-04-01; tri par sid croissant; 80 premières. Au contrôle
métadonnées: 100 candidates. Calibration: 40 premières.
Réservés neufs disjoints: 40 suivantes. Aucun réservé ne sélectionne
paires, strates ou seuils. Terrain jamais calculé pour les mixes
dans cette lignée; aucun recyclage hydrologie WA ni autre terrain
déjà lu en PASS.
Observable: tmpf, température de l'air en degrés Fahrenheit,
rapports horaires réguliers (report_type horaire), grille horaire
UTC reconstruite; heure sans rapport régulier = NaN, aucun
remplissage, aucune interpolation. Si plusieurs rapports dans une
même heure UTC: premier chronologiquement.
Axe déclaré: niveau 0 semestre chaud 2013-04-01T00:00Z inclus à
2013-10-01T00:00Z exclu (4392 heures) -> niveau 1 semestre froid
2013-10-01T00:00Z inclus à 2014-04-01T00:00Z exclu (4368 heures).
Conditions par cellule identiques électricité: pas {1,2},
n {512,1024}, bruit ajouté relatif {0; 0,5; 1,5} = 12 cellules,
2 niveaux, 2 fenêtres par niveau/cellule; 250 premiers échantillons
de chaque niveau rejetés, départs 0,256,512,... dans le niveau,
fenêtre finie et non constante exigée, aucune fenêtre traversant un
niveau. Graines bruit: 2026129201 + rang_station*100000 +
cellule*1000 + niveau*100 + replicat (rang 1..80 dans la sélection).
Conditions mesurées niveau 0 (médiane des réplicats): périodicité,
bruit mesuré, lag1, entropie spectrale (définitions lots précédents).
Signe par station/cellule/estimateur: médiane niveau1 - médiane
niveau0, standardisé 1,4826xMAD poolé des réplicats; réactif si
|effet| >= 0,75. Strates: bruit ajouté nul/positif x périodicité
niveau 0 <0,10 / >=0,10.

## Porte d'éligibilité, avant tout mix
Éligibilité sur longueurs/finitude/non-constance seulement, avant
toute batterie: station éligible si les 12 cellules x 2 niveaux x
2 fenêtres existent selon la règle ci-dessus. Porte tenue si
>= 34/40 calibration ET >= 34/40 réservés. Si elle échoue: arrêt,
aucun mix calculé, verdict non évaluable nommé, aucune intégration,
publication honnête dans l'addendum.

## Calibration locale des mixes, mêmes portes complètes
Sélection sur les seules stations calibration éligibles, domaine
nommé météo Minnesota ASOS tmpf horaire semestre chaud->froid:
toutes paires non ordonnées des 28 estimateurs numériques x
4 strates; sélection si >= 60 cellules évaluables en calibration et
>= 75 % de signes opposés en calibration. Aucune sélection sur
réservés. Test unique sur stations réservées éligibles, mêmes
strates. Porte complète tenue si >= 20 sélections, >= 28 stations
réservées évaluables, >= 200 cellules-paires évaluables, proportion
de signes opposés >= 0,60 et gain >= +0,03 contre les mêmes paires
hors strate sur réservés. Descriptifs: par station, par strate,
hors strate, détail paires.
Lecture bornée d'avance: tenue = calibration locale reproductible
avec apport du conditionnement, sur stations neuves, dans une nature
différente (météo), après électricité/parole tenues, WISDM gain non
tenu, hydrologie/air non évaluables; ni motif universel figé, ni
transfert sans recalibration, ni régime, prédiction, causalité,
clinique, référence 4/T_log. Non tenue/non évaluable: aucune
intégration, porte jamais déplacée après lecture, monolithe 2.15.0
inchangé.

## Publication
Addendum v2.15.1 dans FindPrint/TLog-Universel-Propre après ce bras,
quel que soit le verdict: hydrologie non évaluable, observabilité
d(w) porte A non tenue abstention 4/4, ce domaine; README FR/EN
racine mis à jour, addendum FR/EN, rapports, protocoles/amendements,
provenance, runners, résultats/checkpoints dérivés, manifeste
SHA256, zip Release Latest; push texte lots <= 4,3 Mo, relecture
distante écart 0; Release navigateur parent si nécessaire, zip et
notes préparés. Notes honnêtes: référence 4, T_log loi, régime et
prédiction non démontrés. MIT code/textes originaux seulement;
données tierces non relicenciées, brut non redistribué.
