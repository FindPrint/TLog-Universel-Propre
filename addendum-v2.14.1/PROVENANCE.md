# Provenance — addendum v2.14.1

Règle : source complète, nature des lignes, production de chaque
valeur, hachages, ce qui manque.

## Code et théorie
- Monolithe 2.14.0 inchangé (Zackary Drasse-Ménard / TagPrint),
  17 184 lignes, SHA-256
  `d74a705bf20c3abb0ff2d310751edd06f815e067f55ff0db83eb4aefabee83d5`,
  MIT pour code et textes originaux du dépôt.
- Théorie C1–C8 inchangée, SHA-256
  `60717262c14c64d2602cfdd049115ec6e69c47792263891d4896682a55f03809`.
- Aucune intégration dans cet addendum : la porte paires réel n'est
  pas tenue, donc aucune route nouvelle.

## Atlas synthétique
- Séries générées par le runner du checkpoint (AR1, logistique,
  sinus+bruit, Lorenz en calibration ; Hénon, Mackey-Glass, fBm,
  double-puits en réservé), graines gelées au protocole
  `ddf260e28bfda3bad07217b965d1da1f7f4baf921325b2cf9fc5f843835453ee`.
- 288 batteries de 29 champs, aucune moyenne de valeurs.

## MHEALTH (tiers, non relicencié)
- Banos, Garcia, Saez (2014), UCI ML Repository 319,
  DOI 10.24432/C5TW22, **CC BY 4.0**. Mesures instrumentales réelles
  (Shimmer2 50 Hz), étiquettes d'activité du protocole scripté.
- Zip source SHA-256
  `16ad0ce709f3f00df18f348610d15bce0884b79e2143f57f446493673f02b8e0`,
  supprimé après dérivation, retéléchargeable à
  https://archive.ics.uci.edu/static/public/319/mhealth+dataset.zip
- Dérivés inclus avec attribution : records.csv (160 fenêtres,
  29 champs), cellules_paires.csv (240 cellules), resultats.json.
- Protocole gelé avant téléchargement, SHA-256
  `baba111c5450005c69c2d2c51c468f40ab614e005f27f8e19a90715fccfbd6a4`.

## Ce qui manque / limites
- 5 sujets réservés seulement, activités scriptées, session unique.
- Ordre onset sur 4 niveaux : résolution grossière, tenu dégénéré.
- Aucun brut tiers redistribué ; reproduction = retélécharger puis
  runner, comparer hachages.
