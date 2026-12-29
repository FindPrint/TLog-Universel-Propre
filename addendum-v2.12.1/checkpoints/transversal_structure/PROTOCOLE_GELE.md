# Protocole gelé — transversal structure hors amplitude (2026-12-29, avant tout téléchargement de données et tout résultat)

## Question
En simple : la structure du signal (forme + spectre, sans amplitude)
sépare-t-elle mieux que l'amplitude seule, chez des sujets jamais vus,
sur un jeu neuf ? Boston (CHB-MIT), Sienne et UCI HAR ne sont pas
recyclés. Aucune conclusion clinique, aucun diagnostic, aucune
prédiction : discrimination descriptive entre deux types d'essais
déjà annotés (imagerie motrice gauche vs droite, volontaires).

## Jeu neuf, provenance, licence
EEG Motor Movement/Imagery Dataset (EEGMMIDB) v1.0.0, Schalk, G.
(2009), PhysioNet, DOI 10.13026/C28G6P, licence Open Data Commons
Attribution License v1.0 (ODC-By 1.0), accès libre sans compte.
Publication source : Schalk et al., BCI2000, IEEE Trans. Biomed.
Eng. 2004. 109 volontaires, 64 canaux EEG 10-10, 160 Hz, EDF+.
URL de fichier déclarée :
https://physionet.org/files/eegmmidb/1.0.0/Sxxx/SxxxRyy.edf
(accès vérifié par en-tête HTTP 200/302 avant gel, aucun contenu lu).
Nature des lignes : EEG instrumental réel ; chaque ligne livrée est
un snapshot (un essai annoté), traits = mesures instrumentales
dérivées par formules gelées ci-dessous, label = annotation source
T1/T2, groupe = sujet source. Ce qui manque : démographie et statut
des volontaires non documentés dans la diffusion PhysioNet.

## Sujets, runs, snapshots seulement
- Calibration (bloc 0) : S001–S012 (12 sujets).
- Réservés (bloc 1, sujets disjoints, jamais vus avant évaluation) :
  S013–S032 (20 sujets).
- Runs : R04, R08, R12 seulement (tâche 2 : imaginer ouvrir/fermer
  le poing gauche ou droit). T1 = gauche (label 0), T2 = droite
  (label 1), T0 repos exclu.
- Snapshot : un par essai annoté, fenêtre centrale unique
  [onset+0,5 s, onset+3,5 s) à 160 Hz (480 échantillons). Aucune
  fenêtre glissante, aucun recouvrement, aucune série longitudinale.
- Exclusions gelées, nommées et comptées : fichier absent/illisible,
  essai de durée annotée < 3,5 s, canal C3 ou C4 absent, trait non
  fini. Aucune exclusion sur performance, aucun sujet retiré après
  coup. Les sujets à annotations défectueuses connus de la
  littérature (S088, S089, S092, S100, etc.) sont hors plage déclarée.

## Canaux et traits (formules gelées)
Canaux : C3 et C4 seulement (cortex moteur latéral, raison a priori :
désynchronisation mu controlatérale en imagerie motrice ; la
latéralisation est la structure testée, une médiane de canaux la
détruirait). Par fenêtre et par canal : détendage linéaire, puis
passe-bande FFT 4–40 Hz (bins hors bande mis à zéro, inverse) pour
les traits de forme et l'amplitude ; spectre = puissance rFFT avec
fenêtre de Hann sur signal détendé.
Traits structure (8, hors amplitude) :
- spectral_entropy_C3/C4 : entropie de Shannon normalisée du spectre
  de puissance sur les bins 4–40 Hz.
- band_ratio_C3/C4 : puissance 8–13 Hz (mu) / puissance 4–40 Hz.
- hjorth_mobility_C3/C4 : sqrt(var(diff2)/var(diff1)) sur signal
  passe-bande.
- zero_cross_rate_C3/C4 : fraction de changements de signe du signal
  passe-bande centré.
Baseline amplitude déclarée (1) : log_rms = moyenne de
log(RMS passe-bande C3) et log(RMS passe-bande C4). Baseline juste :
même passe-bande que les traits, pas d'amplitude handicapée par la
dérive. log_rms n'entre ni dans le score ni dans la rotation.

## Score gelé et porte
Score structure = moyenne des z (moyenne/écart-type calibration)
des 8 traits, direction de chaque trait = signe de son AUC
calibration (≥ 0,5 → +1, sinon −1), apprise sur calibration
seulement. Aucun poids appris, aucun choix sur réservés.
Évaluation gardée du monolithe 2.12.0 (SHA-256
fb90a3ecbf41d1dde6a56d255700eb3637d641ed1db569967535d20e64908ffd,
non modifié) : --evaluation-gardee --enable-evaluation-gardee,
score / baseline log_rms / label / groupe sujet / bloc,
--gain-min 0.03, --n-null 199 (permutation intra-groupe),
--seed 20261229.
PORTE PRINCIPALE : gain AUC dehors (réservés) = AUC score −
AUC baseline > 0,03. Sinon verdict non tenu, nommé tel quel.
Secondaires rapportés sans choix : AUC calibration score/baseline,
AUC par sujet réservé, directions, p intra-groupe avec sa portée
conditionnelle, seuil Youden calibration sensibilité/spécificité
réservées (descriptif).

## Rotation complète axe/contrôle/cible/flux (calibration seulement)
Entrée : snapshots calibration seulement, 8 colonnes structure,
aucun label, aucun groupe, aucun score, aucune baseline
(snapshots seulement, hors amplitude). Familles déclarées, un vote
par famille : spectral [spectral_entropy_C3, spectral_entropy_C4,
band_ratio_C3, band_ratio_C4], forme [hjorth_mobility_C3,
hjorth_mobility_C4, zero_cross_rate_C3, zero_cross_rate_C4].
8 runs vrais --rotation symétriques, un par trait en --control
d'entrée, chacun rotant internement toutes les colonnes (brutes +
familles + cascades mono) : chaque trait est tour à tour
axe/contrôle, cible et flux analysé ; contrôle jamais analysé dans
sa rotation ; aucun consensus exigé ; tous les seuils de chaîne
rapportés. --politique-primaire abstention (garde anti-bord 2.12.0 :
un axe BORD_NON_EVALUABLE n'est jamais primaire), --n-null 0
(fenêtres corrélées intra-sujet : déclarer IID serait faux, p
permutation absent nommé), --n-boot 50, --seed 20261229.
La rotation est une lecture transversale calibration ; elle ne
choisit ni le score ni la baseline (règle gelée ci-dessus), donc
aucune fuite de sélection vers les réservés. Sélection primaire de
chaque run rapportée telle quelle, y compris abstention.

## Livrables et limites
checkpoints/transversal_structure/ : ce protocole + SHA, PROVENANCE.md,
analyse.py rejouable (télécharge si absent, hashes dans
telechargements.csv), fenetres.csv, evaluation.csv,
snapshots_calibration.csv, dictionnaire_colonnes.csv,
rotation_<trait>.json ×8, rotation_par_controle.csv,
evaluation_gardee.json, evaluation_par_sujet.csv, resultats.json,
MANIFEST_SHA256.txt vérifié. Rapport :
RAPPORT_TRANSVERSAL_STRUCTURE.md à la racine du workspace privé.
EDF bruts supprimés après extraction (hashes et URL conservés,
retéléchargeables à l'identique), déclaré dans PROVENANCE.md.
Privé, rien publié, monolithe non modifié (hash avant/après).
Limites nommées d'avance : un centre, volontaires, imagerie
seulement ; fenêtres corrélées intra-sujet (AUC poolée ≠ preuve au
niveau sujet, d'où AUC par sujet et nul intra-groupe) ; référence 4,
T_log loi, régime, prédiction non démontrés, inchangés quoi qu'il
arrive ici.
