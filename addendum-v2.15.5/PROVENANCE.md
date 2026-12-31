# Provenance — addendum v2.15.5, règle future de sélection

- Choix Zackary 30 décembre 2026 19:47 EST : publier v2.15.4
  (texte vérifié 11/11 écart 0, tête
  520e2cfe0f027d1f303d8dec95f10e92d5efcab3), puis règle future
  terrain neuf.
- Règle gelée avant terrains, sans rétroactivité : N_min commun
  60, sélections >= 3 % des candidates éligibles et >= 10,
  reproduction >= 0,60, gain >= +0,03; ancienne règle >= 20
  descriptive seulement.
- Terrain 1 vent NDBC : protocole gelé SHA-256
  b7a672fe10290595cce26e985b1203c201491d147197b4cc392ba5e9453bb3bc,
  amendement sélection présence avant valeurs. Sources NOAA NDBC
  station_table + Historical Standard Meteorological Data stdmet
  WSPD 2019/2020, données publiques fédérales US, attribution
  NOAA/NDBC, 161 fichiers, 46 613 693 octets, SHA-256 par fichier
  dans ndbc_meta.json, brut supprimé après agrégation, non
  redistribué. Éligibilité 23/40 et 16/40, aucun mix.
- Terrain 2 plaintes 311 NYC : protocole gelé SHA-256
  abdeceb9eda3e1da9f981d5257096b48710f0d34a029a59ecc5813a7c0654d72
  (gelé après le seul verdict d'éligibilité NDBC), amendement
  transport avant comptages, incident redémarrage consigné.
  Sources NYC Open Data 311 Service Requests 76ig-c548 (2019) et
  erm2-nwe9 (2020), agrégation Socrata ZIP/jour/heure, données
  publiques NYC, attribution requise, 25 réponses, 58 004 102
  octets, SHA-256 par réponse dans nyc311_meta.json, brut non
  redistribué.
- Nature des lignes : cellules dérivées (signes d'estimateurs par
  unité × condition), pas de mesure instrumentale nouvelle.
  Sélection aveugle présence/métadonnées, calibration et réservés
  disjoints, aucun réservé ne sélectionne.
- Production : run_ndbc.py et run_311.py, monolithe 2.15.0
  SHA-256 4057bcb4c8b706555cfaccbb9c88ea1dd841b1af29c7d9c54714a4c26265c9be,
  théorie C1–C8 inchangée, livrés dans l'addendum v2.15.1.
- Manque : un seul terrain évaluable, ancienne règle aussi tenue
  là; 3 % non démontré optimal ni universel. Candidate seulement,
  aucune intégration.
