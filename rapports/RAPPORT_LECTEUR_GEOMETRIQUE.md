# Nouveau lecteur géométrique — rapport
# 28 décembre 2026, privé, rien publié, protocole gelé avant runs

## Verdict d'abord

**NON démontré comme lecteur universel, pont réel non fait,
aucune intégration.** Le meilleur candidat au score gelé,
`PCA_RatioParticipation` (rang effectif de participation),
lit D dans le bon sens et bat CorrelationD2 en bruit/cadence
au banc de sélection (10/18 cellules MONOTONE_UTILISABLE
contre 7/18, rho médian 0,949 contre 0,370, coût ~1,2 ms
contre ~106 ms par nuage), mais il échoue la porte
confirmatoire gelée : **5/8 cellules**, échecs uniquement par
saturation ambiante (médiane D6 = 10,3–11,1 > P−2 = 10 sur
tore et sphère-produit à sigma 0,20). Le pont ERA5 réservé
n'a donc pas été exécuté, conformément au protocole ; le
balayage de flux ERA5 non plus. Monolithe 2.9.0 intact
(`8b81ee19…` avant/après).

En langage simple : le rang effectif PCA voit la dimension
monter, vite et plus robustement au bruit que D2, mais il
surestime et colle au plafond du nombre de flux quand la
dimension vraie approche la moitié des flux. Plus de flux
n'a pas réparé : à P=48 il ne tient qu'1/6 cellules en
construction indépendante, et les flux dérivés ne tiennent
jamais (0/6 à tout P). Ce n'est pas le lecteur qui ouvre le
pont réel en l'état.

## Protocole et provenance

- Protocole gelé avant tout run :
  `checkpoints/lecteur_geometrique/PROTOCOLE_GELE.md`,
  SHA-256 `969b10a2…`. Script vérifiant le SHA avant run,
  `resultats.json` points inclus, `run.log`, rejeu `run2.log`
  (champs scientifiques identiques ; seuls les temps muraux
  diffèrent, nommés), `MANIFEST_SHA256.txt`.
- Deux incidents avant résultats : bug d'interface
  NN1Echelle (NaN sous-échantillons) corrigé conformément à
  la définition gelée avant tout résultat imprimé ; un
  redémarrage runtime a tué un run à l'étape P, relancé à
  graines identiques. Aucun seuil, candidat ou critère
  changé après lecture.
- Données banc : simulées hypothétiques, graines neuves
  déclarées au protocole. Réel ERA5 : non exécuté (porte
  fermée), provenance reel_tlog inchangée.

## Étape A — sélection, 12 candidats, P=12, bruit × cadence

648 nuages, D vrai 1..6, 3 familles, sigma {0,01;0,10;0,30},
pas {1;4}, barres MONOTONE_UTILISABLE héritées S82.

| Candidat | Cellules /18 | rho médian | Dérive bruit+cadence | Erreur calibration | Coût ms |
|---|---:|---:|---:|---:|---:|
| PCA_RatioParticipation | 10 | 0,949 | 1,81 | 1,71 | 1,2 |
| PCA_RangEntropie | 10 | 0,928 | 2,56 | 2,81 | 1,2 |
| CorrelationD2 | 7 | 0,370 | 5,03 | 0,45 | 105,6 |
| BoitesOccupation | 6 | 0,586 | 0,61 | 0,94 | 44,6 |
| PCA95 | 5 | 0,839 | 4,00 | 3,00 | 2,0 |
| TakensMLE | 4 | 0,618 | 3,36 | 0,88 | 11,0 |
| KnnRayonPente | 3 | 0,159 | 4,00 | 0,59 | 1,5 |
| LocalPCA90 | 2 | −0,244 | 5,25 | 2,00 | 11,0 |
| MSTPente | 0 | −0,240 | 5,79 | 1,87 | 1,4 |
| LevinaBickelK20 | 0 | −0,253 | 4,95 | 1,30 | 1,4 |
| NN1Echelle | 0 | −0,285 | 5,25 | 2,29 | 1,2 |
| TwoNN | 0 | −0,565 | 5,47 | 3,19 | 7,6 |

Lecture : les estimateurs kNN (Levina-Bickel, TwoNN, MST,
NN1, LocalPCA) lisent D à l'envers ou saturent dès que le
bruit d'observation standardisé domine les plus proches
voisins — même mécanisme que les échecs antérieurs.
CorrelationD2 tient à faible bruit (sigma 0,01 : 5/6
cellules) et s'effondre à sigma 0,30 (rho négatifs).
Les rangs effectifs PCA tiennent linéaire et sinusoïdal
presque partout, échouent le tore par surestimation
(pente 1,5–1,9 : le tore T^D occupe 2D directions).
La cadence (pas 1 contre 4) ne change presque rien à
sigma égal : le point fragile est le bruit, pas la cadence,
dans ce banc.

## Étape P — nombre de flux 3/6/12/24/48, indépendants contre dérivés

Top 3 + CorrelationD2, conditions (0,10,pas1) et (0,30,pas4),
6 cellules par P×construction. Passes du primaire
PCA_RatioParticipation, construction indépendante :
P3 0/6, P6 1/6, P12 3/6, P24 2/6, P48 1/6. Construction
dérivée : **0/6 à tout P**, pour les quatre candidats sauf
CorrelationD2 dérivé P24 2/6 et P48 3/6 (nommé, secondaire).
Coût primaire ~4,3 ms (P3) à ~6,4 ms (P48) par nuage dans
ce lot (temps partagé des distances réparti entre candidats
du lot, nommé) ; CorrelationD2 ~106–117 ms, quasi plat en P
(le coût est en N, pas en P, à N=800).

Lecture : ajouter des flux indépendants au-delà de 12 ne
répare pas la saturation du rang effectif — le bruit
standardisé remplit les directions ajoutées. Les flux
dérivés (carrés, produits, sin/cos du même latent) ne
portent pas de dimension nouvelle lisible par ces lecteurs :
famille dérivée = un contenu déguisé, confirmé ici.
P de fonctionnement gelé par la règle : 12 (aucun P ne
tient 6/6 en indépendant).

## Étape B — confirmatoire, graines neuves, famille réservée

Primaire seul, P=12, conditions interpolées (0,20,pas2) et
(0,05,pas1), familles linéaire/tore/sinusoïdal +
sphère-produit réservée : **5/8 MONOTONE_UTILISABLE**.
Linéaire 2/2 (rho 0,94–0,99), sinusoïdal 2/2 (0,94),
sphère-produit 1/2, tore 0/2. Les trois échecs sont la
seule saturation ambiante : médiane D6 10,32 / 11,13 /
10,84 > 10, rho restant 0,91–0,99 et pentes 1,25–1,60.
Porte 8/8 non tenue : pont ERA5 et balayage flux ERA5
**non exécutés**, aucune substitution (PCA_RangEntropie,
2e au classement, ne remplace pas le primaire sous ce
protocole).

## Ce que ça veut dire, ce que ça ne veut pas dire

Veut dire : un lecteur de rang effectif est le meilleur
candidat mesuré ici en sens, robustesse au bruit et coût,
mais sa calibration absolue est mauvaise (erreur médiane
1,71, surestimation tore/sphère) et il sature au plafond
des flux ; aucun candidat testé ne lit D de façon monotone
utilisable à travers bruit, cadence, familles et nombre de
flux aux barres gelées. Ne veut pas dire : géométrie sans
information (rho confirmatoires 0,86–0,99 partout), ni
pont réel réfuté pour ce lecteur (non exécuté, porte
fermée avant), ni référence 4, T_log, régime ou prédiction
démontrés.

Limites nommées : familles simulées AR(1)/tore/sinusoïdal/
sphère, D≤6, N=800, standardisation par colonne qui
amplifie le bruit des flux faibles, coût réparti entre
candidats du lot, ERA5 non testé pour ce lecteur.
Suite seulement sous nouveau protocole gelé : lecteur
corrigé de la saturation (rang effectif débruité, seuil de
valeurs propres type Marchenko-Pastur, ou D2 à bruit
contrôlé), porte confirmatoire d'abord, pont réel ensuite.
Aucune intégration au monolithe.
