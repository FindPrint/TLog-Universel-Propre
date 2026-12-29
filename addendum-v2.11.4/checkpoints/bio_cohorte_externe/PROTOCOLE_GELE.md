# Protocole gelé — cohorte externe autre centre (longitudinal EEG)

Date de gel : 2026-12-29, AVANT tout téléchargement de données externes et
AVANT tout résultat externe. Au moment du gel, aucune donnée externe n'a été
consultée ; seuls le rapport et le CSV CHB-MIT existants ont été relus, et les
coefficients ci-dessous ont été réappris uniquement sur les fenêtres de
calibration CHB-MIT existantes (reproduction exacte du score publié :
écart max 4,4e-16 sur les scores réservés du CSV).

## Question
Le score longitudinal calibré sur CHB-MIT (Children's Hospital Boston / MIT)
se transporte-t-il, sans aucun réglage, à une cohorte d'une autre institution,
sur la même tâche descriptive : fenêtres d'événement vs fenêtres far_pre ?

## Source externe candidate (à vérifier après gel, avant téléchargement de signaux)
Siena Scalp EEG Database (PhysioNet), autre hôpital/institution que Boston.
Vérifier et nommer : provenance complète (auteurs, institution, date),
licence, DOI, accès libre sans compte ni credential. Si inaccessible ou non
libre : choisir un autre jeu libre documenté (vraies séries continues
physiologiques multi-sujets, événements datés comparables, EEG de crises si
possible) sous les mêmes règles, ou s'abstenir en le nommant. Jamais de
compte, jamais de credential, jamais de simulation.

## Calibration figée (CHB-MIT seulement, aucun réglage externe)
- Calibration : chb01, chb02, chb03, chb05 ; 222 fenêtres primaires
  (30 event, 192 far_pre) du CSV
  `checkpoints/bio_longitudinal_transversal/fenetres_longitudinal.csv`,
  SHA-256 ddba8eb8f1dfd2b08473a9ddcd711371b63675354ad88f3b05edb1893aa9c0d4.
- Traits (ordre figé) : log_rms, log_line_length, spectral_entropy,
  band_ratio, hjorth_mobility, zero_cross_rate.
- Standardisation calibration seulement :
  mu = [3.6925367703141045, 2.289958025605041, 0.73563942894309,
        0.31214343903825426, 0.4123956237846616, 0.13969068717017133]
  sd = [0.868953130345664, 1.1702303973747, 0.07557610703001577,
        0.1400204748333123, 0.33782938696962106, 0.12342240572422031]
  (écart-type population, +1e-9, comme le code CHB-MIT d'origine.)
- Logistique d'origine (descente de gradient, lr 0,5, 2000 itérations,
  pénalité L2 0,01·w) réapprise sur la seule calibration :
  w = [0.9968879083349544, 0.8693427911888914, -0.24592735536264476,
       0.5098962272212396, -0.7630923515795355, -1.0323304565773426]
  b = -2.7315164590837444
  score = 1 / (1 + exp(-(z·w + b))), z = (traits - mu) / sd.
- Seuil figé (Youden J maximal sur scores de calibration, égalité -> plus
  petit seuil) : 0.15761421083525284. Sur calibration (optimiste, nommé) :
  sensibilité 1,000, spécificité 0,901.
- Baselines, direction fixée par la calibration : log_rms AUC calibration
  0,898 -> direction croissante ; log_line_length AUC calibration 0,827 ->
  direction croissante. Aucune inversion sur données externes.
- Interdits sur l'externe : restandardisation, recalibration, nouveau seuil,
  choix de sujet/fenêtre/trait sur résultats, exclusion sur résultats.

## Sélection externe (déterministe, avant scores)
- Tous les sujets externes sont réservés ; aucun ne sert à calibrer.
- Par sujet : premier événement, dans l'ordre de la liste officielle du jeu,
  satisfaisant onset >= 600 s depuis le début de son fichier, durée >= 20 s,
  et segment [onset-600, fin d'événement] présent dans le fichier.
  Un événement par sujet, comme le plan CHB-MIT (un fichier par sujet).
- Exclusions techniques déclarées (avant scores, nommées une à une) :
  aucun événement éligible ; fichier illisible ; fréquence d'échantillonnage
  non réductible à 256 Hz par décimation entière ; moins de 8 canaux EEG
  valides ; plus de 20 % de fenêtres du sujet à traits non finis.
- Abstention (verdict non concluant, pas un échec du score) si moins de
  3 sujets utilisables ou plus de 20 % de traits manquants au total.

## Fenêtres et traits (définitions exactes du code CHB-MIT)
- Fenêtres 10 s non chevauchantes relatives à l'onset : far_pre débuts
  -600..-130 s (48 fenêtres, [-600,-120)), peri_pre débuts -120..-10 s
  (livrées, hors primaire), event débuts 0,10,... strictement inférieurs à
  la durée (la dernière fenêtre event peut dépasser la fin si la durée n'est
  pas un multiple de 10, comme dans le code CHB-MIT). Pas de post.
  Primaire : event vs far_pre.
- Canaux EEG seulement : exclure labels vides, '-', '--', plage digitale
  nulle, et labels contenant ECG, EKG, EMG, EOG, VNS ou ANNOT.
- Fréquence : décimation entière vers 256 Hz avant traits (ex. 512 -> 256,
  échantillons pairs, sans filtre anti-repliement ; aliasing possible,
  nommé). Si 256 Hz natif : aucun changement. But : définitions dépendantes
  du pas d'échantillonnage (line length, mobilité, zero-cross) comparables
  à la calibration 256 Hz. Aucun autre prétraitement, aucun filtrage.
- Traits par fenêtre, formules exactes du code CHB-MIT :
  log_rms = log(médiane canaux RMS + 1e-9) ;
  log_line_length = log(médiane canaux mean|diff| + 1e-9) ;
  spectral_entropy = entropie normalisée de la PSD moyenne des canaux
  (rfft, fenêtre décentrée par canal) sur 0,5-45 Hz ;
  band_ratio = puissance 4-30 Hz / puissance 0,5-45 Hz, même PSD moyenne ;
  hjorth_mobility = médiane canaux std(diff)/std ;
  zero_cross_rate = médiane canaux fraction de changements de signe.
  Écart nommé au résumé « médiane canaux » : entropie et band_ratio viennent
  de la PSD moyenne des canaux dans le code d'origine ; on garde la
  définition d'origine, pas le résumé.

## Portes gelées
- Tenu si et seulement si : AUC externe du score figé >= 0,70 ET
  AUC externe du score > AUC externe baseline RMS + 0,03. Sinon non tenu.
- Rapporter aussi : AUC externe line length, AUC par sujet (score, RMS,
  line length), sensibilité/spécificité au seuil figé (global et par sujet),
  nombres de sujets/fenêtres event/far_pre, exclusions techniques.
- Intégration seulement si tenu ; le monolithe n'est pas modifié par cette
  tâche dans tous les cas.

## Livrables et provenance
CSV externes (événements, fenêtres traits+scores, dictionnaire), analyse.py,
resultats.json, PROVENANCE.md (source/auteurs/date/licence/URL/DOI, hash de
chaque téléchargement, plages d'octets si téléchargement partiel),
MANIFEST_SHA256.txt vérifié, rapport séparé simple puis détail.
Données brutes volumineuses : ne conserver que le nécessaire ; les segments
bruts téléchargés peuvent être supprimés après extraction des traits, en
gardant URL, plage d'octets, taille et SHA-256 permettant de les retélécharger
à l'identique. Ce qui est supprimé est nommé.

## Limites déclarées d'avance
Discrimination descriptive event vs far_pre seulement. Aucune conclusion
clinique, aucun diagnostic, aucune prédiction de crise. Un événement par
sujet, fenêtres d'un même sujet corrélées : l'AUC poolée n'est pas une
preuve au niveau patient. Différences de centre, montage, population et
matériel entre cohortes sont le test lui-même, pas un défaut à corriger
après coup.
