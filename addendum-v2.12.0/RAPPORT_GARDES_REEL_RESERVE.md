# Gardes 2.12.0 sur réel réservé groupé — verdict

**Verdict : gardes tenues sur réel réservé, gain non tenu. Aucune intégration nouvelle, monolithe 2.12.0 inchangé par ce test.**

En simple : sur un autre domaine (activité smartphone), sujets réservés jamais vus, le score sépare presque parfaitement mais l'amplitude seule aussi ; la garde dit honnêtement PAS_DE_GAIN au lieu de vendre le score.

## Provenance
UCI Human Activity Recognition Using Smartphones, Anguita et al. 2013, UCI ML Repository id 240, CC BY 4.0, téléchargé 2026-12-29, zip SHA-256 c00b803081a5c797cd5e4b83700a9810b38d53d9d84e01917e090e1fdbc81031. Protocole gelé avant téléchargement SHA 810f7466…, amendement stride 4 rotation avant résultats. Calibration train officiel 7 352 fenêtres / 21 sujets, réservé test officiel 2 947 / 9 sujets, aucun sujet commun. Label marche vs statique. Baseline log_rms. Score moyenne z 5 traits hors baseline, directions calibration.

## Chiffres
- Rotation 6 runs, primaire toujours EVALUABLE ; axe spectral BORD_NON_EVALUABLE exclu de l'éligibilité dans 2 runs.
- Réservé : AUC score 0,999796, AUC baseline 0,998552, gain +0,001244 contre >0,03 exigé : PAS_DE_GAIN_HORS_ECHANTILLON. Plafond : baseline déjà quasi parfaite.
- Nul intra-groupe 199 : p=0,465.
- Refus : sans baseline REFUSE_BASELINE_ABSENTE ; sans groupe abstention sans p ; fuite groupe REFUSE_FUITE_GROUPE code 2 (premier test fuite mal construit nommé en erratum, retest correct).

Limites : tâche facile au plafond, gain impossible à démontrer ici ; gardes d'instrument, pas preuve de signal. Référence 4, T_log loi, régime, prédiction non démontrés. Aucune conclusion clinique.
CSV : checkpoints/gardes_reel_reserve/fenetres.csv, evaluation.csv, snapshots_calibration.csv, dictionnaire_colonnes.csv.
