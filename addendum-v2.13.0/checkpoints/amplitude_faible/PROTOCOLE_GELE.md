# PROTOCOLE GELÉ — Test 3, terrain amplitude faible par construction

Gel : 2026-12-29, avant génération des sujets réservés et avant tout
résultat. Travail privé, rien publié, monolithe non modifié, aucune
intégration. Toute modification de ce fichier après gel invalide le test
(le runner vérifie le SHA-256 gelé avant de générer quoi que ce soit).

## Question

Contexte déclaré : sur RAVDESS/EEGMMIDB, l'amplitude a battu la structure.
Question de ce test : si l'amplitude est neutralisée par construction, la
structure sépare-t-elle les deux étiquettes chez des sujets/générateurs
réservés, jamais vus en calibration ?

Nature des lignes : signaux 100 % simulés par le générateur synthétique
ci-dessous. Aucune mesure réelle, aucun sujet humain, aucun jeu externe.
Construction favorable déclarée d'avance : le trait d'autocorrélation au
lag 250 et la bande de modulation 3,5–4,5 Hz sont alignés sur la période
de rafale générée (235–265 échantillons, soit 3,77–4,26 Hz). Ce test peut
seulement montrer que le lecteur lit cette structure quand l'amplitude est
neutralisée. Il ne prouve aucune généralisation réelle, ni référence 4,
ni T_log, ni régime, ni prédiction (non démontrés, inchangés).

## Monolithe (lecture seule)

- Fichier : `~/workspace/tlog-prive-niveau-superieur/monolith/TLog_Universel_Propre.py`
- Version : 2.12.0
- SHA-256 attendu, vérifié avant et après :
  `fb90a3ecbf41d1dde6a56d255700eb3637d641ed1db569967535d20e64908ffd`
- Routes utilisées, sans modification du code :
  - `--rotation` sur les traits de calibration seulement ;
  - `--evaluation-gardee --enable-evaluation-gardee`, groupe = sujet,
    gain-min 0,03.

## Générateur complet (gelé)

Constantes : fréquence d'échantillonnage fs = 1000 Hz ; longueur d'essai
N = 2000 échantillons (2 s) ; sujets de calibration 40 (ids globaux
0–39) ; sujets réservés 40 (ids globaux 1000–1039), disjoints ;
16 paires d'essais par sujet, chaque paire = 1 essai label 1 + 1 essai
label 0, soit 32 essais par sujet, 1280 essais par bloc, 2560 au total,
640 par étiquette dans chaque bloc.

### Paramètres sujet (tirés par graine déclarée)

Pour un sujet d'id global `g` : générateur
`numpy.random.default_rng(2026122900 + g)`, tirages dans cet ordre exact :

1. `carrier_hz` ~ Uniforme(38, 68) — fréquence de porteuse du sujet ;
2. `period_samples` ~ Uniforme(235, 265) — période de rafale du sujet ;
3. `sigma_samples` ~ Uniforme(28, 44) — largeur gaussienne de rafale ;
4. `base_level` ~ Uniforme(0,20 ; 0,35) — niveau de base de l'enveloppe ;
5. `burst_amp` ~ Uniforme(0,85 ; 1,30) — amplitude de rafale ;
6. `noise_sd` ~ Uniforme(0,12 ; 0,25) — écart-type du bruit additif.

Les graines de calibration (2026122900–2026122939) et réservées
(2026123900–2026123939) sont disjointes : aucun paramètre sujet réservé
n'est vu en calibration.

### Paire d'essais (graine déclarée)

Pour le sujet `g`, paire `p` (0–15) : générateur
`numpy.random.default_rng(202612300000 + g*1000 + p)`, tirages dans cet
ordre exact :

1. `phase` ~ Uniforme(0, period_samples) ;
2. `amp_mult` ~ Uniforme(0,85 ; 1,15) ;
3. permutation de 125 blocs (`rng.permutation(125)`) ;
4. `carrier_phase_label1` ~ Uniforme(0, 2π) ;
5. `carrier_phase_label0` ~ Uniforme(0, 2π) ;
6. `noise_label1` ~ Normale(0,1), N valeurs ;
7. `noise_label0` ~ Normale(0,1), N valeurs.

### Enveloppes

- Label 1 (rafales périodiques lisses) : pour n = 0..1999,
  `env1[n] = base_level + burst_amp*amp_mult * Σ_k exp(-0,5*((n-c_k)/sigma_samples)^2)`
  où les centres `c_k = phase + k*period_samples` parcourent tous les
  entiers k tels que `c_k` ∈ [-period_samples, N + period_samples].
- Label 0 : même multi-ensemble de valeurs d'enveloppe, mélangé par
  blocs : `env1` découpée en 125 blocs consécutifs de 16 échantillons,
  blocs permutés par la permutation tirée ci-dessus, puis concaténés.
  Par construction : histogramme d'enveloppe identique, RMS d'enveloppe
  identique, au bit près (assertion vérifiée par paire dans le runner).
  Seul l'ordre temporel à l'échelle > 16 échantillons est détruit.

### Signal et normalisation

Pour chaque étiquette L ∈ {0,1} :
`raw_L[n] = env_L[n] * sin(2π*carrier_hz*n/fs + carrier_phase_L) + noise_sd * noise_L[n]`,
puis normalisation RMS exacte par essai :
`x_L = raw_L / sqrt(mean(raw_L^2))`, donc RMS(x_L) = 1 exactement
(à l'arrondi flottant près).

- Baseline déclarée : `log_rms = log(RMS(x_L))`, identiquement 0 par la
  normalisation exacte ; stockée 0.0 exactement. Son AUC vaut donc 0,5
  par construction : la porte (a) est un contrôle de construction, pas
  une découverte, et elle est nommée comme telle dans le rapport.
- Diagnostic non trivial, hors porte : `log_rms_pre = log(RMS(raw_L))`,
  avant normalisation ; son AUC (brute et à direction apprise en
  calibration) est rapportée pour montrer que l'amplitude était déjà
  appariée avant forçage. Elle ne remplace pas la baseline déclarée.

### Traits de structure (gelés, calculés sur x normalisé)

Enveloppe estimée : `env_est` = moyenne mobile centrée de `|x|`, fenêtre
25 échantillons, bords par réflexion (`numpy.pad(..., mode="reflect")`,
convolution valide).

1. `env_autocorr_lag250` : corrélation de Pearson entre `env_est[:-250]`
   et `env_est[250:]` (moyennes de segments retirées séparément).
2. `hjorth_mobility` : `sqrt(var(diff(x)) / var(x))`, variances ddof=0.
3. `spectral_entropy` : fenêtre de Hann, PSD `|rFFT(x*hann)|^2`, bins
   1–250 Hz inclus, p normalisée sur ces bins,
   `(-Σ p log p) / log(nombre de bins)`.
4. `zero_cross_rate` : `mean(x[:-1]*x[1:] < 0)`.
5. `band_ratio_mod` : `env_est` décentrée, fenêtre de Hann, PSD rFFT ;
   puissance des bins 3,5–4,5 Hz inclus divisée par puissance des bins
   0,5–20 Hz inclus (résolution 0,5 Hz).

### Score de structure (gelé)

Sur la calibration seulement : moyenne et écart-type (ddof=0) de chaque
trait, direction = signe(moyenne label1 − moyenne label0) en calibration
(+1 si différence nulle). `score_structure` = moyenne des 5 z dirigés
`direction * (trait − moyenne_cal) / ecart_type_cal`, appliquée telle
quelle aux réservés. Aucun réajustement sur les réservés.

## Portes (gelées)

- Porte (a), validité de construction : AUC baseline `log_rms` sur les
  réservés dans [0,45 ; 0,55]. Attendue exactement 0,5 par construction
  (voir ci-dessus) ; le diagnostic `log_rms_pre` est rapporté à côté.
- Porte (b), gain : AUC(score) − AUC(baseline) sur les réservés > 0,03
  (strict), telle que calculée par l'évaluation gardée du monolithe
  (directions apprises en calibration par la route elle-même).

AUC = Mann-Whitney, égalités au rang moyen (définition du monolithe).

## Rotation complète (calibration, gelée)

Fichier d'entrée : les 5 traits des 1280 lignes de calibration seulement,
sans label, sans groupe, sans score, ordre de génération (sujet, paire,
label1 puis label0). Commande :
`--rotation --control env_autocorr_lag250 --seed 20261229 --n-null 39
--n-boot 100 --politique-primaire abstention` (anti-bord strict, pas de
`--descriptive-bord`), familles déclarées :
`[["env_autocorr_lag250","band_ratio_mod"],["hjorth_mobility","zero_cross_rate"],["spectral_entropy"]]`.
Chaque trait est contrôle à tour de rôle ; un axe bord n'est jamais
primaire (politique abstention déclarée). Lecture descriptive seulement,
jamais verdict de régime.

## Évaluation gardée (gelée)

`--evaluation-gardee --enable-evaluation-gardee --score score_structure
--baseline log_rms --label label --groupe sujet_id --bloc bloc
--gain-min 0.03 --n-null 999 --seed 20261230`.
Groupe = sujet (disjoint entre blocs, vérifié par la route), nul par
permutation des étiquettes intra-groupe sur les réservés, statistique =
moyenne par sujet de (AUC score − AUC baseline). p rapporté tel quel.

## Rapports gelés

Verdict portes (a)/(b), AUC score/baseline/gain réservés, p intra-groupe,
AUC par trait (calibration et réservés), AUC score par sujet réservé
(médiane/min/max), diagnostic `log_rms_pre`, rotation (statut, primaire
ou abstention, maxsep/p/q/anti-bord par contrôle, loupes brute et
familles), limites nommées. Livrables : rapport, CSV des traits +
dictionnaire, `resultats.json`, `PROVENANCE.md`, manifeste SHA-256
vérifié, runner déterministe rejouable (relance = mêmes chiffres).
