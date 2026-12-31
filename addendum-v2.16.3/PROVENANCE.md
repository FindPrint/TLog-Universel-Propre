# Provenance — deux pistes restantes (2026-12-30)
- Demande: Zackary, 30 décembre 2026 21:16 EST, « Les deux pistes restantes »
  (permutation D atteignable ; prédiction autre tâche sans plafond).
- Protocole gelé avant valeurs: PROTOCOLE_GELE.md, SHA-256 dans PROTOCOLE_GELE.sha256.
- Données: simulations propres seulement, graines du protocole (Ising A 501..505,
  B 601..605 par D=2,3,4,5 ; prédiction train 41001..41400, test 42001..42400).
  Aucun brut tiers, aucune redistribution tierce.
- Tc Ising déclarés approchés dans le protocole (2,269185 ; 4,5115 ; 6,680 ; 8,778) ;
  limite taille/dimension nommée.
- Code: run_deux_pistes.py ; calibration Bernoulli du monolithe 2.16.2
  (SHA-256 c0602ed7073664f5644068a5bc08fa7b1ccde97979b4764accc807b7a8122796),
  théorie C1-C8 inchangée (60717262c14c64d2602cfdd049115ec6e69c47792263891d4896682a55f03809).
- Sorties: traj_observables.csv (dérivé agrégé par trajectoire), resultats.json, run.log.
- Ce qui manque: aucune donnée réelle; verdicts bornés aux simulations nommées.
