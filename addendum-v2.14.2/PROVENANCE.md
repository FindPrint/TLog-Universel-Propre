# Provenance — addendum v2.14.2

Règle : source complète, nature des lignes, production de chaque
valeur, hachages, ce qui manque.

## Code et théorie
- Monolithe 2.14.0 inchangé (Zackary Drasse-Ménard / TagPrint),
  17 184 lignes, SHA-256
  `d74a705bf20c3abb0ff2d310751edd06f815e067f55ff0db83eb4aefabee83d5`,
  MIT pour code et textes originaux du dépôt.
- Théorie C1–C8 inchangée, SHA-256
  `60717262c14c64d2602cfdd049115ec6e69c47792263891d4896682a55f03809`.
- Aucune intégration : les portes mixes réel et multivarié ne sont
  pas tenues, donc aucune route nouvelle.

## Lot conditions / axe fin / mixes synthétique
- Protocole gelé `a268a0f239168ab4080acb13c3a3508a4204e91482b2200357adefbb5c487551`,
  amendement bras B avant batteries. Séries synthétiques générées
  par le runner (576 batteries), graines au protocole.
- MHEALTH (tiers, non relicencié) : Banos, Garcia, Saez (2014),
  UCI 319, DOI 10.24432/C5TW22, **CC BY 4.0**, mesures réelles
  50 Hz, étiquettes scriptées. Zip SHA-256
  `16ad0ce709f3f00df18f348610d15bce0884b79e2143f57f446493673f02b8e0`,
  supprimé après dérivation, brut non redistribué :
  https://archive.ics.uci.edu/static/public/319/mhealth+dataset.zip
  Dérivés inclus avec attribution (records_axe_fin.csv 280).

## Lot mixes réel neuf / multivarié
- Protocole gelé avant téléchargement
  `3f21a156953f91210fcb673a212e166e48a3df4b63f30ec35b4ac779cbb274c1`,
  amendement fenêtres avant toute batterie
  `a90a4564a76358e2d8b99f2c708506ed820c053b0923f6dc66550f7e39d17437`,
  incident zip imbriqué consigné, portes inchangées.
- PAMAP2 (tiers, non relicencié) : Reiss & Stricker, UCI 231,
  DOI 10.24432/C5NW2H, **CC BY 4.0**, mesures réelles 100 Hz,
  étiquettes scriptées, jamais calculé avant dans cette lignée.
  Zip SHA-256
  `76b3580bd5a804121f507717cb498c66a312ef5c774f4a78ac470e6558add352`,
  supprimé après dérivation, brut non redistribué :
  https://archive.ics.uci.edu/static/public/231/pamap2+physical+activity+monitoring.zip
  Dérivés inclus avec attribution (records_mixes_reel.csv 72,
  cellules_mixes_reel.csv). Sujets éligibles selon règle gelée :
  6 seulement ; 1-5 et 7-9 exclus nommés.
- Multivarié : cellules synthétiques du lot précédent réutilisées
  nommément ; réservés déjà vus par la souche univariée.

## Ce qui manque / limites
- Terrain réel mixes : 1 sujet éligible, activités scriptées,
  fenêtres chevauchantes, bruit ajouté expérimental.
- Aucun brut tiers redistribué ; reproduction = retélécharger puis
  runner, comparer hachages.
