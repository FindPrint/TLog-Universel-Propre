# Provenance — addendum v2.15.4, question sélections

- Question posée après publication v2.15.3 (texte vérifié 16/16
  écart 0, tête `395c3b37340ac6ffc0bba288acd5e97991173646`), choix
  Zackary 30 décembre 2026 19:36 EST.
- Protocole gelé avant analyse nouvelle :
  `checkpoints/question_selections/PROTOCOLE_GELE.md`, SHA-256
  `102e621656171c8b867a2e0c8a991b2b61549cfc28665163ed6ad63e302a9b98`.
- Données relues : `cellules.csv` dérivés des 7 checkpoints
  d'origine (MotionSense, WISDM, électricité, parole, crypto, vélo,
  aéroports), déjà publiés dans les addenda v2.14.3 à v2.15.3 avec
  leurs protocoles gelés, manifestes SHA-256 et provenance propre
  (sources tierces nommées là ; brut non redistribué, aucune donnée
  tierce nouvelle dans cet addendum).
- Nature des lignes : cellules dérivées (signes d'estimateurs par
  sujet × condition), pas de mesure instrumentale nouvelle.
  Analyse descriptive sur terrains déjà lus : aucune porte jugée,
  aucun PASS, aucune sélection refaite sur réservés.
- Production : `run_selections.py` (bootstrap sujets graine
  20261230, 1 000 tirages ; binomial exact), sorties
  `resultats.json` et `synthese_terrains.csv`. Validation : les 7
  comptes historiques de sélections reproduits à l'unité.
- Manque : aucune validation sur terrain neuf d'une règle future ;
  toute règle proposée devra être gelée puis testée sur terrain
  neuf. Monolithe 2.15.0 et théorie C1–C8 inchangés, livrés dans
  l'addendum v2.15.1.
