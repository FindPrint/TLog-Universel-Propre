# Rapport — trois gardes transversales intégrées (2.12.0)

29 décembre 2026. Privé, rien publié. Sur le mot de
Zackary : tout faire, monolithe universel, agnostique,
cohérent avec la théorie C1-C8 et TLog.

## Verdict

**Trois gardes intégrées proprement, test réservé neuf
tenu, monolithe 2.12.0 livrable.** En simple : un axe au
bord ne peut plus devenir le choix principal en silence,
un score ne sort plus jamais sans la baseline simple à
côté et son gain dehors, et un tableau transversal sans
groupe déclaré ne produit plus de p — abstention nommée.

- Monolithe : `monolith/TLog_Universel_Propre.py`,
  16 553 lignes, version
  `2.12.0-universel-propre-gardes-transversal`,
  SHA-256 `fb90a3ecbf41d1dde6a56d255700eb3637d641ed1db569967535d20e64908ffd`,
  sceau vérifié, `--verify` code 0, `--selftest` 25/25,
  régénération modules identique octet par octet.
- Théorie C1-C8 livrée ensemble, inchangée :
  `TLog_theorie_C1_C8.txt`, SHA-256
  `60717262c14c64d2602cfdd049115ec6e69c47792263891d4896682a55f03809`.
- Archive section 37 intacte `a17b6068…`. Aucun domaine
  codé dans les gardes, aucun 4 figé, qualification avant
  classes, familles un vote en rotation, `verdict_regime`
  toujours None, prédiction NON_DEMONTREE.

## Les trois gardes

1. **Rotation anti-bord** (module 25 +
   `selection_primaire` dans `--rotation`, loupe familles
   un vote, classement maxsep) : un axe
   `BORD_NON_EVALUABLE` n'est jamais primaire, même en
   descriptif bord. Politique déclarée
   `--politique-primaire abstention` (défaut : premier
   bord = aucun primaire) ou `suivant` (premier éligible,
   axes bord écartés nommés). C'est exactement le défaut
   mesuré le 29 déc. : les deux meilleurs axes calibration
   étaient bord, seuil masqué, primaire quand même choisi.
2. **Baseline obligatoire** (route opt-in
   `--evaluation-gardee --enable-evaluation-gardee`) :
   baseline simple déclarée ou refus
   `REFUSE_BASELINE_ABSENTE` code 2. Directions apprises
   sur calibration (bloc 0) seulement, AUC score et AUC
   baseline côte à côte hors échantillon (bloc 1), gain
   comparé au `gain_min` déclaré (défaut 0,03, convention
   d'évaluation nommée, pas constante physique). Score
   jamais seul : `score_jamais_seul: true` dans la sortie.
3. **Qualification transversale** avant mesure : groupe/
   sujet déclaré, groupe à cheval calibration/hors
   échantillon = `REFUSE_FUITE_GROUPE` avant tout gain.
   Nul : permutation des étiquettes intra-groupe hors
   échantillon (composition de chaque groupe préservée),
   statistique moyenne par groupe du gain AUC, p rapporté
   avec sa portée conditionnelle. Sans groupe, ou moins
   de 3 groupes à deux classes, ou n_null=0 : abstention
   nommée, aucun p. Lien théorie : C7 nulls qualifie la
   lecture ; C1-C6 ni moyennées ni mises en chaîne ;
   aucun lien démontré référence 4 ni T_log loi.

Gouvernance : contrat exhaustif nouvelle route, schéma
`tlog-clean-evaluation-gardee-v1`, rotation schéma v3,
autotest `gardes_transversal` ajouté (25e), parse exact,
abréviations refusées comme les autres routes.

## Test réservé neuf (protocoles gelés)

Terrain synthétique groupé neuf, graines neuves, Boston
CHB-MIT et Sienne non recyclés. Protocole v1 gelé avant
runs SHA `34990697…` ; banc A v1 trop faible (premier
bord 2/20, porte de force échouée, garde correcte 20/20)
→ protocole v2 gelé SHA `f3d68e9a…`, construction bord
renforcée, graines neuves, portes inchangées. Erratum
runner nommé (crash sérialisation JSON, relance
déterministe mêmes graines ; équivalence : sceau et
`temps_s` exclus, aucune valeur mesurée différente).

- **Banc A v2** (20 rép., premier bord 17/20) : primaire
  jamais bord 20/20, abstention si premier bord 17/17,
  suivant correct 20/20. Porte tenue.
- **Banc B signal** (40 rép.) : gain tenu 100 %, gain
  médian +0,198, p intra-groupe ≤0,05 dans 100 %.
- **Banc B amplitude** (40 rép., score sans lien,
  baseline porte le signal) : PAS_DE_GAIN 100 %, gain
  médian −0,285. La garde voit ce que Boston/Sienne ont
  montré : l'amplitude seule peut battre le score.
- **Score fort, baseline plus forte** (20 rép.) :
  PAS_DE_GAIN 100 % malgré AUC score médiane 0,726 —
  un beau score seul ne suffit plus.
- **Nul** (60 rép.) : fausses p 6,7 % (4/60), sous la
  porte 15 %.
- **Refus/abstentions** : baseline absente, sans opt-in,
  sans groupe, fuite de groupe — 100 % chacun.
- **Équivalence** rotation 2.11.0 contre 2.12.0, même
  CSV : écart 0 hors champs nouveaux et sceau/temps.

Smoke CLI livrable : évaluation OK gain +0,188 p calculé,
sans baseline refus code 2, sans groupe abstention p.

## Limites nommées

- Banc synthétique : les gardes sont des gardes
  d'instrument, pas une preuve scientifique nouvelle.
  Référence 4, T_log loi, régime et prédiction toujours
  non démontrés.
- Le nul intra-groupe est conditionnel à la composition
  des groupes ; il ne prouve ni régime ni causalité, et
  la moyenne par groupe pondère chaque groupe également
  (choix déclaré dans la sortie).
- Indépendance calibration/hors échantillon déclarée par
  l'appelant ; le code refuse la fuite de groupe visible,
  il ne prouve pas l'indépendance réelle des blocs.
- La sélection primaire lit la loupe familles ; les
  rotations brutes restent rapportées côte à côte, aucun
  consensus imposé entre loupes.
- Rien publié ; publication seulement sur le mot de
  Zackary, après retest, comme toujours.

## Provenance

Checkpoints : `checkpoints/gardes_transversal/`
(protocoles gelés, runners, résultats v1/v2, baseline
2.11.0, candidat = livrable, CSV équivalence/smoke,
verify, selftest, manifeste SHA-256). Code de test hors
monolithe ; seules les gardes d'instrument sont dans le
module `modules_propre/25_gardes_transversal.py`.
