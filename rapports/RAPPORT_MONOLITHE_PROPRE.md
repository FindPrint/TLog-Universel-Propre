# Nouveau monolithe propre — rapport

Date : 2026-12-28. Privé, rien publié.

## Verdict

**Nouveau fichier séparé créé, ancien intact en archive, aucune
commande dormante exposée, rotation unifiée incluse, équivalence
des sorties clés tenue, autotests 14/14, sceau propre vérifié.**

- Nouveau livrable : `monolith/TLog_Universel_Propre.py`
  - version `1.0.0-universel-propre`, schema `tlog-universel-propre-v1`
  - 16 493 lignes, 719 656 octets
  - SHA-256 `2981f3f92f216e9b297d914213a7b85b230b2bbb2bb42648279f121dfa210e28`
  - sceau interne `04854b4297c6baff9565be794d8a004ffa1dad3d15981abf9c652bd85e2a0d56`
    (hash du fichier, digits du sceau mis à zéro)
- Archive intacte nommée : `monolith/TLog_Private_Next_Monolith.py`
  - version `3.13.0-private-gouvernance-section37`
  - 27 445 lignes, 1 124 612 octets
  - SHA-256 inchangé avant/après :
    `a17b6068c162633587f92816f8f61c42cdc0a1a8ca2f563d466aa4e6e5b02b2f`
- Original V3.2.4 intact : `f89401dc…` (parent nommé dans l'archive).

Le nouveau fichier est environ 40 % plus petit : les sections
dormantes 07A, 09 F3, 10 interface historique, 11 multi-axes,
12 loupe, 13 nul périodique, 14 extensions V3.0, 15–19
qualifications dormantes et 26 F3 scores sont exclues
physiquement. Les moteurs 21/22 (cassure v2, IAAFT) sont gardés
comme dépendances prouvées ; leurs anciennes routes ne sont pas
des commandes ici.

## Architecture

Autour des classes, qualification avant mesure :

donnée → qualification unique → C1 confinement,
C2 saturation-rugosité, C3 criticité-transition,
C4 criticité-ralentissement, C5 dynamique-complexité,
C6 chaos, C7 nulls simples, C8 IAAFT seul → lecture
ancres/rang, seuils axe/rotation/cascade/mono, cassure,
aiguillage, hybride explicite seulement, gouvernance.

Théorie C1-C8 embarquée verbatim, SHA-256
`60717262c14c64d2602cfdd049115ec6e69c47792263891d4896682a55f03809`,
route `--theory`.

## Routes canoniques seulement, par métier

| Métier | Routes |
|---|---|
| Lecture | `--qualification`, `--ancres`, `--rang` |
| Seuils | `--axe`, `--rotation`, `--cascade`, `--mono`, `--cassure`, `--aiguillage` |
| Nulls | dans `--ancres` (C7/C8 si `--n-null > 0`) et `--rang` |
| Hybride explicite | `--hybride --enable-hybride` seulement |
| Gouvernance | `--protocole`, `--verify`, `--capabilities`, `--selftest`, `--theory`, `--doctor` |

16 routes canoniques au total. Chaque route de données a un
contrat exhaustif section 37 repris sous nom propre : arguments
exacts, aucune abréviation argparse (`--inp` refusé, code 2),
défauts effectifs, types de nuls internes, ordre `undeclared`
par défaut, échangeabilité IID exigée pour tout nul permutation
effectif, schema_id et version portés par chaque sortie,
provenance des calibrations incluse.

Correspondance vers l'archive documentée dans `--capabilities`
(ex. `--private-next` → `--axe`), **pas des commandes** :
toute ancienne route appelée ici reçoit un refus nommé code 2.
Exclues nommées : ancres legacy C1-C5, C1-C7, calibrees, C5
autonome, cassure v3, F3 scores, garde-m autonome, verify-legacy,
`--f3`, `--blackbox`, `--loupe`, `--multiaxis`,
`--periodic-exploratory`, S55/S57, qualified-*, prospective,
modes natifs voie1/voie2/nuage/axe.

Hybride : aucune dormance. Sans `--enable-hybride`, statut
`NON_ACTIVE_EXPLICITE_REQUIS`, code 2, non certifié, jamais
diagnostic, décision humaine obligatoire.

## Rotation unifiée `--rotation`

Nouvelle section 38. Axe cible `--control` requis, flux = toutes
les autres colonnes. Trois loupes côte à côte, jamais moyennées :

1. **Rotations brutes** : chaque colonne contrôle à tour de rôle,
   les autres flux analysés, contrôle jamais analysé dans son
   run, nul permutation, FDR Benjamini-Hochberg `q_bh_fdr`.
2. **Rotations de familles** : flux dérivés regroupés, un vote
   par famille, même rotation sur la table des familles.
3. **Cascades mono** : chaque flux seul le long de l'axe cible,
   cascade individuelle 5 seuils + bootstrap.

Plus aiguillage bruit sur l'axe cible, qualification d'abord,
anti-bord strict sur chaque seuil rapporté (seuil masqué si bord,
sauf `--descriptive-bord` étiqueté). `qui_mene_qui_suit` donne
l'ordre d'arrivée des seuils centraux évaluables par loupe mono
et familles, et les top flux de la loupe brute sur l'axe cible.
Aucun consensus exigé, aucun verdict de régime, prédiction
non démontrée. Sans `--exchangeability iid`, la permutation
effective par défaut (`--n-null 39`) est refusée code 2 ;
`--n-null 0` lit sans nul.

Exemple synthétique (`checkpoints/monolithe_propre/exemple.csv`,
marche tot à 0,40, tard à 0,65) : statut LECTURE, ordre mono
tot/m/m2 à 40,0 % mènent, tard à 65,0 % suit dernier,
aiguillage `bruite_scan`. Sortie complète :
`checkpoints/monolithe_propre/exemple_rotation.json`.

## Preuves

- `--verify` : code 0, `PROPRE_VERIFIE`, sceau vérifié, routes
  canoniques exactes, contrats exhaustifs, théorie vérifiée.
- `--selftest` : code 0, **14/14** (rotation, qualification,
  ancres C1-C8, rang, axe, cascade v62, mono, cassure v4,
  aiguillage, hybride, anti-bord, garde m, verify, aucune
  commande dormante). Logiciel seulement.
- Équivalence ancien/nouveau sur le même CSV synthétique,
  sorties clés identiques hors gouvernance (version, schema,
  SHA, contrat), champs volatils (temps, mémoire, horodatage)
  et détail d'intégrité source (le nouveau sceau propre remplace
  l'avertissement d'ancien sceau) :
  ancres, mono, aiguillage, axe, cascade, rang = **6/6 identiques**.
  Rang : code 2 des deux côtés, anti-bord, comportement conservé.
  Détail : `checkpoints/monolithe_propre/equivalence.json`.
- Refus dormants testés code 2 : `--private-next`, `--f3`,
  `--blackbox`, `--loupe`, `--multiaxis`, `--s55-axis`, `--mode`.
- Régénération : `checkpoints/monolithe_propre/build_universel_propre.py`
  assemble les parties prouvées de `modules/` + section 38
  (`checkpoints/monolithe_propre/section38_universel_propre.py`),
  vérifie le SHA d'archive avant écriture, recalcule le sceau.
  L'archive n'est jamais écrite par le générateur.

## Limites nommées

- Propre veut dire interface propre : le code des moteurs 21/22
  et du noyau 01–08 reste présent comme dépendances prouvées,
  sans commande exposée. Ce n'est pas une réécriture des moteurs.
- L'équivalence est prouvée sur un CSV synthétique et les
  autotests, pas sur toutes les données possibles.
- Référence 4, T_log, régime physique et prédiction toujours
  non démontrés, écrit dans les sorties. Aucune conclusion
  clinique. Hybride non certifié.
- Toute édition future passe par la section 38 ou les parties
  `modules/`, puis régénération et nouveau sceau ; ne pas éditer
  le livrable à la main sans régénérer.
