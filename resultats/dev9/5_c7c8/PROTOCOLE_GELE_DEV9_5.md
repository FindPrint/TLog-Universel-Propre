# Dev9 chantier 5 — division C7 en C7 structure / C8 spectre, protocole gelé avant runs
Date : 2026-12-27, ajout Zackary 14 h 09. Privé, rien publié.
Lecture seule du monolithe : un autre chantier (1, garde m) modifie la copie
en parallèle, SHA transitoire au départ `c9e5be80...` (23 182 lignes, section 28
présente). Aucune écriture dans la copie avant verdict ; intégration seulement
si séparation tient, après vérification de stabilité SHA et relecture de l'état
courant, par-dessus l'état final du chantier 1 ; si conflit/instabilité, section
prête dans ce dossier et blocage nommé, jamais d'écrasement.
Original stable, batterie importée en lecture seule (bytecode désactivé) :
`~/workspace/tlog-archive-retest-2026-12-27/monolith/TLog_V3_2_4_Universel_Candidate.py`
SHA `f89401dc3e894aa3c42a909b67e0fb75baa36d65d9d2024ffe09a8ec3fa70464`.
Théorie C1-C7 `TLog_theorie_C1_C7.txt` SHA `342d4c5f...`.
Formules C1/C4 et générateurs de nuls : reprises telles quelles de la copie
(sections 23/27, lues au départ) dans le script externe, provenance nommée ;
la copie n'est ni importée ni modifiée pendant les runs.
Contexte : dev4, l'ancienne C5 nulls qualifiait sans séparation supérieure en z,
rang contre nul ; dev8, C7 référence transversale, artefact m démasqué en
tendance (blanc rangs centraux, logistique hors nul).

## Hypothèse (Zackary, 14 h 09)
C7 nulls de structure (bruit blanc, permutation : ordre/structure cassés) et
C8 nulls de spectre (fBm H=0,5, IAAFT : spectre/corrélation gardés ou imposés,
dynamique cassée) qualifient différemment les classes C1-C6.
Limite nommée d'avance : le fBm H=0,5 de l'instrument est un mouvement
brownien renormalisé (même moyenne/écart que x), il n'impose pas le spectre
de x comme l'IAAFT ; il impose une corrélation intégrée de référence. La
cohérence interne de la famille spectre est donc un test, pas un acquis.
De même blanc (gaussien, même moyenne/écart) et permutation (distribution
exacte, ordre détruit) ne diffèrent que par la marginale.

## Données — représentants des réserves, régimes connus
Les 54 séries dev7B `checkpoints/dev7/B/series/` (18 systèmes × 3 graines,
n=2000, déjà vues : réserves/atlas, pas une validation indépendante) :
marche_aleatoire, ou_phi0.95, fuite_exponentielle, exponentielle_saturante,
diffusion_fbm_H0.75, fgn_H0.75, ising_L48_T1.9/Tc/T2.9,
branchement_m0.65/m1.0/m1.35, kuramoto_K0.6/Kc1.596/K2.6,
logistique_r3.2/rinf/r3.9. Étiquettes par construction (recettes dev7B).
Valeurs réelles des champs batterie : `battery_n2000` des checkpoints json
dev7B (même batterie originale) ; C1/C4 recalculés de x, formules dev8.

## Champs par classe (figés, représentants nommés, exclusions nommées)
- C1 confinement (direct) : moins_log_ratio_ecart_type,
  moins_log_ratio_etendue, derive_moyenne_normalisee (ratios bruts = doublons
  log, exclus de l'extrémité).
- C2 saturation-rugosité (7/7) : Higuchi, Katz, Petrosian, Sevcik,
  BoxCounting, DFA_Dim, PermutationEntropy.
- C3 criticité-transition (4/5) : InformationD1, TwoNN, VisibilityGraph,
  FisherInfo. CorrelationD2 exclu d'avance (souvent invalide, dev8).
- C4 ralentissement (direct) : lag1, log_tau_integre. Susceptibilité
  (variance) exclue de l'extrémité : les quatre nuls la fixent par
  construction (renormalisation/distribution exacte), rang sans information ;
  rapportée en descriptif si calculée.
- C5 dynamique-complexité (3/6) : LevinaBickel, PCAIntrinsic95, LZ76_Witness.
  LocalPCA, GraphDimension, MFA_Dim exclus d'avance (coût, redondance
  géométrique) — limite nommée : C5 partielle.
- C6 chaos (4/11) : SpectralBeta, Hurst, SampleEn, MultifractalDeltaAlpha.
  SpectralR2/SpectralDimension/SpectralRegime = dérivés de beta, HurstRS_Raw
  doublon, MaxLyapunov/SingularityFmax exclus (coût) — C6 partielle nommée.
Appels directs aux fonctions de l'original, exactement ceux de
`_v25_legacy_battery` pour ces champs ; échec/non-fini = None, jamais imputé,
comptes de validité rapportés.

## Nuls, rang, scores (figés)
Par série, 14 tirages par nul, graine `2027123000 + index_serie*1000`
(index = ordre alphabétique des 54 fichiers), ordre blanc, permutation,
fbm_h05, iaaft, générateurs de l'instrument (IAAFT 20 itérations, distribution
exacte + amplitudes spectrales ; fBm brownien renormalisé même moyenne/écart ;
blanc gaussien même moyenne/écart ; permutation mêmes valeurs).
Percentile par champ : moyenne(nuls < réel) + 0,5·moyenne(nuls = réel),
comme `_pn_c5_rank`. Hors nul : percentile 0 ou 1.
Extrémité de classe contre un nul : E = médiane des champs valides de
2·|percentile − 0,5| ∈ [0,1] (0 = centre du nul, 1 = hors de tous les tirages
pour le champ médian). Fraction hors nul par classe×nul rapportée à côté.
Familles : E_structure = moyenne(E_blanc, E_permutation) ;
E_spectre = moyenne(E_fbm, E_iaaft) ; désaccord D = E_structure − E_spectre
par série×classe. Cohérences internes : I_structure = |E_blanc − E_permutation|,
I_spectre = |E_fbm − E_iaaft|. Matrice de désaccord par paire de nuls rapportée
(qui porte l'écart). Aucune moyenne entre classes pour le verdict par classe ;
un E pooled (moyenne des 6 classes) seulement pour les AUC de régime.
Checkpoints reprenables par série dans `series/` (json) ; un checkpoint
conforme existant n'est pas recalculé.

## AUC régimes par famille de nul (figées, direction E plus haut = positif)
Score = E pooled et, en secondaire, E par classe, pour chaque nul et famille.
Contrastes dev8, étiquettes par construction :
1. critique (Ising Tc, branchement m1.0, Kuramoto Kc, logistique rinf)
   contre non-critique (les deux témoins de chaque famille) ;
2. confiné (OU, saturante, fGn H0.75) contre fuite (marche, exponentielle,
   fBm H0.75) ;
3. rugueux (OU, fGn H0.75) contre lisse (fBm H0.75, saturante).
AUC jamais retournée après coup ; IC95 bootstrap par série stratifié,
10 000 tirages, graine 20271230, descriptif (séries déjà vues, graines
appariées entre systèmes d'une famille : IC optimistes, nommé).

## Critère de séparation (gelé ; tient seulement si A, B, C et D)
A. Désaccord systématique : médiane |D| sur 54×6 série×classe ≥ 0,20,
   et médiane |D| > médiane I_structure et > médiane I_spectre
   (les familles diffèrent plus entre elles qu'en dedans).
B. Au moins 3 classes sur 6 : |médiane D de classe| ≥ 0,20, IC95 bootstrap
   par série de la médiane D (10 000 tirages, graine 20271230) excluant 0,
   et signe cohérent ≥ 65 % des séries avec |D| ≥ 0,05.
C. Qualification différente nommée : au moins 2 classes où la médiane sur
   séries de la fraction de champs hors nul diffère de ≥ 0,25 entre
   E_structure et E_spectre (moyenne des deux nuls de chaque famille).
D. AUC : au moins 1 des 3 contrastes où |AUC_structure − AUC_spectre|
   (E pooled) ≥ 0,15, sens nommé et interprétable.
Si A échoue par I_spectre ≥ médiane |D| : séparation ne tient pas en l'état
(fBm ≠ IAAFT comme référence), même si blanc/permutation contre IAAFT
diffèrent ; ce sous-résultat est rapporté nommé, sans créer C8.
Si le critère tient : fichier `TLog_theorie_C1_C8.txt` même style minimal
(C7 structure, C8 spectre, reste inchangé au mot près autant que possible),
copie mise à jour (théorie embarquée verbatim, route `--private-ancres-c1c8`,
carte en tête) sous la garde de stabilité ci-dessus, équivalence anciennes
routes à graines fixes, autotest. Sinon : aucun fichier théorie C1-C8,
aucune modification du monolithe, rapport seul.
Rapport `RAPPORT_DEV9_5.md` dans ce dossier, verdict chiffré d'abord, limites.
Rien publié, original intact, aucun verdict de régime, référence 4 et T_log
non testés ici.

## Limites connues d'avance
Séries déjà vues (réserves dev7B), 3 graines/système, étiquettes par
construction ; n_null=14, résolution percentile 1/15 ; C5/C6 partielles,
CorrelationD2 exclu ; E = extrémité médiane, perd le sens (au-dessus/en
dessous du nul) — percentiles signés rapportés par champ en checkpoint ;
fBm renormalisé ≠ spectre de x ; coût : 54×56 évaluations de champs
représentants n=2000, machine partagée avec les autres chantiers dev9.
