# Provenance — calibration locale WISDM 25/26

- Demande: Zackary Drasse-Ménard, 2026-12-30, les trois —
  éligibilité WISDM d'abord, calibration locale 25/26,
  publication ensuite.
- Protocole gelé avant téléchargement/calcul:
  PROTOCOLE_GELE.md, SHA-256
  77907d30dd97b12c7d1ee9108322d1081fc2b540ca380fc49776817c3432aa91.
- Instrument: monolithe 2.14.0, 17 184 lignes, SHA-256
  d74a705bf20c3abb0ff2d310751edd06f815e067f55ff0db83eb4aefabee83d5;
  théorie C1-C8 SHA-256
  60717262c14c64d2602cfdd049115ec6e69c47792263891d4896682a55f03809.
  Aucune intégration (gain +0,019 < porte gelée +0,03),
  monolithe et théorie inchangés.
- Données: WISDM Smartphone and Smartwatch Activity and
  Biometrics Dataset, Weiss (Fordham WISDM Lab), 2019, UCI
  Machine Learning Repository dataset 507,
  https://archive.ics.uci.edu/dataset/507,
  DOI 10.24432/C5HK59, licence CC BY 4.0 (page UCI).
  Archive téléchargée après gel depuis la source officielle
  UCI: wisdm-dataset.zip, 309 713 877 octets, SHA-256
  1cf32e8d3a0ecc101bd299fba22545273dcb7de1c9565e0b7844abdfbc6b1695.
  Fichiers utilisés: raw/phone/accel/data_<sujet>_accel_phone.txt,
  sujets 1600-1650, SHA par fichier dans wisdm_meta.json.
  Nature des lignes: mesures instrumentales accéléromètre
  téléphone en poche, 20 Hz nominal, codes d'activité
  scriptée D (assis) et B (jogging); observable = magnitude
  3 axes calculée par le runner. Brut non redistribué dans
  l'addendum (dérivés agrégés seulement), attribution
  Weiss/UCI/DOI conservée. L'archive brute locale n'est pas
  incluse au checkpoint publié; son SHA ci-dessus permet de
  vérifier un retéléchargement officiel.
- Production des valeurs: runner run_wisdm.py (ce dossier),
  mêmes conditions que MotionSense (pas {1,2}, n {512,1024},
  bruit ajouté relatif {0; 0,5; 1,5}, 250 échantillons
  rejetés par essai, 2 fenêtres), graines
  2026129001 + sujet*100000 + cellule*1000 + niveau*100 +
  replicat. Sélection des paires sur sujets calibration
  éligibles seulement; test unique sur réservés neufs.
  Aucune moyenne de valeurs d'estimateurs.
- Sorties: wisdm_meta.json (éligibilité, longueurs, SHA),
  records.csv (2 352 batteries), cellules.csv (signes par
  sujet/cellule/estimateur), resultats.json, run.log.
- Ce qui manque: aucun essai jogging téléphone pour les
  sujets 1609 et 1616 (exclus à l'éligibilité); taux réel
  par sujet non certifié (polling possible); pas de
  gyroscope ni de montre utilisés; domaine d'une autre
  nature non testé; confirmation complète non tenue
  (gain contre hors strate), donc aucune route intégrée.
- Licences: code et textes originaux MIT; WISDM CC BY 4.0
  avec attribution; aucun brut tiers redistribué ici.
