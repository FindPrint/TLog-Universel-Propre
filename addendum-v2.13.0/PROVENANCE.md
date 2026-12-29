# Provenance — addendum v2.13.0

Règle : source complète, nature des lignes, production de chaque valeur,
hachages, ce qui manque. Détail par checkpoint dans son `PROVENANCE.md`
et son protocole gelé.

## EmoDB — apport au-delà de l'amplitude

- Jeu : Berlin Database of Emotional Speech (EmoDB), émotions actées
  allemandes, 10 acteurs. Protocole gelé avant téléchargement le
  2026-12-29, SHA-256 `318c0621…` (voir
  `checkpoints/apport_amplitude/PROTOCOLE_GELE.md` et sa provenance).
- **Licence incertaine** : le zip source utilisé ne contenait aucune
  licence explicite ; les sources secondaires divergent (CC0-1.0 /
  CC BY 4.0, parfois pour EmoDB 2.0) et la littérature signale que la
  première version circulait sans accord formel. **Décision : aucune
  redistribution** — ni bruts, ni données dérivées ligne-à-ligne
  (`fenetres.csv`, `evaluation.csv`, `snapshots_calibration.csv`
  exclus de cet addendum ; leurs hachages d'origine sont dans
  `checkpoints/apport_amplitude/MANIFEST_ORIGINAL_SHA256.txt`).
  Publiés : protocole, provenance, dictionnaire, runner (retélécharge
  à la source), résultats agrégés, rotations agrégées, rapport.
  Conséquence nommée : la rotation EmoDB n'est pas rejouable depuis les
  seules données publiées.

## EEGMMIDB — latéralisation sujets neufs

- Jeu : EEG Motor Movement/Imagery Dataset v1.0.0, Schalk, G. (2009),
  PhysioNet, DOI 10.13026/C28G6P, licence **ODC-By 1.0**.
  Attribution : Schalk (2009). Source :
  https://physionet.org/content/eegmmidb/1.0.0/
- Lignes publiées : traits dérivés (snapshots), pas les bruts EDF
  (URL et SHA-256 dans `telechargements.csv`, retéléchargeables).
  Calibration S001–S012 réutilisée depuis
  `addendum-v2.12.1/checkpoints/transversal_structure/fenetres.csv`.

## Synthétique — amplitude faible par construction

- Aucune donnée externe ni sujet humain. Générateur, graines et
  construction favorable déclarés au protocole gelé
  (`checkpoints/amplitude_faible/PROTOCOLE_GELE.md`). Données publiées
  intégralement. Non-reproductibilité bit-à-bit nommée : champs
  `temps_s` de `rotation_calibration.json`.

## PTB-XL — confirmation autre domaine

- Jeu : PTB-XL v1.0.3, Wagner et al., PhysioNet,
  DOI 10.13026/kfzx-aw45, licence **CC BY 4.0**. Source :
  https://physionet.org/files/ptb-xl/1.0.3/
- Lignes : ECG instrumentaux anonymisés, dérivation II `records100`.
  Étiquettes SCP du jeu, contraste pur MI vs NORM. Traits dérivés
  publiés avec attribution CC BY 4.0. Métadonnées
  (`ptbxl_database.csv` SHA-256
  `7600de9c1b27d181d850b3c6038a35d7c3ddb6bb33b702e3a20252a6859d216b`,
  `scp_statements.csv` SHA-256
  `ad05b0b1fcae83bb1230755ad9cfc7c96f303feddc08a4a9ad5bdc9ca63bac8f`)
  et bruts `.hea`/`.dat` non redistribués : hachés ligne à ligne dans
  `fenetres.csv`, retéléchargeables par `runner.py`.
- Protocole gelé avant tout téléchargement PTB-XL, SHA-256
  `4e5927f68c206c54a617a492ffe50b04a519e2d67f4f7dde3c5fe597c1cae9ea`.

## Monolithe et théorie

- Monolithe 2.13.0 : SHA-256
  `5bf2c5033cc38e98f9c324c3fd3c585f808ca9c554a5ab958b524691fc9d7c56`,
  assemblé depuis `monolith/modules_propre/` par `build_propre.py`
  (régénération identique). Archive section 37 intacte nommée dans le
  code, jamais écrite.
- Théorie C1–C8 inchangée : SHA-256
  `60717262c14c64d2602cfdd049115ec6e69c47792263891d4896682a55f03809`.
- Code et textes originaux : MIT. Données tierces : licences propres
  ci-dessus, non relicenciées.
