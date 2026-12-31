# Amendement sélection — avant toute valeur de série
Date: 2026-12-30 (America/Toronto), après gel du protocole
`b7a672fe10290595cce26e985b1203c201491d147197b4cc392ba5e9453bb3bc`,
avant lecture de toute valeur WSPD, de tout signe et de toute
éligibilité de série.

Constat sur métadonnées seulement (station_table.txt, SHA-256
7f7e9f3ae84e84aff9e69a3a6104c02dc06a9cfbd9d3a37c4f31d3546539595f,
1 947 lignes): le type déclaré est en casse mixte — les bouées
NDBC classiques sont « 3-meter foam buoy », « 6-meter NOMAD buoy »,
etc. (minuscule), alors que « Buoy » majuscule désigne surtout des
stations étrangères, Atlas et DART tsunami sans archive stdmet
historique NDBC. Le protocole gelé exigeait des « identifiants
utilisables dans l'URL historique ».

Amendement, sélection aveugle présence seulement:
- Type bouée: type déclaré contenant « buoy » insensible à la
  casse, à l'exclusion des types contenant « DART » ou « Tsunami »
  (pas d'observable vent stdmet par construction documentée).
- Type côtier: type déclaré contenant « C-MAN » (inchangé).
- Dans chaque type, identifiants triés croissant; on retient les
  40 premières stations dont les deux fichiers historiques
  {station}h2019.txt.gz et {station}h2020.txt.gz existent
  (requête HEAD 200 seulement, aucune valeur lue). Présence
  d'archive = métadonnée, comme l'intersection de présence du
  terrain vélo.
- Partage inchangé: calibration 20 premières de chaque type,
  réservés 20 suivantes de chaque type.
- Tout le reste du protocole gelé est inchangé: observable,
  axe, cellules, graines, éligibilité >= 34/40 des deux côtés,
  règle future primaire (N_min commun 60, sélections >= 3 % des
  candidates éligibles et >= 10, reproduction >= 0,60, gain
  >= +0,03), ancienne règle descriptive seulement.
Si moins de 40 stations par type passent la présence HEAD: arrêt,
verdict non évaluable nommé, aucun mix.
