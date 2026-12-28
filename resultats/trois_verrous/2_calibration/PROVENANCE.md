# Provenance — verrou 2, 28 déc. 2026

- Demande : Zackary, 28 déc. 2026, verrou 2 (calibration A élargie,
  test B neuf, candidats saturation/transition/surge + témoins
  négatifs). Privé, rien publié.
- Instrument : monolithe propre 2.3.0
  `~/workspace/tlog-prive-niveau-superieur/monolith/TLog_Universel_Propre.py`,
  SHA-256 `3d541225e7f79b150254e14d0223440c55221939d2e3508c5aaf49300feab5b6`,
  11 116 lignes, inchangé pendant le verrou ; route opt-in
  `--evaluate-gates` seulement pour B, `ancres_c1_c8` (n_null=0,
  graine 20261228) pour les tensions A.
- Précédent : `checkpoints/portes_systemes/` et
  `RAPPORT_PORTES_SYSTEMES.md` (calibration A 7 balayages, candidat
  transition 6/12 B, témoins abstention 4/4, prédiction 0/16,
  T_log 0/16). Aucune donnée du précédent réutilisée : graines A
  110000+, B 210000+/220000+, disjointes du précédent (101–213).
- Protocole : `PROTOCOLE_GELE.md` écrit et haché avant toute
  génération (SHA-256
  `f78bad0c0a225b65598b7f834eaea1560b66dc990da753c1d48aefa6969f481f`),
  code gelé par SHA dans le protocole, une déviation mécanique nommée
  dans `DEVIATIONS.md` (chemin corrigé, avant génération B).
- Nature des lignes : séries synthétiques maison uniquement, aucune
  mesure instrumentale réelle, aucun mot humain encodé. Générateurs
  dans `scripts/generateurs.py` : Ising 2D damier Metropolis
  (continuation, flux moyennés sur 8 instantanés), TFIM 1D
  diagonalisation exacte éparse (déterministe), Kuramoto fréquences
  gaussiennes N(0,1) (R moyenné sur 100 pas), branchement avec
  immigration en ensemble, logistique en ensemble de conditions
  initiales, réponses génériques analytiques + bruit gaussien,
  témoins blanc/AR1/sinus/Ising stationnaire. Fenêtres, observables
  et flux principaux par régime : protocole gelé et `scripts/plan.py`.
- Étiquettes de régime : définies par construction (fenêtre/observable)
  et vérifiées par mesures indépendantes du monolithe
  (`scripts/mesures.py`, profil de pente), critères gelés ; non
  confirmées exclues de A (20/99), signalées en B (15/66 régime),
  jamais ré-étiquetées. Vérités externes (Tc Ising 2,269185, hc TFIM
  1, Kc Kuramoto ~1,596, branchement m=1, accumulation logistique
  3,5699) utilisées post-hoc seulement, jamais dans le pipeline.
- Calibration : dérivée du jeu A seulement (79 séries confirmées),
  règle gelée `scripts/calibration_A.py`, écrite et hachée avant
  génération B (`calibration_externe_A.json` SHA-256
  `0a18da57a4a1efa5f392f087d10ebc23cbbd716cee4d3356c6566fc6d0050d6d`) ;
  d_ref par classe = médianes A transition, jamais 4 figé.
- B : 78 séries à identifiants neutres, correspondance système/régime
  dans `plan_B.json` hors des entrées du monolithe ; protocoles JSON
  par série dans `protocoles/` ; sorties brutes dans `runs_B/`
  (rc 0 partout) ; résumé `resume_B.json`/`.csv` par
  `scripts/resume_B.py`, lecture seule.
- Hachages : `MANIFEST_SHA256.txt` couvre tous les fichiers du
  checkpoint sauf lui-même. Environnement : Python 3.12, numpy 1.26.4,
  scipy 1.11.4 (mesurés sur la machine le 28 déc. 2026).
- Ce qui manque : aucune donnée réelle ; TFIM sans variation de
  graine ; étiquettes surge/logistique souvent non confirmées aux
  critères gelés ; multiplicité entre runs non corrigée ; aucun
  candidat obtenu, donc aucune validation de régime, de prédiction
  ni de T_log universel. Candidat ≠ régime démontré.
