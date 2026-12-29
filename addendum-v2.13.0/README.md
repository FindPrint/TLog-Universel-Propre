# Addendum v2.13.0 — trois portes, confirmation PTB-XL, route apport-structure

**Verdict d'abord.** La construction « amplitude + résidu de structure »
tient au critère gelé sur un second domaine à groupes réservés nombreux
(PTB-XL, gain hors échantillon **+0,033580 > 0,03**, 1 031 patients
réservés), de justesse : l'intervalle bootstrap par patient
[+0,0165 ; +0,0514] inclut des gains sous la porte. Une route générique
opt-in `--apport-structure --enable-apport-structure` entre donc dans le
monolithe **2.13.0** comme instrument d'évaluation gardée. **Référence 4,
`T_log` loi, régime et prédiction restent non démontrés. Aucune
conclusion clinique.**

## Les quatre résultats, bornes en tête

| Porte | Gain réservé | Groupes réservés | Borne honnête |
|---|---|---|---|
| Apport EmoDB ([rapport](RAPPORT_APPORT_AMPLITUDE.md)) | +0,220648 (AUC 0,727 → 0,948) | 4 acteurs | Émotions actées, généralisation hors base non démontrée ; structure seule 0,948 |
| Latéralisation EEGMMIDB ([rapport](RAPPORT_LATERALISATION.md)) | +0,065078 (AUC 0,562) | 20 sujets neufs | Effet modeste et hétérogène (primaire < 0,50 chez 6/20) |
| Amplitude faible synthétique ([rapport](RAPPORT_AMPLITUDE_FAIBLE.md)) | +0,5 (AUC 0,5 → 1,0) | 40 sujets simulés | Construction favorable déclarée, trop facile, aucune généralisation réelle |
| Confirmation PTB-XL ([rapport](RAPPORT_CONFIRMATION_PTBXL.md)) | **+0,033580** (AUC 0,682 → 0,716) | **1 031 patients** | Contraste pur MI/NORM, dérivation II 100 Hz, âge/sexe non ajustés, IC inclut < 0,03 |

Chaque rapport ouvre en langage simple, puis chiffres, protocole gelé,
provenance et limites. Les échecs antérieurs (RAVDESS −0,135, EEGMMIDB
structure −0,009, Boston +0,022, Sienne −0,040, UCI HAR +0,001) restent
publiés dans les addenda précédents, au même niveau.

## Monolithe 2.13.0

- `monolith/TLog_Universel_Propre.py` : 17 005 lignes, SHA-256
  `5bf2c5033cc38e98f9c324c3fd3c585f808ca9c554a5ab958b524691fc9d7c56`,
  `--verify` PROPRE_VERIFIE, `--selftest` **26/26**.
- Nouvelle route opt-in `--apport-structure --enable-apport-structure` :
  baseline simple déclarée obligatoire, traits déclarés, directions et
  résidualisation appris en calibration seulement, gain AUC hors
  échantillon contre baseline, groupe obligatoire, fuite de groupe
  refusée, refus sans opt-in/sans baseline/sans groupe,
  `verdict_regime = None`, `prediction = NON_DEMONTREE`, aucun domaine
  codé, aucune référence figée. Autotests : signal, amplitude seule,
  fuite, refus. La route reproduit exactement le gain PTB-XL du runner
  (`checkpoints/apport_confirmation_ptbxl/apport_structure_monolithe.json`).
- `monolith/modules_propre/` : sources modulaires et
  `build_propre.py` (régénération identique vérifiée par `--check`).
- `theorie/TLog_theorie_C1_C8.txt` : théorie C1–C8 **inchangée**
  (SHA-256 `60717262c14c64d2602cfdd049115ec6e69c47792263891d4896682a55f03809`),
  livrée avec le monolithe.

```bash
python3 addendum-v2.13.0/monolith/TLog_Universel_Propre.py --verify
python3 addendum-v2.13.0/monolith/TLog_Universel_Propre.py --selftest
python3 addendum-v2.13.0/monolith/TLog_Universel_Propre.py \
  --apport-structure --enable-apport-structure \
  --input addendum-v2.13.0/checkpoints/apport_confirmation_ptbxl/evaluation_apport.csv \
  --baseline log_rms \
  --traits log_spectral_centroid,spectral_entropy,band_ratio_ecg,hjorth_mobility,zero_cross_rate,log_mean_abs_diff \
  --label label --groupe groupe --bloc bloc --gain-min 0.03
```

## Contenu et reproduction

- `checkpoints/apport_amplitude/` : protocole gelé, provenance, runner,
  résultats agrégés. **Licence EmoDB incertaine : aucun brut et aucune
  donnée dérivée ligne-à-ligne redistribués** (`fenetres.csv`,
  `evaluation.csv`, `snapshots_calibration.csv` exclus, hachages dans
  `MANIFEST_ORIGINAL_SHA256.txt`). Relancer le runner retélécharge à la
  source ; vérifier la licence avant tout usage ou redistribution.
- `checkpoints/lateralisation/` : EEGMMIDB (ODC-By 1.0, attribution
  Schalk 2009, DOI 10.13026/C28G6P), traits dérivés publiés.
  `analyse.py` réutilise la calibration
  `../transversal_structure/fenetres.csv` publiée dans
  l'addendum-v2.12.1 : copier ce dossier à côté avant rejeu complet.
- `checkpoints/amplitude_faible/` : synthétique, générateur et graines
  au protocole gelé, données publiées intégralement.
- `checkpoints/apport_confirmation_ptbxl/` : PTB-XL v1.0.3 (CC BY 4.0,
  Wagner et al., DOI 10.13026/kfzx-aw45), traits dérivés publiés avec
  attribution ; métadonnées et bruts `.hea`/`.dat` non redistribués
  (hachés, retéléchargeables à la source par `runner.py`).
- `PROVENANCE.md` : sources, licences, exclusions nommées.
- `MANIFEST_SHA256.txt` : hachages de tous les fichiers de l'addendum,
  vérifiable depuis sa racine (`sha256sum -c MANIFEST_SHA256.txt`).

Code et textes originaux : MIT (voir `LICENSE` à la racine du dépôt).
Données tierces : licences propres ci-dessus, non relicenciées.
