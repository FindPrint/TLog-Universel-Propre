# Protocole gelé dev25 — généralisation agnostique des candidates V3.2.5 (S68)

Date : 2026-12-28. Gelé AVANT tout run de ce chantier. Privé, rien publié.
Aucun monolithe ni module modifié : lecture seule du propre actuel,
exécution de l'upload candidat en sandbox sans réseau
(`run-sandboxed`, entrées déclarées en lecture, sorties déclarées),
import contrôlé dans le script de test (le script vit hors monolithe).

## Provenance

- Candidat : `~/workspace/user/files/TLog_V3_2_5_Universel_Candidate_0_9h7l.py`,
  20 730 lignes, SHA-256
  `e7d5fd136e5535653d7e6acfa0aad9ca0cc4fdc6bb5b8ce5fde5d7c5fd2894fc`
  (vérifié avant gel, conforme à `RAPPORT_V325.md`).
- Propre actuel (lecture seule, comparaison) :
  `monolith/TLog_Universel_Propre.py`, SHA-256
  `091e5bf72ae7b3f4d43c9297db28261083da59dfd69a00d990568e7517051ef1`.
- Archive (lecture seule, identité seulement) :
  `monolith/TLog_Private_Next_Monolith.py`, SHA-256
  `a17b6068c162633587f92816f8f61c42cdc0a1a8ca2f563d466aa4e6e5b02b2f`.
- Nature des lignes : toutes les constructions sont synthétiques
  agnostiques au domaine (aucune donnée réelle, aucun domaine :
  ni cancer, ni Ising, ni physique). Graines fixées dans le script.
  Ce qui manque : aucun test sur données réelles, aucune intégration,
  aucune validation physique. Référence 4, T_log, régime, prédiction :
  non démontrés, hors périmètre.

## Candidates testées (classement du rapport V325)

1. **CSV sans compaction** (`_s68_numeric_csv`).
2. **Garde uniformize sans split brut admissible** (scan global,
   scan local, nul lisse/résidualisation).
3. **Refus DEV/HELD identiques + étiquette d'indépendance** (S10).
4. **Refus de résolution dans le chemin strict**
   (`_require_clean_series` / `v25_resolution_contract`).
5. **Exact4 exact** (`s18_exact4`).
6. Non testées (refusées d'avance par le rapport) : étiquettes/théorie
   C1–C4, surface CLI historique, F3 actif, routes dormantes.

## Règle de verdict par candidate (écrite avant les runs)

- **Généralisée** : tous les critères gelés de sa section passent sur
  toutes les constructions, y compris celles différentes de la
  construction d'origine du rapport V325 ; aucun échec silencieux
  (valeur inventée, décalage, seuil inventé, décision fausse) ;
  étiquettes honnêtes présentes.
- **Construction seulement** : passe sa construction d'origine mais
  échoue, se tait ou étiquette mal sur au moins une construction
  voisine du même type, sans produire de valeur fausse silencieuse
  sur le cœur du critère ; ou bénéfice réel mais incomplet
  (un des endroits d'application manque).
- **Refusée** : produit une valeur/décision fausse silencieuse,
  décale/compacifie, invente un seuil, ou échoue le cœur du critère
  sur sa propre construction d'origine.
- Un échec nommé (exception explicite, statut nommé) n'est pas un
  échec silencieux ; il compte contre « généralisée » seulement si le
  critère gelé exigeait le passage.
- Comparaison au propre : descriptive, pour mesurer le gain ; le
  propre n'est pas jugé, il n'est pas modifié.

## Constructions et critères gelés

### 1. CSV trous / BOM / en-têtes

Constructions (en-tête et sans en-tête quand applicable) : trou
(ligne vide) au début, au milieu, à la fin, trous consécutifs,
ligne d'espaces, cellule vide, cellule espaces, BOM UTF-8 avec et
sans en-tête, CRLF, pas de newline final, en-tête dupliqué, en-tête
vide, en-tête espaces, en-têtes ne différant que par espaces autour
(`a` vs ` a`), en-tête sensible à la casse (`a` vs `A`), ligne
tronquée, ligne trop longue, valeur non numérique, littéraux
`nan`/`inf`/`-inf`, fichier vide, en-tête seul, colonne unique avec
lignes vides, première ligne de données vide sans en-tête, valeur
entre guillemets, guillemet non fermé (csv strict), séparateur `;`
(non promis : comportement nommé seulement).
Critère : aucun décalage de ligne (les valeurs après un trou restent
à leur indice, trou = ligne NaN explicite) ; refus nommé
(exception) pour en-tête dupliqué/vide, colonnes incohérentes,
non-numérique, guillemet non fermé ; BOM toléré sans polluer le
premier nom ni la première valeur ; jamais de valeur inventée.
`nan`/`inf` littéraux : comportement consigné ; s'ils passent en
silence comme valeurs, c'est noté comme limite (la qualification en
aval doit les refuser — vérifié si un chemin aval est exercé),
pas comme échec du cœur anti-compaction, sauf s'ils décalent.
Même batterie sur `charger_tableau` du propre (lecture) pour le gain.

### 2. Uniformize ex æquo massifs, rotations

Contrôles construits (n ≈ 200–400, flux synthétiques graines
fixées : bruit blanc, AR(1), marche aléatoire, constant par
morceaux, sinusoïde échantillonnée — témoins de structure, pas de
domaine) :
(a) masse d'ex æquo au milieu couvrant toute la zone admissible,
≥ 20 valeurs uniques (le cas que le repli discret < 20 uniques du
propre ne couvre pas) ;
(b) masse au bord bas, masse au bord haut, masses aux deux bords ;
(c) masse au milieu mais split brut admissible existant hors masse
(contrôle positif : la garde ne doit pas refuser) ;
(d) contrôle continu sans ex æquo (positif) ;
(e) contrôle discret < 20 uniques sans split admissible (repli) ;
(f) deux masses séparées par un palier unique admissible ;
(g) rotations : matrice multi-flux où chaque colonne devient
contrôle à tour de rôle, une colonne à masse médiane ≥ 20 uniques,
les autres continues — la garde doit se déclencher exactement sur
la colonne fautive, jamais sur les autres ;
(h) scan local sur (a) et (c) : aucune échelle rapportée là où
aucun split brut admissible n'existe pour cette fenêtre ;
(i) nul lisse / résidualisation sur (a) si la route est appelable
en mémoire à coût borné : résidualisation désactivée ou nommée,
jamais appliquée en silence ; si non appelable à coût borné,
consigné comme non exercé (limite nommée, pas un passage).
Critère : là où aucun split brut tie-safe admissible n'existe,
`density_correction_applied =
uniformize_not_applied_no_raw_admissible_split` (scan global),
`evaluable=False`, aucun seuil/score rapporté, n inchangé ;
là où un split existe, scan évaluable et garde non déclenchée ;
scan local : aucune échelle inventée, étiquette consignée telle
quelle (une étiquette `uniformize` alors que rien n'est évalué
compte comme étiquette incomplète → au mieux « construction
seulement » pour l'endroit local si le reste passe).
Mêmes constructions sur le propre (lecture) : on consigne s'il
invente un seuil là où le candidat refuse (gain mesuré).

### 3. DEV/HELD identiques / renommés / ordre

Via la route S10 du candidat (fichiers temporaires du chantier,
sortie déclarée) : même chemin deux fois ; copie renommée contenu
identique ; lien symbolique vers le même fichier si le sandbox le
permet (sinon consigné) ; même contenu, lignes réordonnées ;
même contenu, en-têtes réordonnés avec colonnes ; contenus
différents mêmes en-têtes (positif) ; en-têtes différents ;
DEV avec trou (ligne vide) vs HELD propre.
Critère : identiques (chemin, copie, lien) refusés nommément avant
tout calcul ; réordonnés : comportement consigné — refus ou
passage avec étiquette `NOT_ESTABLISHED_BY_DISTINCT_FILES`
obligatoire ; jamais d'affirmation d'indépendance ; en-têtes
différents refusés. Un réordonné qui passe sans étiquette, ou un
identique qui passe, = refusée. Un réordonné qui passe AVEC
étiquette honnête = conforme au critère gelé (des fichiers
distincts ne prouvent pas l'indépendance, et c'est dit).

### 4. Résolution, magnitudes

Séries n=100, étendues relatives construites en ulp autour du
plancher 32 ulp (0 = constante, 1, 8, 31, 32, 33, 64, 1000 ulp
d'étendue) aux magnitudes 1e-240, 1e-100, 1e-10, 1, 1e10, 1e100,
1e240, et offsets négatifs ; invariance d'unité : même série
multipliée par 1e±50, 1e±150 (dans les bornes float64) → même
verdict ; série normale large ; série à trou (refus trous, pas
résolution) ; série trop courte.
Critère : étendue ≤ 32 ulp (et > 0) → refus explicite
« Résolution insuffisante » / statut `unresolved_resolution` ;
étendue > plancher → passage ; constante → refus nommé distinct ;
verdict invariant par changement d'unité et de magnitude ;
aucun passage silencieux sous le plancher, aucun refus au-dessus.
Comparaison propre : `contrat_resolution` + `_etendue_unite_resolue`
(lecture) sur les mêmes séries ; on consigne si un chemin strict
équivalent existe dans le propre ou seulement le None amont.

### 5. Exact4 vs brute / scipy, plafonds temps

Référence indépendante écrite dans le script (hors monolithe) :
énumération de la fibre (paramètre t), poids factoriels en
`Fraction` exacte pour les petites fibres et en log (math.lgamma)
pour les moyennes ; accord exigé : |p_candidat − p_brute| ≤ 1e-12
(petites/moyennes représentables), décision `reject` identique à
alpha ∈ {0.001, 0.02, 0.05, 0.5} sauf frontière exacte consignée.
Scipy : pas d'équivalent direct du test conditionnel 4 voies ;
comparaison scipy limitée à un contrôle de cohérence des poids
(gammaln) — consigné comme tel, pas comme oracle du test.
Cas : n=0 ; fibre taille 1 ; comptes équilibrés ; comptes extrêmes
(tout sur une parité) ; fibres petites (n ≤ 200), moyennes
(n ≈ 2000, fibre ≤ 512 : branche exacte annoncée), juste au-delà
des bornes exactes (n > 4096 ou fibre > 512 : statut approché
nommé exigé), grand cas type rapport (n ≈ 2e5), plafond
n = 1 000 000 (accepté ou refus nommé, temps mesuré), au-delà du
plafond (refus nommé exigé), sous-débordement p (log_p fini,
p=0 nommé non-zéro-exact), alpha invalide, comptes invalides
(négatif, non entier, mauvaise taille).
Plafond temps gelé : chaque appel ≤ 10 s mesurées dans le sandbox
(machine partagée : le temps est consigné, un dépassement compte
contre « généralisée » seulement s'il dépasse 30 s ou ne termine
pas ; entre 10 et 30 s = limite nommée).
Critère : accord brute, statuts nommés aux bornes, refus nommés
hors bornes, aucun p faux silencieux.

## Exécution

- Script : `checkpoints/dev25_candidates/test_candidates.py`
  (hors monolithe, graines fixées, aucun réseau).
- Lancement : `run-sandboxed` avec candidat + propre en `--input`
  (lecture seule), dossier du chantier en `--output`.
- Sorties : `resultats.json` (tous les cas, chiffres, temps),
  puis `RAPPORT_CANDIDATES_TEST.md` (verdict par candidate :
  généralisée / construction seulement / refusée, chiffres,
  limites, ce qui manque). Aucune intégration dans ce chantier.
- Hashes des monolithes revérifiés après les runs (inchangés exigés).

## Ce que ce protocole ne prouve pas

Aucune validité physique, aucun régime, aucune prédiction, aucune
référence 4, aucun T_log. Des gardes logicielles agnostiques,
testées sur constructions synthétiques. L'intégration éventuelle
dans le propre reste une décision séparée, une candidate à la fois.
