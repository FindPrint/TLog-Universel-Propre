# Multi-références — intégration et test réel

28 décembre 2026, choix TagPrint sur le mot de Zackary. Privé,
rien publié.

## Verdict d'abord

**Intégration tenue, test réel non démontré.** La calibration
séparée à deux références du lot C est maintenant une route
opt-in du monolithe propre, avec refus non identifiable et
statut gradué. Sur le champ réel ERA5, systèmes réservés
2010–2019, les deux paires déclarées sont refusées non
identifiables : l'IC95 de dc1 est trop large (1,360 primaire,
1,226 secondaire, seuil gelé 1,0), dc1/dc2 rendues null,
jamais inventées. Le flot prédit pourtant bien mieux que la
persistance (réduction MAE 0,891 primaire) : prédire la courbe
ne suffit pas à identifier les deux références sur D=1..3.

En langage simple : l'outil sait maintenant apprendre deux
seuils séparés quand le système simulé les porte, et il refuse
proprement sur le réel testé parce que le premier seuil n'est
pas mesurable assez précisément avec trois dimensions
seulement. Ce n'est ni une référence 4, ni une loi, ni un régime.

## Intégration

- Nouvelle route canonique opt-in explicite
  `--multi-references --enable-multi-references`, module
  `modules_propre/23_multi_references.py`, contrat exhaustif,
  schéma `tlog-clean-multi-references-v1`.
- Forme normale couplée, aucune référence figée :
  `d ln u/dl = s1(dc1-D)-a*u-b*v`,
  `d ln v/dl = s2(dc2-D)-c*v-d*u`, l=ln b. dc1/dc2 apprises
  séparément sur le bloc A déclaré au protocole préenregistré,
  évaluées sur B jamais vu, ancres initiales observées exclues
  des métriques.
- Refus nommé `REFUSE_NON_IDENTIFIABLE` (code 2, dc null) :
  observable identiquement nulle sur A, axe D ou échelles
  insuffisants, pente sous plancher, IC95 dc trop larges,
  jacobienne quasi singulière. Refus de fuite comme
  `--calibration-d` : sans opt-in, blocs recouvrants, lignes
  identiques A/B, conditions partagées non autorisées,
  réponse fournie dans le protocole.
- Statut gradué hors échantillon à seuils gelés 2026-12-28,
  non surchargeables : validée MAE log B ≤ 0,05, R2 ≥ 0,90,
  réduction vs persistance ≥ 0,50, largeurs IC95 dc ≤ 0,30 ;
  fragile 0,15 / 0,50 / 0,20 / 1,0 ; sinon NON_VALIDEE.
  Verrous inchangés : `verdict_regime=None`,
  `prediction=NON_DEMONTREE`.
- Livrable : version `2.10.0-universel-propre-multi-references`,
  schéma v10, 15 743 lignes, SHA-256
  `9e542869e12cffccb1738cdef47ebfa7d44e98b766b3e7408474042709e465c2`,
  sceau `cc10eb117c03391e0715262e08b63a5162ed781eed91abc96062c610e67c432c`
  vérifié, `--verify` code 0 `PROPRE_VERIFIE`,
  `--selftest` **23/23** (autotest multi-références 8/8 :
  deux références retrouvées, gradué validée, leurre et v nul
  refusés, fuites refusées), régénération `modules_propre/`
  identique octet par octet, archive intacte `a17b6068…`.
- Équivalence contre baseline 2.9.0 capturée avant édition :
  qualification et ancres identiques hors gouvernance ;
  verify/capabilities ne diffèrent que par la nouvelle route,
  le nouveau module et le nouvel autotest nommés
  (`checkpoints/multi_references/equivalence.json`).

## Test réel, protocole gelé

Protocole gelé avant tout ajustement réel :
`checkpoints/multi_references/PROTOCOLE_GELE.md`, SHA-256
`ca433cb4138661d524c4815499dc606464e1deac8b2383d93eaeade26813c329`,
vérifié par le script avant calcul.

Provenance : réanalyse ERA5 (ECMWF/Copernicus) via Open-Meteo,
CC BY 4.0, grille mensuelle déjà provenancée
(`checkpoints/reel_tlog/donnees/PROVENANCE.md`, npz SHA-256
`e91ee64d…`), aucun téléchargement nouveau. Nature : réanalyse,
pas mesure de station directe. Construction : anomalies par
mois calendaire, climatologie par décennie séparée ; par année
(condition), D=1/2/3, b ∈ {1,2,3,4,6}, variance population des
moyennes de blocs ; normalisation par médiane des ancres b=1 du
bloc A seulement (facteurs consignés). A = années 2000–2009,
B réservé = 2010–2019, jamais vu en calibration.

| Paire déclarée | Statut | Gradué | MAE log B | R2 log B | Réduction vs persistance | IC95 dc1 / dc2 |
|---|---|---|---|---|---|---|
| Primaire température/vent | REFUSE_NON_IDENTIFIABLE rc 2 | NON_VALIDEE | 0,167 | 0,947 | 0,891 | 1,360 / 0,438 |
| Secondaire température/précipitations | REFUSE_NON_IDENTIFIABLE rc 2 | NON_VALIDEE | 0,240 | 0,870 | 0,860 | 1,226 / 0,594 |
| Refus sans opt-in | REFUSE_FUITE_OU_DECOUPAGE rc 2 | NON_VALIDEE | — | — | — | — |

Critère gelé primaire non tenu : refus non identifiable, et
MAE 0,167 au-dessus du seuil de tenue 0,15 en plus. Aucun seuil
déplacé, aucune paire choisie après lecture, dc1/dc2 null dans
les sorties.

## Limites nommées

- D=1..3 seulement : identification faible de dc1, c'est la
  raison mesurée du refus, pas un échec de prédiction de courbe.
- Réanalyse, cellules anisotropes, années non indépendantes,
  forme normale couplée imposée comme hypothèse de lecture.
- Le PASS simulé du lot C (dc1=3,9998, dc2=3,0000, MAE 0,0161)
  reste un résultat de famille simulée ; le réel testé ne le
  confirme pas. Référence 4 universelle, T_log loi, régime et
  prédiction toujours non démontrés.
- Suite nommée seulement sous nouveau protocole gelé : axe D
  plus riche ou observables à mécanisme déclaré, porte
  d'identifiabilité d'abord.

Fichiers : `checkpoints/multi_references/` (protocole gelé,
script, tables, protocoles JSON, sorties, résultats,
équivalence, selftest, `MANIFEST_SHA256.txt` vérifié).
