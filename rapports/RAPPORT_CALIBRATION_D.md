# Calibration auto de D — rapport, 28 décembre 2026
# Privé, rien publié, protocole gelé avant runs de campagne

## Verdict d'abord

**Tenu et intégré.** Le code calibre maintenant lui-même la
référence de dimension, par une formule sœur de T_log, sans
calibration externe fournie et sans référence figée :
route opt-in explicite `--calibration-d
--enable-calibration-d`, découpage temporel/blocs déclaré au
protocole préenregistré, le code fait le découpage, apprend
R et s sur le bloc A, évalue sur le bloc B jamais vu et
inverse D par trajectoire. Refus de fuite code 2. Domaine de
validité nommé en sortie. Campagne gelée conforme : quartique
R appris 4,001, sextique 3,001, leurre 2,502, leurre sans
référence non démontré, 6 fuites sur 6 refusées, réel tenu
3 sur 3 en calibration domaine nommé (ERA5, solaire,
finance), aucun R réel proche de 4. Référence 4 universelle,
régime et prédiction restent non démontrés.

En langage simple : avant, il fallait fournir la calibration
de l'extérieur, ou déclarer le mécanisme. Maintenant
l'instrument fait le travail lui-même, mais seulement si on
lui déclare honnêtement comment couper les données en deux :
une partie pour apprendre, une partie jamais vue pour
vérifier. Il apprend la référence sur la première, il la
teste sur la seconde, et il peut même retrouver D d'une
trajectoire à partir de sa pente. Si on essaie de tricher —
même jeu des deux côtés, réponse fournie d'avance, test
avant l'apprentissage — il refuse. La procédure est la même
partout, c'est ça l'universel ; la référence apprise reste
celle du domaine nommé, elle ne voyage pas.

## La formule sœur

- Tension de ta théorie : T_log(D,b) = s·(D−R)·ln b.
- Flot observable : ln u = c_condition + s·(R−D)·ln b.
- Calibration inverse sur A seulement, moindres carrés
  ln u = c + alpha·ln b + beta·D·ln b, puis s = −beta et
  **R = alpha/s**. R est la dimension où la tension s'annule.
- Inversion sur B : pente_j = d ln u/d ln b par trajectoire,
  **D_estimé,j = R_A − pente_j/s_A**, comparé au D déclaré.
- L'ajustement libre sur B est un garde-fou d'évaluation ;
  il ne réajuste jamais la calibration. Tension par D
  rapportée seulement si tenu. Aucun 4 codé comme référence :
  4 ne sort que si les données l'apprennent.

## Livrable

- Monolithe : `monolith/TLog_Universel_Propre.py`, version
  `2.8.0-universel-propre-calibration-d`, schéma
  `tlog-universel-propre-v8`, 14 459 lignes, SHA-256
  `1baf0c36ba8212872e5c9051bcd14277d8461c226cd954a4c265bc0559759c47`,
  sceau `fb283822…` vérifié, `--verify` code 0
  `PROPRE_VERIFIE`, 21 routes canoniques.
- Nouveau module source : `modules_propre/22_calibration_d.py`,
  contrat gouvernance exhaustif, autotest anti-décalage
  inclus. Régénération depuis `modules_propre/` identique
  octet par octet (`--check`).
- Archive intacte : SHA-256 `a17b6068…b02b2f` inchangé.
- `--selftest` : 22/22 (nouvel autotest `calibration_d`
  inclus, 10 contrôles).
- Équivalence qualification/ancres contre baseline capturée
  avant modification : identique hors gouvernance et sceau
  source (`checks detail expected`, intégrité, pas mesure).

## Construction — ce que le code refuse

`REFUSE_FUITE_OU_DECOUPAGE` code 2, calibration null :
opt-in explicite absent ; découpage absent ou type inconnu ;
blocs A/B non déclarés ou recouvrants ; lignes non assignées
(aucun abandon silencieux) ; temporel non croissant ou
embargo violé ; lignes de mesure (D,b,u) identiques entre A
et B — renommer la condition ne masque pas un doublon ;
contenu A identique au contenu B ; conditions partagées
entre A et B sans autorisation déclarée ; référence, pente
ou opérateur fournis dans le protocole (la calibration auto
doit apprendre, pas recevoir la réponse). Identifiabilité
contrôlée des deux côtés : |s_A| et |s_B libre| ≥ plancher,
sinon référence non identifiable — corrige la faiblesse
nommée de la campagne réelle, où le plancher n'était
contrôlé que sur B. Garde m obligatoire si série déclarée
(sur le bloc test), sinon non applicable nommée.
Sortie : R_A, s_A, IC95 jackknife de R_A, ajustements
libre/fixé sur B, ratios RMSE contre pentes libres par D,
D estimé par trajectoire B et erreurs, domaine de validité
(domaine nommé, découpage, plages D/b de A, SHA canoniques
A/B distincts, portée domaine nommé seulement).

## Campagne gelée — résultats

Protocole : `checkpoints/calibration_d/PROTOCOLE_GELE.md`,
SHA-256 `b443c87f…`, écrit et haché avant les runs. Seuils
hérités : simulé R ±0,05, s ±0,10 ; réel R ±0,25, s ±0,15 ;
erreur D moyenne ≤ tolérance R du bras. Reproduction :
`python3 checkpoints/calibration_d/campagne.py`.

| Cas | Statut | R appris A | s appris A | erreur D moy. B |
|---|---|---|---|---|
| S1 quartique | TENUE | 4,001 | 1,001 | 0,004 |
| S2 sextique | TENUE | 3,001 | 2,000 | 0,003 |
| S3 leurre réf. 2,5 | TENUE | 2,502 | 1,002 | 0,005 |
| S4 leurre sans référence | NON_DEMONTREE | null (s=0,002) | 0,002 | null |
| S5a–f fuites (6 cas) | REFUSE rc 2 | — | — | — |
| R1 ERA5 grille D=1/2/3 | TENUE | 0,207 | 0,820 | 0,217 |
| R2 solaire moments | TENUE | −0,263 | −0,246 | 0,240 |
| R3 finance moments | TENUE | −0,020 | −0,479 | 0,063 |

- Le sextique apprend 3, le leurre apprend 2,5 : la
  calibration ne force pas 4. Le leurre sans référence donne
  s ≈ 0 des deux côtés, R non identifiable rapporté null.
- Écart corrigé en cours de campagne, nommé : au premier
  run, S5b (lignes dupliquées, condition renommée) passait,
  parce que l'identité de ligne incluait la condition.
  Corrigé en identité de mesure (D,b,u) seulement, autotest
  ajouté, campagne relancée en entier, aucun seuil déplacé.
  Après correction : 72 lignes identiques détectées, refus.
- Réel : tables dérivées déjà provenancées de la campagne
  `reel_tlog` (ERA5/Open-Meteo CC BY 4.0, SILSO, FRED ;
  provenance complète là-bas), concaténées A+B avec colonne
  bloc et condition rendue unique par bloc, aucune valeur
  D/b/u modifiée. R appris voisins de 0 ou négatifs, jamais
  4. Erreur D moyenne ERA5 0,217 sous la barre 0,25 mais
  erreur max 0,668 : tenu en moyenne, pas trajectoire par
  trajectoire. Solaire 0,240, proche de la barre. IC95 de
  R_A larges sur le réel (ERA5 [−0,19 ; 0,61], solaire
  [−0,85 ; 0,32]) : tenu ne veut pas dire précis.
- Agnosticité : aucun nom de domaine dans le moteur hors
  autotest synthétique nommé ; domaine, découpage et seuils
  viennent du protocole de l'appelant.

## Limites nommées

- Le code ne choisit ni le découpage, ni le domaine, ni les
  seuils : « auto » veut dire qu'il apprend et évalue
  lui-même à découpage déclaré, pas qu'il invente la
  déclaration. Un découpage malhonnête mais formellement
  disjoint (même système, construction qui fuit l'avenir)
  n'est pas détectable par les SHA ; distinct ne prouve pas
  indépendance, écrit dans la sortie.
- Générateurs simulés dans la famille du modèle ajusté : la
  récupération exacte est en partie algébrique. La valeur du
  test est dans la discrimination (sextique, leurre 2,5,
  leurre sans référence, fuites) et dans le réel.
- Réel : seuils larges hérités de la campagne réelle gelée ;
  axe de moment p pour solaire/finance, pas une dimension
  d'espace ; ERA5 réanalyse, pas mesure de station.
- Transfert entre domaines non testé ici : déjà rejeté 2/2
  dans la campagne réelle. La calibration ne voyage pas.
- Référence 4 universelle, T_log comme loi générale, régime
  et prédiction : toujours non démontrés. Calibration tenue
  = stabilité de procédure dans le domaine nommé, aux
  tolérances déclarées, rien de plus.

## Provenance

Protocole gelé, script, données, protocoles JSON, sorties,
résultats, baseline d'équivalence, manifeste SHA-256
(46 fichiers, vérifié) : `checkpoints/calibration_d/`.
Nature des lignes : simulé = échantillons hypothétiques,
graines écrites dans `campagne.py` ; réel = tables dérivées
de la campagne `reel_tlog`, provenance complète dans
`checkpoints/reel_tlog/donnees/PROVENANCE.md`. Rien publié.
