# Dev15 chantier 3 — transfert des traits C1–C8 entre domaines
# Protocole gelé AVANT tout résultat de traits (2026-12-27)

Privé, tests hors monolithe, rien publié. Monolithe intact,
SHA256 b9ac2546cf3e8fe010f58ce548a7addb4353394f6742cb3e7b94ccdf461174c8
(vérifié avant gel, revérifié après run).
Contexte : RAPPORT_DEV14.md (événement niveau sur résidus non tenu,
climat événement trivial 47/47 par accélération de tendance).
Question du chantier : des traits C1–C8 calibrés sur un domaine A
se transfèrent-ils, sans aucun réglage, à un domaine B jamais vu —
et inversement ?

## Domaines (mêmes séries réelles que dev12/13/14, provenance dev12)
- climat : NOAA GML Mauna Loa CO2 mensuel, checkpoints/dev12/data/
  climat_t_valeur.csv, SHA256 82d6a67cb727424102cf94e6f26af69400051f00f80935e777f20b8a592a4ab1, n=825.
- solaire : WDC-SILSO sunspot mensuel V2.0, checkpoints/dev12/data/
  solaire.csv, SHA256 3e5f4964ddbef70f2cd32e54a0d6d2cd908976d98505bd88ddc70204a045faf1, n=3335.
- finance : FRED DGS10 hebdomadaire, checkpoints/dev12/data/
  finance_t_valeur.csv, SHA256 f2df92e6c0113dddb4bbf7ea75ec59a8bbe8e2523ac850f29fda58ffcaffd89e4, n=1408.
Sources officielles et licences : RAPPORT_DEV12.md. Aucune donnée nouvelle.

## Fenêtres et événement (gelés, identiques dev13/14 sauf événement)
W/pas/H/période : climat et solaire 240/6/24/12 (mois),
finance 260/4/26/52 (semaines). Positions p = W, W+pas, ... < n-H.
Prétraitement causal fenêtre passée seulement : détendance linéaire
+ désaisonnalisation par phase (moyennes de phase des résidus de
tendance, fenêtre seulement), comme dev13/14. Traits calculés sur
les résidus de fenêtre r, normalisés z = (r-moyenne)/écart-type.
Événement futur (définition nouvelle, gelée ici, jamais recyclée
après lecture) : événement de volatilité sans échelle —
écart-type des résidus futurs > écart-type des résidus de fenêtre,
où les résidus futurs viennent du modèle tendance+saison ajusté sur
la fenêtre passée seulement et extrapolé causalement sur H
(comme dev14). Justification écrite avant résultats : l'événement
de niveau dev14 est trivial en climat (47/47) ; le ratio
d'écarts-types est sans échelle et comparable entre domaines.
Aucun trait ne voit le futur ; l'événement ne sert qu d'étiquette.

## Traits : un représentant gelé par classe C1–C8 (sur z)
- C1 confinement/fuite : log(sd(seconde moitié)/sd(première moitié)).
- C2 saturation-rugosité : dimension fractale de Higuchi, kmax=10.
- C3 criticité-transition : TwoNN d, plongement délai m=3, tau=1,
  d = N / somme log(r2/r1), r1>0.
- C4 criticité-ralentissement : autocorrélation lag-1.
- C5 dynamique-complexité : Levina-Bickel MLE d, même plongement,
  k=10, médiane des d_i locaux.
- C6 chaos : entropie d'échantillon m=2, r=0,2, distance de
  Chebyshev, auto-appariements exclus, forme lissée
  -log((A+0,5)/(B+0,5)).
- C7 nul simple (référence C1–C4) : z du lag-1 contre 20 permutations
  de z, (lag1-moyenne_perm)/sd_perm (0 si sd_perm=0).
- C8 nul spectral IAAFT (référence C5/C6, définition de travail
  restreinte, séparation non démontrée) : z de l'entropie
  d'échantillon contre 10 surrogats IAAFT de z (50 itérations
  spectre/rangs), (SampEn-moyenne_iaaft)/sd_iaaft (0 si sd=0).
Graines : RNG par fenêtre, seed = 20261227 + indice_domaine*100000
+ indice_position (domaines dans l'ordre climat, solaire, finance),
permutations tirées avant IAAFT. Déterministe, double exécution
comparée bit à bit sur resultats.json.

## Calibration A -> test B, inverse inclus, aucun réglage sur B
6 paires ordonnées : climat->solaire, climat->finance,
solaire->climat, solaire->finance, finance->climat, finance->solaire.
Calibration sur TOUTES les positions de A ; test sur TOUTES les
positions de B, jamais vues par la calibration (ni moyenne, ni
écart-type, ni coefficient, ni seuil, ni signe).
Classifieur gelé : régression logistique sur les 8 traits,
standardisation par moyenne/écart-type de A seulement (sd=0 -> 1),
pénalité L2 lambda=1,0 sur les pentes (objectif -log-vraisemblance
+ 0,5*lambda*||beta||^2), intercept non pénalisé, Newton/IRLS
100 itérations max, tolérance 1e-10. Aucune sélection de traits.
Seuil de décision gelé : probabilité >= 0,5. Aucun seuil de Youden,
aucun rééquilibrage, aucun réglage sur B sous quelque forme.
Secondaire descriptif (sans verdict) : AUC univariée par trait sur B,
signe orienté par l'AUC univariée sur A seulement (>0,5 garde,
<0,5 inverse, =0,5 garde) ; AUC de calibration sur A rapportée
comme en-échantillon, jamais comme preuve.

## Critères écrits AVANT résultats
Par paire A->B, transfert tenu si les trois ensemble :
AUC_B >= 0,70 ET sensibilité_B >= 0,50 ET spécificité_B >= 0,80
(seuil 0,5 gelé ; AUC Mann-Whitney, égalités 0,5).
Si B (ou A) n'a qu'une classe d'événement : paire non évaluable,
comptée non tenue, nommée comme telle.
Verdict d'ensemble : transfert tenu si >= 4/6 paires tenues ET
médiane des AUC_B (paires évaluables) >= 0,70. Sinon non tenu.
Aucun recyclage : ni trait, ni événement, ni lambda, ni seuil,
ni critère ne change après lecture des résultats.

## Limites nommées avant résultats
Fenêtres chevauchantes : positions dépendantes, AUC/sens/spec
descriptifs, aucune p-value ni IC revendiqué. Un seul représentant
par classe : un échec juge ce représentant et ce classifieur, pas
toute la classe ; une réussite ne démontre ni régime, ni référence
4, ni T_log, ni prédiction clinique/financière/climatique.
C7 est proche d'une fonction monotone du lag-1 (collinéarité C4
attendue) ; C8 reste définition de travail restreinte C5/C6.
Étiquettes par construction (ratio de volatilité), pas vérité terrain.
