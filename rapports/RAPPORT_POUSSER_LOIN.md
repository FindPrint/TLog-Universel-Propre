# Pousser plus loin — rapport de synthèse
# 28 décembre 2026, privé, rien publié, protocoles gelés avant runs

## Verdict d'abord

**Un lot PASS (C multi-couplages), un PARTIEL (A fenêtre
adaptative), deux NON (B observables, D lecteur spectral).
Aucune porte monotonie PASS, donc pont réel ERA5 non fait,
aucune intégration, monolithe 2.9.0 intact
(`8b81ee19…` avant/après).**

En langage simple : pousser plus loin a produit un vrai gain
et trois réponses négatives propres. Le gain : quand le
mécanisme a deux références, la calibration séparée les
retrouve toutes les deux sans les imposer, et la formule à
une seule référence casse avec un biais mesuré. Les réponses
négatives : la fenêtre adaptative ne s'est jamais adaptée
(plancher partout), l'instrument localise les transitions
connues moins bien que l'observable physique et souvent
moins bien qu'une dérivée simple, et le lecteur spectral
diffusion comprime la dimension au lieu de la lire. Ce ne
sont pas des verrous codés en dur : ce sont des mesures.

## Protocole et provenance

- Protocole gelé avant tout run :
  `checkpoints/pousser_loin/PROTOCOLE_GELE.md`, SHA-256
  `f23a070f85834ef24316827c2b548ffea88d308e793384de73b3a3dae9bf010e`,
  vérifié par chaque script avant calcul. Graines neuves
  980M–995M, jamais recyclées des lots précédents.
- Données : bancs simulés hypothétiques (A, C, D) et systèmes
  simulés à vérité connue (B) ; aucun téléchargement, aucune
  donnée réelle nouvelle, pont ERA5 non exécuté (porte
  fermée), provenance reel_tlog inchangée. Nature des lignes :
  échantillons hypothétiques générés par les scripts des lots,
  points inclus dans chaque `resultats.json`.
- Chaque lot : rejeu `run2.log` scientifiquement identique
  hors temps/coûts, `MANIFEST_SHA256.txt` vérifié.
- Porte monotonie graduée (PASS >= 10/12 et dur >= 4/6)
  déclarée dans le protocole avant données, différente du
  10/10 du lot détrendage ; comptes bruts rapportés tels
  quels. Aucun seuil, candidat, graine ou critère changé
  après lecture ; aucune substitution de comparateur ;
  aucune inversion de signe.

## Lot A — fenêtre adaptative déclarée, primaire rang : PARTIEL

Primaire `RangBrut + causal_moyenne_adaptative` :
**7/12 cellules MONOTONE_UTILISABLE, 2/6 en condition dure**
(douce 5/6). Porte PASS non tenue, pas de pont par ce lot.

Fait central : **W = 50 (plancher) sur les 576 nuages.**
rho1 toujours négatif (médianes -0,279 douce / -0,367 dure),
tau médian ~0,5, 25*tau ≈ 12-14, le clip [50,400] impose 50.
L'adaptativité n'a jamais été exercée au-delà du plancher ;
la primaire a fonctionné comme moyenne causale fixe W50,
N_effectif 400. Le gain sur les comparateurs (sans 2/12,
W100 5/12, W200 linéaire 5/12, rho médian primaire 0,896)
est confondu — fenêtre plus courte, N plus petit, résidus
t>=400 seulement — et non attribuable à l'adaptativité.
Causalité tenue : invariance préfixe écart 0,0, W invariant
au futur remplacé, refus nommés 6/6. Rétention marche
amplitude 2 : adaptative 0,512, W100 0,762, sans 1,003.
Détail : `checkpoints/pousser_loin/A_fenetre_adaptative/RAPPORT_LOT_A.md`.

Veut dire : une fenêtre causale courte aide le rang brut,
mais ce lot ne démontre rien sur l'adaptativité. Ne veut
pas dire : adaptativité inutile partout — exercer la branche
exigerait un banc où rho1 > ~0,33, et isoler la cause du
gain un nouveau protocole gelé (W50 fixe à N/période égaux).

## Lot B — observables physiques, transitions connues : NON TENU

Critère gelé : battre la baseline dérivée en erreur médiane
sur >= 4/6 systèmes ET erreur médiane normalisée <= 0,10
sur >= 4/6. **Résultat : 3/6 et 1/6.**

| Système | Vérité | Instrument | Observable | Baseline | Err. norm. instr. |
|---|---:|---:|---:|---:|---:|
| Ising 2D | 2,2692 | 2,40 | 2,2263 Binder | 2,30 | 0,1308 |
| Kuramoto | 1,5958 | 1,90 | 1,80 | 1,80 | 0,1217 |
| TFIM 1D | 1,0000 | 1,35 | 0,20 bord | 1,70 | 0,1944 |
| Logistique | 3,5699 | 3,83 | 3,57 | 3,86 | 0,4335 |
| Branchement | 1,0000 | 1,12 | 1,30 bord | 1,06 | 0,2000 |
| Percolation | 0,5927 | 0,59 | 0,58 | 0,65 | 0,0077 |

L'instrument n'est précis que sur la percolation ; décalé
vers le haut sur Ising (+0,13), Kuramoto (+0,30), logistique
(+0,26, il lit la zone chaotique établie, pas
l'accumulation), branchement (+0,12). L'observable physique
est bien plus proche de la vérité sur Ising, Kuramoto,
logistique, percolation. Limites nommées : minimum du gap
TFIM au bord bas tel que déclaré, variance branchement
tronquée pic au bord, Kc limite N infini, 5 graines sans IC.
Détail : `checkpoints/pousser_loin/B_observables/RAPPORT_LOT_B.md`.

Veut dire : en localisation de transition connue, le scan
de séparation ne remplace ni l'observable du domaine ni
une dérivée simple. Ne veut pas dire : instrument inutile
en analyse sans vérité connue — ce lot ne teste que la
localisation contre vérité.

## Lot C — multi-couplages non linéaire : PASS

Flot du/dl=(4-D)u-u²-0,7uv, dv/dl=(3-D)v-v²-0,4uv.
Calibration deux couplages : **dc1 = 3,99984** IC95
[3,99964 ; 4,00004], **dc2 = 2,99997** [2,99979 ; 3,00014],
retrouvés sans les imposer (départ générique, bornes
déclarées). **MAE log réservée 0,0161** (<= 0,05 gelé, au
plancher du bruit injecté sigma=0,02). Référence unique sur
u seul : R = 2,8330, **biais -1,1670**, MAE réservée 0,894,
aucune prédiction de v possible : la forme à une référence
mélange seuil, freinage croisé et saturation, et casse
proprement. Témoin v0=0 : dc2 `NON_IDENTIFIABLE_REFUSE`,
null nommé, pas inventé.
Détail : `checkpoints/pousser_loin/C_multi_couplages/RAPPORT_LOT_C.md`.

Veut dire : la calibration séparée généralise à deux
références dans cette famille de flot, et le refus
d'identifiabilité fonctionne. Ne veut pas dire : référence
universelle, T_log loi, régime ou prédiction démontrés —
modèle ajusté de même famille fonctionnelle que le
générateur, D axe déclaré connu, un seul flot, sigma=0,02.

## Lot D — lecteur spectral diffusion : NON

Primaire `DiffusionSpectrale|causal_moyenne_W100` :
**0/12 cellules, 0/6 en dur** ; sans détrendage 0/12 aussi.
d_est comprimée ~2,1-3,7 pour D vrai 1-6, pentes OLS
-0,128 à 0,280 (critère [0,40 ; 1,60] échoué 12/12),
inversions en dur tore rho -0,933, sphere_produit -0,674,
aucune inversion de signe appliquée. Comparateurs :
RangBrut W100 5/12, CorrelationD2 sans 7/12 (douce 6/6,
dur 1/6), aucun ne tient la porte. Coût diffusion médiane
278 ms/nuage contre RangBrut ~0,4 ms.
Détail : `checkpoints/pousser_loin/D_lecteur_spectral/RAPPORT_LOT_D.md`.

Veut dire : cette construction déclarée (k=10, epsilon
médiane 10e voisin, fenêtre t dans [1,30]) ne lit pas D
sur ce banc. Ne veut pas dire : toute méthode spectrale
réfutée — changer k/epsilon/fenêtre serait un nouveau
protocole gelé.

## Pont réel, intégration, ce qui manque

- Pont ERA5 : **non fait**, aucune porte monotonie PASS
  (A PARTIEL 7/12, D 0/12), conformément au protocole.
- Intégration : **aucune**, monolithe 2.9.0 intact
  `8b81ee19790f1f13dce0c11519c2e51f4a778591aaa10325a626537add18d406`.
- Ce qui manque / suites seulement sous nouveau protocole
  gelé, graines neuves : banc rho1 > 0,33 pour exercer
  l'adaptativité et W50 fixe témoin à N égal ; calibration
  deux couplages hors famille fonctionnelle et sur
  observables réelles ; localisation instrument avec zone
  plutôt que point contre observables ; lecteur spectral
  autres k/epsilon/fenêtre déclarés d'avance.
- Référence 4 universelle, T_log loi, régime et prédiction :
  **toujours non démontrés**. Ce qui est démontré de plus
  aujourd'hui : calibration séparée à deux références dans
  sa famille, refus d'identifiabilité, et trois limites
  mesurées de plus (adaptativité non exercée, localisation
  battue par observable/baseline, diffusion comprimée).

## Fichiers

- Protocole : `checkpoints/pousser_loin/PROTOCOLE_GELE.md`
  (+ `.sha256`)
- Lot A : `checkpoints/pousser_loin/A_fenetre_adaptative/`
  (rapport, script, resultats.json 576 points, run/run2,
  manifeste)
- Lot B : `checkpoints/pousser_loin/B_observables/`
- Lot C : `checkpoints/pousser_loin/C_multi_couplages/`
- Lot D : `checkpoints/pousser_loin/D_lecteur_spectral/`
