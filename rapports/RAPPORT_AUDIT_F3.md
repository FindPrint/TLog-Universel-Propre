# Audit F3 section 09 — 27 décembre 2026, lecture seule
Ajout de Zackary 11 h 44. Aucune suppression, rien enlevé sans son mot.
Comparaison moteur natif _v25_legacy_battery contre
f3_compute_29_estimators, mêmes séries, graine 20261227 : Ising
bin200 colonne m, sinus n=500, bruit blanc n=500, Lorenz x n=500,
Hénon n=500. Détail checkpoints/refactor_profond/audit_f3.json,
script audit_f3.py hors monolithe.

## Champs identiques et divergents
Identiques à 1e-9 sur les 5 séries, 9 champs : Katz, Petrosian,
Sevcik, PermutationEntropy, FisherInfo, LZ76_Witness,
MultifractalDeltaAlpha, SingularityFmax, et MFA_Dim 4/5,
SpectralDimension 4/5. Par série : 9, 12, 10, 11, 10 champs
identiques sur 29.
Divergents partout ou presque : Higuchi, DFA_Dim, CorrelationD2,
InformationD1, TwoNN, VisibilityGraph, LevinaBickel, PCAIntrinsic95,
GraphDimension, SpectralBeta/R2/BruteInfo/Regime, Hurst, HurstRS_Raw,
SampleEn, 0/5. Écarts maximaux observés : InformationD1 3,55 et
LevinaBickel 2,41 sur bruit blanc, PCAIntrinsic95 2,35, CorrelationD2
1,28 sur Ising. Causes : plongement, échelles et gardes différents,
pas une erreur unique. Mêmes 29 clés, aucune clé supplémentaire.
Coût : natif 0,74-0,88 s par batterie, F3 0,07-0,14 s, environ
6 à 10 fois plus rapide, au prix de gardes et d'échelles différentes.

## Uniques F3, sans équivalent natif direct
f3_detection_scores : scores level/variance/dynamic/anchor_shear,
0,18 s Lorenz. f3_compute_holographic_state : état holographique,
ancres, qualification, 0,10 s. f3_causal_early_warning : trajectoire
et alertes préfixe, 0,05 s. f3_map_tdcnw_card : carte cellules,
p_global_robust, 5,6 s à n_null=5. f3_calibrated_29_matrix,
f3_joint, f3_pregate_null_regime : calibration par surrogats propre à
F3. Générateurs Hénon/Lorenz/AR1 : fixtures de test dans le monolithe,
à sortir vers les tests externes si Zackary le dit.

## Recommandation par fonction
- Garder témoin dormant : tout le moteur 29 champs F3, preuve de
  divergence chiffrée ci-dessus ; le relier aux classes exigerait de
  choisir une échelle par champ divergent, décision scientifique.
- Relier aux classes, candidat : scores de détection et état
  holographique comme lectures descriptives, après protocole gelé.
- Enlever, seulement sur le mot de Zackary : générateurs de fixtures
  du monolithe vers les tests externes ; doublons identiques 9 champs
  si un jour F3 est fusionné.
- Ne pas enlever : early warning et carte TDCNW, uniques, non testés
  contre vérité terrain dans cet audit.
Limite : 5 séries, pas de vérité terrain par champ, coût machine du
jour sous contention possible.
