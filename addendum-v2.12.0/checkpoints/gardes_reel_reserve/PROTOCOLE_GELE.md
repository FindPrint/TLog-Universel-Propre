# Protocole gelé — gardes 2.12.0 sur réel réservé groupé (2026-12-29, avant téléchargement)
Jeu: UCI Human Activity Recognition Using Smartphones (Anguita et al. 2013), autre domaine (activité smartphone), sujets groupés, split officiel train/test sujets disjoints. Licence CC BY 4.0 (UCI ML Repository id 240).
Calibration = train officiel, réservé = test officiel, aucun réglage sur réservé.
Signal: total_acc x/y/z, norme par échantillon, fenêtres officielles 128 @50Hz.
Traits par fenêtre: log_rms (baseline déclarée), hjorth_mobility, zero_cross_rate, spectral_entropy, band_ratio, log_line_length.
Label binaire gelé: dynamique (1,2,3 marche) =1, statique (4,5,6) =0.
Score gelé: moyenne z (calibration) des 5 traits hors baseline, directions signe AUC calibration seulement.
Rotation: entrée calibration traits seuls sans label/groupe/score, --rotation --politique-primaire abstention, familles déclarées amplitude(log_rms,log_line_length)/forme(hjorth_mobility,zero_cross_rate)/spectral(spectral_entropy,band_ratio). Porte: primaire jamais BORD_NON_EVALUABLE.
Évaluation gardée: --evaluation-gardee score/baseline log_rms/label/groupe sujet/bloc train-test, gain-min 0.03. Porte gain: AUC score - AUC baseline > 0.03 sur réservé; sinon PAS_DE_GAIN honnête = garde tenue, signal non tenu.
Refus testés: sans baseline, fuite groupe (sujet réservé injecté calibration), sans groupe abstention sans p.
Aucune conclusion clinique. CSV livrés.
