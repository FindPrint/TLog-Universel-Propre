# Lot C (S82) — Estimateurs, cartes, validation — 28 décembre 2026

Privé, rien publié. Monolithe intact (lecture seule, importé comme
module ; SHA-256 avant et après :
`8b81ee19790f1f13dce0c11519c2e51f4a778591aaa10325a626537add18d406`,
version 2.9.0-universel-propre-statut-calibration).
Protocole gelé avant tout run :
`checkpoints/s82_estimateurs/PROTOCOLE_GELE_S82.md`
(SHA-256 `417b99a76366fd1941e796329962ec18361a2ca742aa793fb092d80b7f6aacb4`).
Graines neuves espace S82 (base 82000000, offsets par bras).
**1 078 batteries** au total (A 256 + interactions 96 + B fenêtres 270
+ B orientations 162 + B n/cadence 162 + C 132). Aucune moyenne
d'ancres : chaque estimateur jugé seul, familles en comptages.

## Verdict d'abord

1. **Les estimateurs discriminent, mais les contrastes gelés saturent.**
   29/37 champs numériques sont « discriminants » au critère gelé
   (max |AUC−0,5| ≥ 0,35 et disponibilité ≥ 90 %) et 31/37 sont
   « monotones » (|Spearman| ≥ 0,8 dans une famille graduée). Mais
   14 à 25 champs sur 35 obtiennent une AUC parfaite sur chaque
   contraste : ces contrastes (blanc vs AR0.95, vs marche, vs
   Lorenz28…) sont trop faciles pour classer les estimateurs entre
   eux. Le classement utile est l'AUC moyenne sur les 8 contrastes
   (tableau §2) : Higuchi, Katz, Sevcik et C4_lag1 parfaits 8/8 ;
   les champs C1 confinement derniers (0,09–0,19), puis
   GraphDimension (0,22), FisherInfo (0,23), VisibilityGraph (0,25).
2. **Deux champs sont le plus souvent absents.** CorrelationD2 :
   disponibilité 20 % au bras A, 34–37 % aux fenêtres du bras B.
   SpectralDimension : 18 % au bras A, 25–33 % au bras B. Tous les
   autres champs ≥ 91 %. Un None est un résultat : ces deux
   estimateurs ne répondent pas sur la majorité des séries testées.
3. **Les familles sont à peine plus cohérentes entre elles qu'entre
   familles.** Médiane |rho| Spearman intra-famille 0,296 contre
   0,220 inter-familles (666 paires). 18 paires doublons
   (|rho| ≥ 0,90), dont des doublons exacts par construction
   (DFA_Dim ↔ Hurst, trio Spectral*, paires ratio/log C1, tau/log-tau
   C4) et un doublon inter-familles gênant : Katz ↔ C4_lag1,
   rho = −0,995 — la « rugosité » C2 lit presque uniquement le lag-1
   sur ces flux.
4. **Le bruit d'observation tue le signal, pas la taille n.**
   Interaction phi×bruit signalée (|I| > 0,5) pour 27/37 champs ;
   l'effet de phi à bruit 2 ne vaut médianement que 8,8 % de son
   effet à bruit 0 (25 champs à effet initial > 1 écart-type).
5. **Cartes : les signes des 16 estimateurs « dimension » se
   contredisent au niveau du hasard de signe.** Taux de contradiction
   vs nul blanc : 0,30–0,54 selon système et échelle (0,5 = partage
   moitié-moitié). Pente micro→macro : 0,46–0,53, y compris blanc
   0,46 (niveau nul). La structure est par famille : en méso, Lorenz28
   donne C2 0+/6− contre C3 2+/2− ; logistique3.99 donne C2 5+/1−
   contre C5 0+/4−. Les familles lisent des directions opposées par
   construction — moyenner les ancres les annulerait, ce qui confirme
   la règle « sans moyenne » sur données, pas seulement en principe.
   L'incertitude de fenêtre, elle, décroît proprement avec l'échelle
   (IQR relatif médian micro 0,083, méso 0,037, macro 0,017) sans
   faire disparaître les contradictions de signe.
6. **Orientations : la cadence est le point fragile.** Invariants
   (rho de profil ≥ 0,9 sur 18 séries) : signe inversé 35/37,
   arrière 27/37, blocs64 inversés 23/37, décimée ×2 17/37,
   décimée ×4 7/37, différenciée 4/37, intégrée 4/37, mélangée 2/37
   (FisherInfo et variance C4 : distribution seule, attendu).
   VisibilityGraph n'est pas invariant au signe inversé (rho −0,08) :
   défaut nommé. Les 5 champs C1 s'inversent exactement en arrière
   (rho −1) : comportement directionnel correct pour du confinement.
7. **Validation physique réservée : les estimateurs suivent, les
   baselines simples suffisent.** Au-delà des baselines
   (écart-type, lag-1, moyenne |diff|) : **0/111** paires
   estimateur×système. Ising L=32 : 19/37 suivent chi mesurée
   (|rho| ≥ 0,8), meilleure baseline écart-type rho = 0,998.
   Lorenz-96 : 14/37 suivent l'énergie mesurée, baseline 0,983,
   LZ76 égale la baseline sans la dépasser. Kuramoto : 0/37 suit r
   moyen au seuil gelé (meilleur : InformationD1 −0,776, baseline
   −0,766). Localisation de transition Ising : erreur médiane des
   estimateurs 0,19–0,23 en T selon L, contre 0,06 pour
   l'écart-type (L=16/32) ; meilleurs estimateurs à 0,06, à égalité
   avec la baseline, jamais devant.
8. **Ce que ça ne démontre pas** : ni régime, ni référence 4, ni
   T_log, ni prédiction. Analyse seulement, sur flux synthétiques et
   systèmes simulés déclarés.

## 1. Provenance et reproduction

- Source : monolithe privé 2.9.0 ci-dessus, `batterie_champs`
  (29 champs : C2 7, C3 5, C5 6, C6 11 dont SpectralRegime
  catégoriel) + champs directs C1 (5) et C4 (4) = 37 champs
  numériques jugés. Séries brutes telles que générées, sans z-score
  ajouté (la route --ancres n'en fait pas) ; échelles des
  générateurs déclarées au protocole (AR/OU/fGn variance 1, Lorenz
  x/10, sinus période 64…).
- Nature des lignes : séries synthétiques simulées par le harnais
  S82 (générateurs dans `s82_compute.py`), observables physiques
  mesurées sur les mêmes trajectoires simulées au bras C. Aucune
  donnée réelle, aucun mot humain comme valeur.
- Cécité bras C : la fonction de calcul ne reçoit que la série ;
  les étiquettes (T, K, F, observables) sont jointes après.
  Tc d'Onsager 2,269185314 : jugement post-hoc seulement.
- Reproduction : `python3 s82_compute.py ABC` puis
  `python3 s82_analyse.py` dans `checkpoints/s82_estimateurs/`
  (graines S82 fixes ; bootstrap d'analyse graine 82999999).
- Écarts au protocole : aucun critère changé. Deux lectures
  descriptives ajoutées après coup, nommées comme telles :
  AUC moyenne sur les 8 contrastes (le max gelé sature) et ratio
  d'atténuation bruit2/bruit0 (l'indice gelé, standardisé par un
  écart-type quasi nul, donne des valeurs énormes peu lisibles).
  Figure 3, panneau droit : disponibilité minimale au lieu de
  médiane (médiane = 1,00 partout, panneau vide d'information).

## 2. Bras A — estimateurs et familles vs flux indépendants

n=1024, 8 répliques, 32 conditions (blanc, AR phi 7 valeurs, fGn H
5, logistique r 4, Lorenz rho 3, OU theta 4, sinus SNR 4, marche,
tendance 3). AUC signée sur 8 contrastes gelés ; monotonie Spearman
poolée dans 7 familles graduées ; stabilité = IQR intra-condition
médian rapporté à l'IQR global (plus petit = plus stable).

| Champ | Famille | Dispo | AUC moy. \|écart\| | AUC max \|écart\| | Monotonie max | Stabilité IQR rel. | Discr. | Mono. |
|---|---|---|---|---|---|---|---|---|
| C1_derive_moyenne_normalisee | C1_confinement | 1.00 | 0.113 | 0.250 | 0.94 | 0.568 | non | oui |
| C1_moins_log_ratio_ecart_type | C1_confinement | 1.00 | 0.090 | 0.266 | 0.67 | 0.769 | non | non |
| C1_moins_log_ratio_etendue | C1_confinement | 1.00 | 0.188 | 0.328 | 0.66 | 0.931 | non | non |
| C1_ratio_ecart_type_dernier_premier_quart | C1_confinement | 1.00 | 0.090 | 0.266 | 0.67 | 0.727 | non | non |
| C1_ratio_excursion_mediane_deuxieme_premiere_moitie_invariante_translation | C1_confinement | 1.00 | 0.188 | 0.328 | 0.68 | 0.814 | non | non |
| BoxCounting | C2_rugosite | 1.00 | 0.387 | 0.500 | 0.94 | 0.248 | oui | oui |
| DFA_Dim | C2_rugosite | 1.00 | 0.469 | 0.500 | 0.98 | 0.083 | oui | oui |
| Higuchi | C2_rugosite | 1.00 | 0.500 | 0.500 | 0.98 | 0.024 | oui | oui |
| Katz | C2_rugosite | 1.00 | 0.500 | 0.500 | 0.99 | 0.021 | oui | oui |
| PermutationEntropy | C2_rugosite | 1.00 | 0.439 | 0.500 | 0.94 | 0.029 | oui | oui |
| Petrosian | C2_rugosite | 1.00 | 0.457 | 0.500 | 0.97 | 0.086 | oui | oui |
| Sevcik | C2_rugosite | 1.00 | 0.500 | 0.500 | 0.99 | 0.083 | oui | oui |
| CorrelationD2 | C3_transition | 0.20 | — | — | 0.87 | 0.033 | non | oui |
| FisherInfo | C3_transition | 1.00 | 0.230 | 0.406 | 0.74 | 0.533 | oui | non |
| InformationD1 | C3_transition | 1.00 | 0.490 | 0.500 | 0.96 | 0.043 | oui | oui |
| TwoNN | C3_transition | 0.94 | 0.379 | 0.500 | 0.89 | 0.134 | oui | oui |
| VisibilityGraph | C3_transition | 1.00 | 0.254 | 0.484 | 0.67 | 0.574 | oui | non |
| C4_lag1 | C4_ralentissement | 1.00 | 0.500 | 0.500 | 0.99 | 0.017 | oui | oui |
| C4_log_tau_integre | C4_ralentissement | 1.00 | 0.469 | 0.500 | 0.97 | 0.022 | oui | oui |
| C4_susceptibilite_variance | C4_ralentissement | 1.00 | 0.383 | 0.500 | 0.98 | 0.082 | oui | oui |
| C4_tau_integre | C4_ralentissement | 1.00 | 0.469 | 0.500 | 0.97 | 0.018 | oui | oui |
| GraphDimension | C5_complexite | 0.91 | 0.221 | 0.344 | 0.87 | 0.618 | non | oui |
| LZ76_Witness | C5_complexite | 1.00 | 0.447 | 0.500 | 0.97 | 0.038 | oui | oui |
| LevinaBickel | C5_complexite | 0.94 | 0.467 | 0.500 | 0.94 | 0.038 | oui | oui |
| LocalPCA | C5_complexite | 0.94 | 0.289 | 0.500 | 0.97 | 0.000 | oui | oui |
| MFA_Dim | C5_complexite | 0.94 | 0.307 | 0.500 | 1.00 | 0.000 | oui | oui |
| PCAIntrinsic95 | C5_complexite | 1.00 | 0.344 | 0.500 | 0.95 | 0.000 | oui | oui |
| Hurst | C6_chaos | 1.00 | 0.469 | 0.500 | 0.98 | 0.083 | oui | oui |
| HurstRS_Raw | C6_chaos | 1.00 | 0.471 | 0.500 | 0.98 | 0.115 | oui | oui |
| MaxLyapunov | C6_chaos | 0.94 | 0.408 | 0.500 | 0.94 | 0.172 | oui | oui |
| MultifractalDeltaAlpha | C6_chaos | 1.00 | 0.320 | 0.500 | 0.98 | 0.335 | oui | oui |
| SampleEn | C6_chaos | 1.00 | 0.426 | 0.500 | 0.97 | 0.055 | oui | oui |
| SingularityFmax | C6_chaos | 1.00 | 0.342 | 0.500 | 0.83 | 0.420 | oui | oui |
| SpectralBeta | C6_chaos | 1.00 | 0.496 | 0.500 | 0.98 | 0.094 | oui | oui |
| SpectralDimension | C6_chaos | 0.18 | — | — | 0.80 | 0.536 | non | oui |
| SpectralDimensionBruteInfo | C6_chaos | 1.00 | 0.496 | 0.500 | 0.98 | 0.094 | oui | oui |
| SpectralR2 | C6_chaos | 1.00 | 0.477 | 0.500 | 0.92 | 0.051 | oui | oui |

Familles (comptages, jamais moyenne de valeurs) :
C2 rugosité 7/7 discriminants, 7/7 monotones ; C3 transition 4/5 et
3/5 (CorrelationD2 absent, VisibilityGraph/FisherInfo non
monotones) ; C5 complexité 5/6 et 6/6 (GraphDimension sous le seuil
AUC) ; C6 chaos 9/10 et 10/10 (SpectralDimension absent) ;
C1 confinement 0/5 et 1/5 (seule la dérive moyenne est monotone,
via la tendance) ; C4 ralentissement 4/4 et 4/4.
SpectralRegime (catégoriel, 256 séries) : bruit_plat 112,
stationnaire_ou_bruit_colore_faible 70, powerlaw_fbm 45,
lisse_exponentiel_ou_periodique 16, non_powerlaw_r2_faible 13.
TwoNN, LevinaBickel, LocalPCA, MFA_Dim, MaxLyapunov : disponibilité
0,94 — les None tombent sur la logistique périodique (r=3,2 et
3,83, points dupliqués dans le plongement).

Redondance (figure 2) : 18 doublons |rho| ≥ 0,90 sur 666 paires.
Exacts par construction : DFA_Dim↔Hurst (−1), SpectralBeta↔
SpectralDimension↔SpectralDimensionBruteInfo (±1), C1 ratio↔
moins-log-ratio (−1, deux paires), C4 tau↔log-tau (1). Mesurés :
Katz↔C4_lag1 −0,995, Katz↔Sevcik 0,976, Sevcik↔C4_lag1 −0,960,
CorrelationD2↔C4_variance 0,944 (sur ses 20 % de réponses),
CorrelationD2↔GraphDimension 0,923, C4_lag1↔tau 0,920,
CorrelationD2↔InformationD1 0,914, Higuchi↔C4_lag1 −0,906,
Katz↔tau −0,906. Conséquence : compter les votes par famille
surcompte les doublons ; un vote par famille reste nécessaire mais
ne suffit pas à rendre les familles indépendantes (intra 0,296 vs
inter 0,220).

Interactions (AR phi {0,0,9} × bruit {0,0,5,2} × n {256,1024}) :
27/37 signalées. Atténuation médiane à bruit 2 : effet restant
8,8 % ; PermutationEntropy, SampleEn, LevinaBickel, Petrosian
tombent à ~0 ; DFA_Dim/Hurst changent de signe d'effet (le bruit
blanc domine la mémoire) ; VisibilityGraph et FisherInfo n'ont
presque pas d'effet phi à aucun bruit (effets standardisés −0,11 et
faible) — insensibles plutôt que robustes. L'effet à n=256 est
comparable ou plus grand qu'à n=1024 : ce n'est pas n qui protège,
c'est l'absence de bruit d'observation.

## 3. Bras B — cartes micro / méso / macro, signe, incertitude

6 systèmes longs N=8192 × 3 répliques ; fenêtres micro 128 (6),
méso 512 (6), macro 2048 (3). Signe vs nul = signe(médiane système
− médiane blanc même échelle) pour les 16 estimateurs dimension
gelés ; blanc est sa propre référence (signes nuls par construction,
ligne blanche figure 3).

| Système | micro +/−, contradiction | méso +/−, contradiction | macro +/−, contradiction | pente micro→macro +/−, contradiction |
|---|---|---|---|---|
| ar0.95 | 4/10, 0,44 | 4/11, 0,42 | 3/10, 0,38 | 8/6, 0,53 |
| blanc | référence | référence | référence | 9/4, 0,46 |
| fgn0.9 | 5/9, 0,49 | 4/8, 0,48 | 2/10, 0,30 | 9/4, 0,46 |
| logistique3.99 | 8/5, 0,51 | 7/7, 0,54 | 6/8, 0,53 | 5/9, 0,49 |
| lorenz28 | 4/10, 0,44 | 3/12, 0,34 | 3/12, 0,34 | 7/8, 0,53 |
| marche | 5/10, 0,48 | 5/10, 0,48 | 5/10, 0,48 | 8/8, 0,53 |

Lecture : aucun système ne fait converger les signes, à aucune
échelle ; la contradiction ne baisse pas proprement du micro au
macro (logistique et marche restent ~0,5). Ce n'est pas du bruit de
fenêtre : l'IQR relatif médian tombe de 0,083 (micro) à 0,017
(macro). C'est un désaccord de construction entre familles
(§ verdict 5) : la carte honnête est le vecteur de signes par
famille, pas un signe global. Disponibilité par échelle : seuls
CorrelationD2 (0,34/0,35/0,37) et SpectralDimension (0,25/0,31/0,33)
manquent ; tous les autres champs répondent à toutes les échelles,
y compris micro 128.

Neuf orientations temporelles (segment n=1024, profil 18 séries,
figure 4) : avant 37/37 (trivial), signe inversé 35/37 (exceptions :
VisibilityGraph rho −0,08, défaut ; C1_derive_moyenne −1 par
construction), arrière 27/37 (C1 5/5 inversés exactement, correct ;
VisibilityGraph 0,66, GraphDimension 0,73, SingularityFmax 0,79,
SampleEn 0,81, CorrelationD2 0,89), blocs64 inversés 23/37,
décimée ×2 17/37 (rho médian 0,87), décimée ×4 7/37 (0,77),
différenciée 4/37 (SpectralBeta, SpectralDimensionBruteInfo,
HurstRS_Raw, MaxLyapunov), intégrée 4/37 (Higuchi, SpectralBeta,
SpectralR2, SpectralDimensionBruteInfo), mélangée 2/37 (FisherInfo,
C4_variance). La cadence déclarée n'est pas un détail : décimer par
4 change le classement des systèmes pour 30/37 champs.

Variations n (256→4096) et cadence (1→8) : dérive standardisée
médiane |0,09| IQR dans les deux cas — la plupart des champs sont
stables en n et en cadence au sens de la médiane, les exceptions
sont nommées : InformationD1 +2,70 avec n (la dimension lue croît
avec n, artefact connu de l'estimateur, pas du système),
Petrosian −1,35 avec n, Sevcik +0,54 ; CorrelationD2 +2,95 en
cadence (sur ses rares réponses), FisherInfo +0,66.

## 4. Bras C — validation indépendante, observables physiques

Systèmes réservés (jamais utilisés pour régler quoi que ce soit ;
aucun réglage n'existe dans ce lot), étiquettes jointes après calcul.
Critère gelé : suit si |Spearman poolé vs observable| ≥ 0,8 ;
au-delà des baselines si > meilleure baseline + 0,05.

**Ising 2D** (m(t), 1024 balayages, T 8 valeurs) : L=32, 19/37
suivent chi ; meilleurs LZ76 −0,958, Katz −0,941, C4_lag1 0,941
(= baseline lag-1, même quantité), Higuchi −0,916, SampleEn −0,901,
LevinaBickel −0,896 ; baseline écart-type 0,998, moyenne |diff|
0,564. 0/37 suit |m| moyen ni l'énergie : les estimateurs lisent les
fluctuations (non monotones en T, pic près de Tc, figure 5), pas le
niveau du paramètre d'ordre. Échelles réservées : L=16, 15/37
suivent chi ; L=48, 19/37 — stable en échelle. Pic de chi mesurée à
T=2,4 sur les trois L (grille grossière, taille finie, m(t)
autocorrélée : chi estimée sur 1024 balayages). Localisation
(plus grand saut de médiane) : erreur médiane estimateurs
L=16 : 0,19, L=32 : 0,19, L=48 : 0,23 ; écart-type 0,06/0,06/0,23 ;
moyenne |diff| 0,065 partout ; meilleurs estimateurs 0,06 (égalité
baseline). CorrelationD2 : aucune réponse exploitable sur m(t).

**Kuramoto** (r(t), K 7 valeurs, N=128) : 0/37 suit r moyen au seuil
gelé ; InformationD1 −0,776, baseline moyenne |diff| −0,766,
écart-type −0,638. À K fort, r(t) est quasi constante et les
estimateurs dégénèrent (InformationD1 médiane 0 à K=4) : la série
choisie porte peu d'information au-delà de son niveau, que la
baseline lit déjà.

**Lorenz-96** (x0(t), F 6 valeurs, N=20) : 14/37 suivent l'énergie
moyenne mesurée ; LZ76 0,983 = baseline écart-type 0,983,
SampleEn 0,977, Petrosian 0,974, PermutationEntropy et
LevinaBickel 0,973 ; MaxLyapunov −0,02, InformationD1 −0,06 :
les champs « chaos » nominaux ne lisent pas l'énergie.

**Limite de circularité, nommée** : les observables sont mesurées
sur la même trajectoire que la série analysée, et chi = L²·Var(m)/T
est presque la définition de la baseline écart-type (rho 0,998 en
partie tautologique) ; idem énergie Lorenz-96 vs écart-type de x0,
r moyen vs niveau de r(t). « Baseline suffit » vaut donc pour ces
observables-là ; une validation plus dure exigerait un canal de
mesure indépendant de la série (autre observable, autre instrument).
Ce qui reste démontré sans circularité : les estimateurs suivent
les fluctuations près de la transition (forme non monotone en T,
figure 5), de façon stable de L=16 à L=48, et aucun ne localise Tc
mieux que |diff| moyen.

## 5. Figures

- `checkpoints/s82_estimateurs/figures/fig1_auc.png` — AUC signée
  par estimateur × contraste gelé.
- `fig2_redondance.png` — corrélations Spearman entre estimateurs.
- `fig3_cartes.png` — contradiction de signe vs nul et disponibilité
  minimale, système × échelle.
- `fig4_orientations.png` — invariance avant vs 9 orientations.
- `fig5_ising.png` — Ising L=32, estimateurs et baselines vs T,
  chi mesurée en pointillés.

## 6. Ce qui manque / suite proposée (sans décision prise)

- Contrastes plus durs (paramètres voisins, bruit ajouté) pour
  classer les estimateurs là où l'AUC ne sature pas.
- Canal d'observable indépendant au bras C pour lever la
  circularité baseline/observable.
- CorrelationD2 et SpectralDimension : soit réparer leur
  disponibilité, soit les déclarer témoins dormants — décision de
  Zackary, rien changé au monolithe dans ce lot.
- VisibilityGraph : invariance au signe inversé à corriger ou à
  documenter comme asymétrie assumée.
- Aucune publication, monolithe intact, théorie inchangée.

Fichiers : `checkpoints/s82_estimateurs/` (protocole gelé + SHA,
`s82_compute.py`, `s82_analyse.py`, CSV par bras une ligne par
batterie, `brasA_correlations_spearman.csv`, `synthese.json`,
figures, `MANIFEST_SHA256.txt`).
