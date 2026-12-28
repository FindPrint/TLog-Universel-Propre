# Détrendage contrôlé + rang effectif débruité — rapport
# 28 décembre 2026, privé, rien publié, protocole gelé avant runs

## Verdict d'abord

**NON démontré, pont ERA5 non fait, aucune intégration.**
Le détrendage causal aide le rang brut en sélection
(6/24 cellules MONOTONE_UTILISABLE sans détrendage ->
10/24 en causal linéaire W200 et 10/24 en causal moyenne
W100, avant/après côte à côte), et la causalité est prouvée
(écart préfixe 0,0, refus nommés), mais la combinaison
primaire gelée `RangBrut|causal_lineaire_W200` échoue la
porte confirmatoire : **4/10 cellules** (graines neuves,
familles réservées sphère-produit et student lourd incluses).
Le débruitage Marchenko-Pastur n'aide pas : médiane et bord
tombent à 4/24, compte à 0/24, seul le doux égale le brut
détrendé en sélection (10/24) sans le dépasser. Conformément
au protocole, le pont ERA5 n'a pas été exécuté et le
monolithe 2.9.0 reste intact (`8b81ee19…` avant/après).

En langage simple : enlever la tendance proprement, sans
regarder le futur, améliore la lecture, mais pas assez pour
tenir sur des familles et des graines jamais vues, surtout
à fort bruit et forte tendance. Le seuil MP enlève trop :
il coupe le signal avec le bruit. Ce n'est pas encore un
module à intégrer.

## Protocole et provenance

- Protocole gelé avant tout run :
  `checkpoints/detrendage_rang/PROTOCOLE_GELE.md`,
  SHA-256 `34cfd782…`. Script vérifiant le SHA avant run,
  `resultats.json` points inclus, `run.log`, rejeu `run2.log`
  (champs scientifiques identiques, vérifié par comparaison
  hors temps/coûts), `MANIFEST_SHA256.txt`.
- Incident avant résultats confirmatoires : bug d'interface
  sphère-produit (traits > P=12) corrigé conformément à la
  définition du lot lecteur géométrique, campagne relancée
  en entier à graines identiques. Aucun seuil, candidat,
  méthode ou critère changé après lecture.
- Données banc : simulées hypothétiques, graines neuves
  déclarées au protocole (960M/970M). Réel ERA5 : non
  exécuté (porte fermée), provenance reel_tlog inchangée.

## Causalité, fuite, préservation

- Invariance préfixe : écart max 0,0 pour les deux méthodes
  causales quand le futur est remplacé par du bruit. Aucun
  point futur n'entre dans un résidu, prouvé, pas seulement
  déclaré.
- Refus : méthode inconnue et fenêtre >= N refusées nommément,
  aucune sortie numérique.
- Préservation descriptive d'une marche commune amplitude 2 :
  rétention 1,00 sans détrendage, 0,76 en moyenne W100,
  0,57 en linéaire W200. Le détrendage linéaire efface donc
  une part réelle d'un saut : risque nommé, avant/après
  obligatoire si un jour intégré.

## Étape A — sélection, 15 combinaisons, 24 cellules

864 nuages, D vrai 1..6, 3 familles, sigma {0,05;0,20},
pas {1;4}, tendance amp {0;2}, barres héritées inchangées.

| Combinaison | Cellules /24 | rho médian | Dérive | Erreur calib. | Coût ms |
|---|---:|---:|---:|---:|---:|
| RangBrut + causal_lineaire_W200 | 10 | 0,885 | 0,90 | 0,93 | 1,99 |
| RangBrut + causal_moyenne_W100 | 10 | 0,878 | 0,98 | 0,94 | 0,71 |
| RangMPDoux + causal_moyenne_W100 | 10 | 0,821 | 1,28 | 0,73 | 0,71 |
| RangMPDoux + sans | 10 | 0,751 | 1,34 | 0,78 | 0,09 |
| RangMPDoux + causal_lineaire_W200 | 8 | 0,827 | 1,14 | 0,75 | 1,99 |
| RangBrut + sans | 6 | 0,856 | 1,55 | 1,00 | 0,09 |
| RangMPMediane (3 méthodes) | 4 | 0,47–0,55 | ~1,0 | ~1,0 | — |
| RangMPBord (3 méthodes) | 4 | 0,15–0,35 | ~0,8 | ~1,0 | — |
| RangMPCompte (3 méthodes) | 0 | 0,06–0,23 | — | 2,00 | — |

Avant/après par lecteur (cellules /24) : RangBrut 6 -> 10/10 ;
RangMPDoux 10 -> 8/10 ; RangMPMediane 4 -> 4/4 ;
RangMPBord 4 -> 4/4 ; RangMPCompte 0 -> 0/0. Le détrendage
aide le lecteur brut, pas les lecteurs MP durs. Échecs du
primaire en sélection : tore à forte tendance (le détrendage
retire la dérive d'angle qui portait la dimension, renversements
D4), sinusoïdal à forte tendance (pente ~0,37), saturation
ambiante tore sans tendance (médiane D6 11,2 > 10).

## Étape B — confirmatoire, graines neuves, familles réservées

Primaire seule, conditions interpolées (0,12,pas2,amp1) et
(0,30,pas1,amp2), 5 familles : **4/10 MONOTONE_UTILISABLE**.
Condition douce : linéaire, sinusoïdal, tore, student lourd
tiennent (rho 0,88–0,98), sphère-produit échoue
(rho 0,799, saturation D5->D6). Condition dure
(sigma 0,30, amp 2) : **0/5**, rho 0,49–0,77, renversements
tore/sinusoïdal/sphère. Porte 10/10 non tenue : pont ERA5
**non exécuté**, aucune substitution (RangMPDoux, égal en
sélection, ne remplace pas le primaire sous ce protocole),
aucune intégration.

## Ce que ça veut dire, ce que ça ne veut pas dire

Veut dire : le détrendage causal contrôlé est sain comme
procédure (causalité prouvée, refus, avant/après) et aide
mesurablement le rang brut sous tendance ; le débruitage MP
dur (soustraction médiane/bord, compte) détruit le signal
dans ce banc, le doux ne dépasse pas le brut. Ne veut pas
dire : détrendage inutile partout (gain 6 -> 10 en sélection),
ni pont réel réfuté pour ce lecteur (non exécuté, porte
fermée avant), ni référence 4, T_log, régime ou prédiction
démontrés.

Limites nommées : familles simulées, D <= 6, P=12, tendance
linéaire + sinusoïde lente seulement, tau MP estimé par la
médiane (approximation), détrendage linéaire qui efface
43 % d'un saut, ERA5 non testé pour ce lecteur. Suite
seulement sous nouveau protocole gelé : détrendage moyenne
W100 en primaire déclaré d'avance (rétention saut meilleure,
coût moindre), ou fenêtre adaptative déclarée, porte
confirmatoire d'abord, pont réel ensuite. Aucune intégration
au monolithe.
