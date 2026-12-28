# Dev24 — réécriture propre des moteurs (28 déc. 2026)

## Verdict d'abord

**Réécriture terminée et équivalence tenue : le livrable passe de
17 174 à 9 354 lignes (−45,5 %), version
`2.0.0-universel-propre-reecrit`, `--verify` rc 0
`PROPRE_VERIFIE`, `--selftest` 15/15, sorties identiques à la
baseline 1.1.0 sur 35/36 cas hors gouvernance (le 36e,
`--capabilities`, ne diffère que par 3 étiquettes de modes de
nuls renommées, nommées ci-dessous), codes de retour identiques
36/36, privé, rien publié, archive intacte.**

En langage simple : l'intérieur n'est plus l'historique empilé.
Il ne reste que les moteurs que les routes canoniques appellent
réellement, regroupés par métier autour des classes C1-C8, avec
des noms actuels, une seule version, un seul wrapper de contrat,
un seul wrapper zone/pas, et une source modulaire
(`modules_propre/`) qui régénère le fichier unique à l'octet près.
Aucune formule, aucun paramètre, aucune graine, aucun ordre RNG
n'a changé : c'est prouvé par l'équivalence exacte des sorties,
flottants JSON inclus, sur synthétique et réel.

Ce que ça ne dit pas : référence 4, T_log, régime et prédiction
toujours non démontrés, `verdict_regime = None`, alarme `None`,
hybride non certifié jamais diagnostic. Réécrire le code ne
démontre aucune science de plus.

## Avant / après chiffré

| | Avant 1.1.0 | Après 2.0.0 |
|---|---|---|
| Fichier | `monolith/TLog_Universel_Propre.py` | même chemin |
| Lignes | 17 174 | 9 354 (−7 820) |
| Octets | 749 379 | 422 480 (−326 899) |
| SHA-256 | `b84e016960974a8b84c59c9ce9657bbadacaa0f08f6c28665ce19c27d4c7fa11` | `091e5bf72ae7b3f4d43c9297db28261083da59dfd69a00d990568e7517051ef1` |
| Version | `1.1.0-universel-propre-zone-pas` | `2.0.0-universel-propre-reecrit` |
| Schéma global | `tlog-universel-propre-v2` | `tlog-universel-propre-v3` |
| Sceau | `d942b477…` | `69d819e631cc219cf82f7f485c507fa0b29686663d4a6c913d577bfd233f3627` |
| Définitions haut niveau | 314 (dont 8 noms dupliqués) | 213, aucun doublon |
| Théorie C1-C8 | SHA `60717262…f03809` | inchangée, même SHA, verbatim |

Archive jamais modifiée, vérifiée avant et après :
`monolith/TLog_Private_Next_Monolith.py`, 27 445 lignes, SHA-256
`a17b6068c162633587f92816f8f61c42cdc0a1a8ca2f563d466aa4e6e5b02b2f`.
Copie avant conservée :
`checkpoints/dev24_reecriture/TLog_Universel_Propre_avant_1.1.0.py`
(même SHA que l'avant ci-dessus).

## Inventaire et méthode

Atteignabilité statique versionnée
(`checkpoints/dev24_reecriture/analyse_atteignabilite.py`,
résultats `atteignabilite.json`) : chaque définition de haut
niveau est une version ; une référence dans un corps se résout
vers la version finale (liaison globale à l'appel), une référence
au niveau module vers la version courante à cet endroit (captures
comme l'ancien moteur aiguillage sous la surcouche zone/pas) ;
portées locales suivies. Racines : `main` final + initialisation
finale (contrats canoniques, zone/pas). Les enregistrements de
routes privées antérieurs, écrasés par la table canonique, sont
morts par construction.

Résultat : **470 versions, 327 vivantes, 143 mortes, 5 324 lignes
de définitions mortes**. Mortes par ancienne section : théorie/
contrats 21, qualification observation 02A 17 (entière), voies/
triangulation 05 11 (entière), interface historique 08 11,
gouvernance 36 11, numérique 10, préambule/sceaux anciens 9,
nuls anciens 04 8 (sauf IAAFT), axe 8, cassure v3/ancres
calibrées 22 8 (entière sauf surrogat IAAFT), contrats 37 6,
estimateurs 5, ancres legacy 21 4, C5 autonome 23 4, ancres
C1-C7 route 27 3, routes propres 38 3 (versions écrasées),
garde-m route 1, hybride 1, anti-bord rang v1 1.

Baseline capturée **avant** modification
(`checkpoints/dev24_reecriture/baseline/`, harnais
`harnais_equivalence.py`) : 36 cas — qualification (avec/sans
pas), ancres (avec/sans nulls C7/C8), rang, axe, rotation,
cascade, mono, cassure, aiguillage, protocole, hybride
synthétique sans activation (rc 2) et actif, verify,
capabilities, theory, doctor, aiguillage réel dev22 NIST
(thermocouples, pas 1 °C) et réel dev12 climat (CO2), refus
abréviation/NaN/doublons/pas incomplet, refus de 12 anciennes
routes. Provenance des réels : reprise dev22/dev12, fichiers
`checkpoints/dev22/1_lisse/data/thermocouples_nist.csv` et
`checkpoints/dev12/data/climat_t_valeur.csv`, inchangés.

Ordre de réécriture par risque croissant, équivalence à chaque
pas : (1) inventaire + baseline ; (2) extraction des vivants et
renommage, candidat comparé à la baseline ; (3) gouvernance
littérale et routes réécrites, candidat comparé ; (4) docstrings
et derniers renommages, candidat final comparé + autotest ;
(5) remplacement du livrable seulement après équivalence
complète, régénération `--check` identique, autotest du livrable.
Un écart réel a été attrapé par le harnais au pas (4) : une
référence héritée `_load_table` restée dans le wrapper gouvernance
écrit à la main (routes en rc 2 `NameError`) ; corrigée en
`charger_tableau`, équivalence relancée en entier. Aucun écart
inexpliqué subsiste.

## Modules réécrits, un par un

Source : `modules_propre/` (18 parties + `build_propre.py` +
README). Le livrable est leur concaténation dans l'ordre, sceau
recalculé ; `--check` prouve la régénération identique octet par
octet. Équivalence ci-dessous : la même comparaison 35/36 +
autotest 15/15 couvre chaque module par ses routes ; aucun module
n'a été accepté sur la seule lecture.

| Module | Lignes | Contenu réécrit |
|---|---:|---|
| `00_entete.py` | 70 | version unique, schéma, sceau, imports seuls utilisés |
| `01_theorie.py` | 11 | théorie C1-C8 verbatim (1 ligne longue d'origine), classes |
| `02_numerique.py` | 213 | fini/JSON, résolution, zscore, plongement, BH |
| `03_estimateurs.py` | 1 283 | champs C2 rugosité, C3 transition, C5 complexité, C6 chaos ; registre par groupe nommé par rôle actuel |
| `04_nulls.py` | 81 | C7 nulls simples, C8 IAAFT, rang contre nul |
| `05_axe.py` | 1 821 | scan maxsep/local, moments fusionnables, hygiène, verdict permutation, chargement |
| `06_familles_cassure.py` | 630 | familles un vote, trois verdicts, cassure étape 1 + deux étages |
| `07_qualification.py` | 262 | qualification unique, intégrité source sur le nouveau sceau |
| `08_classes_ancres.py` | 668 | C1 confinement, C4 ralentissement, ancres C1-C8 directes (plus d'étage C1-C7 ni de théorie intermédiaire), garde m |
| `09_cascade_mono.py` | 917 | cascade cinq seuils, bootstrap, walk-forward, CSD, témoins, mono-colonne |
| `10_rang.py` | 686 | rang par classe, anti-bord rang censuré (version finale seule) |
| `11_anti_bord_grille.py` | 408 | anti-bord strict, grille raffinée, protocole événement |
| `12_aiguillage.py` | 186 | moteur aiguillage, abstention, familles un vote |
| `13_hybride.py` | 548 | hybride explicite, statut final direct sans étiquette intermédiaire |
| `14_rotation.py` | 243 | rotation unifiée, qui mène / qui suit |
| `15_zone_pas.py` | 591 | zone 22 fenêtres, plancher 5,0 pts, pas déclaré, multi-pas — fonctionnel identique dev23 |
| `16_gouvernance.py` | 451 | contrats littéraux finaux, parse exact, nuls effectifs (modes canoniques seuls), colonne, refus, wrapper unique, émission protégée |
| `17_routes.py` | 285 | routes par métier, correspondance archive, verify/capabilities/selftest/main uniques |

Renommages systématiques par tokens (chaînes de sortie intactes) :
`pn_*`, `_pn_*`, `PN_*`, `v25_*`, `s46_*`, `s61_*`, `V30_*`,
`CLEAN_*`, `_zp_*`, versions de moteurs multiples → noms de
métier (`route_axe`, `cassure_deux_etages`, `ancres_c1_c8`,
`cascade_seuils`, `aiguillage_moteur`/`aiguillage`,
`envelopper_contrat`, `charger_tableau`, `emettre`…), une seule
constante `VERSION`, docstring courte sur les 213 définitions
(66 ajoutées, 0 manquante au final), aucun doublon de définition,
aucune définition ni constante jamais référencée dans le final.

Gouvernance réécrite, pas recopiée : contrats finaux en littéral
(plus de construction par copie des anciens contrats privés ni de
mutation zone/pas après coup), modes de nuls canoniques seuls
(les modes c5/f3/c1c7/garde-m morts ont disparu), branches
mortes du wrapper retirées (validation référence rang et
exception colonne cascade qui ne pouvaient plus se déclencher
sous les noms canoniques — comportement prouvé inchangé par
l'équivalence), verify/capabilities uniques fusionnant l'ancien
étage zone/pas (`modules_presents` remplace `sections_presentes`).

## Équivalence chiffrée

Comparaison exacte hors champs volatils/gouvernance nommés
(version*, schéma, SHA, sceau, contrat effectif, temps, mémoire,
`modules_presents`/`sections_presentes`, détail d'intégrité) :

- **35/36 cas identiques**, codes de retour identiques 36/36,
  flottants sérialisés identiques (aucune tolérance nécessaire :
  aucun réordonnancement flottant, formules et ordre RNG intacts).
- Seul écart : `--capabilities`, 3 étiquettes de modes de nuls
  renommées (`c1c8` → `ancres_c1_c8`, `next_interne` →
  `axe_interne`, `v62` → `cascade`). Écarts de gouvernance assumés
  hors comparaison : version 2.0.0 partout (y compris champs
  `version_moteur`/`version_monolithe` renommés depuis
  `version_route_originale`/`version_monolithe_prive`), schéma
  global v3, SHA/sceau, `modules_presents`, étiquettes schéma
  hybride (« supervise explicite ») et cassure (« deux étages
  spline/IAAFT »), clés d'autotests renommées, message d'erreur
  garde m renommé.
- `--selftest` : 15/15 avant, 15/15 candidat, 15/15 livrable
  (rotation, qualification, ancres C1-C8, rang, axe, cascade,
  mono, cassure, aiguillage, hybride, anti-bord, garde m,
  zone/pas, verify, aucune commande dormante).
- Contrats conservés et testés par baseline + autotest : schéma
  par route inchangé (v1/v2 selon route), provenance des
  calibrations inchangée, anti-bord strict, garde m, familles un
  vote, abstention aiguillage, rang censuré, qualification avant
  mesure, NaN et doublons refusés rc 2, abréviations refusées
  rc 2, anciennes routes refusées rc 2 (12 testées), hybride sans
  `--enable-hybride` rc 2 `NON_ACTIVE_EXPLICITE_REQUIS`, pas
  incomplet rc 2, zone/pas dev23 inchangés (NIST et climat
  identiques à la baseline, zone et multi-pas inclus).

## Ce qui reste, nommé honnêtement

- Les corps de formules sont repris avec renommage, regroupement
  et docstrings, **pas réimplémentés ligne à ligne** : réécrire
  chaque formule à la main aurait risqué l'équivalence sans gain
  scientifique. Ce qui est réécrit : sélection des vivants,
  noms, architecture en modules, gouvernance, routes, verify,
  ancres directes C1-C8, statuts hybride. Ce qui est conservé tel
  quel : l'arithmétique, dans le même ordre.
- Clés et étiquettes de sortie héritées conservées pour
  l'équivalence du contrat de sortie, nommées : `walk_forward_v62`,
  `bootstrap_axe_v62`, événements `v62_start`/`v62_done`,
  `s61_numeric_contract`, `legacy_value`, `version_private_next`
  (valeur = version unique), `family: private_qualification`,
  `anciens_contrats_dormants`, statut poids domaine
  `DORMANT_NON_ACTIF_sans_revalidation`, `lieu_logique: avant
  C1-C5`. Les changer serait un changement de contrat de sortie,
  pas de code interne ; à décider séparément si Zackary le veut.
- Provenances `devXX` conservées dans calibrations, docstrings et
  zone (provenance nommée, règle permanente) ; correspondance et
  commandes exclues de l'archive conservées dans
  `--capabilities` (documentation, pas des commandes) ; théorie
  verbatim en une ligne longue, comme l'original embarqué.
- Noms de méthodes en anglais conservés quand ce sont des noms
  d'estimateurs (`higuchi_fd`, `sample_entropy`…) : ce sont les
  noms des méthodes, pas de l'historique interne.
- Équivalence prouvée sur 36 cas + autotests, pas sur toutes les
  données possibles. Les branches d'erreur rarement prises sont
  conservées par construction (même code renommé), pas toutes
  exercées.

## Fichiers

- Livrable : `monolith/TLog_Universel_Propre.py` (9 354 lignes,
  SHA ci-dessus, sceau vérifié).
- Source modulaire : `modules_propre/` (18 parties,
  `build_propre.py`, README) ; régénération prouvée `--check`.
- Chantier : `checkpoints/dev24_reecriture/` — copie avant,
  baseline 36 cas, harnais, analyse d'atteignabilité, script de
  réécriture `reecrire.py`, candidat et ses sorties, équivalence,
  verify/selftest finaux, `MANIFEST_SHA256.txt`.
- Rapport : ce fichier, `RAPPORT_REECRITURE.md`. Privé, rien publié.
