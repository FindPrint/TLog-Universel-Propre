# Rapport — biologique longitudinal vs transversal

Verdict: longitudinal fort mais porte gain baseline non tenue; transversal axe entropie non tenu, ne surpasse pas le temps. Aucune intégration, privé, rien publié.

En simple: sur sujets réservés jamais vus en calibration, les traits EEG distinguent fenêtres d'événement et fenêtres lointaines avant événement AUC 0,886. Mais RMS seul fait déjà 0,864, gain +0,022 sous +0,03 gelé. Ordonner les snapshots transversaux par entropie spectrale casse: AUC 0,376 réservés, direction calibrée inversée dehors, sensibilité seuil 12,5%, spécificité 88,0%.

Provenance: CHB-MIT Scalp EEG Database v1.0.0, Guttag 2010, Children's Hospital Boston/MIT, PhysioNet DOI 10.13026/C2K01R, licence ODC-By-1.0. EEG instrumental 256 Hz, événements onset/offset annotés, dates surrogate relations temporelles conservées. Téléchargement partiel HTTP Range fenêtres onset-600 à fin+300, métadonnées .meta et SHA manifeste. Calibration chb01,chb02,chb03,chb05; réservés sujet-disjoints chb08,chb09,chb11,chb13,chb14,chb18,chb19,chb22. Même centre: pas cohorte institution externe, limite majeure. chb21 exclu car même personne que chb01 selon documentation.

Protocole gelé avant EDF/résultats SHA 2edb088b... Fenêtres 10s, primaire event vs far_pre [-600,-120), 222 fenêtres calibration, 440 réservées dont 56 event, 384 far_pre. Traits médiane canaux EEG: log RMS, log line length, entropie spectrale, band ratio, Hjorth mobility, zero-cross. Logistique propre L2 faible, standardisation calibration seulement. Baselines RMS 0,864, line length 0,731 réservés.

Par sujet réservé AUC longitudinal: chb08 0,988, chb09 1,000, chb11 0,938, chb13 0,717, chb14 0,323, chb18 1,000, chb19 0,917, chb22 1,000. Hétérogénéité réelle, chb14 inverse.

Transversal: snapshots mêmes fenêtres sans temps/sujet en entrée, axe déclaré entropie spectrale. Il ne surpasse pas: AUC 0,376 contre longitudinal 0,886. Cela falsifie cet axe, pas le transversal en général. Le score traits lui-même n'utilisait pas le temps comme variable; la lecture longitudinale est l'ordre et l'ancrage événement, pas une preuve que le temps ajoute au-delà des traits. Suite seulement nouveau protocole: axe transversal déclaré d'avance autre état physiologique, cohorte institution externe, sujets neufs, sans recycler entropie ni choisir axe sur réservés.

Incident parser nommé: canaux factices '-' à plage digitale nulle produisaient NaN chez 3 sujets; exclusion canaux factices/non-EEG réparée avant verdict, protocole inchangé.

Aucune conclusion clinique, diagnostic ou prédiction de crise. Discrimination descriptive event vs far_pre seulement. Référence 4, T_log loi, régime, prédiction non démontrés. Contention Lorenz parallèle nommée, calcul séquentiel léger.

CSV: evenements.csv, fenetres_longitudinal.csv, snapshots_transversal.csv, dictionnaire_colonnes.csv dans checkpoints/bio_longitudinal_transversal/.
