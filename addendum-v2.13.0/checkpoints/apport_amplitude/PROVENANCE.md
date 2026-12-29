# Provenance — Apport structure au-delà de l'amplitude (EmoDB)

29 décembre 2026. Privé, rien publié, aucune redistribution.

## Source

- Jeu : EmoDB, Berlin Emotional Speech Database — Burkhardt, F.,
  Paeschke, A., Rolfes, M., Sendlmeier, W. F., Weiss, B. (2005),
  « A database of German emotional speech », Interspeech 2005.
  Parole émotionnelle actée allemande, 10 acteurs
  (03, 08, 09, 10, 11, 12, 13, 14, 15, 16), phrases lues,
  7 émotions actées codées dans le nom de fichier
  (W colère, L ennui, E dégoût, A peur, F joie, T tristesse,
  N neutre).
- URL téléchargée après le gel du protocole :
  `http://emodb.bilderbar.info/download/download.zip`
  (source citée par MathWorks et audeering, déclarée au
  protocole). Premier transfert coupé à ~86 % côté serveur,
  repris par requête Range (`curl -C -`) ; archive finale
  vérifiée par `zipfile.testzip()` (aucun membre corrompu).
- Fichier : `download.zip`, 40 567 066 octets, SHA-256
  `259383ffa7cf08b26043b652600a5e4ef3d945aa21c4e631f82563886b7f32c7`.
  Contenu : 535 .wav (16 kHz observé sur les fichiers utilisés),
  annotations `.lablaut`/`.silb`/`.labsilb` (non utilisées),
  `erklaerung.txt` et `erkennung.txt` (taux de reconnaissance
  par fichier d'un test de perception à 20 auditeurs ; non
  utilisés dans le test).
- Zip source supprimé après extraction des traits, comme gelé ;
  SHA-256 ci-dessus et SHA-256 de chaque .wav utilisé conservés
  (`sha256_wav` dans `fenetres.csv`). Le runner retélécharge le
  zip s'il est absent.

## Licence

Aucune licence explicite n'est incluse dans le zip téléchargé :
les seuls documents sont `erklaerung.txt` (qui renvoie à des
`info.txt`/`info.xls` absents du zip) et `erkennung.txt`.
Aucune licence n'est donc revendiquée ni inventée ici, et le jeu
n'est pas relicencié. Usage : recherche privée, aucune
redistribution des .wav ni du zip ; seuls des traits agrégés par
fichier, les hachages et le rapport existent localement.
Publication éventuelle : seulement sur le mot de Zackary, avec
vérification de licence préalable auprès de la source.

## Nature des lignes et production des valeurs

- Lignes : enregistrements vocaux réels d'acteurs (mesure
  instrumentale audio 16 bit, 16 kHz, fichier entier, aucun
  rognage ni filtrage). Étiquettes : émotion actée déclarée par
  le jeu dans le nom de fichier (mot humain du jeu, pas une
  mesure d'état interne). Aucune conclusion clinique.
- Traits : formules gelées au protocole, reprises du runner
  RAVDESS `checkpoints/reel_difficile/runner.py` ; baseline
  `log_rms`, 6 traits de forme sur signal normalisé RMS = 1.
- Score structure, résidu (OLS calibration), standardisations,
  modèles logistiques A/B/C (implémentation propre, L2
  lambda = 1, Newton amorti) : calibration acteurs
  03, 08, 09, 10, 11, 12 seulement ; réservés 13, 14, 15, 16
  jamais lus pour construire quoi que ce soit.
- Rotation et évaluation gardée : monolithe
  `monolith/TLog_Universel_Propre.py` 2.12.0, SHA-256
  `fb90a3ecbf41d1dde6a56d255700eb3637d641ed1db569967535d20e64908ffd`,
  inchangé avant/après (revérifié par hash après les runs).
- Protocole gelé avant téléchargement :
  `PROTOCOLE_GELE.md`, SHA-256
  `318c062182203c50c7c7f474213e6f1359dbddb20c193b38909d7c4a2a323226`.
  Aucun écart au protocole.

## Ce qui manque

Licence explicite du jeu (absente du zip, voir ci-dessus) ;
conditions d'enregistrement et éventuelle normalisation
d'amplitude par fichier (non documentées dans le zip — pertinent
vu la direction négative de la baseline, voir rapport) ;
démographie des acteurs au-delà des identifiants ; généralisation
hors de cette base (4 acteurs réservés seulement).
