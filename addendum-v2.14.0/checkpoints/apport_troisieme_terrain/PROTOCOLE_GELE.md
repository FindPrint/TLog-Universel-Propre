# Protocole gelé — Apport de structure, troisième terrain (WISDM, 2026-12-29)

Gelé le 2026-12-29 à 14 h 41 EST (America/Toronto), AVANT tout
téléchargement des données WISDM et avant tout résultat sur ce terrain.
Seules les métadonnées publiques du jeu (page UCI : nombre de sujets,
licence, fréquence nominale, codes d'activité) ont été consultées pour
choisir le terrain. Aucun réglage après lecture des résultats ; tout
écart sera nommé erratum, jamais silencieux.

Contexte : même construction « amplitude + résidu de structure » tenue
sur EmoDB (parole, gain réservé +0,220648, 4 acteurs réservés seulement)
et confirmée sur PTB-XL (ECG, gain réservé +0,033580, 1 031 patients
réservés, IC95 bootstrap [+0,0165 ; +0,0514]). Route opt-in
`--apport-structure --enable-apport-structure` intégrée au monolithe
2.13.0, SHA-256
`5bf2c5033cc38e98f9c324c3fd3c585f808ca9c554a5ab958b524691fc9d7c56`.
Question de ce lot : la construction tient-elle sur un troisième
domaine, autre que parole/EEG/ECG, avec des groupes réservés disjoints
nombreux ? Aucune modification du monolithe dans ce lot, quel que soit
le verdict ; SHA vérifié avant et après. Aucune conclusion clinique ni
diagnostique. Référence 4, T_log loi, régime, prédiction : non
démontrés, inchangés.

## Choix du terrain (avant résultats, sur accès/licence/groupes)

- Retenu : WISDM Smartphone and Smartwatch Activity and Biometrics
  Dataset (UCI id 507), 51 sujets, licence CC BY 4.0 déclarée par UCI,
  téléchargement libre sans compte. Domaine : activité physique /
  accélérométrie portée, distinct de parole/EEG/ECG.
- Écartés sur métadonnées seulement : DSADS (8 sujets, trop peu de
  groupes réservés), capteurs gaz UCI (10 batches, groupes trop peu
  nombreux), vibration machine (peu de machines/bearings indépendants
  dans les jeux libres usuels, groupes ambigus). RAVDESS, EmoDB,
  PTB-XL, EEGMMIDB, UCI HAR, Boston, Sienne : non recyclés, par mandat.

## Jeu, source, licence

- Weiss, G. (2019). WISDM Smartphone and Smartwatch Activity and
  Biometrics Dataset [Dataset]. UCI Machine Learning Repository.
  DOI 10.24432/C5HK59. Licence CC BY 4.0 (page UCI).
- Page source :
  https://archive.ics.uci.edu/dataset/507/wisdm+smartphone+and+smartwatch+activity+and+biometrics+dataset
- Archive `wisdm-dataset.zip` téléchargée depuis UCI (le runner essaie
  dans l'ordre les deux formes d'URL UCI du même fichier, enregistre
  l'URL effective, la taille et le SHA-256 ; aucun autre miroir).
- 51 sujets (id 1600–1650), 18 activités de 3 minutes, smartphone en
  poche et montre au poignet dominant, accéléromètre et gyroscope,
  fréquence nominale 20 Hz (la documentation signale que le taux réel
  peut dévier ; aucun rééchantillonnage, voir limites).
- Nature des lignes : mesures instrumentales réelles d'accéléromètre
  (m/s²), étiquettes d'activité scriptée du protocole de collecte
  (codes A–S sans N), pas des mots humains ni des échantillons
  hypothétiques.
- Archive brute : téléchargée pour extraction seulement, hachée,
  non conservée dans le checkpoint après extraction (retéléchargeable
  à la source par le runner) ; SHA-256 de chaque fichier source
  utilisé conservé dans `fenetres.csv`. Traits dérivés conservés en
  privé dans ce lot (rien publié), avec attribution CC BY 4.0 dans
  `PROVENANCE.md`.

## Flux, étiquette, groupes, découpage (gelés)

- Flux unique déclaré : accéléromètre du smartphone (poche) seulement.
  Découverte dans l'archive : entrées `.txt` dont le chemin contient
  `phone` et `accel` (insensible à la casse), hors fichiers ARFF de
  traits précalculés. Si aucune entrée ne correspond : arrêt nommé,
  aucun changement de jeu ni de flux.
- Format de ligne attendu : `sujet,code,timestamp,x,y,z` (point-virgule
  final toléré sur z). Ligne illisible/non finie : comptée, exclue,
  et elle casse la contiguïté du segment en cours.
- Étiquette : code `A` (walking / marche) = 0 ; code `C` (stairs /
  escaliers, montée et descente non distinguées par le jeu) = 1.
  Justification a priori : deux locomotions d'amplitude comparable,
  où la forme peut différer ; aucun autre code n'entre dans les
  modèles, tous sont comptés en exclusions par code.
- Groupe = sujet. Découpage déterministe sur les id déclarés
  1600–1650 : trier par SHA-256 hexadécimal croissant de
  `20261229|wisdm507|subject=<id>`, les 34 premiers en calibration
  (bloc 0), les 17 derniers en réservé (bloc 1). Aucun sujet dans les
  deux blocs ; vérifié, fuite = arrêt nommé. Un sujet absent ou sans
  fenêtre éligible est compté, jamais remplacé.

## Fenêtres (gelées)

- Segment contigu : suite maximale de lignes consécutives du même
  fichier, même sujet, même code retenu (A ou C), sans ligne
  intermédiaire d'autre code/sujet ni ligne illisible, et sans rupture
  temporelle : rupture si `timestamp` non strictement croissant ou si
  l'écart dépasse 10× l'écart positif médian du fichier (médiane
  calculée sur toutes les lignes lisibles du fichier, règle déclarée
  ici, avant résultats).
- Garde de transition : retirer les 200 premiers et 200 derniers
  échantillons de chaque segment ; segment restant < 200 échantillons :
  exclu et compté.
- Fenêtres non chevauchantes de 200 échantillons (10 s nominales à
  20 Hz) depuis le début du segment gardé ; queue incomplète écartée
  et comptée en échantillons.
- Plafond : au plus 10 fenêtres par sujet × étiquette, choisies par
  SHA-256 hexadécimal croissant de
  `20261229|wisdm507|window|<sujet>|<label>|<run_id>|<start>`.
  Aucune autre sélection. Fenêtre à RMS nul ou trait non fini :
  exclue, comptée, sans remplacement.

## Signal et traits (gelés)

Signal d'une fenêtre : norme euclidienne de l'accélération téléphone,
`m = sqrt(x² + y² + z²)` en m/s² (invariante à l'orientation, déclarée
ici). Centrage `mc = m − mean(m)`.

- Baseline déclarée : `log_rms = log(sqrt(mean(mc²)))`.
- 6 traits de forme sur `y = mc / rms(mc)` (RMS = 1) :
  1. `log_spectral_centroid` : y décentré, fenêtre de Hann, puissance
     rFFT, bins f ≥ 0,3 Hz à sr nominal 20 Hz,
     log(Σ f·P / Σ P).
  2. `spectral_entropy` : −Σ p·log(p+1e-12) / log(n_bins), mêmes bins.
  3. `band_ratio_gait` : puissance 1–3 Hz / puissance 0,3–9 Hz,
     mêmes P (bande de pas adaptée au domaine, gelée ici avant
     résultats ; les bandes EmoDB/PTB-XL ne sont pas réutilisées).
  4. `hjorth_mobility` : sqrt(var(diff(y)) / var(y)), var ddof=0.
  5. `zero_cross_rate` : fraction de changements de signe de
     y − mean(y) sur les différences successives.
  6. `log_mean_abs_diff` : log(mean(|diff(y)|)).

## Score, résidu, modèles (gelés, identiques aux terrains précédents)

- S = moyenne des z dirigés des 6 traits ; direction, moyenne,
  écart-type (ddof=0) de calibration seulement ; direction +1 si
  AUC calibration ≥ 0,5 sinon −1.
- R = S − (a + b·log_rms), OLS calibration seulement.
- z_baseline, z_résidu, z_trait standardisés calibration ddof=0.
- Logistiques L2 λ=1, intercept non pénalisé, calibration seulement :
  A [z_baseline] ; B [z_baseline, z_résidu] primaire ;
  C [z_baseline + 6 z_trait] secondaire, jamais une porte.
- Scores = logits. AUC par rangs, égalités moyennées.
- Évaluation primaire via la route du monolithe 2.13.0 :
  `--apport-structure --enable-apport-structure` sur
  `evaluation_apport.csv` (baseline `log_rms`, 6 traits, label,
  groupe sujet, bloc, `--gain-min 0.03 --l2 1.0`). Le runner recalcule
  la même construction de son côté ; tout écart runner/route est nommé.

## Porte et lectures

- **Porte primaire : AUC réservée B − AUC réservée A > 0,03,
  strictement** (fenêtres réservées poolées, sujets réservés jamais
  vus en calibration). Tenue ou non, rapportée telle quelle.
- Descriptifs : AUC calibration/réservé A/B/C, baseline dirigée, S, R ;
  gains ; coefficients ; directions et AUC des traits en calibration
  et réservé ; effectifs sujets/fenêtres par bloc × étiquette ;
  fenêtres par sujet ; AUC et gain par sujet réservé quand les deux
  étiquettes sont présentes (médiane, dispersion) ; corrélations
  S/R avec log_rms ; exclusions comptées à chaque étape.
- Incertitude descriptive : bootstrap par sujet réservé
  (rééchantillonner les sujets réservés avec remise, toutes leurs
  fenêtres, scores fixés sans réapprentissage, 2 000 tirages,
  graine 20261229), IC95 percentile du gain B−A, fractions gain > 0
  et gain > 0,03. Jamais une porte.
- Rotation calibration complète : snapshots calibration seulement
  (7 colonnes baseline + traits, ordre déterministe par hash de
  sélection pour ne pas créer de blocs d'étiquette artificiels),
  chaque colonne contrôle à tour de rôle,
  `--politique-primaire abstention --seed 20261229 --n-null 0
  --n-boot 50`, familles [[log_rms], [log_spectral_centroid,
  spectral_entropy, band_ratio_gait], [hjorth_mobility,
  zero_cross_rate, log_mean_abs_diff]], un vote par famille,
  primaire jamais bord (anti-bord). La rotation ne choisit ni score
  ni modèle ; ses lignes sont des fenêtres corrélées dans un sujet,
  lecture descriptive seulement.

## Intégration (décision gelée avant résultat)

- Aucune modification du monolithe dans ce lot, tenue ou non : la
  route est déjà intégrée (2.13.0). Le verdict dit seulement si la
  généralisation de la construction tient sur ce troisième terrain
  nommé, ou non. Si non tenue : la route reste justifiée par
  EmoDB + PTB-XL dans leurs périmètres, la généralité n'est pas
  étendue, et l'échec est rapporté au même niveau. Rien publié.

## Livrables

`checkpoints/apport_troisieme_terrain/` : ce protocole + SHA,
`PROVENANCE.md`, `runner.py` rejouable (retélécharge à la source),
`fenetres.csv`, `evaluation.csv` (scores), `evaluation_apport.csv`
(entrée route), `snapshots_calibration.csv`,
`dictionnaire_colonnes.csv`, `resultats.json`, `rotation_*.json`,
`apport_structure_monolithe.json`, `MANIFEST_SHA256.txt` vérifié.
Rapport : `RAPPORT_APPORT_TROISIEME_TERRAIN.md` à la racine du projet
privé. Monolithe SHA avant/après identique au SHA ci-dessus.

## Limites écrites avant résultats

Contraste marche contre escaliers seulement (montée/descente
confondues dans le code C), activités scriptées de 3 minutes, un seul
flux (accéléromètre téléphone en poche, norme seulement : orientation
et axes perdus), fréquence nominale 20 Hz possiblement irrégulière
sans rééchantillonnage, fenêtres corrélées à l'intérieur d'un sujet
(l'effectif indépendant est le nombre de sujets : 34/17 attendus),
démographie des sujets non fournie par la page UCI consultée, traits
génériques artisanaux. Un gain tenu confirme la construction sur ce
terrain nommé en plus d'EmoDB et PTB-XL, pas partout : RAVDESS et
EEGMMIDB restent non tenus. Aucune conclusion clinique, aucun
diagnostic, aucune prédiction en général.
