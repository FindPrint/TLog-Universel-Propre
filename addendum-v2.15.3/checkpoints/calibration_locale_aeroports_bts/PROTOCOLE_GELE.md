# Protocole gelé — terrain périodicité, aéroports BTS 2019→2020
Date: 2026-12-30 (America/Toronto). Choix Zackary 18:02 EST: publier
v2.15.2, puis terrain périodicité. Publication texte v2.15.2 faite et
vérifiée 17/17 écart 0 avant ce gel (tête a40d0ea3). Instrument:
monolithe 2.15.0 SHA-256
4057bcb4c8b706555cfaccbb9c88ea1dd841b1af29c7d9c54714a4c26265c9be;
théorie C1-C8 SHA-256
60717262c14c64d2602cfdd049115ec6e69c47792263891d4896682a55f03809.
Batterie 29 champs, SpectralRegime catégoriel exclu des signes,
aucune moyenne de valeurs d'estimateurs, universel, agnostique.
Aucune valeur de ce terrain lue avant ce gel: existence et tailles
du PDF FAA CY2019 et des 24 fichiers mensuels BTS vérifiées par
requêtes HEAD seulement (200, total 608 730 712 octets).

## Raison a priori périodicité, déclarée avant valeurs
Le terrain vélo a échoué la porte complète à une sélection près et
toutes ses sélections étaient en périodicité basse, aucune en
périodicité haute: la périodicité mesurée n'y séparait pas les
types d'unités. Ce terrain est choisi parce que la périodicité y
sépare les types d'unités par construction documentée: les grands
et moyens hubs fonctionnent en vagues de correspondances horaires
régulières (banques de départs diurnes répétées chaque jour), donc
périodicité spectrale niveau 0 attendue haute; les aéroports
nonhubs ont quelques départs épars par jour, donc périodicité
attendue basse. En 2020, la pandémie a en outre frappé différemment
le trafic d'affaires des hubs et le trafic essentiel/loisir des
petits aéroports. Attendu a priori: les deux strates de
périodicité niveau 0 peuplées, signes hétérogènes selon les
conditions, et gain de conditionnement ayant de la place. Si une
strate ressort vide ou le gain échoue, ce sera le verdict, sans
déplacement de porte ni re-choix de terrain après lecture.

## Terrain, complétude par métadonnées, partage
Types d'unités par métadonnée FAA publique CY2019 (hub L/M/N,
enplanements 2019), PDF officiel
https://www.faa.gov/sites/faa.gov/files/airports/planning_capacity/passenger_allcargo_stats/passenger/cy19-commercial-service-enplanements.pdf
Sélection aveugle sur métadonnée seulement, aucun comptage BTS lu
pour sélectionner: aéroports hub L ou M triés par Locid croissant,
40 premiers; aéroports hub N triés par Locid croissant, 40
premiers; hub S exclu d'avance (type intermédiaire). Calibration:
20 premiers L/M + 20 premiers N (40). Réservés neufs disjoints:
20 suivants L/M + 20 suivants N (40). Aucun réservé ne sélectionne
paires, strates ou seuils. Si le PDF FAA ne donne pas au moins 40
L/M et 40 N parsables, arrêt et amendement daté avant valeurs.
Données: BTS Reporting Carrier On-Time Performance, fichiers
mensuels officiels PREZIP
https://transtats.bts.gov/PREZIP/On_Time_Reporting_Carrier_On_Time_Performance_1987_present_{AAAA}_{M}.zip
12 mois 2019 et 12 mois 2020, existence vérifiée par HEAD avant ce
gel. Licence: données publiques fédérales US (BTS, US DOT),
attribution requise, brut non redistribué.
Terrain jamais calculé pour les mixes dans cette lignée; aucun
recyclage d'un terrain déjà lu en PASS, vélo non recyclé. Nature
neuve: aviation commerciale, pas mobilité vélo, geste, charge,
parole, marché, météo, rivière ni air. Unités non indépendantes
(même pandémie, mêmes compagnies, réseau commun): limite nommée.
Observable: nombre de départs programmés par heure locale et par
aéroport d'origine (Origin, heure de CRSDepTime, date FlightDate),
grille horaire de l'année civile zéro-remplie par construction
(8 760 heures en 2019, 8 784 en 2020), transformation
ln(1+compte). Vols annulés comptés comme départs programmés
(observable = horaire programmé, déclaré d'avance). Lignes sans
Origin ou sans CRSDepTime valide rejetées et comptées.
Axe déclaré: niveau 0 année 2019 -> niveau 1 année 2020.
Conditions par cellule identiques aux terrains précédents: pas
{1,2}, n {512,1024}, bruit ajouté relatif {0; 0,5; 1,5} = 12
cellules, 2 niveaux, 2 fenêtres par niveau/cellule; 250 premiers
échantillons de chaque niveau rejetés, départs 0,256,512,... dans
le niveau, fenêtre finie et non constante exigée, aucune fenêtre
traversant un niveau. Graines bruit: 2026129501 + rang*100000 +
cellule*1000 + niveau*100 + replicat (rang 1..80, ordre: calibration
L/M, calibration N, réservés L/M, réservés N, Locid croissant dans
chaque bloc).
Conditions mesurées niveau 0 (médiane des réplicats): périodicité,
bruit mesuré, lag1, entropie spectrale (définitions lots
précédents). Signe par aéroport/cellule/estimateur: médiane
niveau1 - médiane niveau0, standardisé 1,4826xMAD poolé des
réplicats; réactif si |effet| >= 0,75. Strates: bruit ajouté
nul/positif x périodicité niveau 0 <0,10 / >=0,10.

## Porte d'éligibilité, avant tout mix
Éligibilité sur longueurs/finitude/non-constance seulement, avant
toute batterie: aéroport éligible si les 12 cellules x 2 niveaux x
2 fenêtres existent selon la règle ci-dessus. Porte tenue si
>= 34/40 calibration ET >= 34/40 réservés. Si elle échoue: arrêt,
aucun mix calculé, verdict non évaluable nommé, aucune intégration.

## Calibration locale des mixes, mêmes portes complètes
Sélection sur les seuls aéroports calibration éligibles, domaine
nommé aéroports BTS départs programmés horaires ln(1+compte)
2019->2020: toutes paires non ordonnées des 28 estimateurs
numériques x 4 strates; sélection si >= 60 cellules évaluables en
calibration et >= 75 % de signes opposés en calibration. Aucune
sélection sur réservés. Test unique sur aéroports réservés
éligibles, mêmes strates. Porte complète tenue si >= 20
sélections, >= 28 aéroports réservés évaluables, >= 200
cellules-paires évaluables, proportion de signes opposés >= 0,60
et gain >= +0,03 contre les mêmes paires hors strate sur réservés.
Descriptifs: par aéroport, par strate, hors strate, détail paires,
périodicité niveau 0 par type hub (L/M contre N) lue comme test de
la raison périodicité, sélections par strate.
Lecture bornée d'avance: tenue = calibration locale reproductible
avec apport du conditionnement sur aéroports neufs, dans un terrain
où la périodicité sépare les types déclarés a priori; ni motif
universel figé, ni transfert sans recalibration, ni régime,
prédiction, causalité, clinique, référence 4/T_log, ni conseil
aérien. Non tenue/non évaluable: aucune intégration, porte jamais
déplacée après lecture, monolithe 2.15.0 inchangé.

## Publication
Rien publié pour ce terrain dans ce choix. Après verdict: addendum
suivant préparé (README FR/EN, rapport, protocole, provenance,
runner, résultats/checkpoints dérivés, manifeste SHA256, zip),
publication proposée sur mot de Zackary seulement. Brut tiers non
redistribué et supprimé localement après agrégation (SHA-256 et
tailles des 25 fichiers sources consignés), attribution BTS/FAA.
