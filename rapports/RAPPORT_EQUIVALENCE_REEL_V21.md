# Équivalence domaines réels — propre 2.1.0 (relance 28 déc. 2026)

## Verdict d'abord

**Équivalence des sorties clés tenue sur données réelles pour la
version corrigée : 30/30 cas, codes de retour identiques 30/30
(21× rc 0, 9× rc 2), 0 écart réel, flottants JSON identiques sans
tolérance. Les seuls écarts sont nommés : gouvernance (400),
zone/pas nouveau dev23 (46), et candidates/fuites 2.1.0 (750) —
dont le masquage anti-bord réel, qui est la correction voulue.
Aucun monolithe modifié (SHA avant = après), privé, rien publié.**

En langage simple : après correction des fuites et intégration des
candidates V3.2.5, le monolithe propre donne toujours exactement
les mêmes nombres scientifiques que l'archive sur le climat, le
solaire, la finance et le PDAC descriptif. Ce qui change, il le
change à côté et en le disant : les seuils de bord non évaluables
ne fuient plus leurs chiffres (60 blocs masqués, 486 valeurs passées
à `null`), la qualification rapporte la résolution, et la
gouvernance porte la nouvelle version. Aucune conclusion
climatique, solaire, financière ou clinique ; référence 4, T_log,
régime et prédiction toujours non démontrés, `verdict_regime = None`
partout.

## Monolithes comparés (intacts)

| | Archive | Propre corrigé |
|---|---|---|
| Fichier | `monolith/TLog_Private_Next_Monolith.py` | `monolith/TLog_Universel_Propre.py` |
| Version | `3.13.0-private-gouvernance-section37` | `2.1.0-universel-propre-fuites-candidates` |
| Lignes | 27 445 | 9 817 |
| SHA-256 avant et après | `a17b6068c162633587f92816f8f61c42cdc0a1a8ca2f563d466aa4e6e5b02b2f` | `d3480bc6f8bc2a15c98d807a7e509eabc51d0e832e2c33014cc3653ee1102239` |

Correspondance de routes inchangée : `--private-ancres-c1c8` →
`--ancres`, `--private-next` → `--axe`, `--private-v62` →
`--cascade`, `--private-mono-feature` → `--mono`,
`--private-aiguillage` → `--aiguillage`, `--private-rang` → `--rang`.

## Données réelles et provenance (aucun retéléchargement, mêmes fichiers)

1. **Climat** — NOAA GML, CO2 mensuel Mauna Loa, récupéré 2026-12-27
   (dev12, source
   https://gml.noaa.gov/webdata/ccgg/trends/co2/co2_mm_mlo.csv,
   usage libre avec crédit NOAA GML/INSTAAR). Entrée
   `climat_t_valeur.csv`, n = 825, SHA-256
   `82d6a67cb727424102cf94e6f26af69400051f00f80935e777f20b8a592a4ab1`.
   Mesure instrumentale/observatoire.
2. **Solaire** — WDC-SILSO, Observatoire royal de Belgique, nombre de
   taches mensuel moyen V2.0, téléchargé 2026-12-27 (dev12,
   https://www.sidc.be/SILSO/DATA/SN_m_tot_V2.0.csv, CC BY-NC
   déclarée). Entrée `solaire.csv`, n = 3 335, SHA-256
   `3e5f4964ddbef70f2cd32e54a0d6d2cd908976d98505bd88ddc70204a045faf1`.
   Mesure d'observatoire, sans unité.
3. **Finance** — FRED (Federal Reserve Bank of St. Louis, source
   H.15), DGS10 rendement Treasury 10 ans hebdomadaire, téléchargé
   2026-12-27 (dev12, attribution FRED, aucune recommandation
   financière). Entrée `finance_t_valeur.csv`, n = 1 408, SHA-256
   `f2df92e6c0113dddb4bb9fef30f88cbfe0b93f6f3bcf0c241ef9f4c5d4a95457`.
4. **PDAC — descriptif seulement, aucune conclusion clinique.**
   `~/workspace/tlog-archive-retest-2026-12-27/data/pdac_tcga_prolif.csv`,
   SHA-256
   `f450113c0b70b8a168d2d311de0ec952249fdd6ac2aa1208bf113b36a5e320a5`,
   n = 178 tumeurs TCGA-PAAD (Broad GDAC Firehose stddata
   2016-01-28, expression RSEM normalisée, résidus v4 corrigés de la
   pureté, selon le rapport du retest 2026-12-27), contrôle
   `PROLIF` (axe externe, pas un temps), 12 flux gènes, colonne
   mono/ancres/rang = `PGC`. Registre PDAC inchangé.

Ce qui manque, nommé : pas de vérité terrain de seuil pour ces
séries réelles, pas de split train/test (série complète), pas de pas
déclaré aux appels (dégradation `PAS_NON_DECLARE` rapportée).

## Cas comparés (30) et méthode — même protocole que la veille

Par domaine : ancres (`--n-null 19` sans IID → refus gouverné ;
`--n-null 0` → mesure), axe (sans IID → refus gouverné), cascade
(`--n-boot 20 --n-null 0`), mono (`--n-boot 20`), aiguillage, rang
(`--n-null-rang 0`) = 7 cas × 4 domaines = 28, plus PDAC ancres et
axe avec `--exchangeability iid` = **30 cas**. Les deux côtés ont
été relancés à neuf (60 sorties brutes conservées), pas de cache de
la veille réutilisé pour les valeurs.

Comparaison : diff profond JSON archive vs propre, chemin par
chemin, aucune tolérance numérique. Classes d'écarts attendus
déclarées avant les runs, d'après `RAPPORT_EQUIVALENCE_REEL.md` et
`RAPPORT_FUITES_CANDIDATES.md` :

- **gouvernance** : version*, schema_id, monolithe_sha256,
  contrat_route_effectif, nom de route, intégrité source,
  qualification_gouvernance, temps/mémoire volatils (dont
  `worker_budget.chosen/safe_cap`, volatils selon la mémoire libre,
  comme `memory_cap` la veille) ;
- **zone/pas nouveau** (dev23, propre seulement) ;
- **candidates/fuites** (2.1.0) : masquage anti-bord réel
  *seulement* dans un bloc non évaluable / non retenu
  (`split_idx`, `seuil_pct`, `ci_pct`, distances, effectifs,
  raisons sans nombres révélateurs), champs nouveaux
  `masquage_reel`/`etiquette` des blocs anti-bord, détail
  `resolution`/`resolution_statut` de la qualification (candidate
  résolution stricte), étiquettes candidates
  (`uniformize_not_applied…`, `unresolved_resolution`,
  `NOT_ESTABLISHED_BY_DISTINCT_FILES`, exact4) ;
- **réel** : tout le reste.

Amendement de classification, nommé : au premier diff, les champs
nouveaux `masquage_reel`/`etiquette` et `resolution`/
`resolution_statut` — nommés dans le rapport fuites/candidates mais
absents de la liste initiale du harnais — comptaient comme écarts
« réels » (premier passage 9/30). Ils ont été ajoutés à la classe
candidates/fuites, puis le diff a été relancé sur les sorties
capturées, sans relancer les mesures. Aucune valeur scientifique
n'a été reclassée : hors blocs non évaluables, tout écart de nombre
reste « réel » et il n'y en a aucun.

## Résultat chiffré

- **30/30 équivalences clés, rc identiques 30/30, 0 écart réel.**
- Écarts attendus comptés : **gouvernance 400** (`version` ×94,
  contrat/SHA/schema/version_monolithe(_prive) ×30 chacun,
  `temps_s` ×22, intégrité source ×21×3, `route`/`t_unix` ×8,
  `qualification_gouvernance` ×5, mémoire volatile ×7),
  **zone/pas 46** (`pas_echantillonnage` ×25, `zone_instabilite`
  ×17, `lecture_multi_pas` ×4),
  **candidates/fuites 750** : `masquage_reel` ×162 (102 blocs
  évaluables à `False`, 60 blocs `BORD_NON_EVALUABLE` à `True`),
  masquage réel 60 blocs × 8 champs (`split_idx`, `seuil_pct`,
  distances ×4, effectifs ×2) + `ci_pct` ×6 = **486 valeurs
  numériques passées à `null`** là où l'archive les laissait
  lisibles, `raisons` ×60 réécrites sans nombres révélateurs
  (ex. « groupe haut 59 < minimum 83 » → « groupe haut sous le
  minimum requis »), `resolution`/`resolution_statut` ×21 chacun
  (statut `resolved_or_constant` partout ici, aucun refus nouveau
  sur ces données réelles).
- Aucune étiquette candidate uniformize/DEV-HELD/exact4 déclenchée
  sur ces 30 cas réels : les candidates ne changent aucune lecture
  ici, elles gardent. Le CSV sans compaction ne change rien non
  plus (fichiers propres, aucun trou).
- Durées : total archive 136,8 s, propre 133,0 s ; cas le plus long
  PDAC ancres IID (archive 63,1 s, propre 61,5 s).

## Lectures descriptives identiques des deux côtés

Mêmes nombres que la veille, archive = propre ; ils décrivent, ils
ne concluent rien sur les domaines.

- **Aiguillage** : climat `ambigu`, abstention, pas de point ;
  solaire `bruite_scan` 1793,538 ; finance `bruite_scan` 141,0 ;
  PDAC `bruite_scan` −0,840 sur PROLIF, descriptif. Zone large non
  stable, `point_rapportable_seul = False` partout.
- **Cascade / mono** : sorties complètes identiques (5 seuils,
  anti-bord strict, bootstrap 20) hors masquage réel des zones de
  bord non évaluables, désormais effectif et pas seulement étiqueté.
- **Ancres / rang** : identiques, C7/C8 exercées en réel seulement
  sur PDAC IID ; rang censuré ou non évaluable comme la veille,
  jamais alarme.
- **Axe PDAC (IID déclaré, descriptif)** : mêmes chiffres que la
  veille (LIEN, CASSURE non démontrée, RÉGIME non établi), aucune
  conclusion clinique, registre inchangé.

## Limites nommées

- Équivalence prouvée sur ces 30 cas réels + batteries fuites
  12/12 + candidates 8/8 + autotests 16/16, pas sur toutes les
  données possibles. Paramètres réduits (`--n-boot 20`,
  `--n-null 0/19`) : les défauts pleins ne sont pas retestés ici.
- Axe complet non exercé sur climat/solaire/finance (refus IID
  honnête) ; mono/ancres/rang PDAC sur une seule colonne (`PGC`).
- Les candidates uniformize/DEV-HELD/exact4 et les refus nouveaux
  (collisions de chemins, arguments dupliqués) ne sont pas exercés
  par ces 30 cas : ils relèvent des batteries ciblées du rapport
  fuites/candidates, pas de ce lot.
- Équivalence de logiciel, pas de science : le propre calcule
  comme l'archive et fuit moins, pas que les seuils réels
  signifient un régime. Référence 4, T_log, prédiction non
  démontrés.

## Fichiers

- Harnais reprenable :
  `checkpoints/equivalence_reel_v21/harnais_equivalence_reel_v21.py`
- Sorties brutes : `checkpoints/equivalence_reel_v21/sorties/`
  (60 fichiers JSON : rc, durée, arguments, sortie complète)
- Résumé chiffré, écarts nommés par cas :
  `checkpoints/equivalence_reel_v21/resume_equivalence_reel_v21.json`
- Manifeste : `checkpoints/equivalence_reel_v21/MANIFEST_SHA256.txt`
  (62 entrées, SHA-256 du manifeste
  `55c941afb44607744bfedd80d5d41e958c84e05be86c217d48bf1debf1386510`)
- Rapport : ce fichier, `RAPPORT_EQUIVALENCE_REEL_V21.md`.
  Privé, rien publié.
