# Protocole gelé — portes verdict/prédiction, 28 déc. 2026

Écrit avant les runs portes, aucun réglage après lecture.
Privé, rien publié. Route opt-in `--evaluate-gates` seulement ;
les routes prudentes gardent `verdict_regime = None` et
prédiction `NON_DEMONTREE` par défaut.

## Fichiers gelés (SHA-256 dans `PROTOCOLES.sha256`)

- `protocole_ising2d.json` — domaine nommé par l'appelant :
  `ising2d_rampe_bin200_simulation`.
- `protocole_tfim.json` — domaine nommé :
  `tfim4x4_diagonalisation_exacte` (fichier TFIM 4×4 existant ;
  aucun fichier TFIM 1D distinct n'a été trouvé dans les données
  existantes, le 4×4 est pris tel quel et nommé comme tel).
- `calibration_externe.json` — plages d'ancres par régime
  dérivées de la théorie C1-C8, provenance et domaine de
  validité écrits dans le fichier, aucune valeur ajustée sur les
  données testées.

## Données

Mêmes copies que le protocole cascade nulls
(`~/workspace/tlog-archive-retest-2026-12-27/data/`) :
`ising_classique_rampe_bin200.csv` (n = 200, contrôle
`temperature`, flux principal `m`, SHA-256
`a633a02951584e2f7d7921478ce5c95c69a6e9b38144d7ef0e6a23c2952b541e`)
et `ising_quantique_tfim4x4.csv` (n = 121, contrôle `h`, flux
principal `mz2`, SHA-256
`bda101ebc588021f951cee1b4b04e22b508b2cae08c0b08034c2124e6f20b78d`).
Lignes = valeurs d'axe de simulation/diagonalisation, pas un temps.

## Critères gelés

Graine 20261228, nuls `iaaft,blocs,residus` (sans IID, permutation
brute interdite dans cette route), `--n-null` du protocole = 39,
alpha 0,05, correction Holm sur les p du score maxsep contre
chaque nul. Candidat `saturation`/`transition`/`surge` seulement
si toutes les portes passent : seuil central évaluable anti-bord,
p ajustées toutes ≤ alpha, accord multi-ancres C1-C6 ≥ 0,6 avec
au moins 3 votes (vote par ancre, aucune moyenne, chevauchement =
abstention d'ancre), stabilité m (d ne suit pas m partout),
stabilité échelles (dispersion du seuil aux pas 1/2/5 ≤ 20 pts),
stabilité blocs rapportée (longueurs ×0,5/×1/×2). Sinon
`abstention` avec raisons de rejet nommées.

Prédiction active dans le protocole : événement = hausse de la
moyenne future du flux principal (horizon 5) sur la moyenne
passée (5) au-delà de 0,5 écart-type passé ; walk-forward causal
(origines pas 5 dès 60), baselines persistance, AR1, tendance ;
métriques rappel, taux de faux positifs, Brier, avance médiane,
IC95 bootstrap par blocs de la différence de Brier.
`EVALUEE_SUPERIEURE_HORS_ECHANTILLON` seulement si Brier
candidat inférieur aux trois baselines avec IC95 de différence
entièrement sous 0, rappel ≥ 0,5, faux positifs ≤ 0,2 et au
moins 5 événements ; sinon `ECHEC_BASELINE`, ou
`NON_DEMONTREE` si événements insuffisants. Domaine nommé dans
chaque sortie. Aucun verdict de régime démontré par un candidat :
c'est une porte opt-in préenregistrée, pas une preuve.

## Amendement T_log gelé avant runs T_log (28 déc., 08 h 47)

`T_log = (d - d_ref) * ln(n)`, d par classe C2/C3/C5/C6, jamais
moyenné. `d_ref` par classe dans `calibration_externe_tlog.json`
(C2 1,5 ; C3 2,5 ; C5 2,5 ; C6 1,0 ; epsilon 0,5), provenance
écrite dans le fichier, jamais 4 figé : `d_ref = 4` seulement
sous hypothèse nommée dans le protocole, absente ici. Tailles
variées : préfixes 0,3/0,5/0,7/0,85/1,0 du flux principal,
pente d contre ln(n) par classe, IC95 jackknife des tailles.
Signe : T_log < -0,5 saturation, |T_log| ≤ 0,5 transition,
T_log > 0,5 divergence. Garde artefact m obligatoire.
`TLOG_EVALUE_DOMAINE_NOMME` seulement si au moins 3 classes
évaluables et accord des signes ≥ 0,6 ; sinon
`TLOG_NON_DEMONTRE`, le défaut. Protocoles
`protocole_ising2d_tlog.json` / `protocole_tfim_tlog.json`,
mêmes critères portes que ci-dessus, aucun réglage après.
