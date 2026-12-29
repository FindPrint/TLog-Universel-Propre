# Protocole gelé — Apport structure au-delà de l'amplitude (EmoDB, 2026-12-29)

Gelé le 2026-12-29 à 13 h 41 EST (America/Toronto), AVANT tout
téléchargement du jeu et avant tout résultat sur ce terrain.
Aucun réglage après lecture des résultats ; tout écart sera nommé
erratum, jamais silencieux. Tâche privée, rien publié, aucune
intégration au monolithe même si la porte est tenue (candidat
seulement, le parent décide). Monolithe non modifié :
`monolith/TLog_Universel_Propre.py`, version 2.12.0, SHA-256
`fb90a3ecbf41d1dde6a56d255700eb3637d641ed1db569967535d20e64908ffd`
(vérifié avant gel, revérifié après). Universel agnostique :
aucun domaine ni constante de domaine dans la construction,
traits génériques amplitude/forme/spectral, aucun 4 figé.
Référence 4, T_log loi, régime, prédiction : non démontrés,
inchangés par ce test. Aucune conclusion clinique : émotions
actées par des acteurs, pas des états internes mesurés.

## Question

Sur un terrain neuf — EmoDB (Berlin Emotional Speech Database,
10 acteurs), jamais utilisé ici ; RAVDESS (gain −0,135) et
EEGMMIDB (gain −0,009) non recyclés en PASS — la structure
(forme/spectral, amplitude retirée puis résidualisée) apporte-
t-elle, hors échantillon sur acteurs réservés disjoints, un gain
d'AUC strictement supérieur à 0,03 par-dessus un modèle
logistique d'amplitude seule ? C'est le test « apport au-delà de
l'amplitude » : le modèle B contient la baseline ET le résidu de
structure, le modèle A la baseline seule ; on ne compare plus un
score de forme seul contre l'amplitude (construction qui a échoué
sur RAVDESS), on compare amplitude+structure contre amplitude.

## Jeu, source, licence (déclarés avant téléchargement)

- Jeu : EmoDB, Berlin Emotional Speech Database (Burkhardt,
  Paeschke, Rolfes, Sendlmeier, Weiss, 2005), parole émotionnelle
  actée allemande, 10 acteurs (identifiants 03, 08, 09, 10, 11,
  12, 13, 14, 15, 16), phrases lues, émotions actées codées dans
  le nom de fichier.
- Source visée, dans cet ordre : (1)
  `http://emodb.bilderbar.info/download/download.zip`
  (~40,5 Mo annoncés, cité par MathWorks et audeering) ;
  (2) à défaut d'accès, un dépôt Zenodo EmoDB, nommé en erratum
  de provenance avec URL exacte. Aucune autre substitution
  silencieuse.
- Licence/provenance : à vérifier dans la documentation incluse
  dans le zip téléchargé (fichiers texte/PDF du zip) et rapportée
  telle quelle dans `PROVENANCE.md`. Aucune relicence : ce test
  ne redistribue ni les .wav ni le zip ; seuls des traits
  agrégés par fichier (CSV), les hachages et le rapport sont
  produits localement, en privé.
- Hachages : SHA-256 et taille du zip téléchargé calculés et
  rapportés ; SHA-256 de chaque .wav utilisé conservé dans le
  CSV (`sha256_wav`). Les .wav bruts ne sont pas extraits sur
  disque (lecture en mémoire depuis le zip) ; le zip source est
  supprimé après extraction des traits (hashes conservés,
  retéléchargeable à l'URL ci-dessus ; le runner le retélécharge
  s'il est absent).
- Nature des lignes : enregistrements vocaux réels d'acteurs
  (mesure instrumentale audio), étiquettes = émotion actée
  déclarée par le jeu (mot humain du jeu, pas une mesure d'état
  interne). Aucune interprétation clinique ou psychologique.

## Groupes, découpage, étiquette (gelés)

- Groupe = acteur. Calibration (bloc 0) : acteurs 03, 08, 09,
  10, 11, 12 (6 acteurs). Réservé hors échantillon (bloc 1) :
  acteurs 13, 14, 15, 16 (4 acteurs). Disjoints ; aucune
  direction, moyenne, écart-type, coefficient ni résidualisation
  ne lit le bloc 1. Limite nommée d'avance : n = 4 acteurs
  réservés seulement, l'incertitude entre acteurs est grande
  quel que soit le gain.
- Nom de fichier EmoDB attendu : `AA` acteur (2 chiffres),
  texte (lettre + 2 chiffres), lettre d'émotion, lettre de
  version, `.wav` (ex. forme `03a01Wa.wav`). Fichier au nom
  illisible : exclu, compté, nommé.
- Étiquette binaire gelée, contraste d'activation actée :
  label 1 = W (colère, Wut) + A (peur, Angst) ;
  label 0 = L (ennui, Langeweile) + T (tristesse, Trauer).
  Émotions E (dégoût), F (joie), N (neutre) exclues a priori.
  Tous textes et versions gardés. Effectifs par acteur/émotion
  non supposés équilibrés : comptés et rapportés tels quels.
  Fichier manquant, illisible, vide, non fini ou trait non fini :
  exclu, compté et nommé, sans remplacement ni rééquilibrage.

## Traits (gelés, définitions reprises du runner RAVDESS)

Signal x : échantillons .wav divisés par 32768 (16 bit attendu ;
autre largeur = exclusion nommée), si multicanal moyenne des
canaux (nommé), fichier entier, aucun rognage, aucun filtrage.
Fréquence d'échantillonnage lue dans chaque .wav.

- Baseline déclarée : `log_rms = log(sqrt(mean(x^2)))`
  (amplitude globale).
- 6 traits de forme sur y = x / rms(x) (signal normalisé
  RMS = 1, amplitude globale retirée), formules exactes du
  runner `checkpoints/reel_difficile/runner.py` :
  1. `log_spectral_centroid` : y décentré, fenêtre de Hann,
     spectre de puissance rFFT, bins f >= 20 Hz,
     centroïde = somme(f·P)/somme(P), log.
  2. `spectral_entropy` : p = P/somme(P) sur les mêmes bins,
     −somme(p·log(p+1e-12)) / log(nombre de bins).
  3. `band_ratio_voice` : puissance 300–3400 Hz / puissance
     20–12000 Hz (mêmes P ; si sr = 16000 Hz, la borne haute
     effective est le Nyquist 8000 Hz, formule inchangée).
  4. `hjorth_mobility` : sqrt(var(diff(y)) / var(y)).
  5. `zero_cross_rate` : fraction de changements de signe de
     y − mean(y) entre échantillons voisins.
  6. `log_mean_abs_diff` : log(mean(|diff(y)|)).

## Score structure, résidu, modèles A/B/C (gelés, hors monolithe)

- Score structure S = moyenne des z dirigés des 6 traits :
  z = direction · (trait − moyenne_calibration) / écart-type
  calibration (ddof=0), direction = +1 si AUC calibration du
  trait >= 0,5, sinon −1. Calibration seulement.
- Résidu R : S résidualisé linéairement sur la baseline en
  calibration : moindres carrés ordinaires S ~ a + b·log_rms
  sur la calibration ; R = S − (a + b·log_rms) pour toutes les
  lignes, a et b de calibration seulement. R est donc, par
  construction en calibration, orthogonal à l'amplitude
  linéaire ; hors calibration cette orthogonalité n'est pas
  garantie et sera rapportée (corrélation réservée descriptive).
- Standardisations (calibration seulement, ddof=0) :
  z_baseline = (log_rms − moy_cal)/sd_cal ;
  z_résidu = (R − moy_cal(R))/sd_cal(R) ;
  z_trait = (trait − moy_cal)/sd_cal pour le secondaire.
- Modèles logistiques, implémentation propre (numpy, aucun
  sklearn), entraînement calibration seulement :
  - Modèle A (baseline seule) : logit = w0 + w1·z_baseline.
  - Modèle B (primaire) : logit = w0 + w1·z_baseline +
    w2·z_résidu.
  - Modèle C (secondaire déclaré, jamais une porte) :
    logit = w0 + w1·z_baseline + somme des 6 z_trait non
    dirigés (la logistique apprend les signes).
  Régularisation L2 déclarée : objectif = somme des pertes
  logistiques calibration + (lambda/2)·||w||² sur les
  coefficients hors intercept, lambda = 1,0 pour A, B et C.
  Optimisation : Newton amorti propre (Hessienne exacte +
  diag(0, lambda, …), pas divisé par 2 tant que l'objectif
  augmente), départ w = 0, 100 itérations max, tolérance
  1e-10 sur le pas. Déterministe.
- Scores rapportés : prédicteurs linéaires (logits) A, B, C ;
  AUC invariante par transformation monotone, donc identique
  en probabilités.

## Porte primaire et lectures (gelées)

- **Porte primaire : AUC réservée (acteurs 13–16) du modèle B
  − AUC réservée du modèle A > 0,03, strictement.** Tenue ou
  non tenue, rapportée telle quelle ; aucun réglage, aucune
  autre construction essayée sur ces réservés après lecture.
- Rapportés aussi, descriptifs : AUC calibration et réservée de
  A, B, C, de la baseline dirigée, de S et de R ; gain B−A et
  C−A calibration et réservé ; coefficients A/B/C ; directions
  et AUC calibration par trait ; effectifs par acteur/émotion/
  label/bloc ; détail par acteur réservé (AUC A/B, gain) —
  jamais une porte ni un réglage, limite n = 4 acteurs nommée.
- Secondaire C : si C−A réservé > 0,03 alors que B−A ne l'est
  pas, c'est une information de construction (pondérations
  apprises vs moyenne z résidualisée), pas un PASS : la porte
  reste B−A.

## Gardes du monolithe (gelées)

1. Rotation complète calibration : entrée
   `snapshots_calibration.csv` (calibration seulement, 7
   colonnes traits `log_rms` + 6 traits, aucun label, aucun
   groupe, aucun score ; ordre déterministe acteur, émotion,
   texte, version). Chaque trait à tour de rôle en axe de
   contrôle : `--rotation --politique-primaire abstention
   --seed 20261229 --n-null 0 --n-boot 50`, familles déclarées
   [["log_rms"] (amplitude),
    ["log_spectral_centroid","spectral_entropy",
     "band_ratio_voice"] (spectrale),
    ["hjorth_mobility","zero_cross_rate",
     "log_mean_abs_diff"] (forme)], un vote par famille.
   Porte anti-bord : le primaire n'est jamais un axe
   `BORD_NON_EVALUABLE` ; abstention si le premier axe classé
   est au bord. Chaque run rapporté, aucun consensus imposé.
   La rotation ne choisit ni score ni modèle : aucune fuite de
   sélection.
2. Évaluation gardée : entrée `evaluation.csv`
   (score_B, log_rms, label, groupe, bloc), route
   `--evaluation-gardee --enable-evaluation-gardee
   --score score_B --baseline log_rms --label label
   --groupe groupe --bloc bloc --gain-min 0.03
   --n-null 999 --seed 20261229`.
   Le gain du monolithe est AUC(score_B) − AUC(baseline
   dirigée calibration) ; il coïncide avec B−A si le coefficient
   baseline du modèle A est positif (AUC A = AUC baseline
   dirigée), ce qui sera vérifié et nommé. La porte primaire
   reste B−A calculée hors monolithe. Nul intra-groupe du
   monolithe (permutation des étiquettes dans chaque acteur
   réservé, gain moyen par acteur) rapporté avec sa portée
   conditionnelle ; il ne prouve ni régime, ni causalité, ni
   T_log. Refus/abstention du monolithe rapportés tels quels
   s'ils surviennent.

## Livrables gelés

`RAPPORT_APPORT_AMPLITUDE.md` à la racine
`~/workspace/tlog-prive-niveau-superieur/` (simple d'abord,
chiffres exacts, ce que ça veut / ne veut pas dire, limites
n = 4 acteurs réservés) ;
`checkpoints/apport_amplitude/` : ce protocole + son SHA-256,
`runner.py` rejouable (retélécharge le zip s'il est absent,
recalcule traits, modèles, rotation, évaluation gardée),
CSV utilisés (`fenetres.csv`, `evaluation.csv`,
`snapshots_calibration.csv`), `dictionnaire_colonnes.csv`,
JSON de rotation ×7, `evaluation_gardee.json`, `resultats.json`,
`PROVENANCE.md`, `MANIFEST_SHA256.txt` vérifié par
`sha256sum -c` (zip source exclu du manifeste, supprimé après
extraction, SHA-256 dans `PROVENANCE.md`). Monolithe revérifié
inchangé (hash) après les runs.

## Limites écrites avant résultats

Émotions actées allemandes, phrases lues, 10 acteurs d'une même
base, 4 acteurs réservés : généralisation hors base non
démontrée par ce test, quel que soit le gain. Score structure
artisanal gelé (moyenne z dirigés), pas un estimateur C1–C8 ;
ce test juge l'apport de cette construction au-delà de
l'amplitude sous ce découpage, cette étiquette et cette
baseline, pas la référence 4, pas T_log loi, pas un régime,
pas une prédiction, aucune conclusion clinique. Aucune
intégration même si tenu : candidat seulement.
