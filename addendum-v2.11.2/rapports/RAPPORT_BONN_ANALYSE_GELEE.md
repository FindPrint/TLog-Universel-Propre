# Rapport — Analyse Bonn selon le protocole gelé (29 déc. 2026, privé, rien publié)

## En phrases simples d'abord

**Verdict : 14 « apports » sur 16 comparaisons primaires, 2 non concluantes, 0 insuffisante.**
Sur ces segments EEG de Bonn et ce protocole gelé, combiner les estimateurs en
confrontation classe mieux hors échantillon que le meilleur estimateur seul,
au-delà du seuil gelé de 0,02 nat, dans 14 cas sur 16. Les 2 cas non
concluants sont la représentation `natives` en transfert proche (entraîner sur
C vs E, tester sur D vs E, et inverse) : l'effet va dans le bon sens
(−0,032 et −0,027 nat) mais l'intervalle traverse le seuil −0,02, donc le
protocole interdit de conclure. Les représentations fondées sur les réponses
aux perturbations (`deltas_bruts`, `deltas_relatifs`, `reponses_calibrees`)
donnent des apports partout, intra-famille comme en transfert proche, avec
des effets de −0,073 à −0,170 nat.

Ce que ça veut dire : sur ces données réelles mesurées par un instrument, la
confrontation apporte quelque chose par rapport au meilleur estimateur seul,
dans les conditions exactes du gel. Ce que ça ne veut pas dire : ni une
preuve clinique, ni une prédiction de crise chez un patient, ni un diagnostic,
ni la validité de d_ref = 4 ou de T_log (absents de cette analyse, refus
maintenus). Verdict en analyse, jamais en prédiction. Aucune intégration au
monolithe dans ce lot ; monolithe 2.11.0 intact, SHA-256
`364fff8d07bf1c70125e1ace6c35340e7291a574acfe9beaa647b6fcc08cb138` (16 006 lignes, vérifié avant et après).

## Guide de lecture

- **Logloss** : perte logarithmique moyenne sur le test, en nats. Plus bas =
  probabilités meilleures. 0,693 = hasard équilibré ; ici les modèles sont
  entre 0,04 et 0,33 selon le cas, donc le régime (crise E vs entre crises
  C/D) est largement séparable sur ces segments — ce n'est pas le résultat,
  c'est le décor.
- **Δ logloss** = logloss(confrontation) − logloss(référence), apparié par
  segment test. Négatif = la confrontation fait mieux.
- **Seuil gelé** : apport seulement si la borne supérieure de l'IC95 du
  bootstrap apparié (2 000 tirages, graine unique 20261222) est < −0,02 nat ;
  insuffisant si borne inférieure > −0,02 ; sinon non concluant.
- **p brute** = proportion des tirages bootstrap où Δ ≥ −0,02 (définition
  héritée V8.40-B). **p Holm** = correction pour 16 comparaisons primaires.
  p = 0,0000 veut dire 0 tirage sur 2 000, pas une probabilité nulle.
- **Représentations** : `natives` = valeur de l'estimateur sur la série
  propre ; `deltas_*` = réponses aux 11 perturbations moins la valeur propre ;
  `reponses_calibrees` = ces deltas divisés par l'échelle robuste (1,4826×MAD)
  mesurée en entraînement seulement.

## Provenance complète

- **Source** : Andrzejak, Lehnertz, Rieke, Mormann, David, Elger (2001),
  « Indications of nonlinear deterministic and finite dimensional structures
  in time series of brain electrical activity », *Phys. Rev. E* 64, 061907 ;
  Université de Bonn, Département d'épileptologie. Miroir UPF Nonlinear Time
  Series Analysis lu et téléchargé le 12 déc. 2026 (URL complète dans
  `PROVENANCE.md` du dossier Bonn). Usage recherche/éducation seulement ;
  données brutes non republiées, rien publié ici.
- **Nature des lignes** : mesures instrumentales EEG monocanal, 173,61 Hz,
  segments de 23,6 s, 4 097 échantillons par fichier mesurés à l'audit (la
  page annonce 4 096). Ni mots humains, ni échantillons hypothétiques.
  Ensembles : A scalp sain yeux ouverts, B scalp yeux fermés, C intracrânien
  opposé au foyer entre crises, D intracrânien zone épileptogène entre
  crises, E intracrânien pendant crises. Fenêtre primaire échantillons
  1–2 048 (N = 2 048), séries brutes sans filtre (option A gelée).
- **Production des valeurs** : estimateurs terminés le 22 déc. 2026,
  500 segments × 12 conditions (propre + 11 perturbations) × 7 estimateurs
  = 42 000 lignes, checkpoints CSV par ensemble (8 400 lignes + en-tête
  chacun), audit fenêtres 500/500 distinctes, 0 doublon. Cette analyse ne
  régénère aucun estimateur ; elle lit les checkpoints.
- **Hachages** : protocole gelé `d7cd5acfaa21c5913aa89ebe6732caa9f0410c3a5dabf995043e0c66e610f962` ;
  checkpoints A `0035e8d2…`, B `dffc5d6d…`, C `7e4e2d01…`, D `cd83809d…`,
  E `eecfa237…` (complets dans `resultats.json`) ; zip sources et audit dans
  `PROVENANCE.md` (SHA `e7752012…`). Chaîne héritée : protocole V8.40-B du
  9 déc. 2026 et son code `v840b.py` SHA `7e85567a…`, repris tel quel.
- **Ce qui manque, nommé** : identité du patient et du contact par segment
  indisponible → fuite par patient entre entraînement et test non mesurable,
  réserve écrite au gel, elle tient pour tout verdict intra-famille (et le
  transfert proche réutilise les mêmes patients possibles côté E).
  Amplitude : écart-type moyen E = 306,57 contre 40,73–65,62 pour A–D ;
  `natives` se lit avec cette réserve d'échelle, les représentations en
  deltas testent la structure au-delà de l'échelle.

## Protocole appliqué tel quel

Famille primaire de 16 comparaisons exactement comme gelée : 2 architectures
de confrontation (`confrontation_non_collapsante` = 7 estimateurs distincts ;
`superviseur_adaptatif` = empilement logistique sur logits hors-plis des
4 ancres) × 4 représentations × 2 cibles, contre `meilleur_individuel`
(sélection CV5 en entraînement seulement), Holm sur les 16.
Cible 1 intra-famille poolée : C vs E et D vs E, répliques 0–49
entraînement, 50–99 test par paire. Cible 2 transfert proche poolé :
entraînement C vs E → test D vs E, et inverse. « Poolée » = concaténation des
pertes test des deux sous-évaluations (200 entrées ; les 50 segments E test
paraissent dans les deux sous-évaluations — dépendance nommée, non corrigée,
le gel ne la corrige pas). Modèle hérité : logistique L2 λ=1, standardisation
et imputation médiane en entraînement + indicateurs manquant/statut.
Bootstrap apparié 2 000 tirages, un seul flux `default_rng(20261222)`, ordre
d'itération hérité (cible, représentation, architecture, référence).
Secondaire hors Holm rapporté séparément : contre `meilleure_ancre`, et
transfert lointain confondu A/B vs E (le type d'électrode change avec le
régime ; même découpage répliques 0–49/50–99, colonne `split` des
checkpoints). Aucun verdict primaire ne vient des bras secondaires.

### Élément manquant et écarts nommés

1. **Bras calibration locale k=10 : non exécuté.** Le gel le nomme (« 10
   trajectoires étiquetées par régime tirées de l'entraînement seulement »)
   sans règle de tirage, graine, cible ni architecture. Élément introuvable
   dans le gel ; non remplacé silencieusement, aucune valeur inventée.
2. Aucun autre écart. Double exécution GPT en pause depuis le 14 déc.
   (« Continue sans gpt ») : exécution unique ici, nommée comme telle ;
   comparaison chiffre par chiffre due si GPT reprend.
3. Reproductibilité vérifiée : deux exécutions du runner donnent
   `resultats.json` SHA `3a9bcab1…` et `comparaisons.csv` SHA `f79c0a79…`
   bit à bit identiques.

## Résultats primaires (16)

| Cible | Représentation | Architecture | Référence | Δ logloss (nat) | IC95 bootstrap | p brute | p Holm | Verdict gelé |
|---|---|---|---|---|---|---|---|---|
| intra_famille_pooled | natives | confrontation_non_collapsante | meilleur_individuel | -0.0601 | [-0.0811 ; -0.0373] | 0.0000 | 0.0000 | apport |
| intra_famille_pooled | natives | superviseur_adaptatif | meilleur_individuel | -0.0471 | [-0.0668 ; -0.0269] | 0.0035 | 0.0105 | apport |
| intra_famille_pooled | deltas_bruts | confrontation_non_collapsante | meilleur_individuel | -0.1379 | [-0.2010 ; -0.0862] | 0.0000 | 0.0000 | apport |
| intra_famille_pooled | deltas_bruts | superviseur_adaptatif | meilleur_individuel | -0.1129 | [-0.1682 ; -0.0664] | 0.0000 | 0.0000 | apport |
| intra_famille_pooled | deltas_relatifs | confrontation_non_collapsante | meilleur_individuel | -0.1379 | [-0.1992 ; -0.0880] | 0.0000 | 0.0000 | apport |
| intra_famille_pooled | deltas_relatifs | superviseur_adaptatif | meilleur_individuel | -0.1129 | [-0.1721 ; -0.0647] | 0.0000 | 0.0000 | apport |
| intra_famille_pooled | reponses_calibrees | confrontation_non_collapsante | meilleur_individuel | -0.1100 | [-0.1493 ; -0.0769] | 0.0000 | 0.0000 | apport |
| intra_famille_pooled | reponses_calibrees | superviseur_adaptatif | meilleur_individuel | -0.0732 | [-0.1063 ; -0.0444] | 0.0000 | 0.0000 | apport |
| transfert_proche_pooled | natives | confrontation_non_collapsante | meilleur_individuel | -0.0322 | [-0.0609 ; +0.0014] | 0.2040 | 0.4080 | non_concluant |
| transfert_proche_pooled | natives | superviseur_adaptatif | meilleur_individuel | -0.0273 | [-0.0500 ; -0.0025] | 0.2550 | 0.4080 | non_concluant |
| transfert_proche_pooled | deltas_bruts | confrontation_non_collapsante | meilleur_individuel | -0.1695 | [-0.2407 ; -0.1079] | 0.0000 | 0.0000 | apport |
| transfert_proche_pooled | deltas_bruts | superviseur_adaptatif | meilleur_individuel | -0.1327 | [-0.2029 ; -0.0706] | 0.0000 | 0.0000 | apport |
| transfert_proche_pooled | deltas_relatifs | confrontation_non_collapsante | meilleur_individuel | -0.1695 | [-0.2437 ; -0.1093] | 0.0000 | 0.0000 | apport |
| transfert_proche_pooled | deltas_relatifs | superviseur_adaptatif | meilleur_individuel | -0.1327 | [-0.2014 ; -0.0729] | 0.0000 | 0.0000 | apport |
| transfert_proche_pooled | reponses_calibrees | confrontation_non_collapsante | meilleur_individuel | -0.1483 | [-0.1995 ; -0.1058] | 0.0000 | 0.0000 | apport |
| transfert_proche_pooled | reponses_calibrees | superviseur_adaptatif | meilleur_individuel | -0.1030 | [-0.1426 ; -0.0679] | 0.0000 | 0.0000 | apport |

Lecture : intra-famille, apport dans les 8 cas (Δ de −0,047 à −0,138).
Transfert proche, apport dans les 6 cas en deltas/réponses calibrées
(Δ de −0,103 à −0,170), non concluant dans les 2 cas `natives`. La
confrontation non collapsante fait systématiquement mieux que le superviseur
adaptatif sur ces données (Δ plus négatif dans les 8 paires comparables) —
constat descriptif, pas un verdict gelé supplémentaire. Après Holm, les
14 apports gardent p ≤ 0,0105 ; les 2 non concluants sont à p Holm = 0,408.

## Par paire / par direction (descriptif, hors verdict)

Logloss test par sous-évaluation ; Δ = confrontation − meilleur individuel.

| Cible | Sous-évaluation | Représentation | Meilleur individuel (sélection train) | Confrontation | Superviseur | Δ confrontation |
|---|---|---|---|---|---|---|
| intra_famille_pooled | C_vs_E | deltas_bruts | beta 0.2065 | 0.0318 | 0.0650 | -0.1747 |
| intra_famille_pooled | C_vs_E | deltas_relatifs | beta 0.2065 | 0.0318 | 0.0650 | -0.1747 |
| intra_famille_pooled | C_vs_E | natives | lb_m5 0.1527 | 0.0738 | 0.0930 | -0.0789 |
| intra_famille_pooled | C_vs_E | reponses_calibrees | higuchi 0.1380 | 0.0372 | 0.0790 | -0.1008 |
| intra_famille_pooled | D_vs_E | deltas_bruts | lb_m5 0.1738 | 0.0727 | 0.0895 | -0.1010 |
| intra_famille_pooled | D_vs_E | deltas_relatifs | lb_m5 0.1738 | 0.0727 | 0.0895 | -0.1010 |
| intra_famille_pooled | D_vs_E | natives | lb_m5 0.1502 | 0.1090 | 0.1159 | -0.0412 |
| intra_famille_pooled | D_vs_E | reponses_calibrees | lb_m5 0.1805 | 0.0614 | 0.0932 | -0.1191 |
| transfert_lointain_confondu_secondaire | A_vs_E | deltas_bruts | beta 0.1082 | 0.0306 | 0.0408 | -0.0776 |
| transfert_lointain_confondu_secondaire | A_vs_E | deltas_relatifs | beta 0.1082 | 0.0306 | 0.0408 | -0.0776 |
| transfert_lointain_confondu_secondaire | A_vs_E | natives | beta 0.1789 | 0.0566 | 0.0467 | -0.1224 |
| transfert_lointain_confondu_secondaire | A_vs_E | reponses_calibrees | beta 0.1079 | 0.0403 | 0.0478 | -0.0676 |
| transfert_lointain_confondu_secondaire | B_vs_E | deltas_bruts | higuchi 0.1170 | 0.0498 | 0.0663 | -0.0671 |
| transfert_lointain_confondu_secondaire | B_vs_E | deltas_relatifs | higuchi 0.1170 | 0.0498 | 0.0663 | -0.0671 |
| transfert_lointain_confondu_secondaire | B_vs_E | natives | beta 0.3260 | 0.1243 | 0.1038 | -0.2017 |
| transfert_lointain_confondu_secondaire | B_vs_E | reponses_calibrees | higuchi 0.1162 | 0.0527 | 0.0672 | -0.0635 |
| transfert_proche_pooled | train_CvsE_test_DvsE | deltas_bruts | beta 0.3115 | 0.0820 | 0.1383 | -0.2295 |
| transfert_proche_pooled | train_CvsE_test_DvsE | deltas_relatifs | beta 0.3115 | 0.0820 | 0.1383 | -0.2295 |
| transfert_proche_pooled | train_CvsE_test_DvsE | natives | lb_m5 0.1701 | 0.1554 | 0.1518 | -0.0147 |
| transfert_proche_pooled | train_CvsE_test_DvsE | reponses_calibrees | higuchi 0.2511 | 0.0654 | 0.1363 | -0.1857 |
| transfert_proche_pooled | train_DvsE_test_CvsE | deltas_bruts | lb_m5 0.1548 | 0.0454 | 0.0626 | -0.1094 |
| transfert_proche_pooled | train_DvsE_test_CvsE | deltas_relatifs | lb_m5 0.1548 | 0.0454 | 0.0626 | -0.1094 |
| transfert_proche_pooled | train_DvsE_test_CvsE | natives | lb_m5 0.1391 | 0.0895 | 0.1028 | -0.0496 |
| transfert_proche_pooled | train_DvsE_test_CvsE | reponses_calibrees | lb_m5 0.1565 | 0.0456 | 0.0653 | -0.1109 |

Le transfert `natives` non concluant vient surtout de la direction
train C vs E → test D vs E (Δ = −0,015, sous le seuil), l'autre direction
étant à −0,050. En deltas, les deux directions dépassent largement le seuil.

## Secondaires (hors Holm, aucun verdict primaire)

| Cible | Représentation | Architecture | Référence | Δ logloss (nat) | IC95 bootstrap | p brute | p Holm | Verdict gelé |
|---|---|---|---|---|---|---|---|---|
| intra_famille_pooled | natives | confrontation_non_collapsante | meilleure_ancre | -0.0641 | [-0.0892 ; -0.0397] | 0.0000 | — | apport |
| intra_famille_pooled | natives | superviseur_adaptatif | meilleure_ancre | -0.0511 | [-0.0725 ; -0.0304] | 0.0025 | — | apport |
| intra_famille_pooled | deltas_bruts | confrontation_non_collapsante | meilleure_ancre | -0.1583 | [-0.2422 ; -0.0886] | 0.0000 | — | apport |
| intra_famille_pooled | deltas_bruts | superviseur_adaptatif | meilleure_ancre | -0.1334 | [-0.2171 ; -0.0626] | 0.0000 | — | apport |
| intra_famille_pooled | deltas_relatifs | confrontation_non_collapsante | meilleure_ancre | -0.1583 | [-0.2434 ; -0.0903] | 0.0000 | — | apport |
| intra_famille_pooled | deltas_relatifs | superviseur_adaptatif | meilleure_ancre | -0.1334 | [-0.2201 ; -0.0633] | 0.0000 | — | apport |
| intra_famille_pooled | reponses_calibrees | confrontation_non_collapsante | meilleure_ancre | -0.1409 | [-0.2067 ; -0.0862] | 0.0000 | — | apport |
| intra_famille_pooled | reponses_calibrees | superviseur_adaptatif | meilleure_ancre | -0.1041 | [-0.1679 ; -0.0534] | 0.0000 | — | apport |
| transfert_proche_pooled | natives | confrontation_non_collapsante | meilleure_ancre | -0.0338 | [-0.0647 ; +0.0005] | 0.2035 | — | non_concluant |
| transfert_proche_pooled | natives | superviseur_adaptatif | meilleure_ancre | -0.0289 | [-0.0521 ; -0.0041] | 0.2305 | — | non_concluant |
| transfert_proche_pooled | deltas_bruts | confrontation_non_collapsante | meilleure_ancre | -0.1745 | [-0.2707 ; -0.0904] | 0.0000 | — | apport |
| transfert_proche_pooled | deltas_bruts | superviseur_adaptatif | meilleure_ancre | -0.1378 | [-0.2323 ; -0.0578] | 0.0010 | — | apport |
| transfert_proche_pooled | deltas_relatifs | confrontation_non_collapsante | meilleure_ancre | -0.1745 | [-0.2728 ; -0.0928] | 0.0000 | — | apport |
| transfert_proche_pooled | deltas_relatifs | superviseur_adaptatif | meilleure_ancre | -0.1378 | [-0.2322 ; -0.0584] | 0.0010 | — | apport |
| transfert_proche_pooled | reponses_calibrees | confrontation_non_collapsante | meilleure_ancre | -0.1573 | [-0.2216 ; -0.1035] | 0.0000 | — | apport |
| transfert_proche_pooled | reponses_calibrees | superviseur_adaptatif | meilleure_ancre | -0.1120 | [-0.1754 ; -0.0623] | 0.0000 | — | apport |
| transfert_lointain_confondu_secondaire | natives | confrontation_non_collapsante | meilleur_individuel | -0.1620 | [-0.2164 ; -0.1112] | 0.0000 | — | apport |
| transfert_lointain_confondu_secondaire | natives | confrontation_non_collapsante | meilleure_ancre | -0.0749 | [-0.1361 ; -0.0307] | 0.0075 | — | apport |
| transfert_lointain_confondu_secondaire | natives | superviseur_adaptatif | meilleur_individuel | -0.1772 | [-0.2324 ; -0.1270] | 0.0000 | — | apport |
| transfert_lointain_confondu_secondaire | natives | superviseur_adaptatif | meilleure_ancre | -0.0901 | [-0.1683 ; -0.0322] | 0.0050 | — | apport |
| transfert_lointain_confondu_secondaire | deltas_bruts | confrontation_non_collapsante | meilleur_individuel | -0.0723 | [-0.1044 ; -0.0434] | 0.0000 | — | apport |
| transfert_lointain_confondu_secondaire | deltas_bruts | confrontation_non_collapsante | meilleure_ancre | -0.0730 | [-0.1241 ; -0.0308] | 0.0050 | — | apport |
| transfert_lointain_confondu_secondaire | deltas_bruts | superviseur_adaptatif | meilleur_individuel | -0.0590 | [-0.0834 ; -0.0355] | 0.0000 | — | apport |
| transfert_lointain_confondu_secondaire | deltas_bruts | superviseur_adaptatif | meilleure_ancre | -0.0597 | [-0.1038 ; -0.0232] | 0.0185 | — | apport |
| transfert_lointain_confondu_secondaire | deltas_relatifs | confrontation_non_collapsante | meilleur_individuel | -0.0723 | [-0.1019 ; -0.0433] | 0.0005 | — | apport |
| transfert_lointain_confondu_secondaire | deltas_relatifs | confrontation_non_collapsante | meilleure_ancre | -0.0730 | [-0.1195 ; -0.0306] | 0.0040 | — | apport |
| transfert_lointain_confondu_secondaire | deltas_relatifs | superviseur_adaptatif | meilleur_individuel | -0.0590 | [-0.0841 ; -0.0358] | 0.0005 | — | apport |
| transfert_lointain_confondu_secondaire | deltas_relatifs | superviseur_adaptatif | meilleure_ancre | -0.0597 | [-0.1025 ; -0.0235] | 0.0155 | — | apport |
| transfert_lointain_confondu_secondaire | reponses_calibrees | confrontation_non_collapsante | meilleur_individuel | -0.0655 | [-0.0936 ; -0.0381] | 0.0000 | — | apport |
| transfert_lointain_confondu_secondaire | reponses_calibrees | confrontation_non_collapsante | meilleure_ancre | -0.0707 | [-0.1147 ; -0.0320] | 0.0055 | — | apport |
| transfert_lointain_confondu_secondaire | reponses_calibrees | superviseur_adaptatif | meilleur_individuel | -0.0545 | [-0.0785 ; -0.0317] | 0.0020 | — | apport |
| transfert_lointain_confondu_secondaire | reponses_calibrees | superviseur_adaptatif | meilleure_ancre | -0.0597 | [-0.1009 ; -0.0234] | 0.0155 | — | apport |

Contre `meilleure_ancre`, même dessin : 14 apports, 2 non concluants
(`natives` transfert proche). Transfert lointain confondu A/B vs E : apports
partout, mais le type d'électrode change avec le régime (scalp vs
intracrânien) — confondant nommé au gel, ces chiffres ne prouvent rien sur le
régime seul.

## Artefacts et limites à ne pas perdre

- **d1_m5 est entièrement manquant** : 6 000/6 000 valeurs non finies dans les
  checkpoints ; d1_m3 : 5 428/6 000. L'ancre `criticite` est donc quasi vide
  sur Bonn, et 35/77 couples (estimateur, perturbation) sont non calibrables
  par sous-évaluation primaire (36/77 en lointain), dont les 22 de d1_m3/d1_m5.
  La confrontation gagne donc avec, en pratique, 5 estimateurs informatifs
  (beta, delta_alpha, higuchi, lb_m3, lb_m5) plus les indicateurs de statut.
  Ce n'est pas un écart au protocole — les indicateurs manquant/statut sont
  gelés — mais « 7 estimateurs » ne veut pas dire 7 signaux sur Bonn.
- **`deltas_bruts` et `deltas_relatifs` donnent des logloss identiques** :
  diviser par l'IQR propre (constante par estimateur) est annulé par la
  standardisation en entraînement, et le clip [−10,10] ne mord pas assez pour
  changer les pertes aux chiffres rapportés. Ce ne sont pas deux preuves
  indépendantes ; c'est la même loupe à une échelle près. Les IC diffèrent
  légèrement car le flux bootstrap avance.
- Fuite par patient non mesurable (ci-dessus) ; E test réutilisé dans les
  deux sous-évaluations poolées ; segments d'un même patient possibles des
  deux côtés du découpage. Les IC bootstrap traitent les 200 entrées poolées
  comme échangeables : ils sont donc optimistes si les segments sont corrélés
  par patient. Le gel l'assume et le nomme ; ce rapport aussi.
- Exactitudes test poolées : confrontation 0,945–0,995 selon cible et
  représentation, meilleur individuel 0,885–0,98. L'exactitude n'est pas le
  critère gelé ; le Δ de logloss l'est.
- Rien ici ne démontre d_null, d_ref = 4, une résultante ou T_log ; rien ne
  se branche au monolithe sur cette base. Analyse seulement, privée.

## Fichiers

- Runner : `checkpoints/bonn_analyse_gelee/analyse_bonn_gelee.py`
- Résultats machine : `checkpoints/bonn_analyse_gelee/resultats.json`
  (comparaisons, modèles par sous-évaluation, calibrabilité, hachages),
  `comparaisons.csv`, `MANIFEST_SHA256.txt` vérifié.
- Reproduction : `python3 analyse_bonn_gelee.py` dans ce dossier (lit les
  checkpoints Bonn du 22 déc., chemin absolu dans le script ; ~11 s mesurées).
