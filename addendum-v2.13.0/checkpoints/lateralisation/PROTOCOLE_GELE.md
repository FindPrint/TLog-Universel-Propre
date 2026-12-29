# Protocole gelé — TEST 2 latéralisation sujets neufs (2026-12-29, avant tout téléchargement S033–S052 et tout résultat de contraste)

## Question
En simple : le défaut nommé après le test transversal structure
(score poolé C3+C4 même signe, AUC réservée 0,502 sur S013–S032,
latéralisation annulée par construction) se répare-t-il par un
contraste latéral déclaré a priori, testé sur des sujets neufs
jamais touchés ? Aucune conclusion clinique, aucun diagnostic,
aucune prédiction : discrimination descriptive entre deux types
d'essais déjà annotés (imagerie motrice poing gauche vs droit,
volontaires). Aucune intégration au monolithe même si la porte
est tenue : candidat seulement, décision ultérieure séparée.

Contexte déclaré : `RAPPORT_TRANSVERSAL_STRUCTURE.md`
(SHA-256 c8abac5becd580f9164f1d4ba58a348bb27f9ac43bb45acdb841971d0713426f),
suite déclarée alors : contraste C3–C4, sujets neufs S033+.
Le signe du contraste est fixé ci-dessous en C4 − C3 (voir
score primaire) ; ce choix de signe est physiologique et gelé
ici, avant résultats, pas appris sur données.

## Jeu, provenance, licence
EEG Motor Movement/Imagery Dataset (EEGMMIDB) v1.0.0, Schalk, G.
(2009), PhysioNet, DOI 10.13026/C28G6P, licence Open Data Commons
Attribution License v1.0 (ODC-By 1.0), accès libre sans compte.
Publication source : Schalk et al., BCI2000, IEEE Trans. Biomed.
Eng. 2004, Wadsworth Center. 109 volontaires, 64 canaux EEG
10-10, 160 Hz, EDF+. URL de fichier déclarée :
https://physionet.org/files/eegmmidb/1.0.0/Sxxx/SxxxRyy.edf
Nature des lignes : EEG instrumental réel ; chaque ligne livrée
est un snapshot (un essai annoté), traits = mesures
instrumentales dérivées par les formules gelées du test
précédent, label = annotation source T1/T2, groupe = sujet
source. Ce qui manque : démographie, latéralité et statut des
volontaires non documentés dans la diffusion PhysioNet.

## Sujets, runs, snapshots
- Calibration (bloc 0) : S001–S012 EXISTANTS, déjà vus au test
  précédent. Source unique : lignes bloc 0 de
  `checkpoints/transversal_structure/fenetres.csv`
  (SHA-256 d0abb51cc33a6177906d0e34c9a306eeaec743d7367b169fc18d86843b60f544,
  540 snapshots, 266 droit / 274 gauche). Rôle limité et déclaré :
  échelle z (moyenne/écart-type) des contrastes, directions du
  score secondaire seulement, et snapshots de la rotation.
  Aucun nouveau téléchargement calibration.
- Réservés NEUFS (bloc 1, sujets disjoints, jamais touchés
  avant ce test) : S033–S052 (20 sujets), téléchargés après ce
  gel seulement.
- Runs : R04, R08, R12 seulement (imagerie ouvrir/fermer le
  poing gauche ou droit). T1 = gauche (label 0), T2 = droite
  (label 1), T0 repos exclu.
- Snapshot : un par essai annoté, fenêtre centrale unique
  [onset+0,5 s, onset+3,5 s) à 160 Hz (480 échantillons),
  canaux C3/C4. Aucune fenêtre glissante, aucun recouvrement,
  aucune série longitudinale.
- Traits par canal : exactement ceux du test précédent,
  parseur EDF+ et formules repris de
  `checkpoints/transversal_structure/analyse.py`
  (SHA-256 9554069af5d90bc8f5ee54bbc193845105b668dac7cd17dc7eace43b61de6397,
  protocole précédent SHA-256
  d49c50e1c2c9e6653c3b100861a1a395860bb427d4502a03deda1410c9076378) :
  détendage linéaire ; passe-bande FFT 4–40 Hz pour forme et
  amplitude ; spectre Hann sur signal détendé ;
  spectral_entropy (entropie de Shannon normalisée, bins
  4–40 Hz), band_ratio (puissance mu 8–13 Hz / 4–40 Hz),
  hjorth_mobility (sqrt(var(diff2)/var(diff1)) passe-bande),
  zero_cross_rate (fraction de changements de signe du
  passe-bande centré), par canal C3 et C4.
- Baseline amplitude déclarée : log_rms = moyenne de
  log(RMS passe-bande 4–40 Hz C3) et log(RMS passe-bande C4),
  comme au test précédent. log_rms n'entre ni dans les scores
  ni dans la rotation.
- Exclusions gelées, nommées et comptées : fichier
  absent/illisible, essai de durée annotée < 3,5 s, canal C3 ou
  C4 absent, fenêtre hors signal ou trait non fini. Aucune
  exclusion sur performance, aucun sujet retiré après coup.

## Contrastes latéraux déclarés a priori
Pour chaque trait, D = trait_C4 − trait_C3 :
D_spectral_entropy, D_band_ratio, D_hjorth_mobility,
D_zero_cross_rate. Aucun autre contraste, aucune normalisation
intra-sujet, aucun poids appris, aucun choix sur réservés.

## Score primaire physiologique gelé et porte
Score primaire = z calibration de D_band_ratio :
(D_band_ratio − moyenne_calibration) / écart-type_calibration
(écart-type population, ddof=0, comme au test précédent),
direction + FIXÉE physiologiquement, jamais apprise :
imagerie poing droit (label 1) → désynchronisation mu
controlatérale en C3 → band_ratio_C3 baisse → D = C4 − C3
monte. Symétriquement, poing gauche → désynchronisation en C4
→ D baisse.
PORTE PRIMAIRE : gain AUC réservée = AUC(score primaire,
direction +) − AUC(baseline log_rms brute) > 0,03, sur les
sujets neufs S033–S052 poolés. Sinon verdict non tenu, nommé
tel quel. Rapporté aussi, sans porte séparée : AUC primaire
vs 0,5 (écart AUC − 0,5), AUC baseline, AUC calibration
primaire/baseline, AUC par sujet réservé (primaire, secondaire,
baseline), médianes par sujet.

## Score secondaire déclaré (descriptif, sans porte)
Score secondaire = moyenne des z calibration des 4 contrastes,
direction de chaque contraste = signe de son AUC calibration
(≥ 0,5 → +1, sinon −1), apprise sur calibration seulement.
AUC réservée, gain vs baseline et AUC par sujet rapportés à
titre descriptif ; le secondaire ne peut ni remplacer le
primaire, ni ouvrir une intégration, ni être promu après coup.

## Évaluation gardée monolithe (primaire vs baseline)
Monolithe `monolith/TLog_Universel_Propre.py` 2.12.0,
SHA-256 fb90a3ecbf41d1dde6a56d255700eb3637d641ed1db569967535d20e64908ffd,
NON modifié (hash avant/après vérifié) :
--evaluation-gardee --enable-evaluation-gardee, entrée =
calibration bloc 0 + réservés bloc 1, colonnes score_primaire /
log_rms / label / groupe sujet / bloc, --gain-min 0.03,
--n-null 199 (permutation des étiquettes intra-groupe,
statistique = moyenne par groupe de AUC score − AUC baseline
réservés), --seed 20261229.
Limite nommée d'avance : la route du monolithe apprend les
directions score et baseline sur calibration (signe AUC
calibration), alors que la direction primaire déclarée ici est
physiologique +. Si le monolithe inverse une direction, ses
AUC/gain/p/statut sont rapportés tels quels, séparément, et la
porte primaire ci-dessus reste jugée sur les directions
déclarées (+ primaire, log_rms brute) ; l'écart éventuel est
nommé, jamais masqué ni utilisé pour choisir le verdict le
plus favorable. Le p intra-groupe est conditionnel à la
composition des groupes ; il ne prouve ni régime ni causalité.

## Rotation complète calibration (lecture transversale)
Entrée : snapshots calibration seulement (540 lignes), 4
colonnes contraste seulement, aucun label, aucun groupe, aucun
score, aucune baseline. Familles déclarées, un vote par
famille : spectral [D_spectral_entropy, D_band_ratio], forme
[D_hjorth_mobility, D_zero_cross_rate]. 4 runs vrais
--rotation symétriques, un par contraste en --control
d'entrée, chacun rotant internement toutes les colonnes
(brutes + familles + cascades mono) : chaque contraste est
tour à tour axe/contrôle, cible et flux analysé ; contrôle
jamais analysé dans sa rotation ; aucun consensus exigé ; tous
les seuils de chaîne rapportés. --politique-primaire
abstention (garde anti-bord : un axe BORD_NON_EVALUABLE n'est
jamais primaire), --n-null 0 (fenêtres corrélées intra-sujet :
déclarer IID serait faux, p permutation absent nommé),
--n-boot 50, --seed 20261229. La rotation ne choisit ni score
ni baseline ni direction : aucune fuite de sélection vers les
réservés. Sélection primaire de chaque run rapportée telle
quelle, y compris abstention. maxsep sépare des flux le long
d'un axe ; il ne discrimine pas gauche/droite et ne sera pas
présenté comme tel.

## Téléchargement et bruts
Après ce gel seulement : 60 fichiers EDF S033–S052 ×
R04/R08/R12 depuis PhysioNet (URL ci-dessus), hashes SHA-256,
tailles et URL conservés dans `telechargements.csv`. EDF bruts
supprimés après extraction (déclaré dans PROVENANCE.md,
retéléchargeables à l'identique). Calibration non
retéléchargée : réutilisation déclarée du CSV existant.

## Livrables et limites
`checkpoints/lateralisation/` : ce protocole + PROTOCOLE_SHA256.txt,
PROVENANCE.md, analyse.py rejouable (télécharge les réservés si
absents ; --skip-rotation réutilise les JSON de rotation ;
--skip-download interdit si les traits réservés sont absents),
fenetres.csv (calibration + réservés, traits par canal,
contrastes, scores, baseline), evaluation.csv,
snapshots_calibration_contrastes.csv (540 × 4),
dictionnaire_colonnes.csv (définition, nature, source/licence
par colonne), telechargements.csv (60 fichiers, SHA-256),
rotation_<contraste>.json ×4 + stdout/stderr,
rotation_par_controle.csv, evaluation_gardee.json +
stdout/stderr, evaluation_par_sujet.csv, resultats.json,
analyse_stdout.log, MANIFEST_SHA256.txt vérifié par
sha256sum -c. Rapport : `RAPPORT_LATERALISATION.md` à la racine
du workspace privé (simple d'abord, chiffres exacts, par sujet,
limites). Privé, rien publié, monolithe non modifié.
Limites nommées d'avance : un centre, volontaires, imagerie
seulement ; fenêtres corrélées intra-sujet (AUC poolée ≠ preuve
au niveau sujet, d'où AUC par sujet et nul intra-groupe) ;
calibration déjà vue (échelle/directions secondaire/rotation
seulement, jamais réservés) ; référence 4, T_log loi, régime,
prédiction non démontrés, inchangés quoi qu'il arrive ici ;
aucune intégration même si tenu : candidat seulement.
