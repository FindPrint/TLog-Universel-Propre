# Protocole gelé — paires opposées réel neuf + ordre calibré (2026-12-29)

Gel avant tout téléchargement MHEALTH.

## Terrain
MHEALTH (Banos, Garcia, Saez 2014), UCI ML Repository 319,
DOI 10.24432/C5TW22, CC BY 4.0, 10 sujets, 50 Hz.
URL: https://archive.ics.uci.edu/static/public/319/mhealth+dataset.zip
Jamais utilisé dans les lots précédents de cette lignée.

## Conditions déclarées
Axe d'intensité déclaré: standing still (label 1) -> walking (4) ->
jogging (10) -> running (11). Série: magnitude accéléromètre cheville
gauche, colonnes 6-8 (index 5,6,7), sqrt(x^2+y^2+z^2).
Fenêtres: premier segment contigu de chaque label par sujet, 4 fenêtres
non chevauchantes de 512 échantillons après retrait des 250 premiers.
Batterie 29 champs du monolithe 2.14.0, aucune moyenne de valeurs.

## Groupes
Calibration ordre: sujets 1-5. Réservés: sujets 6-10, disjoints.
Les motifs de paires viennent de l'atlas synthétique gelé
(ddf260e2...), pas des sujets de calibration réels.

## Porte 1 — paires opposées (motifs figés)
48 paires candidates de l'atlas (consensus opposés). Pour chaque sujet
réservé et chaque paire: signe = sign(médiane running - médiane standing)
par estimateur; concordant si les deux signes égalent les consensus atlas
opposés. Cellules non évaluables (valeur absente) exclues et comptées.
Porte tenue si proportion concordante >= 0.60 sur les cellules évaluables
des sujets réservés. Rapport aussi par paire et par sujet, jamais moyenné
en score unique de verdict au-delà de cette proportion de porte.

## Porte 2 — ordre calibré par conditions
Onset par sujet/estimateur: premier niveau (0..3) où la médiane atteint
au moins la moitié de l'effet total standing->running dans le sens de
l'effet; absent si effet nul ou valeur manquante.
Ordre calibration = onset médian sujets 1-5; ordre réservé = onset médian
sujets 6-10. Porte tenue si Spearman >= 0.50 sur estimateurs évaluables
des deux côtés (>= 15 requis, sinon non concluant).

## Intégration
Seulement si porte 1 tenue: route descriptive opt-in paires opposées
(motifs déclarés en entrée, aucun motif codé en dur de domaine,
verdict_regime=None, prédiction NON_DEMONTREE), selftests, monolithe et
théorie livrés ensemble. Sinon aucune intégration.
Référence 4, T_log loi, régime, prédiction, causalité, clinique: non
démontrés, inchangés quel que soit le résultat.
