# Protocole gelé — mixes conditionnés réel neuf, conditions multivarié
Date: 2026-12-29 (America/Toronto). Privé avant publication addendum v2.14.2.
Demande Zackary: les trois — mixes conditionnés strates gelées réel neuf
groupes réservés; modèle conditions multivarié validation système
laissé-de-côté puis réservés; publier addendum v2.14.2. Sans moyenner
les valeurs d'estimateurs, universel, agnostique, théorie C1-C8.
Instrument: monolithe 2.14.0 SHA-256
d74a705bf20c3abb0ff2d310751edd06f815e067f55ff0db83eb4aefabee83d5;
théorie C1-C8 SHA-256
60717262c14c64d2602cfdd049115ec6e69c47792263891d4896682a55f03809.
Batterie 29 champs, SpectralRegime catégoriel exclu des signes.

## Bras 1 — mixes conditionnés, réel neuf
Paires×strates FIGÉES: les 120 sélections du bras C synthétique
(protocole a268a0f2, resultats.json porte_C detail), strates bruit
ajouté nul/positif x périodicité mesurée état bas <0,10 / >=0,10.
Aucune sélection, aucun seuil appris sur le réel.
Terrain neuf jamais calculé dans cette lignée (métadonnées seulement
considérées avant): PAMAP2, Reiss & Stricker, UCI ML Repository 231,
DOI 10.24432/C5NW2H, CC BY 4.0,
https://archive.ics.uci.edu/static/public/231/pamap2+physical+activity+monitoring.zip
Téléchargement après ce gel seulement; zip supprimé après dérivation,
SHA consigné, brut non redistribué.
Observable: magnitude accéléromètre cheville (+-16g), 100 Hz.
Axe déclaré: lying (1, état bas) -> running (5, état haut), activités
scriptées du protocole. Sujet sans segment running ou lying suffisant:
exclu nommé, jamais remplacé après résultats.
Conditions déclarées par cellule, comme le synthétique: pas {1,3},
n {512,1024}, bruit ajouté relatif {0; 0,5; 1,5} = 12 cellules,
2 niveaux, 3 fenêtres distinctes par niveau/cellule (offsets
déterministes espacés dans le segment contigu le plus long après rejet
des 1000 premiers échantillons étiquetés; NaN: fenêtre rejetée et
décalée de 512 jusqu'à fenêtre complète, sinon cellule absente nommée).
Graines bruit: 2026126901 + sujet*100000 + cellule*1000 + niveau*100 + rep.
Conditions mesurées état bas (médiane réplicats): périodicité, bruit
mesuré, lag1, entropie spectrale (définitions du lot précédent).
Signe par sujet/cellule/estimateur: médiane haut - médiane bas,
standardisé 1,4826xMAD poolé; réactif si |effet| >= 0,75.
Groupes réservés: les 9 sujets sont réservés (aucun n'a servi à
sélectionner paires/strates, sélection 100 % synthétique); rapport
par sujet, aucun sujet écarté après résultats hors règle ci-dessus.
Porte 1 tenue si >= 30 cellules-paires évaluables (paire figée, même
strate, deux estimateurs réactifs signes non nuls) et proportion de
signes opposés >= 0,60. Descriptif: mêmes paires hors strate.

## Bras 2 — conditions multivarié, système laissé-de-côté puis réservés
Cellules synthétiques du lot précédent réutilisées nommément
(records_conditions.csv, 576 batteries; systèmes réservés déjà vus
par la souche univariée: ce bras juge le modèle multivarié, pas un
terrain vierge). Calibration AR1/logistique/sinus+bruit/Lorenz,
réservés Hénon/Mackey-Glass/fBm/double-puits. Signes réactifs
|effet| >= 0,75, mêmes définitions.
Modèle par estimateur: régression logistique multivariée sur les
6 conditions (périodicité, bruit mesuré, lag1, entropie spectrale,
pas, log2 n), standardisées sur l'ensemble d'entraînement,
régularisation L2 lambda=1,0, descente de gradient déterministe
(2000 pas, taux 0,5), aucun réglage après résultats.
Validation système laissé-de-côté (LOSO) en calibration: entraîner
sur 3 systèmes, tester le 4e, 4 plis; exactitude LOSO poolée par
estimateur; abstention si LOSO < 0,65 ou < 20 cellules réactives
calibration. Puis réentraînement sur les 4 systèmes calibration et
test unique sur réservés. Baseline: signe majoritaire calibration.
Porte 2 tenue si réservés: couverture >= 0,50, exactitude >= 0,65,
gain >= +0,10 sur baseline, mêmes cellules couvertes.

## Intégration et publication
Route descriptive opt-in intégrée seulement si portes 1 ET 2 tenues.
Sinon aucune intégration, monolithe et théorie inchangés livrés
ensemble. Publication addendum v2.14.2 (texte écart 0 vérifié à
distance, zip Release par le parent navigateur) avec ce lot et le
lot conditions/axe fin/mixes précédent, verdicts bornés.
Aucun verdict régime, prédiction, causalité, clinique; référence 4 /
T_log loi non revendiqués.
