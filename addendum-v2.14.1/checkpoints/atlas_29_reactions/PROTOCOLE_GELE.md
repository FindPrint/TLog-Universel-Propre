# Protocole gelé — atlas des réactions des 29 champs
Date: 2026-12-29. Privé, rien publié. Publication 2.14 parallèle inchangée.
Question Zackary: regarder tous les estimateurs, réactions différentes selon conditions, mixes sans moyenner; un tombe/autre monte peuvent dire même chose; sensibilité peut prévenir cascade; combinaisons; universel agnostique comme théorie C1-C8.

## Instrument
Monolithe 2.14.0 SHA d74a705b..., théorie 60717262... Batterie 29 champs: C2 rugosité 7, C3 transition 5, C5 complexité 6, C6 chaos 11 (dont SpectralRegime catégoriel suivi en transitions, 28 numériques signés). Aucun score moyen, aucun verdict régime/prédiction. Familles rapportées séparément, estimateurs individuels toujours visibles.

## Systèmes synthétiques, balayages déclarés bas→haut
Calibration (apprendre motifs seulement): AR1 phi 0→0.95; logistique r 3.4→4.0; sinus+bruit amplitude bruit 0.05→2; Lorenz rho 20→35.
Réservés (jamais pour choisir motif): Hénon a 0.8→1.4; Mackey-Glass tau 10→30; fBm H 0.1→0.9; double-puits température 0.05→1.0.
9 niveaux également espacés, 4 graines par niveau/système, n=1024 après transitoire. Graines calibration 2026122901+, réservées 2026123901+ décalées par système/niveau/réplicat de façon déterministe dans runner.

## Mesures par estimateur/système
Effet signé = (médiane niveaux 7-9 − médiane niveaux 1-3) / bruit, bruit = 1.4826*MAD intra-niveau poolée des réplicats + 1e-12. Réactif si |effet|>=1. Sensibilité=|effet|. Trajectoire médiane par niveau; onset = premier niveau atteignant 50% du changement signé bas→haut si réactif, sinon absent. Ordre = rang onset (petit=précoce/sensible, peut prévenir). Lead-lag paires: différence onset médiane calibration puis réservée.
Motif consensus calibration par estimateur: signe si >=3/4 systèmes même signe et réactif >=2 systèmes, sinon indéterminé.
Paires opposées concordantes: signes consensus opposés, toutes deux réactives; transfert si signes réservés opposés et réactives dans >=2/4 systèmes réservés.
Paires même sens concordantes rapportées aussi, sans fusion.

## Portes transfert (toutes nommées, pas de moyenne de valeurs)
1 Signes: parmi cellules réservées réactives avec consensus, accord >=70%, et chaque famille C2/C3/C5/C6 >=50% si au moins 5 cellules.
2 Ordre: Spearman onset médian calibration vs réservé >=0.50 parmi estimateurs réactifs des deux côtés (>=8 requis).
3 Paires opposées: au moins 10 paires candidates et >=50% transfèrent selon définition.
Intégration seulement si 1+2+3 tiennent: route descriptive atlas opt-in, aucun verdict. Sinon aucune intégration, atlas privé rapporté.
Limites: synthétique seulement, direction paramètre déclarée, motifs conditionnels, aucune causalité/clinique/régime/T_log/référence4.
Provenance: générateurs écrits dans runner, aucune donnée externe, checkpoints CSV individuels.
