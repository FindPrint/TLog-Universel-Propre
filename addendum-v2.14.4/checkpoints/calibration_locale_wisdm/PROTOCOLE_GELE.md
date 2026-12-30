# Protocole gelé — calibration locale des mixes, confirmation WISDM 25/26
Date: 2026-12-30 (America/Toronto). Demande Zackary: les trois —
éligibilité WISDM d'abord, calibration locale 25/26, publication ensuite.
Instrument: monolithe 2.14.0 SHA-256
d74a705bf20c3abb0ff2d310751edd06f815e067f55ff0db83eb4aefabee83d5;
théorie C1-C8 SHA-256
60717262c14c64d2602cfdd049115ec6e69c47792263891d4896682a55f03809.
Batterie 29 champs, SpectralRegime catégoriel exclu des signes,
aucune moyenne de valeurs d'estimateurs, universel, agnostique.

## Terrain et partage
WISDM Smartphone and Smartwatch Activity and Biometrics Dataset
(Weiss, Fordham WISDM Lab, 2019), UCI Machine Learning Repository
dataset 507, DOI 10.24432/C5HK59, licence CC BY 4.0 (page UCI),
51 sujets 1600-1650, 18 activités x 3 min, téléphone en poche
(Nexus 5/5X ou Galaxy S5, Android), 20 Hz nominal.
Source officielle: https://archive.ics.uci.edu/dataset/507
archive wisdm-dataset.zip (295,4 Mo annoncés). Téléchargement
après ce gel seulement; SHA-256 et taille consignés; brut non
redistribué dans l'addendum (dérivés agrégés seulement), malgré
CC BY 4.0, par sobriété; attribution Weiss/UCI/DOI partout.
Observable: magnitude de l'accélération téléphone 3 axes
(raw/phone/accel/data_<sujet>_accel_phone.txt, colonnes
sujet, code, timestamp, x, y, z; point-virgule final toléré).
Axe déclaré: assis code D (bas) -> jogging code B (haut).
Essai = suite contiguë maximale du même code dans l'ordre du
fichier. Calibration locale: sujets 1600-1624 (25). Réservés
neufs: sujets 1625-1650 (26). Aucun réservé ne sélectionne
paires, strates ou seuils. WISDM jamais calculé pour les mixes
dans cette lignée (un apport amplitude antérieur distinct, sujets
et question différents, ne sert ni à sélectionner ni à juger ici;
aucun recyclage en PASS).
Conditions par cellule, identiques à MotionSense: pas {1,2},
n {512,1024}, bruit ajouté relatif {0; 0,5; 1,5} = 12 cellules,
2 niveaux, 2 fenêtres par niveau/cellule; 250 premiers
échantillons de chaque essai rejetés, départs 0,256,512,...
dans l'essai, essais en ordre du fichier, fenêtre finie exigée,
aucune fenêtre traversant un essai. Graines bruit:
2026129001 + sujet*100000 + cellule*1000 + niveau*100 + replicat.
Conditions mesurées état bas (médiane des réplicats): périodicité,
bruit mesuré, lag1, entropie spectrale (définitions des lots
précédents). Signe par sujet/cellule/estimateur: médiane haut -
médiane bas, standardisé 1,4826xMAD poolé des réplicats; réactif
si |effet| >= 0,75. Strates: bruit ajouté nul/positif x
périodicité état bas <0,10 / >=0,10.

## Porte d'éligibilité, avant tout mix
Éligibilité sur longueurs/finitude seulement, avant toute
batterie: sujet éligible si les 12 cellules x 2 niveaux x
2 fenêtres existent selon la règle ci-dessus. Porte tenue si
>= 21/25 calibration ET >= 22/26 réservés (même fraction que
10/12 MotionSense, arrondie au supérieur). Si elle échoue:
arrêt, aucun mix calculé, verdict non évaluable nommé, aucune
intégration, publication honnête.

## Calibration locale des mixes, domaine nommé
Sélection sur les seuls sujets calibration éligibles, domaine
nommé WISDM assis->jogging téléphone poche 20 Hz: toutes paires
non ordonnées des 28 estimateurs numériques x 4 strates;
sélection si >= 40 cellules évaluables en calibration (échelle
25 sujets, double du >= 20 de MotionSense 12 sujets) et
>= 75 % de signes opposés en calibration. Aucune sélection sur
réservés. Test unique sur sujets réservés éligibles, mêmes
strates. Porte de confirmation tenue si >= 20 sélections,
>= 18 sujets réservés évaluables, >= 200 cellules-paires
évaluables, proportion de signes opposés >= 0,60 et gain
>= +0,03 contre les mêmes paires hors strate sur réservés.
Descriptifs: par sujet, par strate, hors strate, détail paires.
Lecture bornée d'avance: tenue = calibration locale reproductible
sur sujets neufs dans un second domaine nommé, après MotionSense
0,829; ni motif universel figé, ni transfert sans recalibration,
ni régime, prédiction, causalité, clinique, référence 4/T_log.
Même famille de geste que MotionSense (téléphone poche,
assis->jogging), appareil/taux/population différents: dit tel quel.

## Route descriptive opt-in, seulement si confirmation tenue
Si et seulement si éligibilité ET porte de confirmation tenues:
module 27 calibration locale des mixes intégré au monolithe
2.15.0, route opt-in explicite, domaine nommé obligatoire,
fichier de calibration locale obligatoire (paires x strates
apprises hors monolithe sur sujets disjoints, provenance et SHA
déclarés), refus code 2 sans domaine, sans calibration, sans
opt-in, calibration vide/invalide, estimateur inconnu, strate
inconnue, chevauchement déclaré calibration/jugés; sortie
descriptive par paire x strate et par famille, jamais moyennée
en verdict, verdict régime None, prédiction NON_DEMONTREE.
Autotests de refus et de lecture ajoutés au selftest; théorie
C1-C8 inchangée livrée ensemble; verify PROPRE_VERIFIE.
Si non tenue: monolithe et théorie inchangés, aucune route.

## Publication
Addendum v2.15.0 si intégration, sinon v2.14.4, dans
FindPrint/TLog-Universel-Propre: README FR/EN racine mis à jour,
addendum README FR/EN, PROVENANCE, rapport, monolithe et modules,
théorie, checkpoint de ce lot, MANIFEST_SHA256 vérifié, push
snapshot texte, relecture distante écart 0 sur fichiers clés,
zip complet préparé; Release créée par le parent navigateur.
Licences: MIT code/textes originaux seulement; WISDM CC BY 4.0
avec attribution Weiss 2019, UCI, DOI 10.24432/C5HK59, dérivés
agrégés seulement, brut non redistribué.
