# Pousser plus loin — protocole gelé
# 28 décembre 2026, privé, rien publié

Écrit et haché avant tout run de ce lot. Zackary, 14 h 41 :
« Je veux pousser plus loin je ne suis pas satisfait ».
Terrain nouveau, quatre lots. Aucun candidat, seuil, graine,
famille, condition, méthode ou critère ne change après lecture
des résultats. Monolithe propre 2.9.0
(`8b81ee19790f1f13dce0c11519c2e51f4a778591aaa10325a626537add18d406`)
intact pendant les expériences ; intégration en option seulement
si porte monotonie (lot A ou D) ET pont réel ERA5 tiennent aux
critères ci-dessous. Aucune moyenne entre lecteurs, méthodes ou
lots. Aucune inversion de signe après lecture. Avant/après
toujours côte à côte. Graines neuves partout (base 980M+,
jamais 960M/970M des lots détrendage/lecteur).

Critère cellule MONOTONE_UTILISABLE hérité inchangé des lots
lecteur géométrique et détrendage : exclusions <= 10 %, au
moins reps-1 valides par D, Spearman rho(D, d_est) >= 0,85,
pente OLS dans [0,40 ; 1,60] IC95 bootstrap stratifié (1000)
borne basse > 0, >= 4/5 incréments de médianes > 0 et aucun
< -0,20, médiane D6-D1 >= 2,0, incrément D5->D6 >= 0,10,
médiane D6 <= P-2 = 10 (P=12). Banc : D vrai 1..6, P=12,
N=800, familles latentes définies comme aux lots précédents
(lineaire, tore, sinusoidal, sphere_produit, student_lourd),
plus famille réservée nouvelle lot A/D : `melange_gaussien`
(latent AR(1) rho=0,7, projection linéaire orthonormée, puis
mélange par flux x -> x + 0,5*tanh(2x) renormalisé par flux).
Conditions confirmatoires : douce (sigma=0,12, pas=2, amp=1)
et dure (sigma=0,30, pas=1, amp=2), tendance comme au lot
détrendage. 8 répétitions par cellule D.

## Lot A — fenêtre adaptative déclarée, primaire rang

Primaire déclarée d'avance, sans sélection : `RangBrut`
(participation des valeurs propres, colonnes standardisées
ddof=0) + `causal_moyenne_adaptative`. Fenêtre choisie une
fois par nuage sur les 400 premiers points seulement
(burn-in déclaré) : rho1 = médiane sur les flux de
l'autocorrélation lag-1 des différences premières du burn-in,
tau = (1+rho1)/(1-rho1) borné [0,2 ; 20],
W = clip(round(25*tau), 50, 400). Résidus pour t >= 400 :
x_t - moyenne des W points strictement passés [t-W, t).
N_effectif = 400. Aucun point futur n'entre ni dans W ni
dans un résidu ; invariance préfixe testée (écart <= 1e-9
quand le futur est remplacé), refus fenêtre invalide nommé.
Comparateurs rapportés, jamais substitués : `sans`,
`causal_moyenne_W100`, `causal_lineaire_W200` (définitions
lot détrendage), même lecteur RangBrut, avant/après côte à
côte. Rétention d'une marche amplitude 2 rapportée.
Confirmatoire : 6 familles (5 connues + melange_gaussien
réservée) x 2 conditions = 12 cellules, graines
980000000 + 100000*f + 1000*D + rep, bruit 981000000 + ...,
tendance 985000000 + indice.
Porte A déclarée avant runs : PASS si >= 10/12 cellules
MONOTONE_UTILISABLE ET >= 4/6 en condition dure ; PARTIEL
7-9/12 ; sinon NON. Pont réel seulement si PASS.
Note honnête : porte graduée déclarée ici, différente du
10/10 du lot détrendage ; elle est écrite avant données,
pas après, et le compte brut /12 et dur /6 sont rapportés
tels quels pour comparaison.

## Lot B — observables physiques mesurées, transitions connues

Question : la localisation de transition par l'instrument
(scan de séparation type cascade, Cohen d maximal le long de
l'axe déclaré, anti-bord 15-85 %) tient-elle face à
l'observable physique mesurée du même système, et bat-elle
une baseline simple (maximum de dérivée brute lissée fenêtre
5) ? Systèmes et vérités déclarés, tailles/graines réservées
jamais utilisées en calibration dans ce lot :
1. Ising 2D Metropolis L=16,24,32, T de 1,8 à 2,8 pas 0,05,
   vérité Tc=2,269185 ; observable = croisement Binder
   (paires L) et pic de susceptibilité par L.
2. Kuramoto N=100,200, K de 0,5 à 3,0 pas 0,1, fréquences
   gaussiennes sigma=1, vérité Kc=2*sqrt(2/pi)=1,5958
   (limite N infini, écart taille finie nommé) ; observable
   = point d'inflexion de R(K) mesuré.
3. TFIM 1D diagonalisation exacte L=12,14, h de 0,2 à 2,0
   pas 0,05, vérité hc=1 ; observable = minimum du gap.
4. Logistique r de 3,4 à 4,0 pas 0,01, vérité accumulation
   r_inf=3,5699 ; observable = exposant de Lyapunov mesuré,
   premier r où lambda > 0 durablement (3 points).
5. Branchement Galton-Watson Poisson, m de 0,7 à 1,3 pas
   0,02, vérité m=1 ; observable = pic de variance de la
   taille totale / susceptibilité mesurée.
6. Percolation site réseau carré L=32,64, p de 0,4 à 0,75
   pas 0,01, vérité pc=0,5927 ; observable = pic de
   susceptibilité (taille moyenne des amas finis).
Instrument : pour chaque système, flux déclarés avant run
(observables brutes par point d'axe, jamais la vérité),
scan Cohen d multi-flux familles un vote si flux dérivés,
seuil = argmax, zone rapportée. 5 graines par système
(sauf TFIM exact déterministe, 1). Erreur = |seuil - vérité|
normalisée par la largeur d'axe. Critère B déclaré :
instrument bat la baseline dérivée en erreur médiane sur
>= 4/6 systèmes ET erreur médiane normalisée <= 0,10 sur
>= 4/6 ; observable physique rapportée comme référence,
pas comme concurrente à battre. Aucune conclusion régime.

## Lot C — multi-couplages non linéaire

Flot à deux couplages déclaré :
du/dl = (4-D)u - 1,0*u^2 - 0,7*u*v
dv/dl = (3-D)v - 1,0*v^2 - 0,4*u*v
l = ln b, b de 1 à 64 (l de 0 à ln 64), D de 1 à 6 pas 0,5,
(u0,v0) dans {(0,3;0,2), (0,1;0,4), (0,5;0,05)} calibration,
{(0,2;0,3), (0,4;0,1)} réservés test, bruit multiplicatif
log-normal sigma=0,02, 5 graines. Calibration séparée :
(1) référence unique type T_log sur u seul (formule lot
calibration D) ; (2) calibration deux couplages : ajuster
(dc1, dc2, a, b, c, d) par moindres carrés sur trajectoires
calibration, prédire trajectoires réservées.
Critère C déclaré : calibration deux couplages retrouve
dc1=4 et dc2=3 à +-0,15 et erreur de prédiction réservée
(MAE log) <= 0,05 ; biais de la référence unique mesuré et
nommé (pas une porte). Témoin non identifiable : v0=0,
dc2 doit être refusé/non identifiable nommé, pas inventé.
Question : la forme à une référence casse-t-elle proprement
quand le mécanisme a deux références, et la calibration
séparée les retrouve-t-elle sans les imposer ?

## Lot D — lecteur géométrique autre famille : spectral diffusion

Primaire déclarée d'avance : `DiffusionSpectrale`.
Graphe kNN k=10 sur nuage standardisé (N=800, P=12),
poids gaussiens epsilon = médiane des distances au 10e
voisin au carré, laplacien normalisé symétrique, valeurs
propres 0=lambda0<=lambda1<=... ; trace de chaleur
K(t)=sum exp(-lambda_i t), t grille log déclarée
10^-1 à 10^2, 25 points ; d_est = -2 * pente de log K(t)
contre log t sur la fenêtre centrale déclarée t dans
[1, 30] (OLS), None si graphe déconnecté en > 5 composantes.
Comparateurs rapportés jamais substitués : RangBrut,
CorrelationD2 (définitions lots précédents), sans détrendage
et avec causal_moyenne_W100 (avant/après). Même banc,
mêmes conditions, mêmes graines de base décalées
(990000000 + ...) que lot A, 6 familles x 2 conditions.
Porte D : même graduée que A, PASS >= 10/12 et dur >= 4/6.
Coût par nuage rapporté ; sous-échantillon N=400 déclaré si
coût > 2 s/nuage, nommé, jamais silencieux.

## Pont réel ERA5 (seulement si porte A ou D PASS)

Données/provenance/structure/critères identiques au pont D2
réel et au pont prévu lot détrendage : 60 points variable x
année, calibration température+vent 2000-2009, réservé temps
2010-2019 et précipitations, Delta flot spatial
b in {1,2,3,4,6}, baseline log-écart-type, porte bruit
monotone >= 0,70 et gain médian > 0, critères c > 0 IC95
exclut 0, R2 calibration >= 0,30, MAE réservé < baseline.
Lecteur = celui dont la porte a PASS ; si A et D PASS, les
deux rapportés séparément, jamais moyennés. Détrendage
causal NON_APPLICABLE nommé sur nuage spatial ERA5.
Intégration en option au monolithe seulement si porte ET
pont tiennent ; sinon monolithe intact, aucun code intégré.

## Sorties

Chaque lot : script vérifiant le SHA de ce protocole avant
run, resultats.json points inclus, run.log, rejeu run2.log
(champs scientifiques identiques hors temps/coûts),
MANIFEST_SHA256.txt, rapport de lot. Synthèse :
RAPPORT_POUSSER_LOIN.md, verdict d'abord, langage simple
puis détail, provenance nommée, ce qui manque écrit.
Référence 4 universelle, T_log loi, régime et prédiction
restent non démontrés sauf verdict contraire aux critères
ci-dessus, domaine nommé seulement.
