# Confirmation PTB-XL — apport de structure au-delà de l'amplitude

**Verdict d'abord : porte gelée tenue, de justesse, dans ce périmètre nommé.**
Sur des patients jamais vus pendant l'apprentissage, ajouter le résidu de
structure à la seule amplitude fait passer l'AUC de **0,682344** à
**0,715924**, gain **+0,033580**, au-dessus de la porte gelée **> 0,03**.
Ce n'est ni un diagnostic, ni une loi, ni une preuve de TLog : c'est un
gain descriptif hors échantillon, sur un contraste pur, une dérivation,
un jeu de données. L'intervalle bootstrap par patient **[0,0165 ; 0,0514]**
inclut des gains sous la porte : la confirmation tient au critère gelé,
sans marge confortable.

## En simple

On a pris des ECG de patients que le modèle n'avait jamais vus. Avec la
seule « force » du signal (amplitude), on sépare modestement les deux
groupes. En ajoutant la « forme » du signal, nettoyée de ce que
l'amplitude explique déjà, la séparation s'améliore un peu. L'amélioration
dépasse le seuil décidé avant de regarder les données, mais de peu.

## Chiffres

- Jeu : PTB-XL v1.0.3 (Wagner et al., PhysioNet, DOI 10.13026/kfzx-aw45,
  licence CC BY 4.0), ECG 12 dérivations, version `records100` (100 Hz),
  dérivation II seulement.
- Étiquettes : superclasses diagnostiques SCP exactement `{MI}` (label 1)
  contre exactement `{NORM}` (label 0) ; tout le reste exclu et compté
  (voir `resultats.json`, `exclus_etiquette` ; base 21 799 enregistrements).
- Découpage officiel patient-wise : calibration `strat_fold` 1–8,
  réservé folds 9–10. Aucun patient dans les deux blocs (vérifié).
- Échantillon déterministe gelé (tri SHA-256, plafonds par cellule) :
  calibration 2 400 enregistrements / 2 284 patients (1 200 MI, 1 200 NORM) ;
  réservé sélectionné 1 089 / 1 032 patients, analysé **1 088 / 1 031
  patients** (489 MI, 599 NORM) après 1 exclusion de téléchargement
  (timeout, ecg_id 18377, comptée dans `exclus_extraction`).
- Baseline : `log_rms` (log du RMS centré, dérivation II en mV).
- Six traits de forme sur signal normalisé RMS = 1 :
  `log_spectral_centroid`, `spectral_entropy`, `band_ratio_ecg`
  (5–15 Hz / 0,5–45 Hz), `hjorth_mobility`, `zero_cross_rate`,
  `log_mean_abs_diff`. Directions et standardisations : calibration
  seulement. Score structure = moyenne des z dirigés ; résidu =
  structure résidualisée linéairement sur `log_rms` en calibration.
- Modèles logistiques L2 λ = 1 (intercept non pénalisé), appris en
  calibration seulement : A baseline seule, B baseline + résidu,
  C secondaire baseline + six traits (jamais une porte).

| AUC | Calibration | Réservé | Fold 9 | Fold 10 |
|---|---|---|---|---|
| A baseline seule | 0,713290 | 0,682344 | 0,690473 | 0,673949 |
| B baseline + résidu | 0,735552 | **0,715924** | 0,723933 | 0,708405 |
| C baseline + traits (secondaire) | 0,755907 | 0,738395 | 0,752559 | 0,725835 |
| Structure seule | 0,658013 | 0,672631 | 0,669222 | 0,675229 |
| Résidu seul | 0,593024 | 0,624930 | 0,614248 | 0,634092 |
| **Gain B − A** | +0,022262 | **+0,033580** | +0,033460 | +0,034456 |

- Porte primaire gelée avant téléchargement : gain réservé **> 0,03**
  strictement → **tenue** (+0,033580). Protocole :
  `checkpoints/apport_confirmation_ptbxl/PROTOCOLE_GELE.md`,
  SHA-256 `4e5927f68c206c54a617a492ffe50b04a519e2d67f4f7dde3c5fe597c1cae9ea`.
- Bootstrap descriptif par patient réservé (2 000 tirages, graine
  20261229, jamais une porte) : médiane +0,033567, IC95 percentile
  **[+0,016524 ; +0,051430]**, fraction gain > 0 : 100 %, fraction
  gain > 0,03 : **64,7 %**. Le gain est positif de façon stable, mais
  son dépassement de 0,03 n'est pas certain.
- Évaluation gardée du monolithe 2.12.0 (score B contre `log_rms`,
  groupe patient, gain-min 0,03) : `GAIN_HORS_ECHANTILLON_TENU`.
  Nul intra-groupe : p = 0,087 (999 permutations) — peu de patients
  réservés portent les deux classes, donc ce p est peu puissant ; il
  n'était pas la porte et ne doit pas être lu comme un verdict.
- Corrélations : structure–`log_rms` −0,293 (calibration), −0,306
  (réservé) ; résidu–`log_rms` réservé −0,022 (résidualisation effective).
- Rotation calibration complète (chaque trait contrôle à tour de rôle,
  familles amplitude/spectrale/forme un vote, abstention, primaire
  jamais bord) : primaire évaluable pour contrôles `log_rms` et
  `spectral_entropy` (famille forme), abstention premier bord pour les
  cinq autres contrôles. Détail dans `resultats.json` et
  `rotation_*.json`.
- Âge/sexe descriptifs seulement, non ajustés : réservé MI âge médian
  68 ans contre NORM 54 ans — un confondant possible du contraste,
  nommé, pas corrigé dans ce protocole.

## Ce que ça veut dire, et ne veut pas dire

- Veut dire : la même construction « amplitude + résidu de structure »
  qui tenait sur EmoDB (4 acteurs réservés seulement) tient aussi, au
  critère gelé, sur un autre domaine avec **1 031 patients réservés**.
  L'intégration d'une route générique opt-in
  `--apport-structure --enable-apport-structure` dans le monolithe
  2.13.0 est donc justifiée comme instrument d'évaluation gardée.
- Ne veut pas dire : diagnostic d'infarctus, performance clinique,
  généralisation à d'autres dérivations/fréquences/populations,
  référence 4, `T_log` loi, régime démontré, prédiction supérieure en
  général. Le modèle C (traits directs) fait mieux que B : la
  construction résidu n'est pas optimale, elle est la construction
  testée, gelée d'avance.
- Bornes : contraste pur MI/NORM seulement (les cas mixtes, majoritaires
  en pratique, sont exclus) ; dérivation II, 100 Hz ; âge/sexe non
  ajustés ; étiquettes SCP du jeu, pas une vérité clinique indépendante.

## Provenance et reproduction

- Source : https://physionet.org/files/ptb-xl/1.0.3/ — métadonnées
  `ptbxl_database.csv` (6 594 879 octets, SHA-256
  `7600de9c1b27d181d850b3c6038a35d7c3ddb6bb33b702e3a20252a6859d216b`) et
  `scp_statements.csv` (9 720 octets, SHA-256
  `ad05b0b1fcae83bb1230755ad9cfc7c96f303feddc08a4a9ad5bdc9ca63bac8f`),
  non redistribuées dans l'addendum (retéléchargeables à la source).
- Bruts `.hea`/`.dat` : téléchargés, hachés ligne à ligne dans
  `fenetres.csv` (`sha256_hea`, `sha256_dat`), non conservés ni
  redistribués. Traits dérivés publiés avec attribution CC BY 4.0.
- Runner : `checkpoints/apport_confirmation_ptbxl/runner.py` (retélécharge
  à la source, recalcule tout). Monolithe utilisé pour rotation et
  évaluation gardée : 2.12.0, SHA-256
  `fb90a3ecbf41d1dde6a56d255700eb3637d641ed1db569967535d20e64908ffd`.
- La route intégrée 2.13.0 reproduit exactement le gain du runner sur
  `evaluation_apport.csv` (+0,0335801659889865) :
  `apport_structure_monolithe.json`.
