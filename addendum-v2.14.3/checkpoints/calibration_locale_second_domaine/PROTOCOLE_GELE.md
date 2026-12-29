# Protocole gelé — calibration locale des mixes, second domaine neuf
Date: 2026-12-29 (America/Toronto). Demande Zackary: les trois —
second domaine neuf avec éligibilité d'abord; si tenue, route
descriptive opt-in domaine nommé, refus sans calibration,
monolithe 2.15.0 et théorie livrés ensemble; publier addendum
texte écart 0, zip, Release par le parent navigateur. Si non
tenue: aucune intégration, publier addendum honnête.
Instrument: monolithe 2.14.0 SHA-256
d74a705bf20c3abb0ff2d310751edd06f815e067f55ff0db83eb4aefabee83d5;
théorie C1-C8 SHA-256
60717262c14c64d2602cfdd049115ec6e69c47792263891d4896682a55f03809.
Batterie 29 champs, SpectralRegime catégoriel exclu des signes,
aucune moyenne de valeurs d'estimateurs, universel, agnostique.

## Second domaine neuf et partage
USC-HAD (Zhang & Sawchuk 2012, USC Signal and Image Processing
Institute, MotionNode hanche avant droite, 100 Hz, 14 sujets,
12 activités, 5 essais), jamais calculé dans cette lignée.
Source officielle https://sipi.usc.edu/had/ ; archive découverte
depuis cette page, téléchargement après ce gel seulement, SHA de
l'archive et des fichiers utilisés consignés, brut non
redistribué, aucune licence explicite constatée à la source:
citation obligatoire, seuls dérivés agrégés publiés.
Observable: magnitude accélération 3 axes (g). Axe déclaré:
sitting (bas, activité 8) -> running forward (haut, activité 6).
Calibration locale: sujets 1-7. Réservés neufs: sujets 8-14.
Aucun sujet réservé ne sélectionne paires, strates ou seuils.
Conditions par cellule: pas {1,2}, n {512,1024}, bruit ajouté
relatif {0; 0,5; 1,5} = 12 cellules, 2 niveaux, 2 fenêtres par
niveau/cellule; 250 premiers échantillons de chaque essai
rejetés, départs 0,256,512,... dans l'essai, essais en ordre
croissant, fenêtre finie exigée, aucune fenêtre traversant un
essai. Graines bruit: 2026128001 + sujet*100000 + cellule*1000 +
niveau*100 + replicat. Conditions mesurées état bas (médiane des
réplicats): périodicité, bruit mesuré, lag1, entropie spectrale
(définitions des lots précédents). Signe par sujet/cellule/
estimateur: médiane haut - médiane bas, standardisé
1,4826xMAD poolé des réplicats; réactif si |effet| >= 0,75.
Strates: bruit ajouté nul/positif x périodicité état bas
<0,10 / >=0,10.

## Porte d'éligibilité, avant tout mix
Éligibilité sur longueurs/finitude seulement, avant toute
batterie: sujet éligible si les 12 cellules x 2 niveaux x
2 fenêtres existent selon la règle ci-dessus. Porte tenue si
>= 6/7 sujets calibration éligibles ET >= 6/7 sujets réservés
éligibles. Si elle échoue: arrêt, aucun mix calculé, verdict
non évaluable nommé, aucune intégration, publication honnête.

## Calibration locale des mixes, domaine nommé
Sélection sur les seuls sujets calibration éligibles, domaine
nommé USC-HAD assis->course hanche: toutes paires non ordonnées
des 28 estimateurs numériques x 4 strates; sélection si
>= 12 cellules évaluables en calibration et >= 75 % de signes
opposés en calibration. Aucune sélection sur réservés. Test
unique sur sujets réservés éligibles, mêmes strates. Porte tenue
si >= 20 sélections, >= 6 sujets réservés évaluables,
>= 100 cellules-paires évaluables, proportion de signes opposés
>= 0,60 et gain >= +0,03 contre les mêmes paires hors strate
sur réservés. Descriptifs: par sujet, par strate, hors strate.
Lecture bornée d'avance: tenue = calibration locale reproductible
sur sujets neufs dans un second domaine nommé, après MotionSense
0,829; ni motif universel figé, ni transfert sans recalibration,
ni régime, prédiction, causalité, clinique, référence 4/T_log.

## Route descriptive opt-in, seulement si porte tenue
Si et seulement si éligibilité ET calibration locale tenues:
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
Addendum v2.15.0 si intégration, sinon v2.14.3, dans
FindPrint/TLog-Universel-Propre: README FR/EN racine mis à jour,
addendum README FR/EN, PROVENANCE, rapport, monolithe et modules,
théorie, checkpoints (ce lot + éligibilité MotionSense),
MANIFEST_SHA256 vérifié, push snapshot texte, relecture distante
écart 0 sur fichiers clés, zip complet préparé; Release créée
par le parent navigateur, Latest et SHA vérifiés par lui.
Licences: MIT code/textes originaux seulement; MotionSense MIT
avec attribution; USC-HAD sans licence explicite, citation,
dérivés agrégés seulement, brut jamais redistribué.
