# Fuites corrigées + candidates V3.2.5 — rapport

Date : 2026-12-28. Privé, rien publié. Archive
`TLog_Private_Next_Monolith.py` intacte, SHA-256
`a17b6068c162633587f92816f8f61c42cdc0a1a8ca2f563d466aa4e6e5b02b2f`.

## Verdict

**Fuites de l'audit propre corrigées et testées 12/12 ;
candidates V3.2.5 testées sous protocole gelé dev25 :
4 généralisées, uniformize construction seulement à cause
d'une étiquette locale incomplète, corrigée avant intégration ;
intégration une à une faite. Monolithe propre régénéré depuis
`modules_propre/`, sceau vérifié, autotests 16/16.**

Livrable : `monolith/TLog_Universel_Propre.py`, version
`2.1.0-universel-propre-fuites-candidates`, schema
`tlog-universel-propre-v4`, 9 817 lignes, SHA-256
`d3480bc6f8bc2a15c98d807a7e509eabc51d0e832e2c33014cc3653ee1102239`,
sceau `a19ccbeb…`, `--verify` code 0, régénération
`modules_propre/build_propre.py --check` identique octet par octet.

## Fuites corrigées

- **Collisions de chemins** : `--output` et `--telemetry`
  refusés code 2, sans écriture, s'ils aliasent `--input`,
  `--reference-input`, l'autre sortie ou le monolithe,
  liens physiques inclus. Vérifié entrée intacte après refus.
  Télémétrie sérialisée en JSON nettoyé `allow_nan=False`.
- **Masquage anti-bord réel** : en strict, `split_idx`,
  `seuil_pct`, `ci_pct`, distances et effectifs de groupes
  valent `null` dans le bloc anti-bord, la rotation, la zone
  (fenêtres non retenues, référence forcée descriptive) et
  l'hybride (`choix_seuil.seuil` masqué). Raisons sans nombres
  révélateurs. Le descriptif explicite conserve les valeurs
  étiquetées `DESCRIPTIF_BORD`. Rang censuré inchangé :
  information conservée et étiquetée, choix documenté.
- **Arguments dupliqués refusés**, valeurs commençant par
  `--` refusées comme valeurs manquantes nommées, `--help`
  valide le reste de l'argv avant l'aide.
- **Capabilities/verify alignés** : 16 routes canoniques,
  16 contrats publiés, arguments de gouvernance publiés dans
  chaque contrat lisant un tableau, SHA du monolithe sur
  toutes les sorties y compris refus, theory et selftest.
  Règle unique : refus de parse sur stdout, jamais le fichier
  déclaré ; refus de mesure écrit au `--output` déclaré.
- **Erreurs gouvernées** : exceptions de route et erreurs
  argparse internes converties en refus JSON gouverné code 2
  (schema, version, SHA, contrat effectif), plus de traceback
  ni d'erreur stderr sans provenance.
- **Domaines bornés au contrat** : nuls/boot/fenêtre/pas
  ≥ bornes, `--l2` fini ≥ 0, `--target-recall` dans (0,1],
  `--cost-fn` > 0, `--alpha` dans (0,1), calibration en
  vocabulaire, horizons/facteurs entiers positifs. Validation
  aussi dans `hybride_train` au niveau fonction.
- **Divers audit** : `--order unordered` dégradation nommée,
  `--mono --all-columns` lève l'ambiguïté qu'il nomme,
  pas d'échantillonnage jamais étiqueté d'un contrôle inconnu
  (index de lignes nommé + provenance), BOM et lignes vides
  traités par la candidate CSV ci-dessous.

Batterie fuites : **12/12** (écrasement entrée, télémétrie,
masquage réel, doublon, help, hybride nan/recall,
families-json gouverné, rang négatif gouverné, capabilities
16/16, mono all-columns, unordered).

## Candidates V3.2.5, protocole gelé dev25

Protocole gelé avant runs :
`checkpoints/dev25_candidates/PROTOCOLE.md` (`f3a1c544…`),
script et résultats dans le même dossier, rapport détaillé
`RAPPORT_CANDIDATES_TEST.md`. Constructions synthétiques
agnostiques, graines fixées, candidat et propre en lecture
seule pendant le test.

1. **CSV sans compaction — généralisée 31/31, intégrée.**
   `charger_tableau` : utf-8-sig, csv strict, lignes vides =
   slots NaN à l'indice exact puis refus nommé sans décalage,
   en-tête dupliqué/vide et colonnes incohérentes refusés.
2. **Garde uniformize — construction seulement au protocole
   strict, intégrée avec étiquette corrigée.** Global,
   rotations et nul lisse généralisés ; scan local
   n'inventait aucune échelle mais gardait l'étiquette
   `uniformize`. Intégration : garde aux trois endroits
   (scan global, scan local toutes fenêtres, nul lisse déjà
   présent), étiquette
   `uniformize_not_applied_no_raw_admissible_split` partout,
   aucun seuil ni échelle inventés, aucun refus quand un
   split brut existe.
3. **DEV/HELD identiques — généralisée 7/7, intégrée.**
   `garde_dev_held_identiques` (même fichier, copie renommée,
   lien, même SHA refusés ; étiquette
   `NOT_ESTABLISHED_BY_DISTINCT_FILES`) et refus des cohortes
   identiques dans la validation multicentrique hybride.
   Limite nommée : lignes réordonnées non attrapées,
   étiquette honnête.
4. **Résolution stricte — généralisée 71/71, intégrée.**
   Qualification : étendue non nulle ≤ 32 ulp =
   `unresolved_resolution` bloquant nommé, magnitudes
   1e-240 à 1e240, invariance d'unité. Gain = refus nommé,
   pas détection nouvelle.
5. **Exact4 — généralisée dans ses bornes 22/22, intégrée
   en témoin dormant.** `temoin_exact4_dormant`, aucune route
   canonique ne l'expose, décision exacte bornée, `log_p`,
   sous-débordement nommé, plafond mesuré. Autotest dédié.
6. Étiquettes/théorie C1–C4, CLI historique, F3 actif :
   refusés, non intégrés.

Tests d'intégration candidates : **8/8** (BOM, trou refusé
sans compaction, uniformize global et local, DEV/HELD,
résolution, exact4). Autotests complets **16/16**.

## Limites

- Équivalence : sorties clés inchangées hors corrections
  nommées (masquage réel, refus nouveaux, étiquettes) ;
  équivalence domaines réels de la veille non relancée sur
  cette version, autotests et batteries ciblées seulement.
- Le sceau prouve l'intégrité des octets, pas l'authenticité
  ni la science. Référence 4, T_log, régime et prédiction :
  toujours non démontrés, écrit dans les sorties.
- Hybride non certifié, jamais diagnostic. Exact4 dormant :
  aucun verdict sans protocole d'usage gelé.
