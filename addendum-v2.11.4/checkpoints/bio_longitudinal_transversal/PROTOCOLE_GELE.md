# Protocole gelé — biologique longitudinal vs transversal
Date gel: 2026-12-29 avant téléchargement EDF et avant résultats.
Question: signal physiologique continu multi-sujets événements datés; transversal snapshots ordonnés axe déclaré peut-il égaler/surpasser lecture temporelle, sans fuite?
Source: CHB-MIT Scalp EEG Database v1.0.0, Guttag 2010, PhysioNet DOI 10.13026/C2K01R, ODC-By-1.0. EEG instrumental 256 Hz, événements annotés onset/offset secondes. Dates surrogate, relations temporelles conservées.
Sélection déterministe avant résultats: premier fichier par sujet avec onset >=900s et durée >=20s, sujets calibration chb01,chb02,chb03,chb05; réservés sujets disjoints chb08,chb09,chb11,chb13,chb14,chb18,chb19,chb21. Note chb21 même personne que chb01 selon doc: exclu réservés pour fuite identité, remplacé chb22. Validation sujet-disjointe même centre, pas cohorte institution externe: limite nommée.
Fenêtres 10s non chevauchantes relatives onset: far_pre [-600,-120), peri_pre [-120,0), event [onset,end) fenêtres entièrement dedans si possible sinon chevauchantes marquées, post [end,end+300). Primaire event vs far_pre.
Canaux EEG seulement, exclure ECG/VNS/annotations. Agrégation médiane canaux par fenêtre.
Traits: log_rms, log_line_length, spectral_entropy, band_ratio_theta_alpha_beta (4-30 / 0.5-45), hjorth_mobility, zero_cross_rate.
Longitudinal: ordre chronologique conservé; score logistique L2 traits standardisés calibration sujets seulement; baselines log_rms seul, line_length seul, proximité temporelle (abs distance onset) descriptive.
Transversal: mêmes fenêtres snapshots sans temps ni sujet en entrée; axe déclaré spectral_entropy croissant; scan seuil calibré calibration; AUC axe event vs far_pre réservés; score transversal traits sans temps même logistique pour comparaison.
Portes: longitudinal tenu si AUC réservée >=0.70 et >= baseline RMS +0.03. Transversal surpasser temps si AUC axe >=0.70 et >= AUC longitudinal -0.02. Abstention si <3 sujets réservés utilisables ou traits manquants >20%.
Aucune conclusion clinique, diagnostic, prédiction crise. Discrimination descriptive event vs far_pre seulement.
CSV livrés: evenements.csv, fenetres_longitudinal.csv, snapshots_transversal.csv, dictionnaire_colonnes.csv, resultats.json, provenance SHA.
Contention: Lorenz parallèle nommé, calcul séquentiel léger.
