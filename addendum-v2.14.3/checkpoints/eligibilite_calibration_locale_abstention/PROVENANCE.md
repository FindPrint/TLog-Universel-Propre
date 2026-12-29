# Provenance — éligibilité, calibration locale, abstention
- Demande: Zackary, 2026-12-29, les trois (porte d'éligibilité terrain
  réel neuf sujets réservés suffisants avant mixes; calibration locale
  domaine nommé sujets neufs; couverture/exactitude/abstention).
  Privé, rien publié.
- Protocole gelé avant téléchargement/calcul: PROTOCOLE_GELE.md,
  SHA-256 5bcb14675b5ee76eeabcdb4a7fe842a3fe4f5df363dda3f5276335eede2164ba.
  Amendement acquisition avant toute batterie: AMENDEMENT.md,
  SHA-256 4853911ed3032aee2afeae52f0080aac4fa6c7beda83e82a2f44e43d696e0008
  (données dans data/A_DeviceMotion_data.zip, pas en CSV libres;
  aucune batterie ni éligibilité jugée au premier lancement).
- Données réelles mesurées: MotionSense, Malekzadeh et al., iPhone 6s
  poche avant, 50 Hz, 24 sujets, dépôt GitHub mmalekzadeh/motion-sense,
  licence MIT du dépôt, https://github.com/mmalekzadeh/motion-sense .
  Jamais calculé avant dans cette lignée. Zip A_DeviceMotion_data.zip
  SHA-256 bc632abddbb1e92db31daa7b740710bc8f756f90febe385e6f1dc32ff8d92285,
  lu en mémoire, non conservé, brut non redistribué; SHA de chaque
  fichier sit_*/jog_* utilisé dans motionsense_meta.json.
- Nature des lignes: records.csv = 1 152 batteries de l'instrument
  (29 champs) sur fenêtres réelles assis/jogging, pas {1,2},
  n {512,1024}, bruit ajouté expérimental {0; 0,5; 1,5} (graines au
  protocole); cellules.csv = signes par sujet/cellule/estimateur,
  aucune moyenne de valeurs d'estimateurs.
- Instrument: monolithe 2.14.0 SHA-256
  d74a705bf20c3abb0ff2d310751edd06f815e067f55ff0db83eb4aefabee83d5,
  théorie C1-C8 SHA-256
  60717262c14c64d2602cfdd049115ec6e69c47792263891d4896682a55f03809,
  inchangés. Mixes figés: 120 paires x strates du lot synthétique
  (protocole a268a0f2), sélection sans le réel.
- Partage: calibration sujets 1-12, réservés neufs 13-24, disjoints.
- Ce qui manque: aucun autre domaine, aucun appareil/position autre,
  activités scriptées seulement, 2 réplicats par cellule, aucune
  vérité régime/prediction/clinique. Référence 4 et T_log loi non
  démontrés.
