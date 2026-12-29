# PROVENANCE — Test 3, terrain amplitude faible par construction

Privé, rien publié. Date : 2026-12-29.

## Source et nature des lignes

Aucune donnée externe, aucun sujet humain, aucune mesure instrumentale.
Toutes les lignes sont des signaux simulés par le générateur synthétique
déclaré dans `PROTOCOLE_GELE.md` (gelé avant génération des réservés,
SHA-256 `5629bcb183e6e1bb99190298b879189ae888cb4043566a2492100a2738aae75c`,
fichier `PROTOCOLE_GELE.sha256`). Contexte déclaré par la tâche :
amplitude battant la structure sur RAVDESS/EEGMMIDB ; ce test ne contient
aucune ligne de ces jeux et ne les réanalyse pas.

## Générateur et graines (résumé, le protocole fait foi)

- fs 1000 Hz, N 2000 échantillons, 40 sujets calibration (ids 0–39),
  40 sujets réservés (ids 1000–1039), 16 paires d'essais par sujet,
  2560 essais au total.
- Paramètres sujet : `numpy.random.default_rng(2026122900 + id_global)`,
  ordre de tirages gelé (porteuse 38–68 Hz, période 235–265, sigma
  28–44, base 0,20–0,35, amplitude de rafale 0,85–1,30, bruit
  0,12–0,25). Valeurs réalisées dans `sujets.csv`.
- Paire : `numpy.random.default_rng(202612300000 + id_global*1000 +
  paire)`, ordre gelé (phase, multiplicateur d'amplitude, permutation de
  125 blocs de 16, phases de porteuse label 1 puis 0, bruits label 1
  puis 0).
- Label 1 : enveloppe en rafales gaussiennes périodiques lisses.
  Label 0 : même multi-ensemble de valeurs d'enveloppe, blocs de 16
  permutés (histogramme/RMS d'enveloppe identiques ; assertion
  multi-ensemble exact par paire, RMS recalculé égal à 1e-12 près —
  écart de somme flottante selon l'ordre, nommé ici car le protocole
  disait « au bit près » pour le RMS : le multi-ensemble est exact au
  bit, le RMS recalculé ne l'est qu'à l'arrondi de sommation).
- Signal : enveloppe × sinusoïde à la fréquence du sujet + bruit
  gaussien d'écart-type sujet, puis normalisation RMS exacte par essai.
  Baseline `log_rms` identiquement 0 par construction ; diagnostic
  `log_rms_pre` avant normalisation, hors porte.
- Traits et score : formules exactes au protocole gelé ; paramètres du
  score (moyennes, écarts-types, directions) de calibration seulement.
- Rotation : graine 20261229, familles déclarées, politique abstention ;
  tentative 1 `--n-null 39` refusée `NON_QUALIFIE` (permutation sans IID
  déclaré, IID faux pour lignes groupées/appariées), tentative 2
  `--n-null 0` selon `AMENDEMENT_ROTATION.md`, aucun p/q de permutation.
- Évaluation gardée : graine 20261230, n-null 999, gain-min 0,03,
  groupe = sujet.

## Code et monolithe

- Runner : `run_amplitude_faible.py` (ce dossier), déterministe,
  vérifie le SHA du protocole gelé et du monolithe avant génération,
  appelle le monolithe en sous-processus, ne le modifie pas.
- Monolithe : `../../monolith/TLog_Universel_Propre.py`, version 2.12.0,
  SHA-256 avant et après
  `fb90a3ecbf41d1dde6a56d255700eb3637d641ed1db569967535d20e64908ffd`
  (inchangé vérifié par le runner à chaque exécution).
- Environnement : Python 3, numpy 1.26.4 (génération et traits du
  runner ; aucune autre bibliothèque de calcul).

## Fichiers produits et hachages

Voir `MANIFEST_SHA256.txt` (vérifié par `sha256sum -c` depuis ce
dossier). Hachages stables principaux : `donnees_traits.csv`
`ab107c096cc764f72690bb1212e01010906eb9f50e27e79b077f7f3a633bd676`,
`evaluation_gardee.json`
`09a2d066c1188d03cb1aceb4aba95f3343585d435398bfe90695fc0bdadc9d00`,
`resultats.json`
`4b42ff351cf70bc6758f86406edb47e37011abbc7484e121ff3056bb1055cf19`.
Relance du runner vérifiée : données, sujets, traits rotation,
évaluation et `resultats.json` bit-identiques ;
`rotation_calibration.json` brut diffère entre relances seulement par
les champs `temps_s` de l'aiguillage (durées mesurées par le monolithe),
tous les chiffres rapportés identiques — son hachage au manifeste vaut
pour l'exemplaire livré.

## Ce qui manque / limites de provenance

- Aucun signal brut conservé : seuls les traits par essai sont livrés ;
  les signaux se régénèrent bit pour bit par le runner et les graines.
- Aucune donnée réelle, donc aucune provenance d'acquisition à nommer ;
  aucune généralisation réelle ne peut être tirée de ce dossier.
- Construction favorable déclarée (traits alignés sur la période
  générée), baseline dégénérée par construction, rotation sans p/q :
  voir limites du rapport `../../RAPPORT_AMPLITUDE_FAIBLE.md`.
- Référence 4, T_log, régime, prédiction : non démontrés, inchangés.
  Aucune intégration au monolithe, aucune publication.
