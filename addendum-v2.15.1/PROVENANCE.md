# Provenance — addendum v2.15.1

Règle : source complète, nature des lignes, production de chaque
valeur, hachages, ce qui manque. Brut tiers jamais redistribué;
dérivés agrégés seulement. MIT : code et textes originaux
seulement, données tierces non relicenciées.

## Instrument et théorie
- Monolithe 2.15.0, 17 526 lignes, SHA-256
  `4057bcb4c8b706555cfaccbb9c88ea1dd841b1af29c7d9c54714a4c26265c9be`,
  inchangé dans cet addendum, modules source inclus.
- Théorie C1–C8 inchangée, SHA-256
  `60717262c14c64d2602cfdd049115ec6e69c47792263891d4896682a55f03809`.

## Hydrologie USGS Washington (non évaluable)
- Source : USGS NWIS, https://waterservices.usgs.gov/ , débit
  paramètre 00060 ft3/s, stations WA, sélection aveugle sur
  métadonnées avant valeurs, protocole gelé SHA-256 dans le
  checkpoint. Données publiques fédérales US, attribution USGS.
- Nature : mesures instrumentales de débit. URL/tailles/SHA des
  réponses dans `hydrologie_meta.json`. Éligibilité 33/40, 30/40,
  aucun mix. Manque : stations complètes des deux saisons.

## Observabilité d(w) (porte A non tenue, abstention 4/4)
- Source : systèmes synthétiques générés par le runner sous
  protocole gelé et amendement daté avant résultats (graines
  réservées neuves, 9 familles, n=8192). Aucune donnée tierce.
- Nature : échantillons synthétiques hypothétiques, pas des
  spécimens mesurés. Résultats et cache dans le checkpoint.
  Manque : observabilité fBm par CorrelationD2 en plongement ici.

## Météo Minnesota ASOS (non évaluable)
- Source : Iowa Environmental Mesonet, Iowa State University,
  https://mesonet.agron.iastate.edu/ , réseau MN_ASOS, métadonnées
  GeoJSON et réponses asos.py hashées dans `meteo_meta.json`.
  Sources amont déclarées par IEM : Unidata IDD, NCEI ISD, MADIS.
  Données publiques, attribution IEM/Iowa State et amont.
- Nature : mesures instrumentales de température tmpf horaire.
  Éligibilité 0/40, 0/40, aucun signe lu. Manque : grille assez
  longue/dense pour la règle de fenêtres gelée.

## Crypto Binance spot (reproduction 0,902351, gain non tenu)
- Source : Binance, exchangeInfo public
  https://data-api.binance.vision/api/v3/exchangeInfo et fichiers
  mensuels officiels https://data.binance.vision/data/spot/monthly/klines/
  URL/taille/SHA-256 des 1 920 fichiers dans `crypto_meta.json`.
  Attribution Binance, données tierces non relicenciées.
- Nature : mesures de marché instrumentales (clôtures horaires),
  rendements logarithmiques calculés par le runner. Sélection
  aveugle alphabétique après complétude métadonnées 2021+2023
  (amendement avant valeurs : 2019+2021 impossible). Éligibilité
  40/40, 40/40; réservés 0,902351, gain +0,004107 < +0,03.
  Manque : indépendance entre paires, gain au-dessus du plafond.

## Ce qui manque, ensemble
Aucune porte complète nouvelle tenue; référence 4, T_log loi,
régime et prédiction non démontrés. Calibration locale :
électricité porte complète tenue et parole reproduction tenue
(v2.15.0), WISDM et crypto gains non tenus, hydrologie/air/météo
non évaluables. Aucun transfert sans recalibration démontré.
