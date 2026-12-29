# Protocole gelé — gardes transversales, test réservé neuf

Gel : 2026-12-29, avant tout run réservé. Pilote exclu :
graine 999001, construction rotation seulement, aucun
résultat réservé connu. Boston CHB-MIT et Sienne ne sont
pas recyclés : terrain synthétique groupé neuf, graines
2026123000+ (décalées par scénario), aucun domaine codé
dans le monolithe. Candidat : monolithe 2.12.0, module
25_gardes_transversal, selftest 25/25 avant gel.

## Gardes sous test

1. Rotation : axe BORD_NON_EVALUABLE jamais primaire ;
   politique abstention (défaut) ou suivant déclaré.
2. Baseline simple déclarée obligatoire ; gain AUC hors
   échantillon contre baseline, score jamais seul ;
   gain_min déclaré 0,03.
3. Qualification transversale : groupe déclaré, fuite de
   groupe entre blocs refusée avant mesure, nul permutation
   étiquettes intra-groupe ou abstention sans p.

## Banc A — rotation bord (20 répétitions)

n=400, colonnes bord/central/f_bord/f_central/bruit :
f_bord saute à bord>0,96 (amplitude 3, bruit 0,3),
f_central saute à central>0,5 (amplitude 1,2, bruit 0,5).
rotation(n_null=0, n_boot=10), loupe familles.
Portes : (a) primaire jamais bord, 20/20, deux politiques ;
(b) si premier du classement bord, abstention primaire
None dans 100 % de ces cas ; (c) suivant = premier
éligible ou None, 20/20 ; (d) premier bord dans au moins
10/20 répétitions, sinon banc trop faible = non concluant.

## Banc B — évaluation gardée groupée

Groupes : 10 calibration + 10 hors échantillon, 20 lignes
par groupe, label Bernoulli 0,35, effet groupe N(0,0,5)
sur le score. Directions apprises calibration seulement.
- signal (40 rép.) : score = 1,2·y + effet + N(0,1),
  baseline = 0,3·y + N(0,1). Porte : GAIN tenu ≥ 80 %,
  p intra-groupe ≤ 0,05 dans ≥ 80 %.
- amplitude (40 rép.) : score = effet + N(0,1) sans y,
  baseline = 1,2·y + N(0,1). Porte : PAS_DE_GAIN ≥ 95 %.
- score fort, baseline plus forte (20 rép.) :
  score = 1,0·y + effet + N(0,1), baseline = 1,4·y + N(0,1).
  Porte : PAS_DE_GAIN ≥ 80 % malgré AUC score rapportée
  à côté (jamais seule).
- nul (60 rép.) : score = effet + N(0,1),
  baseline = N(0,1), aucun lien y. Porte : p ≤ 0,05
  dans ≤ 15 % (tolérance binomiale autour de 5 %).
- refus/abstentions sur chaque répétition signal :
  baseline absente refusée 100 %, sans opt-in refusé
  100 %, sans groupe abstention p 100 %, fuite de groupe
  (groupe hors échantillon renommé en groupe calibration)
  refusée 100 %.
n_null=199 par évaluation avec groupe.

## Équivalence

Rotation même CSV synthétique, baseline 2.11.0 contre
candidat 2.12.0, n_null=0 : écart 0 hors champs nouveaux
(selection_primaire, politique) et gouvernance/version/
schéma/SHA. Toute autre différence = échec.

## Décision gelée

Toutes portes tenues : intégration 2.12.0 livrable,
régénération modules identique, monolithe + théorie
C1-C8 inchangée livrés ensemble, rapport privé, rien
publié. Une porte échouée : pas d'intégration, candidat
conservé en checkpoint, échec nommé, aucun seuil déplacé.
Référence 4, T_log loi, régime, prédiction : non
démontrés quoi qu'il arrive sur ce banc synthétique.
