# Pont D2 sur données réelles — rapport
# 28 décembre 2026, privé, rien publié, protocole gelé avant résultats

## Verdict d'abord

**Pont NON démontré sur données réelles.** Le pont géométrie–flot
Delta = c·(d_est − d_c), d_est = CorrelationD2 primaire, tenu en
simulé S82 (9/9 mécanismes), ne tient pas sur réel aux critères
gelés : porte monotonie lecteur échouée (0,633 < 0,70), pente c
**négative** sur ERA5 (−0,059, IC95 [−0,146 ; −0,001]), R2
calibration 0,110 < 0,30, d_c empirique non identifiable
(29,3, IC95 immense). Bras scalaire secondaire également
NON_DEMONTRE. Aucune intégration, monolithe 2.9.0 intact
(`8b81ee19…` avant/après).

En langage simple : sur le modèle simulé, plus la dimension
géométrique montait, plus le flot montait, proprement. Sur le
champ réel, c'est l'inverse dans la calibration : les années et
variables à grande dimension estimée ont un flot spatial plus
faible. La prédiction réservée bat quand même les baselines en
erreur moyenne, mais par séparation entre variables
(précipitations contre température/vent), pas par la loi affine
positive annoncée. Inverser le signe après lecture serait
recycler : non fait.

## Protocole et provenance

- Protocole gelé avant tout calcul D2/flot du lot :
  `checkpoints/pont_d2_reel/PROTOCOLE_GELE.md`, SHA-256
  `3b13051042d2f1a6139fafbd975b529020f8ad703929d8ee2cd95090e1a5eb65`.
- Script `checkpoints/pont_d2_reel/pont_d2_reel.py` (vérifie le
  SHA du protocole, importe `_d2_slope_A2` du monolithe en lecture
  seule), `resultats.json` points inclus, `run.log`, rejeu
  identique octet par octet (`run2.log`), `MANIFEST_SHA256.txt`.
- Deux crashs d'interface avant tout résultat imprimé (retour en
  couple de `_d2_slope_A2`, en-tête hydrologie non numérique),
  corrigés sans toucher protocole, seuils ni données.
- Données réelles publiques déjà provenancées
  (`checkpoints/reel_tlog/donnees/PROVENANCE.md`) : ERA5 via
  Open-Meteo CC BY 4.0, réanalyse ECMWF/Copernicus, 240 mois,
  12 lat × 24 lon, température/précipitations/vent, anomalies
  climatologie 2000–2009 ; solaire WDC-SILSO, climat NOAA Mauna
  Loa, finance FRED DGS10, hydrologie USGS Mississippi.
  Aucun téléchargement nouveau, aucun PDAC, aucun simulé comme
  preuve réelle. Nature des lignes : réanalyse et mesures
  instrumentales/publiées selon PROVENANCE.md, aucun mot humain.

## Bras G primaire — ERA5 spatial, 60 points variable × année

Géométrie : nuage 288 points de grille × 12 mois d'anomalies.
Flot : variance des moyennes de blocs spatiaux b ∈ {1,2,3,4,6},
Delta pente de −ln[u(b)/u(1)] contre ln b.
Calibration température + vent 2000–2009 (20), réservé temps
2010–2019 (20), réservé système précipitations 2000–2019 (20).
Exclusions 0/60.

- Porte monotonie bruit : d_est médian 3,20 (sigma 0) → 8,54
  (0,5) → 9,21 (1,0), gain médian +5,85, mais proportion de
  points monotones 0,633 < 0,70 gelé : **porte échouée**
  (saturation entre sigma 0,5 et 1,0, renversements individuels).
- Calibration : c = −0,059, IC95 bootstrap [−0,146 ; −0,001],
  R2 = 0,110, d_c empirique 29,3 non identifiable.
  Critères c > 0, R2 ≥ 0,30, IC d_c ≤ 4 : **3 échoués**.
- Réservé poolé 40 : MAE pont 0,210 < moyenne 0,255 et
  < baseline simple log-écart-type 0,286, Spearman 0,552 :
  **3 critères tenus**, mais lecture nommée : médianes par
  variable, précipitations d_est 2,26 / Delta 1,67 contre
  température 3,65 / 1,29 et vent 3,41 / 1,35. La prédiction
  sépare les variables, elle ne valide pas c > 0.
  MAE réservé système 0,192, réservé temps 0,227.
- Échelles réservées (secondaire) : pont micro c = −0,099,
  R2 micro 0,260, MAE macro réservé 0,522 < 0,588 moyenne,
  Spearman macro 0,164 : faible, signe toujours négatif.

## Bras M secondaire — séries scalaires, nuage retard P=12

35 segments de 192, calibration solaire + climat premières
moitiés (10), réservé finance + hydrologie et secondes moitiés
(25). Exclusions 0/35.
c = +0,008, IC95 [−0,010 ; 0,018] incluant 0, R2 = 0,157,
d_c = −2,37 IC95 [−30,5 ; 0,61], MAE réservé 0,084 < moyenne
0,087 mais > baseline simple 0,074, Spearman 0,418.
**NON_DEMONTRE** aux mêmes critères. Médianes : hydrologie
d_est 3,96 / Delta 0,324 domine le réservé système
(MAE 0,141) contre réservé temps MAE 0,011 : séparation de
systèmes, pas loi commune démontrée.

## Ce que ça veut dire, ce que ça ne veut pas dire

Veut dire : le lien affine positif géométrie–flot est, en l'état,
une propriété du modèle simulé S82, pas du champ réel testé ni
des séries réelles testées ; sur réel, dimension estimée et flot
de coarse-graining se séparent surtout par variable/système, avec
signe opposé sur ERA5. Ne veut pas dire : géométrie et dynamique
sans aucun lien réel (MAE et Spearman réservés montrent une
information prédictive de séparation), ni référence 4, ni T_log
loi, ni régime, ni prédiction démontrés. Aucun signe inversé,
aucun estimateur substitué, aucun seuil déplacé après lecture.

Limites nommées : ERA5 réanalyse anisotrope sans pondération
cos(lat), points année-variable corrélés du même champ,
N=288/P=12 hors régime S82 N=2000, géométrie et flot du même
champ annuel (observables distincts, pas indépendants),
saisonnalité scalaire brute, segments corrélés, calibration
20 points seulement. Suite seulement sous nouveau protocole
gelé : observable de flot indépendante du champ géométrique,
systèmes réels indépendants plus nombreux, lecteur D2 à bruit
d'observation contrôlé (saturation sigma nommée).
