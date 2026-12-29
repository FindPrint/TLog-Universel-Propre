# Provenance — conditions→signe, axe fin, mixes conditionnés
- Demande: Zackary, 2026-12-29 15:45 EST, les trois; privé, non publié.
- Protocole gelé avant calcul: PROTOCOLE_GELE.md SHA-256
  a268a0f239168ab4080acb13c3a3508a4204e91482b2200357adefbb5c487551.
  Amendement B avant batterie B: AMENDEMENT_B.md SHA-256
  8ea7e48b7379a78c8bb1b6b07a22dc86b5818312b5be573aaee4a2880ca97ac6.
- Instrument: monolithe 2.14.0 SHA-256
  d74a705bf20c3abb0ff2d310751edd06f815e067f55ff0db83eb4aefabee83d5;
  théorie C1-C8 SHA-256
  60717262c14c64d2602cfdd049115ec6e69c47792263891d4896682a55f03809.
- Synthétique: générateurs repris de l'atlas gelé ddf260e2, graines et
  grille de conditions dans le protocole; records_conditions.csv =
  576 batteries 29 champs + conditions mesurées état bas;
  cellules_signes.csv = 2688 signes estimateur×cellule.
- Réel: MHEALTH, Banos/Garcia/Saez 2014, UCI 319, DOI 10.24432/C5TW22,
  CC BY 4.0, mesures instrumentales Shimmer2 50 Hz, étiquettes scriptées.
  URL https://archive.ics.uci.edu/static/public/319/mhealth+dataset.zip
  zip SHA-256 16ad0ce709f3f00df18f348610d15bce0884b79e2143f57f446493673f02b8e0
  (supprimé après dérivation). records_axe_fin.csv = 280 fenêtres.
  Partage sujets réutilisé du lot paires; niveaux lying/sitting/stairs
  nouveaux. Aucune redistribution du brut.
- Incidents: redémarrage machine pendant le premier lancement (aucun
  enregistrement produit, relancé); téléchargement MHEALTH incomplet
  au premier essai (zip partiel supprimé, retéléchargé, SHA conforme).
- Manques: modèle de conditions multivarié non testé; mixes
  conditionnés non testés sur réel; 5 sujets réservés; aucune clinique.
