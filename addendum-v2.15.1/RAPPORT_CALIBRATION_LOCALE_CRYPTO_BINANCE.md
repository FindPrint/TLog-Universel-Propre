# Rapport — confirmation calibration locale, crypto Binance spot horaire

**Verdict d'abord : porte complète non tenue, aucune intégration,
monolithe 2.15.0 et théorie C1–C8 inchangés.** Reproduction locale
très forte sur symboles réservés neufs (**3 262/3 615 = 0,902351**,
porte 0,60 tenue), mais gain de conditionnement **+0,004107**, sous
la porte gelée **+0,03** : confirmation complète non tenue, porte
jamais déplacée après lecture.

En simple : apprendre les paires d'estimateurs à réactions opposées
sur 40 paires crypto, puis les tester sur 40 paires neuves du même
marché, se reproduit très bien (90,2 % de signes opposés). Mais
conditionner par les strates n'ajoute presque rien (+0,004) parce
que les mêmes paires hors strate font déjà 0,898 : le plafond est
presque atteint sans conditionnement. C'est le même motif que
WISDM (reproduction 0,837, gain +0,019 non tenu), en plus fort.

## Chiffres

- Terrain : Binance spot, paires USDT TRADING, complétude par
  existence des 24 fichiers mensuels horaires officiels 2021+2023
  vérifiée avant valeurs (amendement daté : 2019+2021 impossible,
  5 retenus/240 vérifiés, aucune valeur lue), sélection aveugle
  alphabétique, 80 symboles, calibration 40 / réservés neufs 40.
  Observable : rendement logarithmique horaire, axe 2021 → 2023.
- Protocole gelé SHA-256
  `51184067dd529b60e8e1be3a179746b7a9cc423d201c3271e6d3a41a849a0f11`,
  amendement avant valeurs, incident redémarrage consigné.
- Éligibilité : **40/40 et 40/40**, porte ≥ 34/40 tenue.
  Batteries : **3 840**.
- Sélections en calibration seulement : **26** paires × strates
  (≥ 60 cellules évaluables, ≥ 75 % opposées en calibration).
- Réservés neufs : **40/40** symboles évaluables, **3 615**
  cellules-paires évaluables, opposées **3 262**, proportion
  **0,902351** (porte 0,60 tenue); hors strate **0,898244**
  (7 233 évaluables); gain **+0,004107** (porte +0,03 **non
  tenue**). Porte complète : **non tenue**.
- Par strate : bruit0_perbas 1 239/1 385 = 0,894585;
  bruitpos_perbas 2 023/2 230 = 0,907175. Aucune sélection en
  périodicité haute.
- Lecture bornée : calibration locale reproductible dans ce
  domaine nommé au sens reproduction, apport du conditionnement
  non démontré ici. Après électricité porte complète tenue
  (0,867523, gain +0,064655), parole reproduction tenue (0,873050),
  WISDM gain non tenu, hydrologie/air/météo non évaluables.
  Unités non indépendantes (marché commun). Ni motif universel,
  ni transfert sans recalibration, ni régime, prédiction,
  causalité, clinique, conseil financier. Référence 4, T_log loi,
  régime et prédiction non démontrés.

## Provenance

Binance, exchangeInfo public
https://data-api.binance.vision/api/v3/exchangeInfo (SHA-256 et
taille consignés dans `crypto_meta.json`; le SHA varie entre
appels, horodatage serveur inclus) et fichiers mensuels officiels
https://data.binance.vision/data/spot/monthly/klines/
(URL, taille et SHA-256 des 1 920 fichiers dans
`crypto_meta.json`). Attribution Binance; données tierces non
relicenciées, brut non redistribué, dérivés agrégés seulement
(records/cellules). Nature des lignes : mesures de marché
instrumentales (clôtures horaires), rendements calculés par le
runner. Ce qui manque : indépendance entre paires et un gain de
conditionnement au-dessus du plafond hors strate.
