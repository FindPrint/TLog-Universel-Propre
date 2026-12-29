# Protocole gelé — latéralisation AUTRE TERRAIN, sujets neufs (2026-12-29, avant tout téléchargement du nouveau jeu et tout résultat)

## Question
En simple : le contraste latéral mu déclaré et tenu sur sujets
neufs EEGMMIDB S033–S052 (D_band_ratio = band_ratio_C4 −
band_ratio_C3, direction + physiologique, AUC réservée 0,562332,
baseline log_rms 0,497254, gain +0,065078, porte > 0,03 tenue,
6/20 sujets < 0,50) tient-il sur un AUTRE jeu d'imagerie
motrice, sujets jamais touchés, même construction, sans aucun
réglage ? Aucune conclusion clinique, aucun diagnostic, aucune
prédiction d'intention : discrimination descriptive entre
essais annotés main gauche / main droite chez des volontaires.
Aucune intégration au monolithe dans ce lot même si la porte
est tenue : candidate descriptive seulement, décision séparée.
Privé, rien publié.

Contexte déclaré : `RAPPORT_LATERALISATION.md` et
`checkpoints/lateralisation/` (protocole gelé SHA-256
7140684e6de9a104aaa7d9e9d9098e0e460d9c9f710fd4d57462b26ab37562a5).
S033–S052 ne sont pas réutilisés comme réservés ici.

## Branche préférée : BNCI2014-001 (BCI Competition IV, dataset 2a)
- Jeu : BNCI Horizon 2020, dataset 001-2014, « Four class motor
  imagery » = BCI Competition IV dataset 2a. 9 sujets, 2 sessions
  (T = training, E = evaluation) sur des jours différents,
  6 runs de 48 essais par session, 4 classes (main gauche
  classe 1, main droite classe 2, pieds classe 3, langue
  classe 4), 22 canaux EEG + 3 EOG, 250 Hz, passe-bande
  d'acquisition 0,5–100 Hz + notch 50 Hz, référence mastoïde
  gauche. Publication source : Tangermann, M. et al. (2012),
  « Review of the BCI Competition IV », Frontiers in
  Neuroscience 6:55, DOI 10.3389/fnins.2012.00055 ; données :
  Institute for Knowledge Discovery, Graz University of
  Technology. Licence déclarée par le dépôt BNCI Horizon /
  MOABB : CC BY-ND 4.0 (attribution, pas de redistribution de
  versions modifiées ; ici usage privé, rien publié, bruts non
  conservés). Accès libre sans compte attendu.
- URL déclarées (motif MOABB bnci.py v1.0.0, BNCI_URL =
  http://bnci-horizon-2020.eu/database/data-sets/) :
  http://bnci-horizon-2020.eu/database/data-sets/001-2014/A0sX.mat
  pour s = 1..9, X ∈ {T, E} (18 fichiers), et variante https du
  même motif en second essai si http échoue.
- Essai d'accès documenté : pour chaque fichier, jusqu'à
  3 tentatives http puis, si échec, 3 tentatives https
  (timeout 180 s). Chaque tentative (URL, statut/erreur,
  octets) est consignée dans `tentatives_acces.csv`.
- Critère d'inaccessibilité (déclaré avant résultats) : si un
  seul des 18 fichiers reste inaccessible sans compte après ces
  tentatives, ou illisible, ou sans labels main gauche/droite
  exploitables dans une session, ou sans canaux C3/C4
  identifiables, la branche BNCI est abandonnée EN ENTIER
  (aucun mélange partiel, aucun sujet BNCI gardé) et le repli
  ci-dessous s'applique. Le motif exact est nommé dans
  PROVENANCE.md et le rapport.
- Sujets réservés neufs : les 9 sujets A01–A09, sessions T+E
  toutes les deux, tous runs contenant des essais. Runs sans
  essai (baseline/EOG) ignorés et comptés. Aucun sujet BNCI
  n'a été touché avant ce lot.
- Essais gardés : classe 1 main gauche (label 0) et classe 2
  main droite (label 1) seulement ; classes 3 (pieds) et 4
  (langue) exclues par construction déclarée et comptées.
  Mapping par le champ classes du fichier si présent (nom
  contenant « left » / « right »), sinon codes 1/2 déclarés.
- Timing déclaré (description du paradigme) : début d'essai
  t = 0 (croix de fixation), indice directionnel à t = 2 s
  pendant 1,25 s, imagerie jusqu'à t = 6 s. Le champ trial du
  fichier .mat donne l'échantillon de début d'essai
  (1-indexé, convention MOABB _convert_mi : trigger[trial-1],
  intervalle dataset [2, 6] s). Snapshot unique par essai :
  fenêtre [début+2,5 s, début+5,5 s), soit [indice+0,5 s,
  indice+3,5 s) — exactement l'analogue de la fenêtre EEGMMIDB
  [onset+0,5, onset+3,5). 3 s à 250 Hz = 750 échantillons.
  Aucune fenêtre glissante, aucun recouvrement.
- Canaux : C3 et C4. Ordre déclaré des 22 canaux EEG + 3 EOG
  (MOABB _load_data_001_2014) : Fz, FC3, FC1, FCz, FC2, FC4,
  C5, C3, C1, Cz, C2, C4, C6, CP3, CP1, CPz, CP2, CP4, P1, Pz,
  P2, POz, EOG1, EOG2, EOG3 (C3 indice 7, C4 indice 11,
  0-indexé). Si le fichier porte un champ channels, il fait foi
  et l'écart éventuel avec l'ordre déclaré est nommé ; sinon
  l'ordre déclaré s'applique.
- Aucune exclusion sur artefacts : le champ artifacts éventuel
  n'est pas utilisé pour exclure (miroir du test EEGMMIDB, où
  aucune exclusion d'artefact n'était appliquée) ; son compte
  sur les essais gardés est rapporté à titre descriptif si
  présent. Exclusions gelées, nommées et comptées : fichier
  illisible (déclenche le critère d'inaccessibilité ci-dessus),
  fenêtre hors signal, trait non fini, label absent/NaN.
  Aucune exclusion sur performance, aucun sujet retiré.

## Repli déclaré (seulement si branche BNCI inaccessible)
EEGMMIDB sujets jamais touchés S053–S072 (20 sujets neufs),
même construction exacte que le test précédent : runs
R04/R08/R12, T1 gauche label 0 / T2 droit label 1, fenêtre
[onset+0,5, onset+3,5) s à 160 Hz (480 échantillons), canaux
C3/C4, URL https://physionet.org/files/eegmmidb/1.0.0/Sxxx/
SxxxRyy.edf, licence ODC-By 1.0, DOI 10.13026/C28G6P.
Si ce repli s'applique, le rapport nomme explicitement :
« même jeu, nouvelle cohorte — pas autre jeu », et la question
« autre terrain » reste ouverte.

## Construction commune (identique aux deux branches)
- Traits par canal C3/C4, formules gelées du test précédent
  (checkpoints/lateralisation/analyse.py, reprise de
  transversal_structure/analyse.py SHA-256
  9554069af5d90bc8f5ee54bbc193845105b668dac7cd17dc7eace43b61de6397),
  généralisées à la fréquence d'échantillonnage du jeu
  (250 Hz BNCI, 160 Hz repli) : détendage linéaire ;
  passe-bande FFT 4–40 Hz ; spectre Hann sur signal détendé ;
  spectral_entropy (entropie de Shannon normalisée, bins
  4–40 Hz), band_ratio (puissance mu 8–13 Hz / 4–40 Hz),
  hjorth_mobility (sqrt(var(diff2)/var(diff1)) passe-bande),
  zero_cross_rate (fraction de changements de signe du
  passe-bande centré). Limite nommée d'avance : hjorth_mobility
  et zero_cross_rate dépendent de la fréquence
  d'échantillonnage ; le primaire band_ratio est un ratio de
  puissances, robuste à ce changement.
- Baseline amplitude déclarée : log_rms = moyenne de
  log(RMS passe-bande 4–40 Hz C3) et log(RMS passe-bande C4).
  Unités d'amplitude propres au jeu : sans effet sur l'AUC
  réservée (invariante à toute transformation monotone
  croissante commune) ; nommé pour l'évaluation gardée.
- Contrastes latéraux déclarés a priori : D = trait_C4 −
  trait_C3 pour les 4 traits. Aucun autre contraste, aucune
  normalisation intra-sujet, aucun poids appris, aucun choix
  sur réservés.

## Échelle z déclarée
Échelle EEGMMIDB EXISTANTE réutilisée (pas de calibration du
nouveau jeu : les 9 sujets BNCI restent tous réservés) :
moyennes/écarts-types population (ddof=0) des 4 contrastes sur
la calibration EEGMMIDB S001–S012 du test précédent
(D_band_ratio : moyenne −0,009917712723473146, écart-type
0,08045267515155659 ; valeurs des 4 contrastes reprises de
checkpoints/lateralisation/resultats.json, vérifiées par le
runner contre la calibration bloc 0 de
checkpoints/transversal_structure/fenetres.csv, SHA-256
d0abb51cc33a6177906d0e34c9a306eeaec743d7367b169fc18d86843b60f544).
Dit explicitement : l'AUC est invariante à la transformation z
(moyenne soustraite, division par écart-type > 0 : monotone
croissante), donc l'échelle ne peut ni créer ni détruire le
gain ; elle sert à exprimer le score dans l'unité du test
précédent et à alimenter l'évaluation gardée. En branche
repli, même échelle (cohérent : même jeu que la calibration).

## Score primaire, secondaire, porte
- Score primaire = z (échelle ci-dessus) de D_band_ratio,
  direction + FIXÉE physiologiquement, jamais apprise :
  imagerie main droite (label 1) → désynchronisation mu
  controlatérale en C3 → band_ratio_C3 baisse → D = C4 − C3
  monte ; symétriquement main gauche → D baisse.
- PORTE PRIMAIRE : gain AUC réservée = AUC(score primaire,
  direction +) − AUC(baseline log_rms brute) > 0,03, sujets
  neufs poolés. Sinon verdict non tenu, nommé tel quel.
  Rapportés aussi, sans porte séparée : AUC primaire,
  AUC primaire − 0,5, AUC baseline, AUC par sujet réservé
  (primaire, secondaire, baseline), médianes par sujet,
  comptes de sujets primaire > baseline, ≥ 0,60, < 0,50.
- Score secondaire déclaré (descriptif, sans porte) : moyenne
  des z des 4 contrastes, directions du test précédent
  apprises sur calibration EEGMMIDB seulement
  (D_band_ratio +1, D_spectral_entropy −1, D_hjorth_mobility
  −1, D_zero_cross_rate −1), jamais réapprises ici. Il ne peut
  ni remplacer le primaire, ni ouvrir une intégration, ni
  être promu après coup.

## Évaluation gardée monolithe 2.13.0
Monolithe `monolith/TLog_Universel_Propre.py` version 2.13.0,
SHA-256 5bf2c5033cc38e98f9c324c3fd3c585f808ca9c554a5ab958b524691fc9d7c56,
NON modifié (hash avant/après vérifié par le runner, échec si
différent) : --evaluation-gardee --enable-evaluation-gardee,
entrée = calibration EEGMMIDB S001–S012 bloc 0 (540 snapshots,
score primaire et log_rms reconstruits avec l'échelle
ci-dessus depuis transversal_structure/fenetres.csv bloc 0) +
réservés neufs bloc 1, colonnes score_primaire / log_rms /
label / groupe sujet / bloc, --gain-min 0.03, --n-null 199
(permutation des étiquettes intra-groupe, statistique =
moyenne par groupe de AUC score − AUC baseline réservés),
--seed 20261229. Groupe = sujet du nouveau jeu (ou du repli).
Limites nommées d'avance : (1) la route du monolithe apprend
les directions score et baseline sur la calibration EEGMMIDB
(signe AUC calibration), alors que la direction primaire
déclarée est physiologique + ; si le monolithe inverse une
direction, ses AUC/gain/p/statut sont rapportés tels quels,
séparément, et la porte reste jugée sur les directions
déclarées ; l'écart éventuel est nommé, jamais utilisé pour
choisir le verdict le plus favorable. (2) Calibration et
réservés viennent de jeux différents en branche BNCI
(amplitudes, référence, fréquence différentes) : seules les
directions (signes) traversent, l'AUC réservée est calculée
dans le nouveau jeu. (3) Le p intra-groupe est conditionnel à
la composition des groupes ; il ne prouve ni régime ni
causalité. Pas de rotation dans ce lot (la question est le
transfert du contraste déclaré, pas une lecture transversale
du nouveau jeu) ; aucune lecture de rotation ne sera présentée.

## Téléchargement, bruts, provenance
Après ce gel seulement : téléchargement des fichiers de la
branche retenue, hashes SHA-256, tailles et URL dans
`telechargements.csv`, tentatives dans `tentatives_acces.csv`.
Bruts volumineux non conservés : supprimés après extraction
et vérification des hashes (déclaré dans PROVENANCE.md,
retéléchargeables à l'identique). Nature des lignes : EEG
instrumental réel ; chaque ligne livrée est un snapshot (un
essai annoté), traits = mesures instrumentales dérivées par
les formules gelées, label = annotation source, groupe =
sujet source. Ce qui manque est nommé dans PROVENANCE.md
(démographie/latéralité/statut selon le jeu).

## Livrables et limites
`checkpoints/lateralisation_autre_terrain/` : ce protocole +
PROTOCOLE_SHA256.txt, PROVENANCE.md, analyse.py rejouable
(télécharge si absent ; --keep-raw conserve les bruts),
fenetres.csv (calibration bloc 0 + réservés bloc 1, traits par
canal, contrastes, scores, baseline), evaluation.csv,
evaluation_par_sujet.csv, dictionnaire_colonnes.csv,
telechargements.csv, tentatives_acces.csv,
evaluation_gardee.json + stdout/stderr, resultats.json,
analyse_stdout.log, MANIFEST_SHA256.txt vérifié par
sha256sum -c. Rapport :
`RAPPORT_LATERALISATION_AUTRE_TERRAIN.md` à la racine du
workspace privé (verdict d'abord, simple, chiffres exacts, par
sujet, limites). Privé, rien publié, monolithe non modifié,
aucune intégration dans ce lot.
Limites nommées d'avance : 9 sujets seulement en branche BNCI
(poolé ≠ niveau personne, d'où par sujet et nul intra-groupe) ;
fenêtres corrélées intra-sujet et intra-session ; deux
sessions poolées sans distinction (déclaré, pas de choix après
coup) ; référence mastoïde gauche BNCI vs référence EEGMMIDB
différente — le contraste C4−C3 soustrait la référence commune
dans chaque jeu, mais les montages ne sont pas identiques ;
calibration EEGMMIDB déjà vue (échelle/directions secondaire/
bloc 0 évaluation seulement, jamais réservés) ; référence 4,
T_log loi, régime, prédiction non démontrés, inchangés quoi
qu'il arrive ici ; aucune clinique.
