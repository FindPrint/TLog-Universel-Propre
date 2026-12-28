# Audit externe du monolithe propre — rapport

Date : 2026-12-28. Privé, rien publié. Aucune modification du
monolithe : lecture et tests ciblés seulement, données synthétiques
d'audit dans `/tmp/audit_propre/`.

## Verdict, en langage simple

**Le cœur de gouvernance tient, mais le fichier n'est pas encore
« propre » au sens strict : une fuite majeure peut détruire le
fichier d'entrée, et plusieurs gardes sont cosmétiques ou
incomplètes.**

En une phrase : les anciennes routes sont bien refusées, la
permutation sans échangeabilité IID déclarée est bien bloquée,
les NaN d'entrée sont bien refusés et le sceau tient — mais
`--output` égal au fichier `--input` écrase l'entrée avec code 0,
la télémétrie cascade peut s'ajouter à l'entrée, un seuil
« masqué » anti-bord reste lisible dans le même JSON, et les
arguments dupliqués sont acceptés en silence (le dernier gagne).

Ce que ce verdict veut dire : l'instrument est utilisable en
privé par un appelant discipliné qui ne confond jamais entrée et
sortie et qui lit les statuts, pas seulement les valeurs.
Ce qu'il ne veut pas dire : ni que la science est démontrée
(référence 4, T_log, régime, prédiction : toujours non
démontrés, écrit dans les sorties), ni que la gouvernance est
fermée à un appelant adverse ou distrait.

## Chiffres de l'audit

- Fichier audité : `monolith/TLog_Universel_Propre.py`,
  version `2.0.0-universel-propre-reecrit`,
  schema global `tlog-universel-propre-v3`,
  9 354 lignes, 422 480 octets.
- SHA-256 avant et après audit, inchangé :
  `091e5bf72ae7b3f4d43c9297db28261083da59dfd69a00d990568e7517051ef1`.
- Sceau interne `69d819e6…f3627` vérifié par `--verify`
  (code 0, `PROPRE_VERIFIE`) et par altération d'une copie :
  copie modifiée → `seal_verified: false`, code 2.
- Archive nommée intacte :
  `TLog_Private_Next_Monolith.py`, SHA-256
  `a17b6068c162633587f92816f8f61c42cdc0a1a8ca2f563d466aa4e6e5b02b2f`,
  revérifiée par hachage direct.
- Régénération depuis `modules_propre/` vers `/tmp` :
  candidat bit à bit identique au livrable (`cmp` propre,
  même SHA-256, même sceau).
- `--selftest` : code 0, **15/15** en 41,2 s (rotation,
  qualification, ancres C1-C8, rang, axe, cascade, mono,
  cassure, aiguillage, hybride, anti-bord, garde m, zone/pas,
  verify, aucune commande dormante). Logiciel seulement.
- Batterie externe ciblée : **141 cas** en sous-processus
  (38 codes 0, 103 codes 2), plus une quinzaine de tests
  séparés (sceau altéré, sorties protégées, télémétrie,
  rang saturé, familles-json invalide, référence dupliquée).
  Deux cas de la batterie ont été contaminés par l'écrasement
  d'entrée décrit plus bas ; ils ont été rejoués proprement
  après restauration du CSV synthétique et leurs verdicts
  corrigés sont ceux rapportés ici.
- Sorties JSON de la batterie : 135/141 parsables en JSON
  strict, **0 jeton `NaN`/`Infinity`** ; les 6 non-JSON sont
  des aides `--help` (3) et des erreurs argparse sur stderr (3).

## Ce qui tient, mesuré

### Routes canoniques et anciennes routes

- 16 routes canoniques annoncées par `--capabilities` :
  lecture `--qualification --ancres --rang`, seuils
  `--axe --rotation --cascade --mono --cassure --aiguillage`,
  hybride explicite `--hybride`, gouvernance `--protocole
  --verify --capabilities --selftest --theory --doctor`.
- **39/39 refus code 2** : les 11 correspondances d'archive
  (`--private-next`, `--private-v62`, etc.), les 20 exclues
  nommées (`--f3`, `--blackbox`, `--loupe`, `--multiaxis`,
  `--periodic-exploratory`, `--s55-axis`, `--s57-multiflux`,
  `--qualified-battery`, `--prospective`, `--mode`,
  `--verify-legacy`, etc.) et 8 abréviations de routes
  (`--ver`, `--cap`, `--qual`, `--rot`, etc.). Message nommé
  « commande inconnue ou dormante exclue », aucune mesure.
- Correspondance d'archive documentée dans `--capabilities`
  sans être des commandes : conforme à l'annonce.

### Abréviations et parse exact

- Abréviations internes refusées code 2 avec raison nommée :
  `--inp`, `--in`, `--col` sur routes de données, `--out`
  sur `--verify`. Le parse de contrat en amont fait le travail ;
  un seul parseur interne (`--rotation`) déclare
  `allow_abbrev=False`, les autres s'appuient sur ce filtre.
- Refusés aussi : argument inconnu, positionnel, `-input`,
  séparateur `--`, interrupteur avec valeur
  (`--descriptive-bord=true`), `--order`/`--exchangeability`
  hors vocabulaire, valeur manquante sur `--verify --output`.
- Forme `--input=… --column=x` acceptée, comme attendu.

### Permutation sans échangeabilité IID

- **10/10 refus code 2** quand un nul permutation est effectif
  sans `--exchangeability iid`, défauts inclus : ancres
  `--n-null 2`, qualification `--n-null 2`, axe par défaut
  (n=200) et axe `--no-lien` (résidus, n=199), cassure par
  défaut (n=200) et cassure `--no-lien` (blocs, n=99),
  rotation par défaut (n=39), cascade par défaut
  (`--n-null 5`), mono `--n-null 2`, rang par défaut
  (`--n-null-rang 10`). La raison nomme les types de nuls
  et le n effectif : bonne provenance de refus.
- Les voies sans permutation passent : `--n-null 0` sur
  ancres, rotation, cascade ; aiguillage sans nul ;
  hybride activé explicitement (bootstrap/validation, pas de
  permutation exigée) ; hybride sans `--enable-hybride`
  refusé code 2 `NON_ACTIVE_EXPLICITE_REQUIS`.
- Limite nommée dans le code et confirmée : l'échangeabilité
  est une déclaration de l'appelant, jamais vérifiée
  empiriquement (`exchangeability_empirically_verified: false`).

### NaN, doublons, colonne ambiguë

- CSV avec `NaN`, `inf`, cellule vide, texte, lignes ragged,
  en-tête plus long que les données : refus code 2 nommé,
  aucune mesure. JSON émis en `allow_nan=False` après
  nettoyage récursif : 0 jeton non fini sur 141 cas.
- En-têtes dupliqués (`t,x,x`) refusés par la qualification ;
  référence rang à en-têtes dupliqués refusée aussi
  (mais en erreur argparse stderr, voir fuites).
- Colonne ambiguë refusée sans devinette : ancres sur
  `a,b` et sur `t,x,y` sans `--column`, cascade sans
  `--control`/`--column`, colonne égale au contrôle,
  contrôle inconnu. Cas automatiques bornés et nommés :
  `time,x`, colonne unique.
- Flux exactement dupliqués sous `--axe` : dédupliqués par
  groupes (`duplicate_groups`), pas comptés deux fois dans
  le scan.

### Anti-bord et rang censuré

- Marche au bord (saut à 2 % de n=300) en mono/cascade/
  rotation stricts : zones et bootstrap marqués
  `BORD_NON_EVALUABLE`, `seuil: null`, `seuil_masque` présent ;
  avec `--descriptive-bord`, valeurs conservées et étiquetées
  `DESCRIPTIF_BORD`. Le statut dit bien son sort.
- Rang saturé vrai : référence lisse 55 fenêtres, courant
  bruit blanc, rang 100,0 → statut `RANG_CENSURE_SATURE`,
  `censure: true`, code 0, interprétation « information
  censurée » ; en descriptif, étiquette `DESCRIPTIF_BORD`
  et statut principal `RANG`. Rang central mais référence
  courte (11 fenêtres < 20) → `BORD_NON_EVALUABLE`, code 2
  en strict, code 0 étiqueté en descriptif. Les quatre cas
  annoncés fonctionnent.
- Zone d'instabilité présente sur les routes seuils,
  `point_rapportable_seul: false`, abstention nommée quand
  la zone est large ; pas non déclaré dégradé nommé
  `PAS_NON_DECLARE` non bloquant, pas NaN/inf/incomplet
  refusé code 2, pas cohérent accepté.

### Schema, version, SHA dans les sorties

- Routes de données échantillonnées (qualification, ancres,
  aiguillage, cassure, mono, cascade, rotation, rang,
  hybride, protocole) : `version`, `schema_id` propre à la
  route (`tlog-clean-*-v1/v2`), `monolithe_sha256` égal au
  SHA du fichier, `contrat_route_effectif` avec arguments
  effectifs, défauts, types de nuls, ordre et échangeabilité
  déclarés, provenance des calibrations. C'est le point fort.
- `--verify`, `--capabilities`, `--doctor` portent version,
  schema global et SHA du monolithe.

## Fuites et défauts, par gravité

### Majeure — `--output` peut détruire l'entrée

`--qualification --input base.csv --column x --output base.csv`
retourne **code 0** et remplace le CSV par le JSON de sortie.
Cause lue dans le code : `emettre()` appelle
`proteger_chemins(parser, [], [output])` — la liste des entrées
est vide, seule la collision avec le fichier source du
monolithe est protégée (ainsi que sortie symbolique ou
répertoire, refusés code 2, vérifiés). Aucune route ne déclare
ses entrées à la protection : `--input`, `--reference-input`
sont donc écrasables par `--output`, y compris par lien
physique. C'est la fuite la plus grave de l'audit : perte de
données silencieuse, code de succès.

Même famille : `--telemetry` cascade écrit en append sans
aucune protection ; pointé sur le fichier d'entrée, il y
ajoute ses lignes JSONL (vérifié, code 0). Pointé sur le
monolithe ou sur la sortie, il les corromprait de même.
Sa sérialisation n'utilise ni nettoyage ni `allow_nan=False`.

### Majeure — le masquage anti-bord est cosmétique

Un seuil masqué reste intégralement lisible dans le même JSON :
le bloc `anti_bord` écrit `split_idx`, `seuil_pct`, `ci_pct`
et les distances au bord (ex. mono bord strict : `seuil: null`
mais `split_idx: 24, seuil_pct: 8.0, ci_pct: [8.0, 8.0]`).
Idem rotation : `split_idx` toujours présent dans le résumé
même quand `seuil_controle`/`seuil_pct` sont mis à null.
Idem rang : la valeur censurée ou non évaluable est écrite
(choix assumé et documenté « aucun masquage » pour le rang).
Conséquence : l'anti-bord strict protège le lecteur qui suit
les statuts, pas un consommateur automatique qui lit les
champs numériques. Le mot « masqué » surestime la garde.

Dans la zone d'instabilité, les estimations des fenêtres non
retenues anti-bord sont aussi écrites (`estimation`,
`position_pct` par fenêtre) et `reference_complete` peut
venir d'un scan forcé descriptif sans étiquette descriptive
au niveau du champ. Sur le cas bord testé, aucune fenêtre
non retenue ne portait d'estimation, mais le code les écrit
quand elles existent.

### Moyenne — arguments dupliqués acceptés en silence

Aucune détection de doublon dans le parse de contrat : le
dernier gagne, sans trace. Vérifié : `--input court --input
base` lit base ; `--exchangeability undeclared
--exchangeability iid` débloque la permutation, l'inverse la
bloque ; drapeau dupliqué idempotent. Le contrat effectif
n'écrit que la valeur finale : la provenance d'appel est
donc incomplète face à un appelant qui se contredit.

Corollaire : une valeur peut avaler le drapeau suivant
(`--column --input …` lit `--input` comme nom de colonne,
puis refuse le positionnel) — refusé au bout du compte,
mais par un message qui ne nomme pas la vraie cause.
Et `--help` placé avant une abréviation court-circuite la
validation du reste (`--ancres --help --inp x` → aide,
code 0) : aucune mesure, mais le parse exact n'est pas
total sur cette voie.

### Moyenne — capabilities et verify surestiment l'exhaustivité

- `--capabilities` annonce 16 routes mais ne donne les
  contrats que de 12 : `--capabilities`, `--selftest`,
  `--theory`, `--doctor` n'ont pas de contrat publié.
- `--verify` liste 11 « routes canoniques » (les routes de
  données + protocole) là où `--capabilities` en liste 16 :
  deux définitions du même nom dans deux sorties de
  gouvernance.
- Les arguments de gouvernance `--order` et
  `--exchangeability` sont acceptés par les 8 routes de
  données qui ne les listent pas dans leur contrat publié
  (vérifié sur `--axe`) : le contrat affiché n'est pas le
  contrat effectif. Ils apparaissent heureusement dans
  `contrat_route_effectif` de chaque sortie.
- `aucune_commande_dormante` et `contrats_exhaustifs` de
  `--verify` sont des tautologies de registre
  (`sorted(ROUTES) == sorted(FONCTIONS_ROUTES)`, dont ROUTES
  est dérivé) : verify prouve le sceau et la théorie, pas
  l'absence de commande dormante par le comportement.
  Le comportement, lui, a été prouvé par les 39 refus
  ci-dessus — mais ce n'est pas `--verify` qui le prouve.
- `--theory` et `--selftest` ne portent pas
  `monolithe_sha256` ; les refus d'ancienne route portent
  version et schema mais pas le SHA ; les refus de parse de
  gouvernance (`--verify --out …`) ne portent ni schema ni
  SHA ; un refus d'abréviation avec `--output` valide
  n'écrit aucun fichier (refus sur stdout seulement), là où
  un refus de permutation écrit bien le fichier déclaré :
  comportement incohérent pour un consommateur en fichier.

### Moyenne — erreurs hors gouvernance

Plusieurs entrées invalides sortent du JSON gouverné :
`--families-json` illisible → traceback Python, code 1,
aucun JSON ; référence rang dupliquée, `--n-null-rang -1`,
`--n-boot -5`, `--window -10` → erreur argparse sur stderr,
code 2, sans version/schema/SHA/contrat. Le refus existe,
la provenance de refus non.

### Mineure — domaines de paramètres non bornés

- Hybride : `--l2 nan` accepté (sortie `BORD_NON_EVALUABLE`,
  code 0), `--target-recall 2` accepté et entraîné
  (code 0). Aucune borne de domaine dans le contrat.
- Négatifs de nuls refusés, mais par des voies différentes
  selon la route (qualification, rotation, argparse) et
  parfois sans raison au niveau supérieur du JSON.
- `--order unordered` accepté partout sans dégradation
  nommée : ancres, rang causal et axe tournent ; seule la
  mention `ordre_non_declare` couvre `undeclared`. Un ordre
  explicitement non ordonné devrait dégrader au moins autant.
- CSV : lignes vides silencieusement sautées (n réduit sans
  mention), BOM UTF-8 collé au premier en-tête (`\ufefft`),
  en-tête ` x` avec espace refusé pour `--column x` (strict,
  mais non nommé comme problème d'espace), série constante
  qualifiée (constance notée dans le détail, pas bloquante).
- `--mono --all-columns` sans `--column` sur table
  multi-colonnes est refusé « colonne ambiguë » alors que le
  drapeau demande explicitement toutes les colonnes : la
  garde d'ambiguïté bloque un usage légitime nommé.
- Sur refus de qualification d'une route zone/pas, le wrapper
  ajoute quand même `pas_echantillonnage` calculé sur
  l'index de lignes mais étiqueté du nom du contrôle inconnu
  demandé : provenance trompeuse dans un refus.

## Limites de cet audit

- Audit logiciel et de gouvernance seulement : aucune
  validation scientifique des estimateurs, des seuils, des
  calibrations ou de la théorie C1-C8. Référence 4, T_log,
  régime et prédiction restent non démontrés.
- Données synthétiques petites (n=300 sauf rang) ; pas de
  test de charge, de très grand tableau, de concurrence,
  ni d'équivalence aux domaines réels.
- Le sceau prouve l'intégrité des octets par rapport à
  lui-même, pas l'authenticité : qui peut réécrire le fichier
  peut recalculer le sceau avec le générateur.
- Les fuites sont démontrées sur les voies testées ; l'absence
  d'autres fuites n'est pas prouvée. En particulier les
  estimateurs internes n'ont pas été relus formule par
  formule.

## Recommandations, dans l'ordre

1. Brancher la protection de chemins sur les entrées réelles
   de chaque route (`--input`, `--reference-input`,
   `--telemetry` comme sortie protégée) et refuser toute
   collision entrée/sortie/télémétrie/monolithe, liens
   physiques inclus, avant toute mesure.
2. Décider ce que « masqué » veut dire : soit retirer
   `split_idx`/`seuil_pct`/`ci_pct` des blocs anti-bord en
   strict, soit renommer en « étiqueté non évaluable » et
   documenter que la valeur reste écrite, comme pour le rang.
3. Refuser les arguments dupliqués et les valeurs commençant
   par `--` dans le parse de contrat ; valider tout l'argv
   même en présence de `--help`.
4. Aligner `--verify` et `--capabilities` : même liste de
   routes, contrats pour les 16, arguments de gouvernance
   listés là où ils sont acceptés ; SHA du monolithe sur
   toutes les sorties, refus compris ; refus toujours écrits
   au `--output` déclaré ou jamais, mais une seule règle.
5. Rattraper les exceptions de route dans le wrapper et les
   convertir en refus JSON gouverné code 2 ; borner les
   domaines (`--l2` fini ≥ 0, `--target-recall` dans (0,1],
   nuls/boot/fenêtre ≥ 0 dans le contrat, pas dans les
   moteurs).
6. Dégrader nommément `--order unordered`, compter les
   lignes vides sautées, lire en `utf-8-sig`, et laisser
   `--all-columns` lever l'ambiguïté qu'il nomme.

Aucune de ces corrections n'a été appliquée : audit seulement,
sur le mot de Zackary pour la suite. Privé, rien publié.
