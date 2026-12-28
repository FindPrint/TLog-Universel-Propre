# Provenance — campagne T_log données réelles, 28 décembre 2026
# Privé, rien publié. Protocole gelé avant résultats :
# PROTOCOLE_GELE.md, SHA-256
# 9a0d1605f7bc17499eb311e6cc10cc335c2e8035ead0e297958a73bc5acb01a5

## Bras G — champ grillé ERA5 via Open-Meteo
- Source : Open-Meteo Historical Weather API, endpoint
  `https://archive-api.open-meteo.com/v1/archive`, paramètre
  `models=era5`. Données : réanalyse ERA5 produite par l'ECMWF pour
  le Copernicus Climate Change Service, servie par Open-Meteo.
  Licence des données API : CC BY 4.0 avec attribution
  (https://open-meteo.com/en/licence). Attribution : Weather data
  by Open-Meteo.com ; contains modified Copernicus Climate Change
  Service information.
- Nature des lignes : valeurs de réanalyse journalières (modèle
  atmosphérique contraint par les observations assimilées), grille
  ERA5 0,25° échantillonnée aux points demandés. Ce ne sont PAS des
  mesures instrumentales directes de station, et aucun mot humain.
- Requêtes : 12 (une par latitude −55…55 pas 10° ; longitudes
  −180…165 pas 15°, 24 points), variables journalières
  `temperature_2m_mean` (°C), `precipitation_sum` (mm),
  `wind_speed_10m_max` (km/h), 2000-01-01 à 2019-12-31, UTC.
  URL exacte, octets et SHA-256 de chaque réponse brute dans
  `grille_manifest.json` (total 58 691 686 octets). Réponses brutes
  non conservées en entier ; reproductibles par les URL consignées.
- Production des valeurs dérivées (`campagne_reel.py`, SHA-256
  c57a2d7f4586af96cc676597146083d8cc64b88c55145d7f94fe9e9444f88df5709587b781f12e7a19d7) :
  moyennes mensuelles par point/variable (240 mois, 2000-01 à
  2019-12) dans `grille_mensuelle.npz`, SHA-256
  e91ee64db6c9ed7307993df2dcac8cc9867063232bd9d93a3d4efd0f3eb59a66 ;
  anomalies par mois calendaire dans chaque période (A 2000–2009,
  B 2010–2019, aucun emprunt) ; u(D,b) = variance population des
  moyennes de blocs non chevauchants, D=1 longitude, D=2
  latitude×longitude, D=3 latitude×longitude×temps,
  b ∈ {1,2,3,4,6} cellules ; condition = variable × moitié.
  Tables : `grille_A.csv` SHA-256
  6e9028fdc9125274c95ead08e5600231b74fa5c6f82f85f981a0f63fc49140a2,
  `grille_B.csv` SHA-256
  527d98c2ae5deada6c882f3161d83f360d9017f5d73714244f6eeb9bdeeb2807.
- Ce qui manque / limites : pas de pondération cos(latitude), pas
  de masque terre/océan, b en cellules anisotropes (15° lon,
  10° lat, 1 mois), points échantillonnés et non la grille ERA5
  complète, changements du réseau d'observation assimilé entre
  2000 et 2019 non corrigés, réponses brutes seulement hachées.

## Bras M — séries réelles déjà présentes dans l'atelier
Copies byte-identiques dans ce dossier, SHA revérifiés le
28 décembre 2026 contre les provenances d'origine (copiées aussi).
Construction dérivée identique pour les quatre : u(p,b) = moyenne
de |x_{t+b}−x_t|^p, p ∈ {0,5;1;1,5;2;3}, b ∈ {1,2,3,6,12,24} pas,
moitiés temporelles A/B, aucune désaisonnalisation ni détendançage.
Tables `moment_<système>_A/B.csv`, SHA dans MANIFEST_SHA256.txt.

- solaire : WDC-SILSO, Royal Observatory of Belgium, nombre de
  taches solaires mensuel moyen total V2.0, téléchargé 2026-12-27
  depuis https://www.sidc.be/SILSO/DATA/SN_m_tot_V2.0.csv.
  Brut atelier SHA-256
  89f7a2e6044d4b5f50d1d5fad1a0987d971b3bef5861b8244586319d5bfc1e79 ;
  série préparée `serie_solaire.csv` (t année décimale, valeur sans
  unité, n=3335, 1749,042–2026,873) SHA-256
  3e5f4964ddbef70f2cd32e54a0d6d2cd908976d98505bd88ddc70204a045faf1.
  Nature : comptage d'observatoire moyenné mensuellement ; dernières
  lignes provisoires selon le drapeau du fichier source.
  Détail : `provenance_solaire.json`.
- climat : NOAA Global Monitoring Laboratory (avec INSTAAR),
  CO2 mensuel moyen à Mauna Loa en ppm, téléchargé 2026-12-27
  depuis https://gml.noaa.gov/webdata/ccgg/trends/co2/co2_mm_mlo.csv
  (Scripps 1958-03–1974-04, Maunakea déc. 2022–juil. 2023 selon
  l'en-tête source). Brut atelier SHA-256
  6b9fb4b215dfc1b83c5248c37c2b6b2d87728600bbd920aaee7bc67b144a52a6 ;
  série préparée `serie_climat.csv` (n=825, 1958,2027–2026,875)
  SHA-256
  82d6a67cb727424102cf94e6f26af69400051f00f80935e777f20b8a592a4ab1.
  Nature : mesure instrumentale de concentration, moyenne mensuelle.
  Détail : `provenance_climat.json`.
- finance : FRED, Federal Reserve Bank of St. Louis (source H.15,
  Board of Governors), DGS10 rendement des Treasury US à 10 ans,
  %, téléchargé 2026-12-27 depuis
  https://fred.stlouisfed.org/graph/fredgraph.csv?id=DGS10
  (endpoint officiel avec cosd=1962-01-01, voir provenance).
  Brut atelier SHA-256
  d9484ed287ccb69d4bbf7ea75ec59a8bbe8e2523ac850f29fda58ffcaffd89e4 ;
  série préparée `serie_finance.csv` hebdomadaire (dernière
  observation par semaine ISO, 2000+, n=1408) SHA-256
  f2df92e6c0113dddb4bb9fef30f88cbfe0b93f6f3bcf0c241ef9f4c5d4a95457.
  Nature : rendement de marché publié, pas une mesure physique.
  Aucune recommandation financière. Détail :
  `provenance_finance.json`.
- hydrologie : USGS National Water Information System, débit
  journalier moyen du Mississippi River at St. Louis, MO (site
  07010000, paramètre 00060, ft³/s), via
  https://waterservices.usgs.gov/nwis/dv/?format=json&sites=07010000&startDT=1900-01-01&endDT=2025-12-31&parameterCd=00060&statCd=00003,
  agrégé mensuellement en dev22. Brut atelier SHA-256
  ed94f71f18fe35a40ee59de54935509027bf370e2f25faa550aa01eb12f1b75b ;
  série préparée `serie_hydrologie.csv` (n=1512 mois,
  1900-01–2025-12) SHA-256
  2c818f91f2ed1f20e60515208083ec07aa81d409bdc36eb4779496355084c878.
  Nature : mesure de jaugeage convertie en débit, moyenne mensuelle
  dérivée. Détail : `provenance_hydrologie.md`.

## Ce qui n'est pas dans cette campagne
Aucune donnée PDAC, aucune donnée simulée comme preuve réelle
(Ising/TFIM exclus), aucun échantillon hypothétique dans les bras
G/M. La seule série « déclarée » du test G5 est les 90 premières
valeurs SILSO réelles, appariement aux lignes arbitraire et nommé.
