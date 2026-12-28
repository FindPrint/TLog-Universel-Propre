# Dev6 — C5 nulls intégrée en instrument dans la copie privée
27 décembre 2026, sur le mot de Zackary (10 h 50). Rien publié.

## Verdict
C5 est dans la copie comme instrument, section 23
`PRIVATE_NEXT_DEV6_C5`, route `--private-c5`. Les rôles révisés dev4
sont appliqués dans les sections `pn_` seulement : C1 saturation,
C2 criticité, C3 complexité, C4 divergence, C5 nulls séparée.
Original intact début/fin, aucune donnée ni code de test dans le
monolithe, calibration toujours externe.

## Intégrité
- Original `f89401dc3e894aa3c42a909b67e0fb75baa36d65d9d2024ffe09a8ec3fa70464`, inchangé.
- Copie avant `a9b53141bc79741487c9101b9bca061ee34a1ddd38a65b64108ebc433c8727ca`, 21 401 lignes.
- Copie après `654ca249d23778734427120c546b88d310b14c5295a7dedbae52b560cc849857`, 21 658 lignes.
- Section 23 : 239 lignes, source séparée `section23_dev6_c5.py`
  SHA `2a9221ee449a44140b0c8c80c9a3a16c88bbf415eba491de50fb98f840746683`.
- Sections d'origine non touchées, y compris leurs mentions
  historiques `d_null` ; seuls `PN_ANCRE_ROLES`, descriptions CLI
  `pn_`, clés de tension et notes des sections 20-22 ont changé.

## Instrument C5
Nulls explicites générés à la volée, même taille, graine déclarée :
bruit blanc gaussien même moyenne/écart, fBm H=0,5 (brownien
renormalisé même moyenne/écart), IAAFT (distribution exacte et
amplitudes spectrales), permutation. Défaut 20 tirages par nul,
sous-ensemble via `--nulls`.
Batterie 29 champs sur la série et chaque nul. Sortie par champ et
par classe : valeur réelle, médiane des nuls, rang/percentile contre
chaque nul, qualification `hors_nul` / `bord_du_nul` / `dans_le_nul`
/ `non_evaluable`, champs hors nul par classe, vecteur de tension
qualifié C5 (`d_sat`, `d_crit`, `d_complexite`, `d_divergence` avec
rangs et qualifications), coût en batteries compté.
Le z contre nul n'est rapporté que si l'écart-type des nuls dépasse
le seuil nommé `1e-8 + 1e-8·|médiane|` ; sinon `null`, contre
l'instabilité au plafond mesurée en dev4. Aucune moyenne globale,
`verdict_regime: null`. T_log d'ancre (C1/C2/C4) étiqueté descriptif,
référence 4 non démontrée ; C3 complexité sans T_log, appui.

## Tests
- `py_compile` OK.
- Autotests : dev1 4/4, dev2 5/5 (dont nouveau contrôle rôles
  C3 complexité/C4 divergence), dev3 4/4, dev6 5/5 — sinus structuré
  hors nul blanc en rang, bruit blanc dans son nul au niveau classe,
  déterminisme graine, pas de verdict régime, coût compté.
  Autotest dev6 allégé à n=250 : 60,9 s mesurées, coût nommé.
- Route `--private-c5` sur colonne `m` Ising bin200 (n=200),
  `--n-null 5` en fumée, graine 20261227, 37,2 s, 21 batteries :
  d_sat 1,104 hors nul blanc/IAAFT/permutation, dans le nul fBm ;
  d_crit 1,818 hors nul sauf permutation ; d_complexite 1,500
  percentile 0 contre les quatre nulls ; d_divergence 0,845 hors
  nul blanc/permutation, dans le nul fBm/IAAFT. Exemple de garde z :
  PCAIntrinsic95 réel 1,0, médiane nuls blancs 8,0, écart-type nul
  nul donc z `null`, rang 0. Sortie
  `checkpoints/dev6_c5_exemple_bin200_m.json` SHA
  `c637d1b618db6e4a265c267626bcb2af26d9e0660448a3fccb07653573a06044`.
  Au défaut 20 par nul : 81 batteries, coût à prévoir en minutes
  selon n, compté dans la sortie.
- Routes existantes : `--private-ancres` et
  `--private-ancres-calibrees` (calibration externe) relancées sur
  bin200 m, nouvelles clés de tension vérifiées ; cassure v3 couverte
  par l'autotest dev3 4/4, route inchangée.

## Limites
Qualification par rang seulement, résolution 1/(n_null+1) ; fBm
H=0,5 renormalisé, pas un nul à spectre libre ; coût élevé
(1 + 4·n_null batteries) ; C5 qualifie des relations, ne démontre
ni régime, ni référence 4, ni T_log.
