# Rapport modules — source modulaire générant le monolithe (chantier 4, 2026-12-28)

## Verdict, en langage simple

Le monolithe privé de 27 445 lignes existe maintenant aussi sous
forme de 40 morceaux ordonnés dans `modules/`, et un générateur les
recolle en un fichier **strictement identique, octet par octet**, au
monolithe livrable. Le livrable reste un seul fichier, il n'a pas été
touché. On peut donc désormais travailler section par section dans
`modules/` et régénérer le monolithe, au lieu d'éditer un fichier de
27 445 lignes. Rien n'est publié ; l'original V3.2.4 est intact.

## Provenance

- Source découpée : `monolith/TLog_Private_Next_Monolith.py`,
  27 445 lignes, 1 124 612 octets, SHA-256
  `a17b6068c162633587f92816f8f61c42cdc0a1a8ca2f563d466aa4e6e5b02b2f`,
  version `3.13.0-private-gouvernance-section37` (section 37,
  gouvernance d'exécution ; voir `RAPPORT_SECTION37.md`).
- Original V3.2.4 : SHA-256
  `f89401dc3e894aa3c42a909b67e0fb75baa36d65d9d2024ffe09a8ec3fa70464`,
  revérifié le 2026-12-28 sur la copie
  `~/workspace/tlog-archive-retest-2026-12-27/monolith/TLog_V3_2_4_Universel_Candidate.py`.
  Non modifié.
- Nature des lignes : code source existant, découpé mécaniquement
  sur les marqueurs `# === BEGIN/END TLOG … ===` déjà présents dans
  le monolithe. Aucune ligne de code ajoutée, retirée ni reformulée
  dans les parties. Les seuls fichiers nouveaux sont le générateur,
  le manifest, ce rapport et le README des modules.

## Construction

`modules/` contient :

- `core/` — 22 parties, 20 714 lignes, 780 950 octets : préambule
  (lignes 1-148, dont carte C1-C8 et sceaux), sections noyau 01 à 19
  (dont 02A et 07A ; noyau intact, non réécrit), queue `__main__`
  (lignes 27443-27445).
- `private/` — 18 parties, 6 731 lignes, 343 662 octets : sections
  privées 20 à 37 dans leur **ordre physique réel** dans le
  monolithe, soit 21, 22, 23, **20**, 24, 25, …, 37. La section 20
  (trois verdicts) a été déplacée après la 23 lors du regroupement
  C1-C5 ; l'ordre numérique n'est pas restauré, car l'ordre
  d'exécution des définitions fait partie du comportement.
- `manifest.json` — ordre d'assemblage, et pour chaque partie :
  fichier, nature (core/private), étiquette de section, lignes
  d'extraction dans le monolithe, lignes, octets, SHA-256 de la partie.
- `build_monolith.py` — générateur : `extract` (redécoupage),
  `build --output` (assemblage vers une copie), `check`
  (assemblage en mémoire comparé au livrable), `update-manifest`
  (après édition assumée d'une partie).
- `README.md` — mode d'emploi et règle d'édition future.

Règle de partition, écrite dans le manifest : chaque octet du
monolithe appartient à exactement une partie ; les lignes de
séparation précédant un marqueur BEGIN appartiennent à la partie de
cette section ; une partie de section finit à la fin de sa ligne
END. L'assemblage est une concaténation d'octets pure, sans en-tête,
séparateur ni reformatage. Garde du générateur : `build` refuse
d'écrire sur le monolithe livrable (rc 1, message nommé) ; le
livrable ne peut donc être remplacé que par une décision explicite,
et une régénération identique se prouve par `check` sans rien écrire.

Ce que les parties ne sont pas : des modules Python importables.
Elles partagent un seul espace de noms, comme dans le monolithe ;
importer une partie seule n'est ni supporté ni voulu. Le produit
livrable reste le fichier unique assemblé.

## Preuves (2026-12-28, artefacts dans `checkpoints/modules/`)

1. **Régénération byte-identique** : `build` vers
   `checkpoints/modules/TLog_Private_Next_Monolith.regenere.py`,
   puis `cmp` avec le livrable : aucune différence. Même SHA-256
   `a17b6068…`, mêmes 1 124 612 octets et 27 445 lignes.
   `check` : `byte_identical: true`, rc 0. Compilation
   `py_compile` du régénéré : OK.
2. **Verify identique** : `--verify`, `--private-verify` et
   `--capabilities` lancés sur le livrable et sur le régénéré :
   rc 0 des deux côtés, sorties JSON **identiques octet par octet**
   (7 163, 7 417 et 16 332 octets). Verdict
   `CORE_ET_PRIVE_VERIFIES`, `core_verified`,
   `private_layer_verified` et `private_seal_verified` vrais.
3. **Autotests** : `--selftest-unified` sur le régénéré, rc 0,
   1 min 24 s ; sortie identique octet par octet au checkpoint
   section 37 (`checkpoints/section37/selftest_unified.json`).
   `all_passed_gouvernance: true`, `echecs_non_legacy: []` ;
   extensions 26/28, seuls échecs S55/S57 sceaux legacy étiquetés
   (`fast.integrity`, `S55_additive_contract.full_source_seal`,
   `S57_qualification.full_seal`), comme avant le découpage —
   `private_section37` 25/25, gouvernance 6/6, anti-bord 15/15,
   rang 15/15. Ce n'est pas un progrès scientifique, c'est la preuve
   que le découpage n'a rien changé.
4. **Test négatif** : copie des modules en `/tmp`, une ligne ajoutée
   à la partie section 37 → `check` refuse, rc 1, partie et
   empreintes nommées. Une partie altérée sans `update-manifest`
   ne peut pas produire un monolithe en silence.
5. **Idempotence** : `extract` relancé sur le livrable, puis
   `check` : toujours byte-identique. `extract` refuse d'écraser
   une partie divergente sans `--force`.
6. **Livrable intact** : SHA-256 et date du livrable inchangés
   après tous les tests (mtime 2026-12-28 04:28 UTC, avant ce
   chantier). Original V3.2.4 intact (voir Provenance).

## Limites, nommées

- L'empreinte d'une partie (manifest) couvre séparateurs inclus :
  définition différente des sceaux internes du monolithe
  (`_TLOG_SECTION_SHA256`, sceaux 36/37). Ne pas les comparer.
- Éditer une partie change le monolithe assemblé et casse ses
  sceaux internes : avant tout remplacement du livrable, recalculer
  les sceaux dans le monolithe (et `_TLOG_SECTION_SHA256` si le
  noyau 01-19 change), retester `--verify` / `--selftest-unified`
  sur la copie assemblée, puis décider explicitement. Le générateur
  ne remplace jamais le livrable tout seul.
- Les lignes d'extraction du manifest décrivent le monolithe du
  2026-12-28 ; après édition d'une partie, elles deviennent
  historiques (l'ordre et les étiquettes restent la référence).
- Théorie, référence 4, T_log, prédiction : toujours non démontrés.
  Ce chantier est de l'outillage logiciel, pas une preuve.
- Privé, rien publié. Aucun dépôt, aucune Release.
