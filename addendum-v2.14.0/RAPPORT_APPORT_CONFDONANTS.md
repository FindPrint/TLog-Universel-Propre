# Baseline confondants obligatoire — intégration 2.14.0 et terrain neuf

**Verdict d'abord : garde intégrée et tenue en logiciel, porte
scientifique non tenue sur le terrain neuf.** La route
`--apport-structure` refuse désormais sans confondants déclarés ni
déclaration explicite aucun confondu connu, rapporte les gains sans
et avec confondants côte à côte, et juge la porte sur le gain avec.
Sur Parkinsons Telemonitoring (14 sujets réservés jamais vus,
confondants âge/sexe/test_time déclarés), le gain avec confondants
vaut **+0,010450**, sous la porte gelée **> 0,03** :
`PAS_DE_GAIN_HORS_ECHANTILLON`. Le gain sans confondants vaut
**−0,021738**. Aucune retouche après résultats. Privé, rien publié.
Monolithe **2.14.0** et théorie C1–C8 inchangée livrés ensemble.

## En simple

Avant, on pouvait mesurer l'apport de la structure sans dire ce qui
pouvait fausser la lecture, comme l'âge sur PTB-XL. Maintenant la
route exige de nommer les confondants connus, ou de déclarer
explicitement qu'on n'en connaît aucun ; sinon elle refuse. Elle
montre toujours les deux chiffres, sans et avec confondants, et le
verdict se juge sur le chiffre avec confondants. Sur le nouveau
terrain, une fois l'âge, le sexe et le temps depuis le recrutement
pris en compte, la structure vocale n'ajoute pas assez chez des
sujets jamais vus pour passer le seuil décidé d'avance. La garde
fonctionne ; le gain, lui, ne tient pas ici.

## Intégration monolithe 2.14.0

- Module `modules_propre/26_apport_structure.py` modifié, en-tête,
  contrat de gouvernance et description de route alignés ;
  régénération par `build_propre.py` identique (`--check` OK),
  archive section 37 intacte `a17b6068…`.
- Nouveaux arguments : `--confondants col1,col2,...` ou
  `--aucun-confondu-connu`. Refus nommés :
  `REFUSE_CONFDONANTS_NON_DECLARES` (ni l'un ni l'autre),
  `REFUSE_CONFDONANTS_CONTRADICTOIRE` (les deux),
  doublons, chevauchement avec baseline/traits/rôles,
  confondu constant en calibration, résidu ajusté constant.
- Construction : résidu sans = structure résidualisée sur baseline ;
  résidu ajusté = structure résidualisée sur baseline + confondants
  déclarés, calibration seulement. Modèles A/B/C sans et
  A_conf/B_conf/C_conf avec, logistique L2, calibration seulement.
  Sortie : `gain_sans_confonduants`, `gain_avec_confonduants`,
  différence, fraction retenue, `porte_jugee_sur`, déclaration.
  Avec déclaration aucun confondu connu, gains sans/avec égaux par
  construction et nommés tels ; déclaration non vérifiée par le
  code, confondance résiduelle toujours possible, écrit en limites.
- Universel, agnostique, cohérent C1–C8 : aucun domaine codé, aucun
  confondu codé en dur, aucun 4 figé, qualification avant mesure,
  `verdict_regime = None`, `prediction = NON_DEMONTREE`, aucune
  conclusion clinique. Théorie inchangée, SHA `60717262…`.
- Monolithe 2.14.0 : 17 184 lignes, SHA-256
  `d74a705bf20c3abb0ff2d310751edd06f815e067f55ff0db83eb4aefabee83d5`,
  `--verify` PROPRE_VERIFIE, `--selftest` **26/26**. Autotest apport
  **13/13**, dont les 5 nouveaux : sans déclaration refusé,
  contradiction refusée, aucun confondu gains égaux, signal survit
  à un confondu déclaré, confondu qui porte les traits fait
  s'effondrer le gain avec et fermer la porte.

## Terrain neuf — Parkinsons Telemonitoring

- Protocole gelé avant téléchargement :
  `checkpoints/apport_confonduants_terrain_neuf/PROTOCOLE_GELE.md`,
  SHA-256
  `435e87d5d83d9d82e7e74b602540de704ee522e188cebb4b10f58c5bbd69177b`.
- Jeu : Tsanas et al., Parkinsons Telemonitoring, UCI id 189,
  DOI 10.24432/C58C8W, CC BY 4.0, 42 sujets, 5 875 enregistrements
  vocaux, mesures de dysphonie dérivées, motor_UPDRS interpolé
  linéairement par les auteurs. Fichier téléchargé 911 261 octets,
  SHA-256
  `f2c7d5025dec4e92e7feae367a5f7ccf58789a10ac6b54bdf15976c599f9dd39`,
  brut non conservé dans le checkpoint, retéléchargeable à la source.
- Découpage sujets par hash gelé : calibration 28 sujets / 1 400
  lignes, réservé **14 sujets / 700 lignes**, plafond 50 lignes par
  sujet, aucun sujet dans les deux blocs, 0 exclusion.
- Label : motor_UPDRS > médiane calibration **20,47** (binarisation
  descriptive arbitraire, seuil appris en calibration seulement).
  Baseline `HNR` ; traits log10 jitter PPQ5, log10 shimmer APQ11,
  log10 NHR, RPDE, DFA, PPE ; confondants déclarés `age`, `sex`,
  `test_time`. Directions calibration : +, +, +, +, −, +.

| AUC réservée | Sans confondants | Avec confondants |
|---|---|---|
| A baseline (+ confondants) | 0,567197 | 0,501951 |
| B A + résidu (ajusté) | 0,545459 | 0,512402 |
| C secondaire A + traits | 0,576745 | 0,541205 |
| **Gain B − A** | **−0,021738** | **+0,010450** |

- Porte gelée gain avec > 0,03 : **non tenue** (+0,010450).
  Gain C avec secondaire +0,039254, jamais une porte.
- En calibration, gain sans +0,061562 et gain avec +0,011049 :
  l'essentiel du gain apparent sans confondants disparaissait déjà
  avec âge/sexe/temps chez les sujets d'apprentissage ; dehors, il
  ne reste pas assez. La baseline avec confondants passe de 0,699952
  en calibration à 0,501951 en réservé : âge/sexe/temps ne
  transfèrent pas entre sujets ici, nommé honnêtement.
- Bootstrap sujet réservé descriptif (2 000 tirages, graine
  20261229, jamais une porte) : médiane +0,015901, IC95
  **[−0,094891 ; +0,110596]**, gain positif 61,5 % des tirages,
  > 0,03 dans 38,6 %. Écart gain runner/route : 0,0 exactement.
- Gardes sur le fichier réel : sans déclaration ->
  `REFUSE_CONFDONANTS_NON_DECLARES` (code 2) ; aucun confondu
  déclaré (contrôle logiciel seulement, faux sur ce terrain) ->
  accepté, gains sans/avec égaux à −0,021738.

## Ce que ça veut dire, et ne veut pas dire

- Veut dire : la garde confondants est réelle dans le code, testée
  en autotest et sur fichier réel, et elle change la lecture quand
  il le faut (autotest confondu porteur, calibration Parkinsons).
  Sur ce terrain nommé, l'apport de structure au-delà de HNR +
  âge/sexe/temps ne tient pas la porte chez des sujets neufs.
- Ne veut pas dire : que l'apport ne tient nulle part (EmoDB,
  PTB-XL sans ajustement âge, WISDM restent leurs périmètres), ni
  diagnostic ou sévérité Parkinson, ni causalité, ni référence 4,
  T_log loi, régime ou prédiction. Confondance résiduelle (centre,
  appareil, traitement, sévérité de base) possible ; étiquette
  interpolée ; lignes corrélées dans un sujet, indépendance = 14
  sujets réservés ; binarisation à la médiane arbitraire.
- Suite honnête : ne pas retoucher ce terrain. Un prochain test
  devrait déclarer ses confondants avant résultats sur un autre
  terrain neuf, porte sur le gain avec, comme ici.

## Provenance et reproduction

- Checkpoint : `checkpoints/apport_confonduants_terrain_neuf/`
  (protocole gelé + SHA, runner rejouable, `evaluation_apport.csv`
  2 100 lignes, `scores_reserve.csv`, sorties route et gardes,
  `resultats.json`, dictionnaire, provenance, manifeste SHA-256).
- Nature des lignes : mesures vocales instrumentales dérivées par
  les auteurs du jeu, étiquette clinique interpolée, confondants
  démographiques/temporels déclarés. Aucune donnée embarquée dans
  le monolithe ; tests et calibrations hors fichier, autotests
  logiciels gardés dans le monolithe sur le mot de Zackary.
