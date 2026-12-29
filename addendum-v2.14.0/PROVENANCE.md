# Provenance — addendum v2.14.0

Règle : source complète, nature des lignes, production de chaque
valeur, hachages, ce qui manque. Détail par lot dans chaque
`checkpoints/*/PROVENANCE.md` ou protocole gelé.

## Code et théorie
- Monolithe 2.14.0 original (Zackary Drasse-Ménard / TagPrint),
  17 184 lignes, SHA-256
  `d74a705bf20c3abb0ff2d310751edd06f815e067f55ff0db83eb4aefabee83d5`,
  MIT pour code et textes originaux du dépôt.
- Théorie C1–C8 inchangée, SHA-256
  `60717262c14c64d2602cfdd049115ec6e69c47792263891d4896682a55f03809`.
- Tests, calibrations et données hors monolithe ; autotests logiciels
  gardés dans le monolithe sur le mot de Zackary.

## Jeux tiers (non relicenciés)
- **WISDM** : Weiss (2019), UCI id 507, DOI 10.24432/C5HK59,
  CC BY 4.0. Mesures instrumentales réelles, étiquettes d'activité du
  protocole. Archive brute non redistribuée (SHA dans le rapport),
  dérivés fenêtres/scores inclus avec attribution.
- **PTB-XL** : Wagner et al., PhysioNet, DOI 10.13026/kfzx-aw45,
  CC BY 4.0. ECG instrumentaux anonymisés ; sensibilité âge sur la
  construction gelée v2.13.0, scores dérivés inclus, bruts non
  redistribués. Aucune conclusion clinique.
- **BNCI2014-001 / BCI IV 2a** : Tangermann et al. (2012),
  DOI 10.3389/fnins.2012.00055, **CC BY-ND 4.0**. Agrégats,
  protocole et runner seulement ; aucun dérivé ligne à ligne
  redistribué (fenêtres/évaluations exclues, manifeste d'origine
  `MANIFEST_ORIGINAL_SHA256.txt` conservé), bruts supprimés après
  extraction, hachages dans `telechargements.csv`.
- **Parkinsons Telemonitoring** : Tsanas et al., UCI id 189,
  DOI 10.24432/C58C8W, CC BY 4.0. Mesures vocales dérivées par les
  auteurs, étiquette motor_UPDRS interpolée, binarisation
  descriptive. Brut haché non conservé, dérivés inclus.
- **Multi-capteurs 67 sujets** : Rivas-Caicedo et al., *Data* 2025,
  DOI article 10.3390/data10080129, jeu Zenodo v2
  DOI 10.5281/zenodo.15830858, CC BY 4.0. IMU instrumentaux,
  démographie par sujet, activités scriptées. Brut supprimé après
  dérivation, hachages des 68 fichiers sources en provenance du
  checkpoint, dérivés inclus avec attribution.

## Ce qui manque / limites de publication
- Aucun brut tiers dans cet addendum ; reproduction = retélécharger
  à la source puis runner du checkpoint, comparer hachages.
- WISDM : démographie non fournie, confondants non déclarables.
- Déclaration « aucun confondu connu » non vérifiable par le code ;
  confondance résiduelle toujours possible, nommée dans les rapports.
