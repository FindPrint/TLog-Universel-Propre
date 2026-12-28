# Inventaire du dépôt préparé — TLog atelier privé, 27–28 décembre 2026

Privé, rien publié. Aucun dépôt créé, aucun envoi externe : cet inventaire
prépare une décision, il ne la prend pas.

Instantané mesuré le **2026-12-28 à 20 h 33 UTC (15 h 33 EST)**, avant
l'écriture du présent fichier, dans
`~/workspace/tlog-prive-niveau-superieur/`. L'atelier bouge vite : tout
chiffre ci-dessous vaut pour cet instantané, pas pour un état futur.

## En simple

- Le livrable propre fonctionne seul, copié dans un dossier vide :
  `--verify`, `--capabilities`, `--help` et `--selftest` (23/23)
  terminent tous avec code de retour 0.
- L'atelier entier fait **7 318 fichiers, 174 066 670 octets
  (≈ 166,0 Mio)**, dont **167 211 564 octets (≈ 159,5 Mio) de
  checkpoints** — c'est là qu'est presque tout le poids.
- Un dépôt public propre et léger est possible sans les checkpoints
  bruts : monolithe + modules + théorie + rapports + protocoles
  ≈ **1,88 Mo, 106 fichiers**. Les figures (34 PNG, 5,09 Mo) et les
  checkpoints choisis s'ajoutent en Release, pas dans l'arbre Git.
- Doivent rester hors dépôt public, sans exception : les flux PDAC
  par échantillon (`sample_id`) de `checkpoints/chantier4/`, les
  sorties PDAC par cohorte tant que licence et provenance par cohorte
  ne sont pas revérifiées pour publication, les `.pyc`, les gros
  checkpoints bruts (`.npz`, JSON/CSV de runs individuels en masse),
  et tout secret — aucun n'a été trouvé au scan ci-dessous.
- Il manque encore pour publier proprement : README FR/EN à la racine,
  `LICENSE`, `PROVENANCE.md` global, `requirements.txt`,
  `MANIFEST_SHA256.txt` global, `.gitignore`. Aucun de ces fichiers
  n'existe à la racine à l'instantané ; il n'y a pas non plus de `.git`.

Ce que cet inventaire ne dit pas : ni que la théorie est démontrée,
ni que la référence 4 / T_log / un régime / une prédiction sont
établis. Le monolithe lui-même écrit « prédiction NON_DEMONTREE ».

## 1. Monolithe propre — le livrable

| Élément | Valeur mesurée |
|---|---|
| Fichier | `monolith/TLog_Universel_Propre.py` |
| Version (`VERSION`) | `2.10.0-universel-propre-multi-references` |
| Schéma (`SCHEMA_ID`) | `tlog-universel-propre-v10` |
| Lignes | 15 743 |
| Octets | 716 477 |
| SHA-256 du fichier | `9e542869e12cffccb1738cdef47ebfa7d44e98b766b3e7408474042709e465c2` |
| Sceau interne (`SCEAU_SHA256`) | `cc10eb117c03391e0715262e08b63a5162ed781eed91abc96062c610e67c432c` |
| Théorie C1–C8 embarquée, SHA-256 | `60717262c14c64d2602cfdd049115ec6e69c47792263891d4896682a55f03809` |
| Modifié (UTC) | 2026-12-28 20 h 18 |
| Dépendances d'import | bibliothèque standard + `numpy` + `scipy` seulement |

Attention de lecture : l'en-tête du fichier dit encore « TLog
Universel Propre 2.0.0 — réécriture des moteurs, 2026-12-28 » alors
que `VERSION` vaut 2.10.0. C'est un écart d'en-tête à corriger ou à
nommer avant publication, pas une erreur de mesure : le sceau et
`--verify` portent sur les octets actuels.

Archive nommée dans le même dossier, intacte, à ne pas confondre
avec le livrable :

| Élément | Valeur mesurée |
|---|---|
| Fichier | `monolith/TLog_Private_Next_Monolith.py` |
| Version nommée | `3.13.0-private-gouvernance-section37` |
| Lignes / octets | 27 445 / 1 124 612 |
| SHA-256 | `a17b6068c162633587f92816f8f61c42cdc0a1a8ca2f563d466aa4e6e5b02b2f` |

`monolith/__pycache__/` (2 fichiers `.pyc`, ≈ 2,18 Mo avec celui du
livrable) : hors dépôt, toujours.

## 2. Test de démarrage en copie propre

Méthode : copie du seul `TLog_Universel_Propre.py` dans
`/tmp/tlog_inventaire_copie_propre/` (dossier vide, aucun autre
fichier de l'atelier), SHA-256 de la copie revérifié identique
(`9e542869…65c2`), puis chaque commande lancée séparément.
Environnement mesuré : Python 3.12.3, numpy 1.26.4, scipy 1.11.4.

| Commande | Code retour | Temps mural | Sortie stdout | stderr |
|---|---:|---:|---:|---:|
| `--verify` | 0 | 1,114 s | 1 832 octets, 70 lignes | 0 octet |
| `--capabilities` | 0 | 0,816 s | 27 733 octets, 780 lignes | 0 octet |
| `--help` | 0 | 0,799 s | 3 599 octets, 27 lignes | 0 octet |
| `--selftest` | 0 | 87,938 s | 902 octets, 34 lignes | 0 octet |

Résultats lus dans les sorties :

- `--verify` : `seal_verified: true`, `theorie_c1_c8_verifiee: true`,
  `aucune_commande_dormante: true`, `contrats_exhaustifs: true`,
  22 routes canoniques listées, verdict `PROPRE_VERIFIE`, avec la
  portée écrite : « intégrité des octets et registre des routes, pas
  authenticité ni science », `prediction: NON_DEMONTREE`.
- `--selftest` : `all_passed: true`, **23/23** contrôles (rotation,
  qualification, ancres C1–C8, rang, axe, cascade, mono, cassure,
  aiguillage, hybride, anti-bord, garde m, zone/pas, exact4 témoin
  dormant, gouvernance anti-décalage, portes, figures, conditions
  T_log, survie, calibration D, multi-références, verify propre,
  aucune commande dormante), portée écrite : « software contracts
  only; no scientific model acceptance ». Le selftest prend
  ≈ 88 s : à annoncer dans le README, ce n'est pas un test instantané.
- `--help` : 27 lignes, une ligne par route canonique.
- `--capabilities` : carte des routes par métier en JSON, 780 lignes.

Conclusion du test : le livrable démarre et se vérifie **seul**,
sans l'atelier autour. C'est la condition de base d'un dépôt public.

## 3. `modules_propre/` — source du livrable

- 24 parties ordonnées `00_entete.py` … `23_multi_references.py`
  (l'ordre d'assemblage place `17_routes.py` en dernier), plus
  `build_propre.py` (76 lignes) et `README.md` (3 584 octets) : 25 fichiers `.py`, 15 819 lignes au total, dont
  15 743 pour les 24 parties — exactement les lignes du monolithe.
- Poids du dossier : 942 986 octets pour 33 fichiers, dont
  `__pycache__/` (`.pyc`, hors dépôt). Parties + build + README
  ≈ 722 778 octets.
- Régénération vérifiée pendant l'inventaire :
  `python3 modules_propre/build_propre.py --check` → code retour 0,
  `regeneration_identique True`, même SHA-256 que le livrable,
  même sceau. Le build vérifie aussi le SHA de l'archive
  section 37 avant toute écriture et ne l'écrit jamais.
- Le README des modules dit « Privé, rien publié » : phrase à
  mettre à jour le jour d'une publication décidée, pas avant.

Ancienne source de l'archive, distincte : `modules/` (43 fichiers,
1 152 373 octets) = 40 parties (`core/` 22 + `private/` 18) +
`build_monolith.py` + `manifest.json` + `README.md`, qui régénère
l'archive section 37 octet pour octet. À publier seulement si on
publie aussi l'archive ; sinon, hors dépôt propre (voir §8).

## 4. Vue d'ensemble des tailles

| Zone | Fichiers | Octets | Lecture |
|---|---:|---:|---|
| Atelier entier | 7 318 | 174 066 670 | ≈ 166,0 Mio |
| `checkpoints/` | 7 130 | 167 211 564 | 96 % du poids |
| `monolith/` | 4 | 4 020 702 | 2 monolithes + 2 `.pyc` |
| `modules/` (archive) | 43 | 1 152 373 | source section 37 |
| `modules_propre/` | 33 | 942 986 | dont `__pycache__` |
| Racine (fichiers seuls) | 106 | 729 411 | rapports, protocoles, théorie, sections |
| `data/` | 0 | 0 | dossier vide |

Extensions dans tout l'atelier (nombre / octets) : `.json`
4 468 / 74 008 703 ; `.csv` 1 028 / 38 895 217 ; `.npz`
776 / 17 279 770 ; `.py` 250 ; `.md` 215 ; `.log` 137 ;
`.stderr` 127 (tous vides, 0 octet) ; `.rc` 103 ; `.txt` 79 ;
`.sha256` 53 ; `.png` 34 / 5 094 458 ; `.pyc` 30 / 6 771 366 ;
`.err` 14 ; `.sh` 1 ; `.jsonl` 1 ; `.all` 1.

## 5. `checkpoints/` — tailles et contenus

7 130 fichiers, 167 211 564 octets, 65 sous-dossiers de campagne
plus 11 fichiers à la racine du dossier (JSON d'exemples Ising /
PDAC / quantique / stationnaire, 4 logs de calibration). Le détail
par sous-dossier est en annexe A. Les plus lourds :

| Checkpoint | Fichiers | Octets | Contenu dominant |
|---|---:|---:|---|
| `chantier2/` | 142 | 43 953 648 | scans Ising/TFIM : JSON ≈ 1 Mo pièce, `.npz`, logs |
| `dev22/` | 515 | 34 940 143 | données réelles brutes + préparées, 192 `.npz` |
| `reparations/` | 548 | 12 054 180 | 347 CSV de scores, JSON, scripts |
| `trois_verrous/` | 925 | 11 509 093 | 363 JSON, 346 CSV, 87 `.rc` + 87 `.stderr` |
| `dev9/` | 990 | 6 079 163 | 539 JSON, 429 `.npz` |
| `figures_auto/` | 185 | 7 543 803 | 25 PNG, JSON, CSV, scripts |
| `dev7/` | 338 | 3 783 472 | 269 JSON, 54 `.npz`, log de séries 2,15 Mo |
| `dev24_reecriture/` | 93 | 3 851 981 | baseline/candidat, sorties d'équivalence |
| `pousser_loin/` | 27 | 3 502 801 | 4 bras A–D, résultats JSON |
| `refactor_profond/` | 9 | 2 926 843 | copies de monolithes `.py` |
| `detrendage_rang/` | 7 | 2 701 712 | `resultats.json` 2,67 Mo |
| `modules/` | 17 | 2 569 296 | monolithe régénéré + `.pyc` |
| `gouvernance/` | 3 | 2 386 396 | monolithe avant gouvernance + `.pyc` |
| `dev8/` | 170 | 1 765 200 | JSON + `.npz` |
| `dev12/` | 42 | 1 611 238 | solaire / climat / finance, provenances |

Plus gros fichiers individuels : `dev22/3_rang/data/
geomagnetique_ap_brut.txt` 5 520 097 octets ;
`reparations/3_orientation/results/scores_B.csv` 4 149 460 ;
`dev22/2_stabilite/resultats_fenetres.jsonl` 3 854 538 ;
`dev22/1_lisse/data/finals2000A.all` 3 785 756 (éphémérides) ;
`dev22/3_rang/data/hydrologie_debit_brut.json` 3 443 133 ;
`trois_verrous/3_prediction/resultats/scores_B.csv` 3 107 264 ;
`detrendage_rang/resultats.json` 2 666 739 ;
`dev7/C/series.log` 2 153 822.

Nature des contenus, en résumé honnête : protocoles gelés et leurs
`.sha256` (53 fichiers `.sha256`, 47 manifestes `MANIFEST*`),
scripts de campagne, résultats JSON/CSV individuels et agrégés,
données synthétiques maison (Ising, TFIM, Kuramoto, logistique…),
données réelles publiques préparées et parfois brutes (voir §7),
figures PNG (voir §6), copies de monolithes avant/après
(`gouvernance/`, `section37/`, `modules/`, `dev24_reecriture/`,
`avis_autre_ia/extrait/sources/TLog_V3_2_5_Universel_Candidate-1.py`
779 640 octets), et journaux (`.log`, `.stderr` vides, `.rc`).

Point de vigilance : plusieurs checkpoints contiennent des copies
complètes de monolithes (avant/après). Les publier telles quelles
multiplie les versions concurrentes dans le dépôt ; les garder en
Release d'archive, nommées par SHA, ou hors dépôt.

## 6. Figures existantes

34 PNG, 5 094 458 octets, aucun PDF/SVG/JPG dans l'atelier.

| Origine | PNG | Contenu |
|---|---:|---|
| `checkpoints/figures_auto/` | 25 | micro/méso/macro des exemples intégrés, s80d (flots, R par mécanisme, d vs m, champs vs D) |
| `checkpoints/s82_estimateurs/figures/` | 5 | AUC, redondance, cartes, orientations, Ising |
| `checkpoints/reparations/` | 2 | R par bras, ablation rotation |
| `checkpoints/trois_verrous/1_garde_m/` | 1 | d par m |
| `checkpoints/d_multivarie_statut/` | 1 | macro multi-JSON |

Ce sont des binaires : dans la voie GitHub par connecteur, ils ne
vont pas dans l'arbre snapshot (UTF-8 seulement) mais en assets de
Release, avec le zip complet. Chaque figure publiée doit garder son
sidecar/protocole et le JSON mesuré dont elle sort, sinon elle ne
prouve rien.

## 7. Données, provenance, licences

### Ce qui existe comme provenance

- 13 fichiers de provenance nommés, tous dans les checkpoints,
  aucun `PROVENANCE.md` global à la racine. Exemples solides :
  `checkpoints/reel_tlog/donnees/PROVENANCE.md` (6 100 octets),
  `checkpoints/dev22/3_rang/PROVENANCE.md` + `provenance.json`,
  `checkpoints/reparations/2_votes/PROVENANCE.md`,
  `checkpoints/trois_verrous/2_calibration/PROVENANCE.md`,
  provenances JSON de `dev12/data/` (solaire, climat, finance),
  `dev22/1_lisse/data/PROVENANCE.json` (URLs Horizons, SHA par fichier).
- 47 manifestes `MANIFEST*` et 53 fichiers `.sha256` dans les
  checkpoints : les protocoles gelés sont hachés campagne par
  campagne. Il manque le manifeste global du dépôt.
- Aucun fichier `LICENSE`, `COPYING`, `NOTICE`, `CITATION`,
  `README` ou `PROVENANCE` à la racine. La licence du code n'est
  donc pas encore écrite dans cet atelier, même si des dépôts
  antérieurs ont été publiés en MIT sur décision de Zackary :
  à confirmer et à écrire avant toute publication de celui-ci.

### Sources réelles et licences déclarées dans les fichiers

| Donnée | Source nommée | Licence / attribution déclarée |
|---|---|---|
| Taches solaires mensuelles V2.0 | WDC-SILSO, Royal Observatory of Belgium | CC BY-NC déclarée dans la provenance (conditions SILSO) — **non commerciale : ne pas relicencier en MIT, attribution + NC à porter** |
| CO2 Mauna Loa mensuel | NOAA Global Monitoring Laboratory / INSTAAR | libre pour public/science, citation NOAA GML + INSTAAR demandée |
| Rendement Treasury 10 ans DGS10 | FRED, Federal Reserve Bank of St. Louis (H.15) | conditions FRED, attribution FRED / Federal Reserve Bank of St. Louis |
| ERA5 via Open-Meteo (bras G, réponses brutes non conservées, 58 691 686 octets hachés) | ECMWF / Copernicus Climate Change Service via Open-Meteo | CC BY 4.0 avec attribution Open-Meteo + Copernicus |
| Indice géomagnétique ap | GFZ, Kp/ap depuis 1932 | CC BY 4.0, citer Matzka et al. 2021, doi données 10.5880/Kp.0001 |
| Débit Mississippi, niveau marin The Battery, séismes M≥5 | USGS NWIS, NOAA Tides & Currents, USGS Earthquake | provenance nommée (URL, station, SHA) ; licence non écrite explicitement dans la provenance dev22 — à écrire avant publication |
| Éphémérides Soleil | NASA/JPL Horizons (`dev22/1_lisse`) | URLs + SHA par fichier ; licence non écrite — à écrire |
| Séries synthétiques (Ising, TFIM, Kuramoto, branchement, logistique, survie simulée…) | générateurs maison, graines au protocole | aucune donnée externe ; lignes = échantillons synthétiques, pas des spécimens mesurés |

### PDAC — le point sensible

- `checkpoints/chantier4/` contient **trois CSV de flux par
  échantillon avec colonne `sample_id`** : `GSE71729_prolif_flux.csv`
  (145 échantillons, 14 850 octets), `GSE62452_prolif_flux.csv`
  (69, 8 852), `ICGC_PACA_AU_prolif_flux.csv` (70, 12 392) —
  valeurs dérivées (PROLIF résiduel + 12 gènes) de cohortes de
  patients PDAC (GEO GSE71729, GSE62452, ICGC PACA-AU via UCSC Xena),
  provenance détaillée dans `RAPPORT_CHANTIER4.md`. Ce ne sont pas
  les matrices d'expression brutes, mais ce sont des lignes par
  patient identifiable par `sample_id` : **hors dépôt public** tant
  qu'une relecture licence/consentement par cohorte n'a pas
  explicitement autorisé la redistribution ligne par ligne.
- Sorties PDAC agrégées/dérivées ailleurs : `integration_v62/
  exemple_pdac_v62.json` (88 413 octets), `mono_feature/
  exemple_pdac_ceacam5_mono.json`, `equivalence_reel*/sorties/
  pdac_*.json` (≈ 25 fichiers), `anti_bord/exemple_pdac_*.json`,
  `dev21_externe/resultats/pdac_complet.json`, et à la racine des
  checkpoints `private_next_pdac.json` / `private_next_pdac_nul.json`
  (2 253 / 2 262 octets, clés LIEN/CASSURE/REGIME). Même règle par
  défaut : hors dépôt public, ou seulement après relecture nommée
  cohorte par cohorte ; les rapports qui les décrivent doivent alors
  dire ce qui est retenu et pourquoi.
- Aucune matrice d'expression brute PDAC n'a été trouvée dans cet
  atelier (`data/` racine est vide) ; les sources locales citées par
  le rapport chantier 4 vivent hors de ce dossier. Ne pas les y
  copier pour « compléter » un dépôt.
- `checkpoints/survie/data/` (20 CSV, 126 847 octets) : données de
  survie **simulées** pour tests (id, durée, événement, groupe),
  pas des patients. Publiables comme exemples synthétiques si le
  protocole le dit — le vérifier fichier par fichier avant inclusion.

### Secrets et identifiants personnels

- Scan par noms de fichiers : aucun `.env*`, `*secret*`,
  `*credential*`, `*.pem`, `*.key`, `id_rsa*`, `*token*`,
  `*password*` dans l'atelier.
- Scan par motifs dans `.py/.md/.txt/.json/.sh` (api key, secret,
  password, bearer, `ghp_…`, `sk-…`, `AKIA…`) : **aucun fichier
  touché**. Ce scan ne prouve pas l'absence absolue ; refaire un
  scan dédié sur l'arbre exact à publier, avant le premier push.
- 463 fichiers texte contiennent des chemins absolus `~/…`
  (provenances et rapports honnêtes, mais à nettoyer ou à assumer
  dans un dépôt public : ils décrivent la machine, pas la science).
- Adresses courriel trouvées : contacts publics dans les en-têtes de
  données sources (NOAA, Horizons) — pas des identifiants privés
  repérés au scan.

## 8. Rapports, protocoles, théorie à la racine

| Groupe | Fichiers | Octets |
|---|---:|---:|
| `RAPPORT_*.md` | 67 | 394 813 |
| `PROTOCOLE_*.md` (+ 1 `.sha256`) | 11 | 22 355 |
| Théorie `TLog_theorie*` | 6 | 105 894 |
| Autres `.md` racine (architecture, bilan, carte, proposition) | 5 | — |
| Sections `.py` racine (`section20…33`, calibrations, seuils) | 16 | 180 238 |

Théorie : `TLog_theorie_C1_C8.txt` (444 lignes, 22 123 octets,
SHA-256 `60717262…f03809`, identique à la théorie embarquée dans
le monolithe) est la version courante. Les autres
(`originale_2026-12-27`, C1–C5, C1–C5 avant harmonisation, C1–C7,
révisée C3C4C5) sont l'historique : publiables comme historique
nommé, ou en Release d'archive, mais une seule théorie « courante »
doit être désignée dans le README pour ne pas créer cinq vérités.

Les rapports racine couvrent dev2→dev22, audit propre, équivalence
réelle, cascade/nulls, calibration D, conditions T_log, survie,
figures auto, gouvernance, section 37, V3.2.5, zone/pas, etc.
Ils disent « privé, rien publié » à plusieurs endroits : mentions
à mettre à jour au moment d'une publication décidée, sans réécrire
les verdicts.

## 9. Ce qui entre dans un dépôt public — proposition en tiers

Rien n'est publié par cet inventaire. Si Zackary décide de publier,
voici le tri proposé, du plus sûr au plus lourd.

### Tier A — arbre du dépôt (UTF-8, léger, reproductible)

≈ 106 fichiers, ≈ 1 878 546 octets mesurés, plus les fichiers à
créer listés en dessous.

- `monolith/TLog_Universel_Propre.py` (716 477 octets) — le livrable.
- `modules_propre/` : 24 parties + `build_propre.py` + `README.md`
  (≈ 722 778 octets), **sans** `__pycache__/`.
- `TLog_theorie_C1_C8.txt` (22 123 octets) — théorie courante.
- `RAPPORT_*.md` (67, 394 813 octets) et `PROTOCOLE_*.md`
  (11, 22 355 octets) de la racine, mentions « privé » mises à jour.
- À créer avant publication : `README.md` FR + `README.en.md`
  (quoi / où / comment reproduire, temps du selftest ≈ 88 s,
  dépendances numpy/scipy et versions testées), `LICENSE`
  (décision de Zackary, à écrire), `PROVENANCE.md` global
  (sources, licences du §7, nature des lignes, ce qui est retenu
  et pourquoi), `requirements.txt`, `MANIFEST_SHA256.txt`,
  `.gitignore` (`__pycache__/`, `*.pyc`, checkpoints bruts).
- Démarrage vérifié depuis copie propre : fait ici (§2), à refaire
  depuis le clone du dépôt avant de le dire prêt.

### Tier B — Release GitHub (binaires et archive complète)

- Les 34 PNG (5 094 458 octets) avec leurs JSON/protocoles sources.
- Le zip complet de la campagne choisie, avec `MANIFEST_SHA256.txt`,
  si la règle « toujours tout publier » est appliquée à ce chantier :
  checkpoints individuels inclus **sauf** les exclusions du §10,
  qui restent nommées dans le manifeste comme retenues, pas
  silencieusement absentes.
- Copies historiques nommées par SHA : archive section 37
  (1 124 612 octets) + `modules/` si on publie l'archive,
  théories antérieures, candidat V3.2.5 de `avis_autre_ia/`
  (attribution de l'autre IA à porter, pas à absorber).

### Tier C — checkpoints choisis, au cas par cas

Par campagne retenue : protocole gelé + `.sha256`, script,
`MANIFEST_SHA256.txt`, rapport, résultats **agrégés** (résumés
JSON/CSV), provenance. Les résultats individuels en masse
(4 468 JSON / 74 Mo, 1 028 CSV / 38,9 Mo, 776 `.npz` / 17,3 Mo
dans tout l'atelier) vont en Release zip, pas dans l'arbre Git :
l'arbre snapshot par connecteur est limité en nombre de fichiers
et en taille, et un dépôt de 7 318 fichiers n'est lisible par
personne.

## 10. Ce qui doit rester hors dépôt public

| Exclusion | Où | Pourquoi |
|---|---|---|
| Flux PDAC par échantillon (`sample_id`) | `checkpoints/chantier4/*.csv` (3 fichiers, 284 échantillons) | lignes par patient, redistribution non relue licence/consentement par cohorte |
| Sorties PDAC par cohorte | `integration_v62/`, `mono_feature/`, `equivalence_reel*/`, `anti_bord/`, `dev21_externe/`, `private_next_pdac*.json` | même relecture requise ; par défaut hors, rapports disent ce qui est retenu |
| Données réelles brutes lourdes | `dev22/3_rang/data/` (24,28 Mo, bruts inclus), `dev22/1_lisse/data/finals2000A.all` (3,79 Mo), `chantier2/data/` (9,45 Mo) | reproductibles par URL + SHA dans les provenances ; licences à porter (CC BY, CC BY-NC solaire) |
| Gros checkpoints de runs | `chantier2/` 43,95 Mo, `dev22/` 34,94 Mo, `reparations/` 12,05 Mo, `trois_verrous/` 11,51 Mo, `dev9/` 6,08 Mo, etc. | Release zip si campagne publiée, jamais arbre Git en vrac |
| `.npz` (776, 17,28 Mo), `.pyc` (30, 6,77 Mo), `__pycache__/` partout | tout l'atelier | binaires régénérables ; `.pyc` jamais |
| Journaux bruts | `.log` 137, `.stderr` 127 vides, `.rc` 103, `.err` 14 | bruit ; garder seulement les logs qui portent une preuve nommée |
| Copies concurrentes de monolithes | `gouvernance/`, `section37/`, `modules/` (checkpoint), `refactor_profond/`, `reorg_c1c5/`, `dev24_reecriture/` candidats | une seule version courante dans l'arbre ; le reste en Release nommé par SHA ou hors |
| Chemins absolus machine | 463 fichiers texte avec `~/…` | nettoyer ou assumer explicitement avant push |
| Secrets | aucun trouvé au scan du §7 | rescan obligatoire sur l'arbre exact à publier ; tout secret trouvé = rotation, pas simple retrait |
| `checkpoints/bilan_depot/BROUILLON_BILAN.md` et le présent inventaire | `checkpoints/bilan_depot/` | documents de décision interne, sauf décision contraire de Zackary |

## 11. Manques avant une publication propre

1. README FR/EN, LICENSE écrite, PROVENANCE.md global,
   requirements.txt, MANIFEST_SHA256.txt global, .gitignore :
   aucun n'existe à la racine.
2. En-tête du monolithe « 2.0.0 » vs `VERSION` 2.10.0 : corriger
   ou nommer, puis resceler et retester (verify + selftest).
3. Licences non écrites pour USGS/NOAA tides/Horizons ; CC BY-NC
   solaire et attributions CC BY à porter dans PROVENANCE.md.
4. Relecture PDAC cohorte par cohorte si quoi que ce soit de PDAC
   doit entrer ; sinon exclusion nommée dans le README.
5. Nettoyage des chemins `~/…` et des mentions
   « privé, rien publié » dans les fichiers publiés.
6. Test de démarrage depuis un clone propre du dépôt créé
   (pas seulement depuis /tmp) et scan secrets sur l'arbre final.
7. Décision de Zackary : publier ou non, quel tier, quel nom de
   dépôt. Cet inventaire ne crée rien et ne publie rien.

## Annexe A — `checkpoints/` par sous-dossier (instantané 20 h 33 UTC)

Fichiers et octets mesurés, triés par nom. Le présent fichier
d'inventaire n'est pas compté ; `bilan_depot/` ne contient ici que
`BROUILLON_BILAN.md` (33 432 octets).

| Sous-dossier | Fichiers | Octets | Extensions dominantes |
|---|---:|---:|---|
| `ancres_test_ising_m.json` (fichier) | 1 | 3307 | — |
| `anti_bord/` | 11 | 216534 | .json×11 |
| `avis_autre_ia/` | 14 | 978233 | .json×4, .txt×3, .md×2, .py×2 |
| `bilan_depot/` | 1 | 33432 | .md×1 |
| `c8_iaaft/` | 66 | 307447 | .json×59, .log×2, .py×2, .md×1 |
| `c8_suite/` | 189 | 666435 | .json×184, .py×2, .log×2, .md×1 |
| `calibration/` | 35 | 17490 | .json×35 |
| `calibration.log` (fichier) | 1 | 779 | — |
| `calibration_d/` | 47 | 259148 | .json×35, .csv×8, .md×1, .sha256×1 |
| `calibration_dev2/` | 35 | 17508 | .json×35 |
| `calibration_dev2.log` (fichier) | 1 | 783 | — |
| `calibration_dev3/` | 17 | 6324 | .json×17 |
| `calibration_dev3.log` (fichier) | 1 | 203 | — |
| `calibration_dev3b.log` (fichier) | 1 | 244 | — |
| `cascade_nulls/` | 57 | 1304263 | .json×29, .stderr×22, .py×3, .md×1 |
| `chantier2/` | 142 | 43953648 | .json×39, .log×37, .csv×32, .npz×28 |
| `chantier4/` | 6 | 67233 | .csv×3, .py×1, .json×1, .md×1 |
| `checkpoints/` | 0 | 0 |  |
| `conditions_tlog/` | 49 | 267553 | .json×34, .csv×11, .md×1, .sha256×1 |
| `d_multivarie_statut/` | 42 | 558101 | .json×26, .md×4, .py×3, .sha256×2 |
| `detrendage_rang/` | 7 | 2701712 | .log×2, .md×1, .sha256×1, .py×1 |
| `dev10/` | 502 | 1559906 | .json×481, .md×8, .py×5, .sha256×3 |
| `dev11/` | 10 | 419064 | .json×4, .md×2, .log×2, .sha256×1 |
| `dev12/` | 42 | 1611238 | .json×22, .csv×12, .md×4, .log×2 |
| `dev13/` | 3 | 4470 | .md×1, .json×1, .py×1 |
| `dev14/` | 4 | 4797 | .md×2, .py×1, .json×1 |
| `dev15/` | 23 | 284988 | .md×6, .csv×6, .sha256×3, .py×3 |
| `dev16/` | 7 | 138463 | .md×2, .sha256×1, .py×1, .json×1 |
| `dev17/` | 6 | 53203 | .md×2, .json×2, .py×1, .log×1 |
| `dev18/` | 6 | 35251 | .md×2, .json×2, .py×1, .log×1 |
| `dev19/` | 6 | 70355 | .md×2, .json×2, .py×1, .log×1 |
| `dev20/` | 7 | 65517 | .json×3, .md×2, .py×1, .log×1 |
| `dev21_externe/` | 18 | 138363 | .json×11, .md×2, .log×2, .sha256×1 |
| `dev22/` | 515 | 34940143 | .json×207, .npz×192, .csv×64, .txt×23 |
| `dev23_zone_pas/` | 19 | 359290 | .json×11, .py×3, .log×2, .md×1 |
| `dev24_reecriture/` | 93 | 3851981 | .json×79, .py×5, .txt×3, .csv×3 |
| `dev25_candidates/` | 46 | 137737 | .csv×38, .json×4, .md×2, .sha256×1 |
| `dev3_ancres/` | 4 | 130630 | .json×2, .md×1, .py×1 |
| `dev4_c3_c5/` | 1026 | 1103662 | .json×1019, .csv×2, .py×2, .log×1 |
| `dev5_reseau/` | 39 | 94083 | .json×37, .md×1, .py×1 |
| `dev6_c5_exemple_bin200_m.json` (fichier) | 1 | 48073 | — |
| `dev7/` | 338 | 3783472 | .json×269, .npz×54, .py×5, .md×5 |
| `dev8/` | 170 | 1765200 | .json×105, .npz×54, .md×4, .log×3 |
| `dev9/` | 990 | 6079163 | .json×539, .npz×429, .log×8, .py×5 |
| `equivalence_reel/` | 63 | 1247553 | .json×61, .py×1, .txt×1 |
| `equivalence_reel_v21/` | 64 | 1439347 | .json×61, .py×1, .txt×1, .pyc×1 |
| `figures_auto/` | 185 | 7543803 | .json×79, .csv×38, .png×25, .py×11 |
| `gouvernance/` | 3 | 2386396 | .py×2, .pyc×1 |
| `hybride/` | 8 | 136878 | .json×6, .py×1, .csv×1 |
| `integration_v62/` | 5 | 194494 | .json×5 |
| `lecteur_geometrique/` | 7 | 2075530 | .log×2, .md×1, .sha256×1, .py×1 |
| `modules/` | 17 | 2569296 | .json×8, .err×7, .py×1, .pyc×1 |
| `mono_feature/` | 7 | 308329 | .json×7 |
| `monolithe_c1c7/` | 8 | 49054 | .json×8 |
| `monolithe_propre/` | 19 | 351118 | .json×14, .py×3, .csv×1, .txt×1 |
| `multi_d_large/` | 14 | 166397 | .json×7, .sha256×2, .csv×2, .md×1 |
| `multi_references/` | 17 | 168666 | .json×10, .csv×3, .md×1, .sha256×1 |
| `pont_d2_reel/` | 7 | 58546 | .log×2, .md×1, .sha256×1, .py×1 |
| `pont_dest_flot/` | 6 | 563332 | .json×2, .md×1, .py×1, .log×1 |
| `portes/` | 13 | 57437 | .json×8, .stderr×2, .sha256×1, .md×1 |
| `portes_systemes/` | 105 | 763231 | .json×35, .csv×27, .stderr×16, .rc×16 |
| `pousser_loin/` | 27 | 3502801 | .log×8, .md×5, .json×5, .py×4 |
| `private_next_ising_bin200.json` (fichier) | 1 | 2297 | — |
| `private_next_pdac.json` (fichier) | 1 | 2253 | — |
| `private_next_pdac_nul.json` (fichier) | 1 | 2262 | — |
| `private_next_quantique.json` (fichier) | 1 | 3334 | — |
| `private_next_stationnaire.json` (fichier) | 1 | 2312 | — |
| `rang/` | 13 | 95311 | .json×9, .md×1, .sha256×1, .py×1 |
| `rang_classes/` | 10 | 85462 | .json×6, .md×1, .sha256×1, .py×1 |
| `reel_tlog/` | 63 | 1056593 | .json×41, .csv×15, .md×3, .sha256×1 |
| `refactor_profond/` | 9 | 2926843 | .py×5, .json×4 |
| `reorg_c1c5/` | 5 | 1088410 | .py×3, .json×2 |
| `reparations/` | 548 | 12054180 | .csv×347, .json×149, .py×18, .log×12 |
| `s70/` | 129 | 659125 | .json×121, .py×3, .pyc×2, .log×1 |
| `s70_phasec/` | 96 | 1340155 | .json×73, .npz×18, .log×2, .md×1 |
| `s82_calibration/` | 83 | 758661 | .json×46, .csv×30, .sha256×3, .md×1 |
| `s82_d2/` | 8 | 386469 | .md×2, .log×2, .sha256×1, .py×1 |
| `s82_estimateurs/` | 18 | 1887816 | .csv×7, .png×5, .py×2, .md×1 |
| `section37/` | 9 | 1184427 | .json×4, .csv×3, .py×1, .txt×1 |
| `seuils_ising_dev2.json` (fichier) | 1 | 14386 | — |
| `survie/` | 35 | 530541 | .csv×20, .py×6, .json×5, .md×2 |
| `trois_verrous/` | 925 | 11509093 | .json×363, .csv×346, .rc×87, .stderr×87 |

Fin de l'inventaire. Privé, rien publié, aucun dépôt créé.
