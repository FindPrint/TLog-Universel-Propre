# Audit V3.2.5-candidate-s68 — rapport (chantier 3)

Date : 2026-12-28. Privé, rien publié, aucun monolithe modifié,
aucune intégration faite. Inspection statique d'abord, exécution
ensuite en sandbox sans réseau (`run-sandboxed`, copie déclarée
en lecture seule) : `--verify`, `--selftest-fast`, retests
indépendants des affirmations S68.

## Verdict en langage simple

Le nouveau fichier n'est pas un nouveau moteur et ne remplace ni
le propre ni l'archive. C'est la base publique V3.2.4 (sections
01–19, classes anciennes C1–C4, 29 champs, F3) avec une petite
couche de gardes S68 — 187 lignes ajoutées contre l'archive —
et sans tout le travail privé des sections 20–37 (C1–C8,
qualification unique, rang, cassure, aiguillage, gouvernance).
Le propre reste l'instrument de travail. Dans la couche S68, il
y a quatre idées qui valent d'être prises, classées plus bas ;
aucune ne s'intègre avant un verdict de généralisation
agnostique au domaine, protocole proposé en fin de rapport.
Référence 4, T_log, régime et prédiction : toujours non
démontrés, et le fichier lui-même le dit (« candidature
logicielle, non-validation physique »).

## Provenance et identité des trois fichiers

| Fichier | Lignes | Octets | SHA-256 |
|---|---:|---:|---|
| Upload `user/files/TLog_V3_2_5_Universel_Candidate_0_9h7l.py` (3.2.5-candidate-s68) | 20 730 | 779 640 | `e7d5fd136e5535653d7e6acfa0aad9ca0cc4fdc6bb5b8ce5fde5d7c5fd2894fc` |
| Propre `monolith/TLog_Universel_Propre.py` (2.0.0-universel-propre-reecrit) | 9 354 | 422 480 | `091e5bf72ae7b3f4d43c9297db28261083da59dfd69a00d990568e7517051ef1` |
| Archive `monolith/TLog_Private_Next_Monolith.py` (3.13.0-private-gouvernance-section37) | 27 445 | 1 124 612 | `a17b6068c162633587f92816f8f61c42cdc0a1a8ca2f563d466aa4e6e5b02b2f` |

Parent nommé par S68 : `f89401dc…` = original V3.2.4 intact,
cohérent avec l'archive. Diff archive → S68 : 187 lignes
ajoutées, 6 902 retirées, dont l'essentiel est la suppression
des sections privées 20–37 (~6 736 lignes) et de la carte C1–C8.
Fonctions : 411 noms uniques dans S68, 407 communs avec
l'archive, 4 nouveaux seulement (`_s68_numeric_csv`,
`at_most_observed`, `range_product`, `scientific_only`, les
trois derniers internes). Contre le propre : 72 noms communs
sur 411 — le propre est une réécriture C1–C8, pas un parent.

## Inspection statique de sécurité (avant toute exécution)

- Aucun réseau, aucun `subprocess`/`os.system`, aucun
  `eval`/`exec`/`compile`, aucun `ctypes`, aucune lecture
  d'environnement, aucune URL. Imports : bibliothèque standard
  + numpy/scipy seulement.
- `pickle` n'apparaît que dans `np.load(..., allow_pickle=False)`
  (2 endroits) : le chargement d'objets arbitraires est refusé.
- `importlib` : `importlib.metadata` (versions) et
  `importlib.util` importé mais jamais utilisé pour charger du
  code externe dans les routes inspectées.
- Écritures : seulement vers les chemins `--output`/rapports
  demandés par l'utilisateur, plus écriture atomique par
  fichier temporaire + `os.replace` (section 11) et nettoyage
  du temporaire en cas d'échec. Aucune suppression de données.
- Effets de bord au niveau module : définitions, constantes,
  enregistrement de routes et d'autotests ; rien ne s'exécute
  avant `__main__`.
- Risque résiduel : surface CLI très large (144 options longues
  uniques contre 85 dans le propre) et calculs lourds possibles
  sur entrée hostile (bornes présentes par endroits, ex.
  exact4 plafonné à 1 000 000 d'enregistrements) — risque de
  temps de calcul local, pas de compromission. Verdict :
  sûr à exécuter en sandbox, ce qui a été fait ; pas une
  raison de l'exécuter hors sandbox sur données non fiables
  sans les bornes du propre.

## Verify et selftest (sandbox, mesurés)

- `--verify` : rc 0, sceau source intégral vérifié
  (`85041b83…`, canonicalisation = digits du sceau mis à zéro,
  authenticité externe par SHA brut requise — dit dans la
  sortie), 20/20 sections vérifiées, théorie embarquée
  vérifiée (textes anciens C1–C4, pas C1–C8), registre
  29 champs vérifié, moteur archivé absent vérifié.
- `--selftest-fast` : 24/24, rc 0 (intégrité, registre,
  refus d'étendue non représentable, gardes Levina–Bickel,
  résolution, trous refusés, invariance par copie maxsep et
  scan local, IAAFT marginal, invariances d'unités, champs
  typés, aucune affirmation physique, moteur archivé absent).
- Ce que ça prouve : le fichier est intérieurement cohérent et
  ses autotests logiciels passent. Ce que ça ne prouve pas :
  aucune validité physique, aucun régime, aucune prédiction.

## Nouveautés réelles S68 (contre l'archive, donc contre V3.2.4)

1. **Refus explicite de résolution non résolue** dans
   `_require_clean_series` : une série dont l'étendue est sous
   le plancher de représentation (32 ulp) lève
   « Résolution insuffisante » au lieu de passer en silence.
   Le statut `unresolved_resolution` existait déjà dans la
   qualification ; c'est le refus dans le chemin strict qui
   est nouveau.
2. **Garde uniformize sans split admissible brut** (axe,
   scan local, nul lisse) : si le contrôle brut n'a aucun
   split tie-safe admissible, l'interpolation « uniformize »
   n'est pas appliquée — étiquette explicite
   `uniformize_not_applied_no_raw_admissible_split`, scan local
   non évaluable nommé, résidualisation du nul désactivée.
   Avant : uniformiser pouvait inventer des splits là où les
   données brutes n'en autorisent aucun.
3. **`s18_exact4` refait en exact** : appartenance aux queues
   par comparaison rationnelle exacte des poids factoriels
   (mode localisé par ratios entiers exacts, produits
   équilibrés), `log_p` rapporté, sous-débordement nommé
   (`p_underflow`, p=0 représenté ≠ zéro exact), décision
   exacte en `Fraction` quand la fibre est bornée
   (n ≤ 4096 et fibre ≤ 512), sinon statut approché nommé
   (`APPROXIMATE_EXTENDED_MASS` / `..._LOG_MASS`), sensibilité
   à la frontière alpha déclarée, plafond d'énumération
   1 000 000, cas n=0 = non disponible nommé (p=None).
4. **`_s68_numeric_csv`** : les lignes vides deviennent des
   slots NaN explicites au lieu d'être sautées (aucune
   compaction silencieuse, l'ordre et les trous sont
   préservés puis refusés en aval par la qualification),
   en-tête dupliqué/vide refusé, nombre de colonnes
   incohérent refusé, `csv` strict, BOM toléré.
5. **DEV/HELD identiques refusés** dans l'ablation S10
   (même fichier ou même SHA-256), en-têtes différents
   refusés, et étiquette honnête
   `independence: NOT_ESTABLISHED_BY_DISTINCT_FILES` — des
   fichiers distincts ne prouvent pas l'indépendance.
6. Détails : selftest de déterminisme comparé sur les champs
   scientifiques seulement (`jobs` exclu comme métadonnée
   d'exécution, jobs=2 exercé) ; étiquettes de classes
   renommées en « Classe 3 — Divergence » et « Classe 4 —
   Référence spectrale / dynamique » (voir risque ci-dessous).

Tout le reste (02A, S45–S62, F3, loupe, multi-axes, nul
périodique, contrats prospectifs/métrologiques) est déjà dans
l'archive sections 01–19, inchangé à la ligne près hors les
points ci-dessus et les sceaux.

## Retest des affirmations (indépendant, sandbox)

- Résolution : série à 1e16 ± 2 (étendue sous le plancher) →
  statut `unresolved_resolution`, refus levé ; série normale
  acceptée (n=100). **Tenu.**
- Uniformize : contrôle 5 valeurs basses + 90 ex æquo au
  milieu + 5 hautes (aucun split brut admissible) →
  `uniformize_not_applied_no_raw_admissible_split`, n inchangé.
  Contrôle 50/50 (split admissible à 50) → repli discret
  nommé, pas la garde. **Tenu, et la garde ne se déclenche
  pas à tort sur le cas admissible.**
- Exact4 contre énumération brute indépendante (poids
  factoriels en log) : accord à 2,2e-16 sur les cas testés ;
  grand cas (n≈216 650, fibre 151) : p=1,8e-10,
  log_p=-22,43, statut approché nommé, rejet cohérent ;
  n=0 → non disponible nommé. **Tenu.**
- CSV : ligne vide préservée en ligne NaN (forme 4×2),
  cellule vide en NaN, en-tête dupliqué/vide et ligne
  tronquée refusés. **Tenu.**
- DEV/HELD : lu statiquement (samefile + SHA + étiquette),
  non exercé en CLI dans cet audit — à exercer dans le
  protocole de généralisation si la candidate est retenue.

## Ce que le propre a déjà, ce qui lui manque

- Déjà : contrat de résolution (`contrat_resolution`, même
  plancher 32 ulp) et `_etendue_unite_resolue` qui rend None
  si non résolu ; repli discret uniformize si < 20 valeurs
  uniques ; `allow_abbrev=False` ; gouvernance, qualification
  unique C1–C8, rang, anti-bord, aiguillage — absents de S68.
- Manque ou plus faible dans le propre : `charger_tableau`
  saute les lignes vides (`if r`) — compaction silencieuse,
  exactement ce que `_s68_numeric_csv` corrige ; uniformize
  du propre n'a pas la garde « aucun split brut admissible »
  (un contrôle à ≥ 20 valeurs uniques mais masse d'ex æquo
  couvrant toute la zone admissible serait interpolé) ;
  pas d'exact4 ; pas de refus DEV/HELD identiques nommé
  (l'hybride/calibration du propre gagnerait la garde).
- Risque d'import en bloc : les étiquettes C3/C4 de S68
  (« Divergence », « Référence spectrale ») et sa théorie
  embarquée C1–C4 contredisent la théorie C1–C8 du propre
  (C3 criticité-transition, C4 criticité-ralentissement).
  Prendre des gardes, jamais les étiquettes ni la théorie.

## Candidates à prendre, classées bénéfice/risque

Aucune intégration avant le verdict de généralisation
ci-dessous. Classement pour ce verdict, pas pour adoption
immédiate.

1. **CSV sans compaction** (`_s68_numeric_csv` adapté à
   `charger_tableau`) — bénéfice élevé (un trou ne doit
   jamais décaler les lignes en silence, règle anti-compaction
   du projet), risque faible (fonction isolée, refus en aval
   déjà en place). Agnostique par construction.
2. **Garde uniformize sans split brut admissible** —
   bénéfice élevé (empêche d'inventer un seuil par
   interpolation là où le contrôle brut n'autorise aucun
   split ; touche axe/rotation/cascade du propre), risque
   faible-moyen (doit s'appliquer aux trois endroits : scan,
   scan local, nul lisse, comme S68, sinon incohérence).
3. **Refus DEV/HELD identiques + étiquette d'indépendance
   non établie** — bénéfice moyen-élevé (gouvernance
   calibration/hybride, anti-fuite), risque faible.
4. **Refus de résolution dans le chemin strict** —
   bénéfice moyen (le propre refuse déjà par None en amont ;
   gain = message et statut explicites partout), risque
   faible. À ne prendre que si un chemin du propre laisse
   passer une série non résolue — à vérifier dans le
   protocole.
5. **Exact4 exact** — bénéfice moyen (outil S18 absent du
   propre ; décision exacte bornée, log_p, sous-débordement
   nommé : propre métrologiquement), risque moyen (120
   lignes d'arithmétique entière, coût à borner et tester
   aux plafonds ; hors cœur C1–C8, candidat témoin dormant
   plutôt que route canonique).
6. **Ne pas prendre** : étiquettes/théorie C1–C4, surface CLI
   historique (144 options), F3 comme moteur actif (reste
   témoin dormant), routes S55–S62 dormantes déjà connues
   de l'archive.

## Verdict de généralisation agnostique — protocole proposé

À geler avant tout run, sur le mot de Zackary. Principe :
chaque candidate est testée comme garde agnostique, sur des
constructions qui ne doivent rien à un domaine, avec critère
écrit d'avance ; une garde qui ne se déclenche que sur sa
construction d'origine n'est pas généralisée.

- Constructions : (a) CSV avec trous à positions variées,
  en-têtes fautifs, BOM, lignes tronquées — critère : aucun
  décalage de ligne, refus nommé, jamais de valeur inventée ;
  (b) contrôles à ex æquo massifs (masses au bord, au milieu,
  ≥ 20 uniques, rotations de chaque flux en contrôle) —
  critère : aucun seuil rapporté là où aucun split brut
  admissible n'existe, et aucun refus là où un split existe ;
  (c) séries à étendue sous/au-dessus du plancher à plusieurs
  magnitudes (1e-240 à 1e240) — critère : refus explicite
  dessous, passage dessus, invariance d'unité ;
  (d) exact4 contre énumération brute et contre scipy sur
  fibres petites, moyennes, au plafond — critère : accord
  exact aux bornes annoncées, statut approché nommé au-delà,
  temps borné mesuré ; (e) DEV/HELD identiques, renommés,
  même contenu autre ordre de lignes — critère : refus des
  identiques, étiquette honnête sinon.
- Domaines témoins pour (b)/(c) : bruit blanc, AR(1), Lorenz,
  marche aléatoire, séries constantes par morceaux — la
  garde doit se comporter pareil, elle lit la structure du
  contrôle, pas le domaine.
- Sortie : verdict par candidate (généralisée / construction
  seulement / refusée), chiffres, puis seulement proposition
  d'intégration dans le propre, une candidate à la fois,
  équivalence des sorties clés vérifiée, sceau régénéré.

## Limites de cet audit

Selftest complet (`--selftest-all`/`--selftest-unified`) non
lancé : le rapide 24/24 + verify suffisent au verdict
logiciel, le complet reste possible sur demande. DEV/HELD lu
statiquement seulement. Aucune campagne scientifique relancée :
S68 n'embarque aucun résultat de campagne et n'en revendique
aucun. Rien publié, aucun fichier modifié hors ce rapport.
