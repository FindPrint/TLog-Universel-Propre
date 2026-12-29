# Rapport — conditions→signe, axe fin réel, mixes conditionnés

**Verdict: mixes conditionnés tenus en synthétique réservé (0,664),
mais conditions→signe non tenu (0,487, sous la baseline 0,579) et axe
fin réel non tenu à la porte de résolution (onset modal 76,9 %).
Aucune intégration, privé, rien publié, monolithe 2.14.0 et théorie
C1-C8 inchangés.**

En simple: oui, les estimateurs réagissent selon les conditions, et
dans des conditions déclarées les paires opposées se reproduisent
mieux. Mais une règle simple « telle condition mesurée → tel signe »
apprise sur 4 systèmes ne transfère pas aux 4 autres: elle apprenait
surtout à reconnaître les systèmes de calibration. Sur l'activité
réelle à 7 niveaux, presque tout réagit encore au même niveau
(walking): l'ordre se reproduit, la cascade fine non.

Protocole gelé avant calcul `a268a0f2...`; amendement bras B
`8ea7e48b...` avant toute batterie B (segment stairs interrompu,
échantillons étiquetés dans l'ordre; portes inchangées).

## A — Conditions mesurables → signe: non tenu
576 batteries synthétiques (8 systèmes × 12 cellules pas/longueur/
bruit × 2 niveaux × 3 réplicats), signes réactifs |effet| ≥ 0,75.
Souche à une condition mesurée par estimateur, calibration seulement,
abstention si exactitude calibration < 0,65 (4 abstentions:
CorrelationD2, VisibilityGraph, LocalPCA, SpectralDimension).
Réservés: couverture 966/1024 = 0,943; exactitude 470/966 = 0,487
(porte 0,65); baseline signe majoritaire 559/966 = 0,579; gain
-0,092 (porte +0,10). Par famille: C2 0,544 (baseline 0,619),
C3 0,500 (0,439), C5 0,503 (0,619), C6 0,431 (0,572).
Lecture: exactitudes calibration souvent 0,85-1,00 puis chute réservée
(ex. Katz 1,00 → 12/43, HurstRS_Raw 0,844 → 7/45): les conditions
mesurées identifient le type de système calibration (périodicité du
sinus, bruit mesuré) plus qu'une loi signe universelle. Quelques
estimateurs transfèrent (MaxLyapunov 31/41, Petrosian 34/45,
PermutationEntropy 33/47) — descriptifs, les choisir après coup
serait du surajustement. Aucune moyenne de valeurs; comptes seulement.

## B — Axe fin réel 7 niveaux: ordre reproduit, résolution non tenue
MHEALTH, lying→sitting→standing→walking→stairs→jogging→running,
280 batteries, sujets 1-5 calibration / 6-10 réservés (partage
réutilisé du lot paires, niveaux lying/sitting/stairs nouveaux).
Spearman onset 0,650 (porte 0,50 tenue), 5 onsets médians distincts
réservés (porte ≥ 4 tenue), erreur absolue médiane 0,0 niveau
(porte ≤ 1,0 tenue), mais 20/26 estimateurs (76,9 %) à l'onset modal
3 = walking (porte ≤ 50 % non tenue). Porte B globale: non tenue.
Précoce réservé: VisibilityGraph/SpectralR2 onset 1 (sitting),
SpectralBeta/SpectralDimensionBruteInfo onset 2 (standing);
tardif: GraphDimension 4 (stairs), HurstRS_Raw 5 (jogging).
Pas de cascade fine démontrée sur cet axe; résolution encore
concentrée au passage repos→marche.

## C — Mixes/paires conditionnées: tenue (synthétique)
Strates déclarées bruit ajouté nul/positif × périodicité mesurée
< 0,10 / ≥ 0,10. Sélection calibration seulement: 120 paires×strates
(≥ 8 cellules, ≥ 75 % opposées en calibration; aucune en strate
bruit nul/périodicité basse). Réservés mêmes strates: 976/1469 =
0,664 de signes opposés (porte 0,60 tenue), contre 0,604 pour les
mêmes paires hors strate. Par strate réservée: bruit0/pér. haute
392/561 = 0,699; bruit+/pér. basse 139/223 = 0,623; bruit+/pér.
haute 445/685 = 0,650. Le conditionnement aide modestement
(+0,061 sur hors strate), en synthétique seulement; réel non testé
ici, aucune paire choisie sur réservés.

## Intégration et limites
Intégration exigeait A ET C: A non tenue, donc aucune intégration,
aucune route ajoutée. Monolithe 2.14.0 SHA d74a705b... et théorie
C1-C8 SHA 60717262... vérifiés inchangés. Limites: souche à une
condition seulement (un modèle multivarié reste non testé, pas
réfuté); systèmes synthétiques de la même famille que l'atlas;
MHEALTH scripté, 5 sujets réservés, partage réutilisé; cellules
réactives corrélées par système/sujet. Référence 4, T_log loi,
régime, prédiction, causalité, clinique: non démontrés, inchangés.

Provenance: checkpoints/conditions_signe_axe_fin_mixes/PROVENANCE.md;
records_conditions.csv 576, records_axe_fin.csv 280,
cellules_signes.csv 2688, resultats.json, manifeste vérifié.
