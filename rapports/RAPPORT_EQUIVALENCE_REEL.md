# Chantier 2 — équivalence archive vs propre sur domaines réels (28 déc. 2026)

## Verdict d'abord

**Équivalence des sorties clés tenue sur données réelles : 30/30 cas,
codes de retour identiques 30/30, 0 écart réel. Les seuls écarts sont
nommés et attendus : gouvernance (version, schéma, SHA, contrat,
nom de route, intégrité source, temps/mémoire volatils) et les champs
nouveaux zone/pas du propre (dev23). Aucun monolithe modifié
(SHA avant = après), privé, rien publié.**

En langage simple : sur le climat, le solaire, la finance et le PDAC
descriptif, le nouveau monolithe propre donne exactement les mêmes
nombres que l'archive — ancres, axe, cascade, mono, aiguillage, rang —
flottants JSON identiques, sans tolérance. Ce qu'il ajoute, il
l'ajoute à côté : la zone d'instabilité (large et non stable partout
ici, point jamais rapportable seul), le pas d'échantillonnage non
déclaré dit comme dégradation, et la lecture multi-pas de
l'aiguillage. Ce que ça ne dit pas : aucune conclusion climatique,
solaire, financière ou clinique ; référence 4, T_log, régime et
prédiction toujours non démontrés, `verdict_regime = None` partout.

## Monolithes comparés (intacts)

| | Archive | Propre |
|---|---|---|
| Fichier | `monolith/TLog_Private_Next_Monolith.py` | `monolith/TLog_Universel_Propre.py` |
| Version | `3.13.0-private-gouvernance-section37` | `2.0.0-universel-propre-reecrit` |
| Lignes | 27 445 | 9 354 |
| SHA-256 avant et après | `a17b6068c162633587f92816f8f61c42cdc0a1a8ca2f563d466aa4e6e5b02b2f` | `091e5bf72ae7b3f4d43c9297db28261083da59dfd69a00d990568e7517051ef1` |

Correspondance de routes (documentée dans `--capabilities` du propre,
pas des commandes) : `--private-ancres-c1c8` → `--ancres`,
`--private-next` → `--axe`, `--private-v62` → `--cascade`,
`--private-mono-feature` → `--mono`, `--private-aiguillage` →
`--aiguillage`, `--private-rang` → `--rang`.

## Données réelles et provenance (aucun retéléchargement)

1. **Climat** — NOAA GML, CO2 mensuel Mauna Loa, récupéré 2026-12-27
   (dev12, `checkpoints/dev12/data/climat_provenance.json`, source
   https://gml.noaa.gov/webdata/ccgg/trends/co2/co2_mm_mlo.csv, brut
   SHA-256 `6b9fb4b2…a52a6`, usage libre avec crédit NOAA GML/INSTAAR).
   Entrée `climat_t_valeur.csv`, n = 825, t = date décimale
   1958,2027–2026,875, valeur = ppm mensuel, SHA-256
   `82d6a67cb727424102cf94e6f26af69400051f00f80935e777f20b8a592a4ab1`.
   Mesure instrumentale/observatoire.
2. **Solaire** — WDC-SILSO, Observatoire royal de Belgique, nombre de
   taches mensuel moyen V2.0, téléchargé 2026-12-27 (dev12,
   `PROVENANCE_SOLAIRE.json`,
   https://www.sidc.be/SILSO/DATA/SN_m_tot_V2.0.csv, brut SHA-256
   `89f7a2e6…c1e79`, CC BY-NC déclarée). Entrée `solaire.csv`,
   n = 3 335, t = 1749,042–2026,873, SHA-256
   `3e5f4964ddbef70f2cd32e54a0d6d2cd908976d98505bd88ddc70204a045faf1`.
   Mesure d'observatoire, sans unité.
3. **Finance** — FRED (Federal Reserve Bank of St. Louis, source H.15),
   DGS10 rendement Treasury 10 ans, hebdomadaire (dernière observation
   par semaine ISO, 2000+), téléchargé 2026-12-27 (dev12,
   `finance_provenance.json`, brut SHA-256 `d9484ed2…89e4`, attribution
   FRED, aucune recommandation financière). Entrée
   `finance_t_valeur.csv`, n = 1 408, t = index entier 0–1407,
   valeur = %, SHA-256
   `f2df92e6c0113dddb4bb9fef30f88cbfe0b93f6f3bcf0c241ef9f4c5d4a95457`.
4. **PDAC — descriptif seulement, aucune conclusion clinique.**
   `~/workspace/tlog-archive-retest-2026-12-27/data/pdac_tcga_prolif.csv`,
   SHA-256 `f450113c0b70b8a168d2d311de0ec952249fdd6ac2aa1208bf113b36a5e320a5`,
   n = 178 tumeurs TCGA-PAAD (Broad GDAC Firehose stddata 2016-01-28,
   expression RSEM normalisée, résidus v4 corrigés de la pureté, selon
   le rapport du retest 2026-12-27, repris par dev21), contrôle
   `PROLIF` (axe externe, pas un temps ; pseudo-temps invalidé),
   12 flux gènes, colonne mono/ancres/rang = `PGC`. Registre PDAC
   inchangé par ce chantier.

Ce qui manque, nommé : pas de vérité terrain de seuil pour ces séries
réelles (aucune exactitude prononcée), pas de split train/test ici
(l'équivalence porte sur la série complète), pas de pas déclaré aux
appels (dégradation `PAS_NON_DECLARE` rapportée, voir ci-dessous).

## Cas comparés (30) et méthode

Par domaine : ancres (avec nuls `--n-null 19` sans déclaration IID →
refus gouverné ; et `--n-null 0` → mesure), axe (sans IID → refus
gouverné), cascade (`--n-boot 20 --n-null 0`), mono (`--n-boot 20`),
aiguillage, rang (`--n-null-rang 0`) = 7 cas × 4 domaines = 28,
plus PDAC ancres et axe avec `--exchangeability iid` (tumeurs
échangeables, déclaration honnête, dev21) = **30 cas**.

Pourquoi les refus font partie du test : depuis la gouvernance
section 37, tout nul permutation effectif exige une déclaration
d'échangeabilité IID. Pour les séries temporelles climat/solaire/
finance, déclarer IID serait faux ; l'appel honnête est donc le refus
`NON_QUALIFIE` rc 2, identique des deux côtés, raison mot pour mot.
Conséquence nommée : le moteur axe complet (LIEN/CASSURE) n'est
exercé en réel que sur PDAC ; sur les trois séries temporelles, les
seuils réels sont exercés par cascade, mono et aiguillage, et les
ancres par `--n-null 0`.

Comparaison : diff profond JSON archive vs propre, chemin par chemin.
Écarts classés avant lecture des valeurs : **gouvernance** (version*,
schema_id, monolithe_sha256, contrat_route_effectif, nom de route,
détail/ok d'intégrité source, qualification_gouvernance, temps_s,
t_unix, mémoire disponible, `worker_budget.memory_cap` volatil selon
la mémoire libre), **zone/pas nouveau** (champs propres dev23 absents
de l'archive), **réel** (tout le reste). Aucune tolérance numérique :
égalité exacte des flottants sérialisés exigée.

## Résultat chiffré

- **30/30 équivalences clés, rc identiques 30/30, 0 écart réel.**
- Écarts attendus comptés : gouvernance — `version` ×94 (champs
  imbriqués inclus), `contrat_route_effectif`/`monolithe_sha256`/
  `schema_id`/`version_monolithe(_prive)` ×30 chacun, `temps_s` ×22,
  intégrité source (`avertissements`/`detail`/`ok`) ×21, `route` ×8
  (refus nommés sous le nom propre de la route), `t_unix` ×8,
  `qualification_gouvernance` ×5, mémoire volatile ×7 au total.
- Zone/pas nouveaux, propre seulement : `pas_echantillonnage` ×25,
  `zone_instabilite` ×17, `lecture_multi_pas` ×4 — exactement les
  routes seuils/qualification annoncées, aucun champ scientifique
  ancien déplacé ni masqué.
- Durées : cas le plus long PDAC ancres IID (archive 96,5 s,
  propre 70,1 s) ; sur les routes seuils, le propre paie la zone
  (+0,1 à +3,6 s par cas ici, ex. axe PDAC 10,4 → 13,9 s), coût
  nommé dev23 (détail par cas au résumé JSON).

## Lectures descriptives identiques des deux côtés (propre cité)

Ces nombres sont les sorties communes archive = propre ; ils
décrivent, ils ne concluent rien sur les domaines.

- **Ancres** (tension C1–C6, `--n-null 0`, C7/C8 = None sans nul) :
  climat C4 4,94 / C2 1,24 / C3 1,10 ; solaire C5 5,38 / C4 2,93 /
  C3 1,80 ; finance C4 4,90 / C5 3,34 / C3 1,79 ; PDAC (PGC) C5 5,73 /
  C3 1,25 / C2 1,10. Jamais moyennées, aucune alerte seuil 4 lue ici.
- **Aiguillage + zone/pas (nouveau)** : climat `ambigu`, abstention,
  pas de point, zone `ZONE_LARGE_NON_STABLE`, multi-pas
  `SENSIBLE_AU_PAS` ; solaire `bruite_scan` 1793,538, zone large,
  `STABLE_AU_PAS` (écart max d'estimation 51,0 pts entre facteurs) ;
  finance `bruite_scan` 141,0, zone large, `STABLE_AU_PAS`
  (19,1 pts) ; PDAC `bruite_scan` −0,840 sur PROLIF, zone large,
  `STABLE_AU_PAS` (15,9 pts). Partout : `point_rapportable_seul =
  False`, abstention de rapport du point, pas non déclaré dit.
  Cohérent avec dev22/dev23 (zones réelles 46–59 pts) : le point de
  scan réel ne se rapporte pas seul.
- **Cascade / mono** : sorties complètes identiques (5 seuils,
  anti-bord strict, bootstrap 20) ; les seuils de bord non évaluables
  restent masqués des deux côtés (ex. finance bord bas groupe 10 <
  minimum 141 ; PDAC central groupe bas 15 < minimum, descriptif).
- **Rang** : climat et solaire `RANG_CENSURE_SATURE` score 0,0
  (censure anti-bord, pas une alarme), finance score 67,1 bande
  [50,80), PDAC `BORD_NON_EVALUABLE` rc 2 des deux côtés. Score de
  rang, jamais alarme, jamais moyenné par classe.
- **Axe PDAC (IID déclaré, descriptif)** : LIEN décision `LIEN`,
  maxsep 0,859, seuil PROLIF −0,873, p permutation 0,00498 ;
  CASSURE `PAS_DE_CASSURE_DEMONTREE` (ΔBIC −76,8, p résidus 0,84) ;
  RÉGIME non établi. Association descriptive seulement, aucune
  conclusion clinique, registre inchangé — mêmes chiffres que le
  checkpoint historique `private_next_pdac.json`.

## Limites nommées

- Équivalence prouvée sur ces 30 cas réels + les 36 cas dev24 +
  autotests, pas sur toutes les données possibles. Paramètres
  réduits pour le lot (`--n-boot 20`, `--n-null 0/19`) : les défauts
  pleins (bootstrap, nuls) ne sont pas retestés ici en réel.
- Axe complet non exercé sur climat/solaire/finance (refus IID
  honnête, voir méthode) ; ancres avec nuls C7/C8 exercées en réel
  seulement sur PDAC IID.
- Mono/ancres/rang PDAC sur une seule colonne (`PGC`) ; cascade et
  aiguillage PDAC sur les 12 flux.
- Le pas n'a pas été déclaré aux appels : `PAS_NON_DECLARE` partout,
  comme les anciens appels — c'est l'équivalence qui est testée, pas
  une nouvelle lecture au pas déclaré.
- Équivalence de logiciel, pas de science : elle dit que le propre
  calcule comme l'archive, pas que les seuils réels signifient un
  régime. Référence 4, T_log, prédiction non démontrés.

## Fichiers

- Harnais reprenable (ne réécrit jamais un monolithe, saute les
  sorties déjà capturées) :
  `checkpoints/equivalence_reel/harnais_equivalence_reel.py`
- Sorties brutes des deux côtés : `checkpoints/equivalence_reel/sorties/`
  (60 fichiers JSON : rc, durée, arguments, sortie complète)
- Résumé chiffré avec écarts nommés par cas :
  `checkpoints/equivalence_reel/resume_equivalence_reel.json`
- Manifeste : `checkpoints/equivalence_reel/MANIFEST_SHA256.txt`
- Rapport : ce fichier, `RAPPORT_EQUIVALENCE_REEL.md`. Privé, rien publié.
