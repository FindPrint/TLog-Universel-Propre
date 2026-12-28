# Réel T_log + route survie — 28 décembre 2026

Verdict d'ensemble : **procédure conditions tenue sur données réelles en calibration dans le domaine nommé (4/5), mécanisme déclaré sans corrélation rejeté, aucun R réel proche de 4 ; route survie intégrée, portes gelées 12/12. Référence 4 universelle, T_log loi, régime et prédiction restent non démontrés. Privé, rien publié.**

## 1. Conditions T_log sur données réelles publiques

Rapport complet : `RAPPORT_REEL_TLOG.md`. Protocole gelé avant ajustement réel `9a0d1605…`, tolérances gelées R ±0,25, s ±0,15, ratios RMSE ≤2.

Bras G, vrai axe D=1/2/3, champ ERA5 via Open-Meteo (ECMWF/Copernicus, CC BY 4.0, provenance complète au checkpoint) :
- Mécanisme moyenne de bloc iid déclaré (R=0, s=1) : NON_DEMONTRE, R̂=0,0738, ŝ=0,7148, champ corrélé.
- Calibration A 2000–2009 → B 2010–2019 jamais vu : tenu, ΔR=0,134, Δs=0,105, ratio 1,18, IC95 large.
- Refus sans conditions et même SHA A=B : rc 2, tension null, corrects.
- Série SILSO déclarée : garde m bloque, NON_DEMONTRE cohérent.

Bras M, axe d'ordre de moment p nommé non-spatial, séries atelier provenance revérifiée SHA :
- Solaire SILSO tenu, climat CO2 NOAA tenu avec réserves (faiblesse plancher |s| nommée, non corrigée après coup), finance DGS10 FRED tenu (ŝ=−0,499 ≈ p/2), hydrologie USGS NON_DEMONTRE.
- Refus sans conditions 4/4 ; transferts croisés solaire↔finance rejetés 2/2 : la calibration ne voyage pas entre domaines.

Lecture : même procédure partout, référence calibrée valable domaine nommé seulement, refus honnête hors conditions. Aucun R̂ réel proche de 4 (environ 0 ou négatifs). Prochaine preuve : mécanisme déclaré non trivial tenu sur réel, tolérances resserrées gelées d'avance, garde sur |s| de calibration.

Écart nommé : protocole gelé sous monolithe 2.6.0, exécution sous 2.7.0-survie régénéré par chantier parallèle ; module conditions inchangé, ré-exécution à résultats identiques, manifeste 62 fichiers vérifié.

## 2. Route survie réécrite propre

Rapport complet : `RAPPORT_SURVIE.md`. Aucun code V3 externe copié, réécriture depuis spécification durée/événement. Protocole gelé avant code `fede61c6…`, portes 12/12.

Intégrée : monolithe 2.7.0-universel-propre-survie, 13 753 lignes, SHA-256 `dd024074d2dc2ddabac80ea5670b2e92d2d8e06533d69380998721a895ce2d35`, sceau vérifié, schéma v7, archive intacte `a17b6068…`.

Route opt-in `--survie` agnostique : qualification avant mesure, censure à droite explicite hypothèse nommée, Kaplan-Meier, log-rank, Cox propre numpy, baselines KM global et exponentielle, hors échantillon concordance et Brier IPCW, anti-bord abstention nommée, non certifié, jamais diagnostic, verdict_regime null, prediction NON_DEMONTREE toujours.

Chiffres synthétiques à vérité connue : HR mesuré 0,328 pour vrai 0,333, concordance hors échantillon 0,624, Brier modèle 0,194 < baseline 0,214 ; témoin nul aucun faux signal ; refus 13/13 ; selftest 21/21 ; équivalence routes existantes 0 feuille mesurée différente hors gouvernance.

Limites : pas d'oracle externe, Schoenfeld approximation nommée, aucune porte prédiction domaine nommé dans la route.
