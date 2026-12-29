# Test 3 — Terrain amplitude faible par construction (synthétique groupé)

Privé, rien publié, monolithe non modifié, aucune intégration.
Protocole gelé avant génération des réservés :
`checkpoints/amplitude_faible/PROTOCOLE_GELE.md`, SHA-256
`5629bcb183e6e1bb99190298b879189ae888cb4043566a2492100a2738aae75c`.

## En simple d'abord

On a fabriqué des signaux où l'amplitude ne peut pas aider : les deux
étiquettes partagent exactement les mêmes valeurs d'enveloppe (même
histogramme, même RMS d'enveloppe), seul l'ordre temporel change —
rafales périodiques lisses contre enveloppe mélangée par blocs de 16 —
et chaque essai est normalisé à RMS exactement 1. Résultat : chez 40
sujets simulés réservés, jamais vus en calibration, le score de structure
sépare parfaitement (AUC 1,0) pendant que la baseline d'amplitude reste
au hasard exact (AUC 0,5). C'est une construction favorable déclarée :
les traits gagnants sont alignés d'avance sur la période de rafale
générée. Cela prouve seulement que le lecteur lit cette structure quand
l'amplitude est neutralisée. Aucune généralisation réelle n'en suit ;
les résultats RAVDESS/EEGMMIDB où l'amplitude battait la structure ne
sont ni contredits ni expliqués par ce test. Référence 4, T_log, régime
et prédiction restent non démontrés.

## Verdict — les deux portes gelées

| Porte | Critère gelé | Mesuré (réservés) | Verdict |
|---|---|---|---|
| (a) Validité construction | AUC baseline `log_rms` ∈ [0,45 ; 0,55] | 0,5 exactement | **TENUE, par construction** |
| (b) Gain | AUC score − AUC baseline > 0,03 | 1,0 − 0,5 = 0,5 | **TENUE** |

Porte (a) nommée honnêtement : `log_rms` est identiquement 0 après la
normalisation RMS exacte, donc son AUC vaut 0,5 par construction — un
contrôle de construction, pas une découverte. Le diagnostic non trivial
hors porte, `log_rms_pre` avant normalisation, donne AUC réservée brute
0,50027099609375 (calibration brute 0,4983056640625 ; à direction apprise
en calibration, −1 : 0,49972900390625) : l'amplitude était déjà appariée
avant forçage, comme prévu par le même multi-ensemble d'enveloppe.

Évaluation gardée du monolithe (`--evaluation-gardee
--enable-evaluation-gardee`, groupe = sujet, gain-min 0,03, n-null 999,
graine 20261230) : statut `GAIN_HORS_ECHANTILLON_TENU`, AUC score
réservée 1,0, AUC baseline réservée 0,5, gain 0,5, gain moyen par sujet
0,5, p intra-groupe 0,001 (minimum atteignable avec 999 permutations :
aucune permutation n'a atteint le gain observé). Qualification
transversale : 1280 essais par bloc, 640 par étiquette par bloc, 40
sujets par bloc, 0 sujet à cheval, 40/40 sujets réservés à deux classes.
AUC score par sujet réservé : médiane 1,0, min 1,0, max 1,0 — séparation
parfaite chez chacun des 40 sujets réservés (16 essais par étiquette).

## Ce qui porte le score, trait par trait

Score gelé : moyenne des 5 z dirigés, moyennes/écarts-types/directions de
calibration seulement. AUC dirigées (direction de calibration appliquée) :

| Trait | Direction cal. | AUC dirigée calibration | AUC dirigée réservée | Moyenne cal. label 1 / label 0 |
|---|---|---|---|---|
| `env_autocorr_lag250` | +1 | 1,0 | 1,0 | 0,9520451860540712 / −0,01838863186783576 |
| `band_ratio_mod` | +1 | 1,0 | 1,0 | 0,8823634920056203 / 0,09970018169480412 |
| `spectral_entropy` | −1 | 0,96662841796875 | 0,9193212890625 | 0,3389867637450631 / 0,43573228253872304 |
| `hjorth_mobility` | −1 | 0,59164794921875 | 0,58173095703125 | 0,5576719484294225 / 0,5808079954193243 |
| `zero_cross_rate` | +1 | 0,50656005859375 | 0,498409423828125 | 0,18691220610305154 / 0,1865436624562281 |

Lecture franche : deux traits séparent déjà parfaitement seuls, en
calibration comme en réservé — l'autocorrélation d'enveloppe au lag 250
et la bande de modulation 3,5–4,5 Hz, tous deux alignés par construction
sur la période générée (235–265 échantillons). L'entropie spectrale suit
fortement. Hjorth est faible, le taux de passages par zéro ne porte rien
(AUC réservée sous 0,5 malgré la direction de calibration). Le score à
1,0 est donc porté par la structure d'enveloppe construite, pas par un
consensus des cinq traits. AUC score calibration : 1,0.

## Rotation complète (calibration, traits seuls)

Entrée : 1280 lignes de calibration, 5 traits, sans label, sans groupe,
sans score. Tentative 1 conforme au protocole gelé (`--n-null 39`) :
refusée avant mesure, statut `NON_QUALIFIE` — permutation brute sans
échangeabilité IID déclarée ; les lignes sont groupées par sujet et
appariées, donc IID serait faux et n'a pas été déclaré. Amendement
minimal documenté (`AMENDEMENT_ROTATION.md`) : `--n-null 0`, tout le
reste identique ; conséquence nommée, aucun p/q de permutation en
rotation. Tentative 2 : statut `LECTURE`, qualification vraie,
aiguillage `bruite_scan`, politique primaire abstention, anti-bord strict.

Sélection primaire (loupe familles, un vote par famille) :
`PRIMAIRE_EVALUABLE`, primaire `env_autocorr_lag250`, maxsep
2,653927676420931. Classement : `env_autocorr_lag250` 2,653927676420931
(EVALUABLE), `spectral_entropy` 2,5667069889367915 (EVALUABLE),
`band_ratio_mod` 2,2000410669352077 (EVALUABLE),
`hjorth_mobility+zero_cross_rate` 0,8033572757337488
(BORD_NON_EVALUABLE, non éligible, jamais primaire).

Rotations brutes, chaque trait contrôle à tour de rôle (contrôle jamais
analysé) :

| Contrôle | maxsep | Seuil contrôle | Seuil % | Anti-bord |
|---|---|---|---|---|
| `spectral_entropy` | 2,1962385881980344 | 0,30893567347472195 | 12,03125 | EVALUABLE |
| `env_autocorr_lag250` | 2,058090475632718 | 0,8858501577083857 | 50,625 | EVALUABLE |
| `band_ratio_mod` | 1,7227127858869395 | 0,7727075416845692 | 50,625 | EVALUABLE |
| `hjorth_mobility` | 1,566935095437971 | masqué | masqué | BORD_NON_EVALUABLE |
| `zero_cross_rate` | 1,010238165489177 | masqué | masqué | BORD_NON_EVALUABLE |

Qui mène / qui suit, par loupe, jamais moyenné : cascades mono le long de
l'axe `env_autocorr_lag250` — `spectral_entropy` puis `band_ratio_mod`
au même seuil contrôle 0,8671032411761187 (50,0 %), puis
`zero_cross_rate` à 84,0625 %, `hjorth_mobility` à 88,828125 % ; loupe
familles — `band_ratio_mod`, `spectral_entropy`, puis
`hjorth_mobility+zero_cross_rate` à 84,0625 %. Zone d'instabilité :
`ZONE_LARGE_NON_STABLE`, zone rapportée [31,32460625558075 ;
97,08913017552389] % du contrôle, largeur 65,76452391994314 points,
abstention de rapport de point — la zone seule se rapporte, jamais le
point seul. Lecture descriptive de calibration seulement : ces seuils
reflètent la bimodalité construite des traits (le label n'était pas dans
le fichier), pas un régime ; verdict régime null, prédiction
NON_DEMONTREE, comme le monolithe l'écrit lui-même.

## Construction, en détail

Générateur synthétique déclaré au protocole gelé, lignes = signaux
simulés, aucune mesure réelle. fs 1000 Hz, N 2000, 40 sujets calibration
(ids 0–39) et 40 réservés (ids 1000–1039), paramètres sujet tirés par
graines déclarées disjointes (porteuse 38–68 Hz, période 235–265,
sigma 28–44, base 0,20–0,35, amplitude de rafale 0,85–1,30, bruit
0,12–0,25), 16 paires par sujet. Label 1 : enveloppe en rafales
gaussiennes périodiques lisses. Label 0 : même multi-ensemble de valeurs
d'enveloppe mélangé par blocs de 16 (histogramme et RMS d'enveloppe
identiques ; multi-ensemble vérifié exact par paire, RMS recalculé égal
à 1e-12 près, la somme flottante dépendant de l'ordre). Porteuse
sinusoïdale à la fréquence du sujet + bruit gaussien déclaré, puis
normalisation RMS exacte par essai. Traits, score, portes, rotation et
évaluation : définitions exactes au protocole gelé, rien réajusté sur
les réservés.

## Limites, nommées

- Construction favorable : lag 250 et bande 3,5–4,5 Hz alignés sur la
  période générée ; séparation parfaite = terrain trop facile pour
  mesurer une marge ou un point de rupture.
- Sujets réservés mais même famille de générateur et mêmes distributions
  de paramètres que la calibration : généralisation à des tirages
  nouveaux, pas à un autre mécanisme, encore moins au réel.
- Baseline dégénérée par construction (porte a) ; seul le diagnostic
  `log_rms_pre` est un contrôle d'amplitude non trivial, et il est hors
  porte.
- Deux traits sur cinq ne portent presque rien ; le score ne doit pas
  être lu comme un consensus de structure.
- Rotation sans p/q (amendement n-null 0), zone d'instabilité large :
  lecture descriptive, aucun seuil ponctuel rapportable seul.
- Aucune intégration au monolithe, aucune publication. Référence 4,
  T_log, régime, prédiction : non démontrés, inchangés.

## Fichiers et reproduction

Dossier `checkpoints/amplitude_faible/` : `PROTOCOLE_GELE.md` (+
`.sha256`), `AMENDEMENT_ROTATION.md`, `run_amplitude_faible.py` (runner
déterministe, vérifie les SHA du protocole et du monolithe avant
génération), `donnees_traits.csv` (2560 lignes, SHA-256
`ab107c096cc764f72690bb1212e01010906eb9f50e27e79b077f7f3a633bd676`),
`dictionnaire_donnees.csv`, `sujets.csv`,
`rotation_calibration_traits.csv`, `rotation_tentative1_non_qualifie.json`,
`rotation_calibration.json`, `evaluation_gardee.json` (SHA-256
`09a2d066c1188d03cb1aceb4aba95f3343585d435398bfe90695fc0bdadc9d00`),
`resultats.json` (SHA-256
`4b42ff351cf70bc6758f86406edb47e37011abbc7484e121ff3056bb1055cf19`),
`PROVENANCE.md`, `MANIFEST_SHA256.txt` vérifié.
Rejouer : `python3 checkpoints/amplitude_faible/run_amplitude_faible.py`
(~1 min). Relance vérifiée : données, évaluation et `resultats.json`
bit-identiques ; `rotation_calibration.json` brut diffère seulement par
les champs `temps_s` de l'aiguillage (mesures de durée du monolithe),
tous les chiffres rapportés identiques. Monolithe 2.12.0 inchangé avant
et après, SHA-256
`fb90a3ecbf41d1dde6a56d255700eb3637d641ed1db569967535d20e64908ffd`.
