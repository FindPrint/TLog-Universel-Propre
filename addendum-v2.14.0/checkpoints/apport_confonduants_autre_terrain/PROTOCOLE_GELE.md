# Protocole gelé — apport avec confondants, autre terrain neuf

Gelé le 2026-12-29 avant tout téléchargement des données du terrain
choisi. Seules des métadonnées publiques (licence, structure,
effectifs annoncés, noms de colonnes documentés, activités) ont servi
au choix. Privé, rien publié. Monolithe 2.14.0 inchangé, SHA-256
`d74a705bf20c3abb0ff2d310751edd06f815e067f55ff0db83eb4aefabee83d5`,
théorie C1–C8 inchangée. Aucun terrain déjà utilisé n'est recyclé
(WISDM, PTB-XL, BNCI, Parkinsons Telemonitoring, EmoDB, EEGMMIDB,
RAVDESS, HAR UCI, Boston, Sienne exclus).

## Question

La route `--apport-structure` (baseline, traits, groupe et
confondants déclarés obligatoires, gains sans/avec côte à côte, porte
jugée sur le gain avec) tient-elle sa porte gelée, gain réservé avec
confondants > 0,03 strictement, sur un autre terrain neuf, groupes
réservés disjoints jamais vus en calibration ?

## Terrain choisi, sur métadonnées seulement

- Rivas-Caicedo, Saldaña-Aristizabal, Niño-Tejada &
  Patarroyo-Montenegro, « A Multi-Sensor Dataset for Human Activity
  Recognition Using Inertial and Orientation Data », *Data* 2025,
  10(8), 129, DOI article 10.3390/data10080129 ; jeu Zenodo version 2,
  DOI 10.5281/zenodo.15830858, licence CC BY 4.0 déclarée dans
  l'article (« Dataset License: CC-BY 4.0 »), téléchargement direct
  documenté : https://zenodo.org/api/records/15830858/files-archive
  (archive RAR annoncée ~375,9 Mo par les métadonnées publiques).
- Métadonnées annoncées : 67 participants de 20 à 70 ans, une session
  supervisée chacun, cinq capteurs MetaMotionRL (poitrine, mains,
  genoux) à 50 Hz, 30 colonnes capteurs + colonne `label`,
  fichier par participant `SynchronizedDataSubjectX_etiquetado.csv`,
  fichier `participants_info.csv` avec `subject_id`, `gender`, `age`,
  `height` (m), `weight` (kg). Activités étiquetées : Sitting (0),
  Sweeping (1), Folding Clothes (2), Walking (3), Moving Boxes (4),
  Riding a Bike (5, vélo stationnaire). Unités annoncées : g pour
  l'accélération, deg/s pour le gyroscope, quaternions unitaires.
  Modalités sélectives annoncées : quaternions poitrine/main
  gauche/genou droit ; accélération et gyroscope poitrine/main
  droite/genou gauche. Noms de colonnes au format
  `<signal>_<axe>_<lieu>`, exemples documentés `q_x_left_hand`,
  `g_z_chest`.
- Pourquoi ce terrain : groupes indépendants nombreux (67 sujets,
  ~22 réservés attendus), confondants réels par sujet déclarés avant
  résultats (âge, sexe, taille, poids), licence claire CC BY 4.0,
  label descriptif non clinique, structure multi-capteurs réelle
  (coordination membre/tronc, cadence, orientation) au-delà d'une
  amplitude simple.
- Alternatives écartées avant résultats, sur métadonnées seulement :
  Pen-Based UCI (44 scripteurs mais identifiant scripteur absent de la
  table à 16 coordonnées normalisées ; confondants longueur/boîte
  dérivés de la même géométrie que les traits) ; Gas Sensor Array
  Drift UCI (10 batches seulement comme groupes, texte historique
  « research only » à côté du CC BY 4.0 actuel, ambiguïté nommée) ;
  PAMAP2 (9 sujets) et MHEALTH (10 sujets), trop petits quand une
  alternative propre plus grande existe ; RealWorld HAR (15 sujets,
  licence non énoncée sur la page du jeu) ; ISOLET (150 locuteurs
  mais ordre exact des 617 traits inconnu selon la documentation,
  aucun confondant démographique par locuteur) ; KU-HAR (90
  participants mais démographie seulement agrégée, table de
  sous-échantillons sans identifiant participant) ; MobiAct
  (67 sujets, démographie présente, licence du jeu non claire) ;
  UniMiB SHAR (30 sujets, licence du jeu non énoncée) ; HARTH
  (22 sujets, CC BY 4.0, mais pas de démographie par sujet dans les
  fichiers UCI) ; MotionSense (24 sujets, licence MIT du dépôt,
  démographie par sujet) gardé comme repli déclaré ci-dessous,
  écarté comme terrain principal parce que plus petit.

## Construction gelée (terrain principal)

- Label binaire descriptif : `y = 1` Walking (code 3), `y = 0`
  Riding a Bike (code 5, vélo stationnaire). Deux locomations
  rythmiques ; aucune clinique, aucun diagnostic. Les autres
  activités sont exclues. Correspondances d'étiquettes acceptées,
  déclarées avant téléchargement : code numérique 3/5 ou chaîne
  normalisée (minuscules, espaces réduits) « walking » /
  « riding a bike » (variantes « ride a bike », « cycling »,
  « biking » acceptées pour le vélo). Toute autre étiquette est
  hors périmètre, comptée.
- Groupe : `subject_id` du nom de fichier / de
  `participants_info.csv`. Fenêtres : dans chaque fichier sujet, en
  ordre de fichier, segments contigus de même étiquette retenue ;
  garde de transition : les 128 premiers et 128 derniers échantillons
  de chaque segment contigu sont écartés ; fenêtres non chevauchantes
  de 128 échantillons (2,56 s à 50 Hz) ensuite ; reste partiel écarté.
- Plafond 30 fenêtres par sujet et par classe : si plus, indices
  également espacés `floor((i+0,5)*N/30)`, i = 0..29, règle
  déterministe avant résultats. Équilibre les sujets et les classes.
- Éligibilité sujet : au moins 10 fenêtres retenues dans chaque
  classe après plafond, démographie complète et finie. Sujet non
  éligible : exclu et compté, aucun remplacement.
- Découpage sujets éligibles par hash : tri par SHA-256 de
  `20261229-multisensor-har-<subject_id>`, calibration = premiers
  `ceil(2/3 * n)`, réservé = reste (attendu 45/22 si 67 éligibles).
  Aucun sujet dans les deux blocs ; réservé jamais vu : directions,
  standardisations, résidualisations et modèles appris en
  calibration seulement, par la route du monolithe.
- Canaux requis, appariement déclaré avant téléchargement sur noms
  normalisés en minuscules : accélération poitrine
  `^(a|acc|accel|acceleration)_[xyz]_chest$`, gyroscope poitrine
  `^(g|gyro|gyroscope)_[xyz]_chest$`, quaternion poitrine
  `^q_[wxyz]_chest$`, et accélérations non-poitrine parmi les lieux
  documentés (left_hand, right_hand, left_knee, right_knee) au même
  motif. Fenêtre avec valeur non finie dans un canal requis, ou RMS
  nul : exclue et comptée. Si un canal requis est absent de
  l'archive, ou moins de 40 sujets éligibles, ou démographie absente :
  blocage structurel documenté et bascule au repli déclaré, avant
  tout résultat.
- Baseline simple déclarée : `log10_rms_acc_chest`, log10 du RMS de la
  magnitude d'accélération poitrine sur la fenêtre (amplitude
  simple, en g).
- Traits de structure déclarés (6), calculés par fenêtre :
  1. `freq_dom_hz` : fréquence dominante (Hz) du spectre de la
     magnitude d'accélération poitrine décentrée, bande 0,3–5 Hz,
     FFT 128 points à 50 Hz ;
  2. `entropie_spectrale` : entropie spectrale normalisée (0–1) de la
     même bande ;
  3. `autocorr_max_10_50` : maximum d'autocorrélation normalisée de la
     magnitude décentrée, retards 10 à 50 échantillons ;
  4. `log10_ratio_gyro_acc_chest` : log10(RMS magnitude gyroscope
     poitrine / RMS magnitude accélération poitrine) ;
  5. `log10_ratio_membre_tronc` : log10(moyenne des RMS de magnitude
     d'accélération des lieux non-poitrine présents / RMS poitrine) ;
  6. `pas_angulaire_quat_chest` : moyenne de
     `2*acos(|q_t · q_{t+1}|)` sur la fenêtre, quaternions poitrine
     renormalisés (rad par échantillon).
- Confondants déclarés obligatoires : `age_years`, `sex_male`
  (1 homme, 0 femme, 0,5 autre/manquant/non binaire déclaré),
  `height_m` (si valeur > 3, interprétée en cm et divisée par 100,
  règle déclarée), `weight_kg`. Aucun autre ajustement.
- Modèles : route `--apport-structure` du monolithe 2.14.0,
  `--gain-min 0.03 --l2 1.0`, A baseline, B baseline + résidu,
  C secondaire baseline + traits ; A_conf baseline + confondants,
  B_conf baseline + confondants + résidu ajusté (structure
  résidualisée sur baseline + confondants, calibration seulement),
  C_conf secondaire. Gains sans (B−A) et avec (B_conf−A_conf) côte à
  côte, AUC A/B/C sans et avec, calibration et réservé.
- Porte primaire gelée : gain réservé avec confondants > 0,03
  strictement. Le gain sans confondants et le modèle C ne sont
  jamais la porte.
- Gardes sur le fichier d'évaluation réel : sans déclaration de
  confondants → refus attendu ; déclaration aucun confondu connu →
  acceptée comme déclaration seulement (contrôle logiciel, faux sur
  ce terrain où des confondants existent, jamais une lecture
  scientifique), gains sans/avec égaux par construction.
- Bootstrap descriptif par groupe réservé : 2 000 tirages de sujets
  réservés avec remise, graine 20261229, scores A_conf/B_conf
  répliqués par le runner à partir des coefficients de la route,
  gain répliqué comparé au gain de la route (écart consigné) ;
  jamais une porte.
- Hétérogénéité par groupe réservé : AUC A_conf, AUC B_conf et gain
  par sujet réservé (deux classes présentes par construction),
  résumé médiane/quartiles/min/max et fraction de gains positifs ;
  descriptif seulement, aucun sujet retiré après résultats.
- Rotation axe/contrôle/cible/flux : non appliquée, les colonnes sont
  des canaux capteurs et des traits de fenêtre déclarés, pas des flux
  interchangeables ; l'indépendance est au sujet, nommée.

## Repli déclaré avant résultats

Si le téléchargement, la licence constatée dans l'archive, ou la
structure du terrain principal bloque (archive illisible, canaux ou
démographie absents, moins de 40 sujets éligibles), bascule unique,
documentée avec la cause, vers MotionSense : dépôt
https://github.com/mmalekzadeh/motion-sense, commit documenté
`261cb0d60611a049ab38127738e42cc510ed50f4`, licence MIT du dépôt,
24 participants, iPhone poche avant 50 Hz, démographie par sujet
(poids, taille, âge, sexe) dans le README / `data_subjects_info.csv`.
Construction de repli gelée : label `y = 1` upstairs (`ups`, essais
3, 4, 12), `y = 0` downstairs (`dws`, essais 1, 2, 11), fichiers
`A_DeviceMotion_data/<act>_<trial>/sub_<id>.csv` ; fenêtres non
chevauchantes de 128 échantillons par fichier, première et dernière
fenêtre de chaque fichier écartées ; plafond 30 fenêtres par sujet et
par classe également espacées ; éligibilité au moins 10 par classe ;
découpage hash SHA-256 de `20261229-motionsense-<id>`, calibration
premiers `ceil(2/3*n)`, réservé reste ; baseline
`log10_rms_useracc` (RMS magnitude userAcceleration) ; traits
`freq_dom_hz`, `entropie_spectrale`, `autocorr_max_10_50` sur la
magnitude userAcceleration, `log10_ratio_gyro_acc`
(rotationRate/userAcceleration), `dispersion_gravite` (écart-type des
RMS par axe de gravity / moyenne), `std_attitude_roll` ; confondants
`age_years`, `sex_male`, `height_m` (cm documentés /100),
`weight_kg` ; même porte, mêmes gardes, même bootstrap, même
hétérogénéité. Aucun autre repli, aucun retour au terrain principal
après résultats du repli.

## Lecture gelée

- Porte tenue : gain avec > 0,03 sur ce terrain nommé seulement,
  sous baseline, traits, confondants, fenêtrage et découpage déclarés.
- Porte non tenue : nommée telle, aucune retouche de traits,
  baseline, confondants, label, fenêtrage, découpage ni seuil après
  résultats.
- Dans les deux cas : référence 4, T_log loi, régime, prédiction,
  causalité et clinique non démontrés. Confondance résiduelle
  possible et nommée d'avance : ordre fixe des activités dans la
  session (fatigue, échauffement), vitesse de tapis / résistance du
  vélo non déclarées, placement exact des capteurs, session unique
  par sujet, fenêtres corrélées dans un sujet (indépendance = sujets
  réservés), binarisation d'activités scriptées.
- Brut non redistribué dans le checkpoint : dérivés, hachages SHA-256
  de l'archive téléchargée et des fichiers utilisés, URL et DOI de
  retéléchargement consignés. Licence CC BY 4.0 (principal) / MIT
  (repli) nommée avec attribution dans la provenance.
