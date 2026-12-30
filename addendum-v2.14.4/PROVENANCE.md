# Provenance — addendum v2.14.4

- Demande: Zackary Drasse-Ménard, 2026-12-30, les trois —
  éligibilité WISDM d'abord, calibration locale 25/26,
  publication ensuite.
- Protocole gelé avant téléchargement/calcul: SHA-256
  77907d30dd97b12c7d1ee9108322d1081fc2b540ca380fc49776817c3432aa91
  (checkpoints/calibration_locale_wisdm/PROTOCOLE_GELE.md).
- Instrument: monolithe 2.14.0 inchangé, 17 184 lignes,
  SHA-256
  d74a705bf20c3abb0ff2d310751edd06f815e067f55ff0db83eb4aefabee83d5;
  théorie C1-C8 inchangée SHA-256
  60717262c14c64d2602cfdd049115ec6e69c47792263891d4896682a55f03809.
  Aucune intégration: gain +0,019 sous la porte gelée +0,03.
- Données: WISDM Smartphone and Smartwatch Activity and
  Biometrics Dataset, Weiss (Fordham WISDM Lab), 2019, UCI
  Machine Learning Repository dataset 507,
  https://archive.ics.uci.edu/dataset/507,
  DOI 10.24432/C5HK59, licence CC BY 4.0. Archive officielle
  wisdm-dataset.zip 309 713 877 octets, SHA-256
  1cf32e8d3a0ecc101bd299fba22545273dcb7de1c9565e0b7844abdfbc6b1695;
  fichiers téléphone-accéléromètre sujets 1600-1650, SHA par
  fichier dans wisdm_meta.json. Mesures instrumentales,
  activités scriptées assis (D) -> jogging (B), magnitude
  3 axes calculée par le runner. Brut non redistribué,
  dérivés agrégés seulement, attribution conservée.
- Détail complet: checkpoints/calibration_locale_wisdm/
  PROVENANCE.md. Ce qui manque: jogging absent sujets 1609
  et 1616; domaine d'une autre nature non testé;
  confirmation complète non tenue.
- Licences: MIT code et textes originaux seulement; WISDM
  CC BY 4.0 avec attribution Weiss/UCI/DOI.
