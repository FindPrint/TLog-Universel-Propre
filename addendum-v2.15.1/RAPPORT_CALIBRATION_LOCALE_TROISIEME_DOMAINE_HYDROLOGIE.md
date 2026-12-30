# Rapport — confirmation calibration locale, troisième domaine (hydrologie)

**Verdict d'abord : non évaluable, aucun mix calculé.** La porte
d'éligibilité gelée n'est pas tenue : **33/40** stations calibration
et **30/40** stations réservées éligibles, contre **>= 34/40** des
deux côtés exigés. Selon le protocole gelé, arrêt avant toute
batterie, aucune intégration, route mixes locaux 2.15.0 inchangée,
puis bras 2 observabilité de d(w). Ce n'est ni une confirmation ni
une réfutation de la calibration locale : le terrain n'a pas fourni
assez d'unités complètes des deux côtés.

En simple : on a pris 80 jauges de rivières de l'État de Washington,
choisies à l'aveugle sur métadonnées, 40 pour calibrer et 40 neuves
pour tester, débit aux 15 minutes, été bas contre hiver haut. Trop
de jauges n'ont pas de données d'été (jauges saisonnières d'hiver)
ou ont des trous qui empêchent les fenêtres exigées. La règle gelée
dit d'arrêter plutôt que de baisser la porte après coup.

## Chiffres

- Sélection aveugle : 254 stations candidates sur métadonnées
  NWIS (WA, ST, iv, paramètre 00060, catalogue couvrant
  2013-12-01..2014-08-31), 80 premières par site_no croissant.
- Éligibilité (12 cellules x 2 niveaux x 2 fenêtres finies non
  constantes, règle identique aux bras précédents) :
  calibration **33/40 = 82,5 %**, réservés **30/40 = 75,0 %**,
  porte **>= 34/40 = 85 %** des deux côtés : **non tenue**.
- Causes d'inéligibilité (17 stations) : 11 sans aucune donnée
  d'été 2014 retournée (longueur 0, jauges saisonnières malgré un
  catalogue couvrant la période), 1 sans donnée des deux périodes,
  5 avec trous (NaN 0,1 % à 38 %) empêchant 2 fenêtres aux grandes
  cellules pas=2, n=1024.
- Mixes calculés : **non**. Batteries : **0**. Aucune sélection de
  paires, aucun réservé lu pour un signe.

## Provenance

- Source : U.S. Geological Survey, National Water Information
  System, services site et valeurs instantanées,
  https://waterservices.usgs.gov/ ; débit paramètre 00060, ft3/s,
  stations de l'État de Washington. Données publiques du
  gouvernement fédéral des États-Unis, attribution USGS.
- Protocole gelé avant téléchargement :
  `checkpoints/calibration_locale_troisieme_domaine_hydrologie/PROTOCOLE_GELE.md`,
  SHA-256 `aa43cce884c3fd6f02f5f0c8e733187ba0121d9ae40c04d6f73d01befaee1ab3`.
- Réponses : URL, tailles et SHA-256 consignés dans
  `hydrologie_meta.json` (16 réponses iv + réponse site) ; séries
  parsées en checkpoint local `series.npz`, brut non redistribué.
- Instrument : monolithe 2.15.0 SHA-256
  `4057bcb4c8b706555cfaccbb9c88ea1dd841b1af29c7d9c54714a4c26265c9be`,
  théorie C1–C8 inchangée. Aucune modification.

## Limites et lecture bornée

Le catalogue NWIS annonce une couverture de période, pas une
présence effective aux deux saisons : c'est ce que l'éligibilité a
mesuré. Choisir d'autres stations après cette lecture, ou baisser
la porte à 33/30, serait du surajustement de terrain ; non fait.
La calibration locale reste tenue sur électricité (0,867523,
gain +0,064655), reproduction tenue sur parole (0,873050) et
MotionSense (0,829, gain +0,056), gain non tenu sur WISDM
(0,837, gain +0,019), non évaluable ici et sur air Beijing.
Référence 4, T_log loi, régime, prédiction, causalité, clinique :
non démontrés. Rien publié sans mot de Zackary.
