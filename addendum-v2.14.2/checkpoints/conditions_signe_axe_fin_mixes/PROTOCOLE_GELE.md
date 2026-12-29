# Protocole gelé — conditions→signe, axe fin réel, mixes conditionnés
Date: 2026-12-29 (America/Toronto). Privé, rien publié.
Demande Zackary: les trois — conditions mesurables (périodicité, bruit, pas,
longueur) prédire le signe des 29, calibration/réservés; axe fin réel ordre
calibré avec résolution; mixes/paires conditionnées seulement dans des
conditions déclarées. Sans moyenner les valeurs d'estimateurs, universel,
agnostique au domaine, cohérent théorie C1-C8 et TLog.
Instrument: monolithe 2.14.0 SHA-256
d74a705bf20c3abb0ff2d310751edd06f815e067f55ff0db83eb4aefabee83d5;
théorie C1-C8 SHA-256
60717262c14c64d2602cfdd049115ec6e69c47792263891d4896682a55f03809.
Batterie: 29 champs C2/C3/C5/C6 du monolithe (SpectralRegime catégoriel
exclu des signes, rapporté comme absence/catégorie, jamais zéro).

## Bras A — conditions mesurables → signe (synthétique)
Générateurs et endpoints repris de l'atlas gelé ddf260e2 (mêmes systèmes):
calibration AR1 (0→0,95), logistique (3,4→4,0), sinus+bruit (0,05→2),
Lorenz (20→35); réservés Hénon (0,8→1,4), Mackey-Glass (10→30),
fBm (0,1→0,9), double-puits (0,05→1,0). Direction du paramètre déclarée,
jamais vue comme vérité de régime.
Conditions déclarées par cellule: pas (stride) ∈ {1,3}, longueur
n ∈ {512,1024}, bruit ajouté relatif à l'écart-type ∈ {0; 0,5; 1,5}.
12 cellules de conditions × 2 niveaux × 3 réplicats × 8 systèmes
= 576 batteries. Graines: base 2026124901 calibration / 2026125901
réservé + système*100000 + cellule*1000 + niveau*100 + réplicat.
Conditions mesurées sur l'état bas (avant transition), médiane des
réplicats: périodicité = part maximale du périodogramme hors DC;
bruit mesuré = part de puissance de la moitié haute des fréquences;
lag1; entropie spectrale normalisée; plus pas et log2(n) déclarés.
Signe par estimateur et cellule: médiane haut − médiane bas,
standardisé par 1,4826×MAD poolé intra-niveau; réactif si |effet| ≥ 0,75.
Prédicteur par estimateur, appris en calibration seulement: souche
(stump) à une condition mesurée (seuil au milieu de deux valeurs
calibration triées, au moins 8 cellules réactives de chaque côté,
direction libre) maximisant l'exactitude calibration; abstention pour
l'estimateur si exactitude calibration < 0,65. Baseline: signe majoritaire
calibration du même estimateur, mêmes cellules réservées évaluables.
Porte A tenue si, sur réservés: couverture ≥ 0,50 des cellules réactives,
exactitude ≥ 0,65, et gain ≥ +0,10 sur la baseline majoritaire.
Rapport par estimateur et par famille (comptes), aucune moyenne de valeurs.

## Bras B — axe fin réel, ordre calibré avec résolution
MHEALTH (Banos, Garcia, Saez 2014, UCI 319, DOI 10.24432/C5TW22,
CC BY 4.0), URL https://archive.ics.uci.edu/static/public/319/mhealth+dataset.zip
Téléchargement après gel seulement; zip supprimé après dérivation,
SHA consigné. Magnitude accéléromètre cheville gauche, 50 Hz.
Axe déclaré à 7 niveaux d'intensité scriptée: lying(3) → sitting(2) →
standing(1) → walking(4) → climbing stairs(5) → jogging(10) →
running(11). 4 fenêtres de 512 par sujet/niveau après rejet de 250
échantillons du premier segment contigu; 10 sujets = 280 batteries.
Sujets 1-5 calibration, 6-10 réservés (même partage que le lot paires;
niveaux lying/sitting/stairs jamais calculés avant ce protocole —
réutilisation du partage nommée, pas un terrain entièrement neuf).
Onset par sujet/estimateur: premier niveau atteignant 50 % du changement
endpoint lying→running dans son sens; médiane par partage.
Porte B tenue si les trois: Spearman onset calibration→réservé ≥ 0,50;
résolution réservée ≥ 4 valeurs médianes d'onset distinctes et ≤ 50 %
des estimateurs à l'onset modal; erreur absolue médiane d'onset ≤ 1,0 niveau.

## Bras C — mixes/paires conditionnées
Mêmes cellules synthétiques du bras A. Strates déclarées avant résultats:
bruit ajouté nul vs ≥ 0,5, croisé avec périodicité mesurée état bas
< 0,10 vs ≥ 0,10 (4 strates). Sélection en calibration seulement:
paire (a,b) × strate retenue si ≥ 8 cellules calibration où a et b sont
tous deux réactifs et proportion de signes opposés ≥ 0,75.
Test sur cellules réservées de la même strate, mêmes paires.
Porte C tenue si ≥ 30 cellules-paires réservées évaluables et proportion
de signes opposés ≥ 0,60. Comparaison descriptive: mêmes paires hors
strate (toutes cellules réservées). Aucune paire choisie sur réservés.

## Intégration
Route descriptive opt-in intégrée seulement si portes A ET C tenues
(B rapportée, ne suffit pas seule). Sinon aucune intégration, monolithe
et théorie inchangés. Aucun verdict régime, aucune prédiction de crise,
aucune clinique, référence 4 / T_log loi non revendiqués.
