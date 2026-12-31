# Provenance — addendum v2.15.3

- Aéroports: BTS Reporting Carrier On-Time Performance, fichiers
  mensuels PREZIP officiels
  https://transtats.bts.gov/PREZIP/On_Time_Reporting_Carrier_On_Time_Performance_1987_present_{AAAA}_{M}.zip
  2019–2020, et PDF FAA CY2019 enplanements/hub
  https://www.faa.gov/sites/faa.gov/files/airports/planning_capacity/passenger_allcargo_stats/passenger/cy19-commercial-service-enplanements.pdf
  25 fichiers, 608 730 712 octets, SHA-256 et tailles par fichier
  dans aeroports_meta.json, données publiques fédérales US,
  attribution BTS/FAA, brut non redistribué et supprimé localement
  après agrégation. Nature des lignes: départs programmés horaires
  agrégés par aéroport d'origine, ln(1+compte), grille horaire
  zéro-remplie, vols annulés comptés comme programmés.
- Sélection aveugle sur métadonnée hub FAA seulement, avant
  valeurs BTS. Protocole gelé 656d4785 avant valeurs.
- Instrument: monolithe 2.15.0 SHA-256
  4057bcb4c8b706555cfaccbb9c88ea1dd841b1af29c7d9c54714a4c26265c9be,
  théorie C1–C8 SHA-256
  60717262c14c64d2602cfdd049115ec6e69c47792263891d4896682a55f03809,
  inchangés, livrés dans addendum-v2.15.1.
- Ce qui manque: aucune publication de cet addendum sans mot de
  Zackary; séries dérivées series.npz dans le zip seulement.
