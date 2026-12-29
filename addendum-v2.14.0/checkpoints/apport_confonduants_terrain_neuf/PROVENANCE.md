# Provenance — apport confondants, terrain neuf

- Source : Tsanas, A., Little, M. A., McSharry, P. E., Ramig, L. O.,
  Parkinsons Telemonitoring, UCI Machine Learning Repository id 189,
  DOI 10.24432/C58C8W, licence CC BY 4.0,
  https://archive.ics.uci.edu/dataset/189/parkinsons+telemonitoring
- Fichier téléchargé après gel du protocole :
  https://archive.ics.uci.edu/ml/machine-learning-databases/parkinsons/telemonitoring/parkinsons_updrs.data
  911 261 octets, SHA-256
  f2c7d5025dec4e92e7feae367a5f7ccf58789a10ac6b54bdf15976c599f9dd39.
  Brut non conservé ici, retéléchargeable à la source par runner.py.
- Nature des lignes : 5 875 enregistrements vocaux de 42 sujets,
  mesures de dysphonie dérivées par les auteurs, motor_UPDRS
  interpolé linéairement par les auteurs, âge/sexe/test_time
  déclarés comme confondants. Aucune conclusion clinique.
- Production des valeurs : protocole gelé SHA-256
  435e87d5d83d9d82e7e74b602540de704ee522e188cebb4b10f58c5bbd69177b
  avant téléchargement ; découpage sujets par hash, plafond
  50 lignes/sujet, label médiane calibration, route monolithe
  2.14.0 SHA-256
  d74a705bf20c3abb0ff2d310751edd06f815e067f55ff0db83eb4aefabee83d5.
- Ce qui manque : centre, appareil, traitement, sévérité de base
  non fournis ; confondance résiduelle possible ; étiquette
  interpolée, pas mesurée à chaque ligne.
