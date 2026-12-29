# Audit V4.8.0 — 29 décembre 2026

## Verdict
Complémentaire en idées, non adoptable tel quel. Nouveautés trajectoire/bell/trio retestées: bell détecte le transitoire 8/8, mais durable 2/8, trio muet 0/8 durable et 0/8 transitoire, fausses alertes témoins 25–37,5 %. Aucune intégration, monolithe propre 2.10.0 intact.

## Provenance
- Upload Zackary `workspace/user/files/Tlog_V4_8_0_Universel_Candidate__1.py`, 31 546 lignes, 1 597 379 octets, SHA-256 `18a532162b77c2615aa4015c85d5338f215f1565358db28cbedb2b2c8b60267f`.
- Comparé monolithe propre 2.10.0 publié, 15 743 lignes, SHA `9e542869…465c2`, revérifié intact après audit.
- Protocole gelé `checkpoints/v480/PROTOCOLE_GELE.md` (amendement coût avant tout résultat: 8 graines, n=400, n_null=7), résultats `checkpoints/v480/resultats.json`, manifeste SHA.

## Sécurité statique et contrats
Aucun subprocess/os.system/socket/urllib/requests/eval/exec/pickle.load. importlib metadata/util et `__import__("numpy")` bénins en lecture; os.remove seulement tmp_csv propre; écritures sur sorties demandées. Pas de réseau.
`--verify` rc0 version 4.8.0 sections 16/16+S15; `--capabilities`/`--doctor` rc0 mais distribution affichée 3.1.0-candidate-s51; `--version` affiche 3.1.0, incohérence de version. `--regression-suite` 38/38. `--selftest-fast` rc1, 25/26, integrity=false. Donc sceau nouveau vert, ancien selftest rouge: empilement de couches, pas gouvernance unique comme le propre.

## Différent / complémentaire
V4.8.0 = lignée archive V3.1→V4.8 empilée (31 546 lignes, 201 options, F3 actif, classes anciennes C1–C4 + C5 voie2, pipeline v6.2 gelé section 07B). Nouveautés absentes du propre: trajectoire z_gap fenêtres, bell-peak transitoire, trio force/vitesse-persistance/direction d_erank/d_pr, axes perceptifs 6 lead/lag diagnostic, baseline tabulaire supervisée, découverte causale ANM/PC-lite/ICP-lite, audit nuls VAR1/covariance, tension spectrum 3x3, multi-peak, hypothèses épistémiques.
Absent de V4.8.0, présent propre: C1–C8 révisées, qualification/gouvernance unique, anti-bord/zone/pas, portes verdict/prédiction, conditions T_log, calibration D et multi-références, survie, statut gradué, figures opt-in. Les deux sont complémentaires en idées, incompatibles en étiquettes C1–C4 et contrats.

## Retest gelé (8 graines/système, n=400, fenêtres 5)
- Durable: shift détecté 2/8, flat 5/8, bell 1/8; trio LOW_SLOPE 8/8. Porte ≥70 % échouée.
- Transitoire burst: bell 8/8; trio LOW_SLOPE 8/8. Bell tient, trio non.
- Bell variance milieu: bell 2/8 seulement.
- Témoin AR1: fausses shift 3/8 (37,5 %), bell 1/8. Porte ≤20 % échouée.
- Témoin GARCH: fausses shift 2/8 (25 %). Porte échouée.
Cause trio: seuils pente duo ≥1,2 durable / ≥2,2 transitoire calibrés sur points synthétiques de la régression, jamais atteints sur trajectoires réelles du banc. Étiquettes régime du trio = verdict déguisé sans calibration témoin.

## Candidates classées
Intégrer (après réécriture propre + porte): aucune en l'état.
Tester (nouveau protocole gelé): 1) bell-peak comme lecture transitoire descriptive opt-in, calibration témoins AR/GARCH d'abord; 2) direction d_erank/d_pr comme champ descriptif (cohérent rang effectif déjà mesuré); 3) audit nuls VAR1/covariance comme témoin dormant; 4) baseline tabulaire comme comparateur supervisé étiqueté.
Refuser: adoption telle quelle, étiquettes C1–C4 anciennes, F3 actif par défaut, trio étiquettes régime, axes6 lead/lag en verdict (diagnostic instable avoué W 0,033–0,372), découverte causale en verdict, version incohérente, selftest integrity rouge.

Référence 4, T_log loi, régime et prédiction toujours non démontrés. Privé, rien publié.
