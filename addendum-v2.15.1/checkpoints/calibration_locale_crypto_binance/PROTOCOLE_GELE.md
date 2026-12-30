# Protocole gelé — confirmation calibration locale, crypto Binance spot horaire
Date: 2026-12-30 (America/Toronto). Choix Zackary 15:45 EST: autre
domaine neuf, puis publier. Second terrain neuf après le bras météo
Minnesota non évaluable 0/40 (défaut de dimensionnement horaire
semestriel constaté à l'éligibilité, aucun mix lu; rapport séparé,
aucun recyclage en PASS). Instrument: monolithe 2.15.0 SHA-256
4057bcb4c8b706555cfaccbb9c88ea1dd841b1af29c7d9c54714a4c26265c9be;
théorie C1-C8 SHA-256
60717262c14c64d2602cfdd049115ec6e69c47792263891d4896682a55f03809.
Batterie 29 champs, SpectralRegime catégoriel exclu des signes,
aucune moyenne de valeurs d'estimateurs, universel, agnostique.
Terrain choisi sur métadonnées seulement, avant téléchargement des
valeurs: aucun résultat de ce terrain lu avant ce gel.

## Terrain, complétude par métadonnées, partage
Binance spot, paires USDT en statut TRADING et spot autorisé selon
exchangeInfo public https://data-api.binance.vision/api/v3/exchangeInfo
(SHA-256 et taille consignés par le runner avant valeurs).
Complétude garantie par métadonnées d'activité avant valeurs:
existence vérifiée par requêtes HEAD des 24 fichiers mensuels
horaires officiels data.binance.vision
data/spot/monthly/klines/{SYMBOLE}/1h/{SYMBOLE}-1h-{AAAA-MM}.zip
pour tous les mois de 2019 et de 2021. Sélection aveugle: symboles
USDT TRADING spot triés alphabétiquement, retenus dans l'ordre si
les 24 fichiers existent, jusqu'à 80. Calibration: 40 premiers.
Réservés neufs disjoints: 40 suivants. Aucun réservé ne sélectionne
paires, strates ou seuils. Terrain jamais calculé pour les mixes
dans cette lignée; aucun recyclage météo/hydrologie/autre terrain
déjà lu en PASS. Nature différente: rendements de marché crypto,
pas geste, charge électrique, parole, météo ni rivière. Unités non
indépendantes entre paires (marché commun): limite nommée, comme
clients/stations corrélés des bras précédents.
Observable: rendement logarithmique horaire ln(clôture_t /
clôture_{t-1}) dans chaque année, grille horaire UTC des klines;
heure absente ou clôture non positive = NaN, aucun remplissage.
Axe déclaré: niveau 0 année 2019 (8 760 klines, 8 759 rendements)
-> niveau 1 année 2021 (8 760 klines, 8 759 rendements).
Conditions par cellule identiques électricité: pas {1,2},
n {512,1024}, bruit ajouté relatif {0; 0,5; 1,5} = 12 cellules,
2 niveaux, 2 fenêtres par niveau/cellule; 250 premiers échantillons
de chaque niveau rejetés, départs 0,256,512,... dans le niveau,
fenêtre finie et non constante exigée, aucune fenêtre traversant un
niveau. Graines bruit: 2026129301 + rang_symbole*100000 +
cellule*1000 + niveau*100 + replicat (rang 1..80).
Conditions mesurées niveau 0 (médiane des réplicats): périodicité,
bruit mesuré, lag1, entropie spectrale (définitions lots précédents).
Signe par symbole/cellule/estimateur: médiane niveau1 - médiane
niveau0, standardisé 1,4826xMAD poolé des réplicats; réactif si
|effet| >= 0,75. Strates: bruit ajouté nul/positif x périodicité
niveau 0 <0,10 / >=0,10.

## Porte d'éligibilité, avant tout mix
Éligibilité sur longueurs/finitude/non-constance seulement, avant
toute batterie: symbole éligible si les 12 cellules x 2 niveaux x
2 fenêtres existent selon la règle ci-dessus. Porte tenue si
>= 34/40 calibration ET >= 34/40 réservés. Si elle échoue: arrêt,
aucun mix calculé, verdict non évaluable nommé, aucune intégration,
publication honnête dans l'addendum.

## Calibration locale des mixes, mêmes portes complètes
Sélection sur les seuls symboles calibration éligibles, domaine
nommé crypto Binance spot USDT rendement log horaire 2019->2021:
toutes paires non ordonnées des 28 estimateurs numériques x
4 strates; sélection si >= 60 cellules évaluables en calibration et
>= 75 % de signes opposés en calibration. Aucune sélection sur
réservés. Test unique sur symboles réservés éligibles, mêmes
strates. Porte complète tenue si >= 20 sélections, >= 28 symboles
réservés évaluables, >= 200 cellules-paires évaluables, proportion
de signes opposés >= 0,60 et gain >= +0,03 contre les mêmes paires
hors strate sur réservés. Descriptifs: par symbole, par strate,
hors strate, détail paires.
Lecture bornée d'avance: tenue = calibration locale reproductible
avec apport du conditionnement, sur symboles neufs, dans une nature
différente (marché crypto), après électricité/parole tenues, WISDM
gain non tenu, hydrologie/air/météo non évaluables; ni motif
universel figé, ni transfert sans recalibration, ni régime,
prédiction, causalité, clinique, référence 4/T_log, ni conseil
financier. Non tenue/non évaluable: aucune intégration, porte
jamais déplacée après lecture, monolithe 2.15.0 inchangé.

## Publication
Addendum v2.15.1 dans FindPrint/TLog-Universel-Propre après ce bras,
quel que soit le verdict: hydrologie non évaluable, observabilité
d(w) porte A non tenue abstention 4/4, météo non évaluable, ce
domaine; README FR/EN racine mis à jour, addendum FR/EN, rapports,
protocoles/amendements, provenance, runners, résultats/checkpoints
dérivés, manifeste SHA256, zip Release Latest; push texte lots
<= 4,3 Mo, relecture distante écart 0; Release navigateur parent si
nécessaire, zip et notes préparés. Notes honnêtes: référence 4,
T_log loi, régime et prédiction non démontrés. MIT code/textes
originaux seulement; données tierces non relicenciées, brut non
redistribué, attribution Binance.
