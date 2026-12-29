# Protocole gelé — éligibilité, calibration locale des mixes, abstention
Date: 2026-12-29 (America/Toronto). Privé, rien publié.
Demande Zackary: les trois — porte d'éligibilité sur terrain réel neuf
avec sujets réservés suffisants avant les mixes; calibration locale
domaine nommé, sujets neufs; couverture/exactitude/abstention.
Sans moyenner les valeurs d'estimateurs, universel, agnostique,
théorie C1-C8. Instrument: monolithe 2.14.0 SHA-256
d74a705bf20c3abb0ff2d310751edd06f815e067f55ff0db83eb4aefabee83d5;
théorie C1-C8 SHA-256
60717262c14c64d2602cfdd049115ec6e69c47792263891d4896682a55f03809.
Batterie 29 champs, SpectralRegime catégoriel exclu des signes.

## Terrain neuf et partage des sujets
MotionSense (Malekzadeh et al., iPhone 6s poche avant, 50 Hz,
24 sujets, 6 activités), dépôt GitHub mmalekzadeh/motion-sense,
licence MIT du dépôt, jamais calculé dans cette lignée (métadonnées
seulement considérées avant ce gel). Téléchargement après ce gel
seulement, fichiers sit_*/jog_* découverts par l'arbre du dépôt,
brut non redistribué, SHA de chaque fichier consigné.
Observable: magnitude de l'accélération totale (gravité +
userAcceleration, 3 axes). Axe déclaré: sitting (bas) -> jogging
(haut), activités scriptées.
Calibration locale: sujets 1-12. Réservés neufs: sujets 13-24.
Aucun sujet réservé ne sert à sélectionner paires, strates, modèle
ou seuil d'abstention.
Conditions déclarées par cellule: pas {1,2}, n {512,1024},
bruit ajouté relatif {0; 0,5; 1,5} = 12 cellules, 2 niveaux,
2 fenêtres par niveau/cellule, dans les essais de l'activité
(250 premiers échantillons de chaque essai rejetés, départs
0,256,512,... dans l'essai, essais en ordre croissant, fenêtre
finie exigée, aucune fenêtre traversant un essai).
Graines bruit: 2026127001 + sujet*100000 + cellule*1000 +
niveau*100 + replicat.
Conditions mesurées état bas (médiane des réplicats): périodicité,
bruit mesuré, lag1, entropie spectrale (définitions des lots
précédents). Signe par sujet/cellule/estimateur: médiane haut -
médiane bas, standardisé 1,4826xMAD poolé des réplicats; réactif
si |effet| >= 0,75. Strates: bruit ajouté nul/positif x
périodicité état bas <0,10 / >=0,10.

## Bras 1 — porte d'éligibilité avant tout mix, puis mixes figés
Éligibilité jugée AVANT toute batterie et tout mix, sur longueurs
et finitude seulement: sujet éligible si les 12 cellules x 2 niveaux
x 2 fenêtres existent selon la règle ci-dessus. Porte d'éligibilité
tenue si >= 10/12 sujets réservés éligibles ET >= 10/12 sujets
calibration éligibles. Si elle échoue: arrêt, aucun mix calculé,
verdict non évaluable nommé, aucune intégration.
Si elle tient: mixes figés du synthétique (120 paires x strates,
sélection calibration synthétique seulement, protocole a268a0f2)
testés sur les seuls sujets réservés éligibles. Porte 1 tenue si
>= 8 sujets réservés évaluables, >= 100 cellules-paires évaluables
(paire figée, même strate, deux estimateurs réactifs, signes non
nuls) et proportion de signes opposés >= 0,60. Descriptifs: par
sujet, par strate, mêmes paires hors strate.

## Bras 2 — calibration locale des mixes, domaine nommé
Sélection sur les seuls sujets calibration éligibles, domaine nommé
MotionSense assis->jogging: toutes paires non ordonnées des
28 estimateurs numériques x 4 strates; sélection si >= 20 cellules
évaluables en calibration et >= 75 % de signes opposés en
calibration. Aucune sélection sur réservés. Test unique sur sujets
réservés éligibles, mêmes strates. Porte 2 tenue si >= 20
sélections, >= 8 sujets réservés évaluables, >= 100 cellules-paires
évaluables, proportion opposée >= 0,60 et gain >= +0,03 contre les
mêmes paires hors strate sur réservés.

## Bras 3 — couverture, exactitude, abstention
Modèle conditions multivarié local par estimateur (logistique,
6 conditions: périodicité, bruit mesuré, lag1, entropie spectrale,
pas, log2 n; standardisation entraînement; L2 lambda=1,0; 2000 pas,
taux 0,5; aucun réglage après résultats), entraîné sujets
calibration, validation sujet laissé-de-côté en calibration
(12 plis), abstention par estimateur si exactitude LOSO sous le
seuil ou < 20 cellules réactives calibration. Balayage descriptif
gelé des seuils LOSO {0,50; 0,60; 0,65; 0,70; 0,80}: couverture,
exactitude, baseline majoritaire calibration et gain sur réservés
rapportés pour chaque seuil, aucun seuil choisi sur réservés.
Porte 3 jugée au seuil primaire 0,65 seulement: couverture >= 0,50,
exactitude >= 0,65, gain >= +0,10 sur baseline, mêmes cellules
couvertes.

## Intégration
Route descriptive opt-in intégrée seulement si porte d'éligibilité
ET portes 1, 2 et 3 toutes tenues. Sinon aucune intégration,
monolithe et théorie inchangés. Privé, rien publié dans ce lot.
Aucun verdict régime, prédiction, causalité, clinique; référence 4 /
T_log loi non revendiqués. Limites nommées d'avance: activités
scriptées, un seul appareil/position, bruit ajouté expérimental,
cellules corrélées par sujet, 2 réplicats seulement.
