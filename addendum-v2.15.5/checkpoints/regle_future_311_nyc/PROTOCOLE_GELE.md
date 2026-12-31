# Protocole gelé — règle future, second terrain neuf plaintes 311 NYC 2019→2020
Date: 2026-12-30 (America/Toronto). Choix Zackary 19:47 EST: publier
v2.15.4, puis règle future terrain neuf. Premier terrain neuf de ce
choix (vent NDBC, protocole gelé b7a672fe…, amendement sélection
présence avant valeurs): éligibilité 23/40 calibration et 16/40
réservés, porte >= 34/40 non tenue, aucun mix calculé, règle future
non testée, verdict non évaluable conservé tel quel. Ce second
terrain est gelé après ce verdict d'éligibilité seulement (aucun
signe, aucune sélection, aucune reproduction lus sur NDBC), avec la
même règle future, les mêmes portes et la même éligibilité, pour
tester la règle sur un terrain à grille complète par construction
(comptes horaires zéro-remplis, comme vélo/aéroports). Aucune porte
déplacée, aucun terrain lu recyclé.
Instrument: monolithe 2.15.0 SHA-256
4057bcb4c8b706555cfaccbb9c88ea1dd841b1af29c7d9c54714a4c26265c9be;
théorie C1-C8 SHA-256
60717262c14c64d2602cfdd049115ec6e69c47792263891d4896682a55f03809.
Batterie 29 champs, SpectralRegime catégoriel exclu des signes,
aucune moyenne de valeurs d'estimateurs, universel, agnostique.
Aucune valeur de ce terrain lue avant ce gel: existence des jeux
vérifiée par métadonnées du catalogue NYC Open Data seulement
(311 Service Requests from 2010 to 2019, id 76ig-c548; from 2020
to Present, id erm2-nwe9). Aucun comptage lu.

## Règle future, identique au protocole NDBC gelé
- N_min commun déclaré = 60 cellules évaluables en calibration.
- Sélection: paire x strate, >= 75 % de signes opposés en
  calibration seulement.
- Porte sélections en proportion: sélections >= 3 % des candidates
  éligibles (paires x strates avec >= 60 cellules évaluables en
  calibration) ET >= 10 sélections absolues.
- Portes reproduction/gain inchangées: >= 28 unités réservées
  évaluables, >= 200 cellules-paires évaluables réservées,
  proportion réservée >= 0,60, gain >= +0,03 contre mêmes paires
  hors strate sur réservés.
- Ancienne règle (>= 20 sélections) descriptive secondaire
  seulement, jamais verdict ni substitution.
- Tenue = candidate seulement, aucune intégration automatique;
  non tenue/non évaluable = règle non adoptée, aucune intégration,
  monolithe et théorie inchangés.

## Terrain neuf, raison a priori, sélection aveugle présence
Nature neuve: demandes de services municipaux 311 par code postal
(ZIP) à New York, jamais calculée pour les mixes dans cette
lignée. Raison a priori déclarée avant valeurs: les ZIP de
Manhattan (préfixes 100, 101, 102) concentrent bureaux, commerce
et vie nocturne, rythme diurne/hebdomadaire des plaintes attendu
fort, périodicité spectrale niveau 0 attendue plus haute; les ZIP
des arrondissements extérieurs (préfixes 103, 104, 110, 111, 112,
113, 114, 115, 116) sont plus résidentiels, rythme attendu plus
étalé, périodicité attendue plus basse. En 2020, la pandémie a en
outre frappé différemment Manhattan (bureaux vidés, bruit de
voisinage) et les arrondissements extérieurs. Attendu: strates de
périodicité peuplées selon le type, signes hétérogènes, gain ayant
de la place. Si échec, ce sera le verdict, sans re-choix après
lecture.
Sélection aveugle présence 2018 seulement (année avant l'axe,
aucun comptage lu): liste distincte des incident_zip présents en
2018 dans le jeu 2010-2019 (requête distinct, métadonnée de
présence); ZIP Manhattan (préfixe 100/101/102) triés croissant,
40 premiers; ZIP extérieurs (préfixe 103/104/110/111/112/113/
114/115/116) triés croissant, 40 premiers. Calibration: 20
premiers Manhattan + 20 premiers extérieurs. Réservés neufs
disjoints: 20 suivants de chaque type. Si moins de 40 ZIP par
type en présence 2018: arrêt, verdict non évaluable, aucun mix.
Données: NYC Open Data, 311 Service Requests 2010-2019
(76ig-c548) pour 2019 et 2020-Present (erm2-nwe9) pour 2020,
agrégation Socrata côté serveur par incident_zip, jour et heure
de created_date, comptages seulement. Licence: données publiques
NYC Open Data, attribution requise, brut non redistribué (seuls
les comptages horaires dérivés des ZIP sélectionnés sont gardés,
réponses API hachées et tailles consignées).
Observable: nombre de demandes créées par heure locale et par
ZIP, grille horaire de l'année civile zéro-remplie par
construction (8 760 heures en 2019, 8 784 en 2020),
transformation ln(1+compte). Lignes sans incident_zip sélectionné
ou hors année exclues par la requête; doublons d'agrégation
sommés et comptés. Unités non indépendantes (même ville, même
pandémie, mêmes agences): limite nommée.
Axe déclaré: niveau 0 année 2019 -> niveau 1 année 2020.
Conditions par cellule identiques aux terrains précédents: pas
{1,2}, n {512,1024}, bruit ajouté relatif {0; 0,5; 1,5} = 12
cellules, 2 niveaux, 2 fenêtres par niveau/cellule; 250 premiers
échantillons rejetés, départs 0,256,512,..., fenêtre finie et non
constante exigée, aucune fenêtre traversant un niveau. Graines
bruit: 2026129701 + rang*100000 + cellule*1000 + niveau*100 +
replicat (rang 1..80, ordre calibration Manhattan, calibration
extérieur, réservés Manhattan, réservés extérieur, ZIP croissant
dans chaque bloc).
Conditions mesurées niveau 0, signes, réactivité >= 0,75 et
strates bruit x périodicité <0,10 / >=0,10: définitions lots
précédents, inchangées.

## Porte d'éligibilité, avant tout mix
ZIP éligible si les 12 cellules x 2 niveaux x 2 fenêtres existent
(finie, non constante). Porte tenue si >= 34/40 calibration ET
>= 34/40 réservés. Si elle échoue: arrêt, aucun mix, verdict non
évaluable, règle future non testée, aucune intégration.

## Jugement
Sélection calibration seulement, domaine nommé plaintes 311 NYC
par ZIP comptes horaires ln(1+compte) 2019->2020; candidates
éligibles et porte règle future comme ci-dessus; test unique sur
réservés. Descriptifs: ancienne règle, par ZIP, par strate, hors
strate, détail paires, périodicité par type (Manhattan contre
extérieur), candidates par strate.
Lecture bornée: tenue = règle future compatible reproduction+gain
sur terrain neuf nommé, candidate seulement; ni motif universel,
ni transfert sans recalibration, ni régime, prédiction,
causalité, clinique, référence 4/T_log, ni conseil municipal.

## Publication
Rien publié dans ce choix. Après verdict: addendum suivant préparé
(README FR/EN, rapport, protocole, provenance, runner, résultats
dérivés, manifeste SHA256, zip) couvrant NDBC non évaluable et ce
terrain, publication sur mot de Zackary seulement.
