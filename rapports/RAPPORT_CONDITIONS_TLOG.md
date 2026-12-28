# Conditions T_log — rapport, 28 décembre 2026
# Privé, rien publié, protocole gelé avant runs de campagne

## Verdict d'abord

**Tenu et intégré.** Le monolithe propre déclare maintenant les
conditions de T_log avant de le calculer : opérateur/interaction,
axe dimension d'espace D, multi-échelles b, observable — ou, hors
conditions d'opérateur, calibration externe apprise sur un jeu A
et testée sur un jeu B distinct. Sans conditions et sans
calibration : refus nommé, aucune valeur T_log. Aucun domaine
codé, aucune référence figée : 4 ne sort que d'un opérateur
d'ordre 4 déclaré ou d'une calibration. Critères gelés C1–C10
tenus. Référence 4 universelle, régime et prédiction restent
non démontrés.

En langage simple : avant, la formule pouvait être lue partout,
avec un 4 posé d'avance. Maintenant l'instrument demande d'abord
« quelle interaction, quel axe de dimension, quelles échelles ? »
Si on ne peut pas répondre, il demande une calibration apprise
ailleurs et testée sur des données jamais vues. Si on ne peut
répondre ni l'un ni l'autre, il refuse. Et quand les conditions
sont déclarées, il vérifie que le flot suit vraiment la forme
annoncée, leurres compris.

## Livrable

- Monolithe : `monolith/TLog_Universel_Propre.py`, version
  `2.6.0-universel-propre-conditions-tlog`, schéma
  `tlog-universel-propre-v6`, 12 719 lignes, SHA-256
  `20a125c37ffb2062e934e25d67558a2501e92833663881d582406ca360116d3c`,
  sceau `8719ea8c…` vérifié, `--verify` code 0
  `PROPRE_VERIFIE`, 19 routes canoniques.
- Nouveau module source : `modules_propre/20_conditions_tlog.py`,
  route canonique opt-in `--tlog-conditions` (contrat gouvernance
  exhaustif, autotest anti-décalage inclus). Régénération depuis
  `modules_propre/` identique octet par octet (`--check`).
- Archive intacte : SHA-256 `a17b6068…b02b2f` inchangé.
- `--selftest` : 20/20 (nouvel autotest `conditions_tlog` inclus).

## Construction

Qualification déclarée dans le protocole préenregistré JSON
(domaine nommé par l'appelant, jamais par le moteur) :

- `colonnes` : `dimension_espace` (axe D), `echelle_b`
  (multi-échelles), `observable` u>0, `condition` optionnelle
  (intercept par trajectoire), `serie` optionnelle.
- `operateur` : type `puissance` d'ordre p avec provenance →
  R=2p/(p−2), s=(p−2)/2 ; ou `reference` et `pente_s` déclarées
  avec provenance. Sans provenance, l'opérateur ne compte pas.
- Modèle de flot : ln u = c_condition + s·(R−D)·ln b, correction
  non linéaire optionnelle du/dlnb = s(R−D)u − a·u² (a ajusté).
- Tension rapportée par D seulement si tenu :
  s·(D−R)·ln(b_max/b_min), signe saturation/transition/divergence,
  aucun verdict de régime, aucune moyenne entre classes.
- Calibration externe : provenance, domaine de validité, SHA du
  jeu A d'apprentissage distinct du SHA du jeu B testé requis ;
  référence et pente apprises sur A, jamais réajustées sur B
  pour le verdict (l'ajustement libre sur B sert de garde-fou).
- Refus `REFUSE_CONDITIONS_ABSENTES` code 2, tension null, si
  conditions du mécanisme incomplètes ET calibration
  absente/invalide, ou axe/échelles insuffisants (D distinctes
  < 3, b distinctes < 4, span ln b < 1 par défaut du protocole).
- Garde m : série déclarée → `alerte_seuil4_gardee` obligatoire,
  artefact m ou non testable bloque en `TLOG_NON_DEMONTRE`.
  Sans série, d n'est pas estimé par reconstruction : garde m
  `NON_APPLICABLE_OBSERVABLE_FLOT_DECLARE`, nommée, pas
  contournée en silence.
- Garde-fous anti-leurre (S80-D) : pente s libre sous plancher =
  référence non identifiable (R rapporté null) ; R et s libres
  comparés à la référence déclarée/calibrée à tolérance du
  protocole ; RMSE libre bornée contre pentes libres par D ;
  RMSE référence fixée bornée contre libre. IC95 de R par
  jackknife sur conditions (linéaire).

## Campagne gelée — résultats

Protocole : `checkpoints/conditions_tlog/PROTOCOLE_GELE.md`,
SHA-256 `c705524c…`, écrit et haché avant les runs. Données
simulées seulement (échantillons hypothétiques, aucune donnée
réelle) : D ∈ {2,3,3.5,4,4.5,5}, u0 ∈ {0.05,0.2,0.8},
b ∈ {1,2,4,8,16,24,32,48}, bruit log-normal σ=0,05, graines
A et B distinctes. Reproduction :
`python3 checkpoints/conditions_tlog/campagne.py`.

| Cas | Statut | R libre | s libre | a libre |
|---|---|---|---|---|
| C1 quartique ordre 4 | CONDITIONS_TENUES_MECANISME | 4,0022 | 1,0025 | — |
| C2 sextique ordre 6 | CONDITIONS_TENUES_MECANISME | 3,0001 | 1,9971 | — |
| C3 leurre référence 2,5 | CONDITIONS_TENUES_MECANISME | 2,4896 | 0,9966 | — |
| C4 quartique non linéaire a=1 | CONDITIONS_TENUES_MECANISME | 4,0041 | 1,0009 | 0,997 |
| C5a leurre exposant 0,3 | NON_DEMONTRE | null (s=−0,0007) | −0,0007 | — |
| C5b leurre saturant ln b | NON_DEMONTRE | null (s=−0,0019) | −0,0019 | — |
| C6 sans opérateur ni calibration | REFUSE_CONDITIONS_ABSENTES, rc 2 | — | — | — |
| C7 calibré A→B | EVALUE_CALIBRE_DOMAINE_NOMME | 4,0003 | 1,0040 | — |
| C7b mauvaise calibration | NON_DEMONTRE | 4,0003 | 1,0040 | — |
| C7c jeu A = jeu B (même SHA) | REFUSE_CONDITIONS_ABSENTES, rc 2 | — | — | — |
| C8 série bruit blanc déclarée | NON_DEMONTRE (garde m) | — | — | — |

- C1–C4 tenus aux tolérances gelées. Le sextique retrouve 3,
  le leurre retrouve 2,5 : la méthode ne force pas 4.
- C5 : les leurres sans référence donnent s ≈ 0, R non
  identifiable rapporté null, RMSE référence fixée 26× et 18×
  le libre. Rejetés, pas quasi-4.
- C7 : calibration apprise sur A seulement (R=3,9985, s=1,0031),
  testée sur B jamais vu (graines et u0 décalés) : tenu.
  Calibration sextique (R=2,9969, s=1,9958) appliquée au flot
  quartique B : NON_DEMONTRE. Même SHA A/B : refus.
- C8 : garde m `ARTEFACT_M_SUSPECT` bloque avant tout calcul
  de tension. Écart corrigé en cours de campagne, nommé : le
  premier run rendait REFUSE au lieu de NON_DEMONTRE pour la
  garde m ; statut corrigé dans le code, campagne relancée en
  entier, aucun seuil déplacé.
- C9 agnosticité : grep du nouveau module, aucun nom de domaine,
  aucun 4 codé comme référence par défaut.
- C10 équivalence : routes `--qualification` et `--ancres`
  contre baseline capturée avant modification : identiques hors
  gouvernance (version, schéma, SHA, contrat) et hors
  `canonical_sha256` d'intégrité de source, qui change avec le
  nouveau module. Aucune valeur mesurée différente.

Exemple de tension C1 (span ln b = 3,871) : D=2 → −7,742
saturation, D=4 → 0 transition, D=5 → +3,871 divergence.
Signe seulement, conditionnel à l'opérateur déclaré.

## Limites nommées

- Les générateurs de campagne sont dans la famille du modèle
  ajusté : la récupération exacte est en partie algébrique. La
  valeur du test est dans la discrimination (sextique, leurre
  2,5, leurres sans référence, mauvaise calibration, refus),
  pas dans le seul R̂ ≈ 4.
- Calibration : SHA distincts ne prouvent pas l'indépendance
  des jeux A et B ; c'est une séparation de fichiers, nommée
  dans la sortie.
- Garde m non applicable au flot déclaré : si l'observable
  vient d'une reconstruction, l'appelant doit déclarer la série
  pour que la garde s'applique ; sans déclaration, l'instrument
  le dit mais ne peut pas le deviner.
- Aucune donnée réelle testée dans cette campagne ; hors
  conditions, la lecture calibrée vaut pour le domaine nommé
  de la calibration, pas universellement.
- Référence 4 universelle, T_log comme loi générale, régime et
  prédiction : toujours non démontrés, écrit dans les sorties.
  Les routes prudentes gardent `verdict_regime: None` et
  `prediction: NON_DEMONTREE`.

## Provenance

Protocole gelé et résultats : `checkpoints/conditions_tlog/`
(`PROTOCOLE_GELE.md`, `campagne.py`, `resultats.json`,
`donnees/`, `baseline/`, `MANIFEST_SHA256.txt`). Nature des
lignes : échantillons hypothétiques simulés, graines écrites
dans `campagne.py`. Aucune donnée externe, rien publié.
