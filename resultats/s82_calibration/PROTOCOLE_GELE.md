# Lot B S82 — calibration / références, protocole gelé
# 28 décembre 2026, privé, rien publié, monolithe intact
# Écrit et haché (SHA-256) avant tout run de campagne S82.
# Aucun seuil, générateur, graine ou critère ne change après
# lecture des résultats. Tout écart est nommé, pas corrigé en
# silence. Le script refuse de tourner si ce fichier change.

## Contexte et question

Monolithe propre 2.9.0 (`monolith/TLog_Universel_Propre.py`,
SHA-256 `8b81ee19…d406` avant campagne, revérifié après) :
route `--calibration-d --enable-calibration-d` (apprend R,s sur
bloc A déclaré, évalue et inverse D sur bloc B jamais vu, refus
de fuite, statut gradué hors échantillon intégré au chantier B),
route `--tlog-conditions` (opérateur/axe D/multi-échelles
déclarés ou calibration externe, refus sinon). Le monolithe
n'est pas modifié par S82 ; les estimateurs géométriques sont
importés en lecture seule.

Question : sur graines neuves et systèmes nouveaux, les trois
quantités que la théorie ne doit pas confondre sont-elles
estimées séparément et honnêtement — (1) D dynamique, dimension
spatiale déclarée d'une trajectoire, retrouvée par inversion du
flot calibré ; (2) d géométrique, dimension intrinsèque d'un
nuage multivarié ; (3) d_c, référence du mécanisme (le R des
routes), avec intervalle bootstrap et refus quand elle n'est
pas identifiable — pour des références 2, 3, 4, 5, 8 et libre,
des interactions à dimensions spatiales déclarées qui encadrent
ou non d_c, des modèles non linéaires, des multi-couplages, et
un mécanisme inconnu calibré sur A puis testé sur B ?

Notation S82 : d_c = R des routes du monolithe. Jamais moyennés :
D dynamique, d géométrique et d_c sont trois lectures séparées ;
aucun pont d_géométrique → d_c n'est affirmé ni testé ici.

## Définitions opérationnelles (séparation stricte)

1. **D dynamique (D_dyn)** : par trajectoire du bloc B,
   D_est = d_c,A − pente_j/s_A, pente_j = d ln u/d ln b
   (sortie monolithe `D_estime_trajectoires_B`). Vérité = D
   spatial déclaré du générateur pour cette trajectoire.
   Erreur = MAE sur B (`erreur_D_moyenne_B`). D_dyn n'existe
   que si d_c est identifiable (ci-dessous), sinon null.
2. **d géométrique (d_geo)** : dimension intrinsèque estimée
   sur nuages multivariés N×P, vérité = dimension latente D du
   manifold générateur. Primaire gelé : CorrelationD2
   (`_d2_slope_A2`, fonction interne importée et nommée, comme
   au chantier A où elle tenait 3/3 en secondaire et où la piste
   « nouveau protocole gelé D2 primaire » était nommée — S82 est
   ce protocole). Secondaire descriptif : LevinaBickel
   (`levina_bickel_cloud`, k=10), jamais substitué au primaire,
   jamais moyenné avec lui.
3. **d_c référence** : apprise sur A seulement par la formule
   sœur ln u = c_condition + s·(d_c−D)·ln b, s = −beta,
   d_c = alpha/s (route `--calibration-d`). IC95 bootstrap
   externe par grappes conditions sur A (1000 rééchantillons,
   graine 829000000 + index de cas), en plus du jackknife et du
   bootstrap du statut gradué du monolithe. **Refus non
   identifiable (externe, gelé)** : si |s_A| < 0,2, ou taux
   d'identifiabilité bootstrap (|s_boot| ≥ 0,2 et d_c fini)
   < 0,90, ou largeur IC95 bootstrap de d_c > 2,0, alors
   d_c rapporté = null, statut externe NON_IDENTIFIABLE,
   D_dyn = null — même si une valeur brute existe.

## Banc flot — générateurs nouveaux, graines neuves

Échantillons hypothétiques simulés, aucune donnée réelle.
Bruit log-normal sigma = 0,03 partout sauf mention. Échelles
b ∈ {1,2,3,5,8,13,21,34} (suite nouvelle). Par bloc : 3 u0
distincts par D, conditions uniques par bloc, bloc 0 = A,
bloc 1 = B, découpage temporel déclaré, seuils protocole
hérités (tolérance référence 0,05, pente 0,10, s_abs_min 0,2,
ratios RMSE ≤ 2,0, D distinctes ≥ 3, b distinctes ≥ 4,
span ln b ≥ 1). Graines neuves : 821000000 + 1000·index_cas
+ bloc (aucune reprise des campagnes conditions/calibration_d/
statut). Vérités (d_c, s) écrites ici avant runs ; l'instrument
ne reçoit ni d_c ni s dans la route calibration (mécanisme
inconnu pour elle), sauf bras conditions déclarées ci-dessous.

Interactions linéaires, D déclaré encadrant d_c :
- L2 : d_c=2, s=1,5 (générique, pas un ordre de puissance),
  D ∈ {0,5;1;1,5;2;2,5;3;3,5}.
- L3 : d_c=3, s=2 (puissance p=6), D ∈ {1;1,5;2;2,5;3;3,5;4;4,5}.
- L4 : d_c=4, s=1 (p=4), D ∈ {2;2,5;3;3,5;4;4,5;5;5,5}.
- L5 : d_c=5, s=2/3 (p=10/3), D ∈ {3;3,5;4;4,5;5;5,5;6;6,5}.
- L8 : d_c=8, s=1/3 (p=8/3), D ∈ {5;6;7;8;9;10;11} encadré.
- L8x : même mécanisme, D ∈ {2;2,5;3;3,5;4;4,5;5} : d_c hors
  plage déclarée (extrapolation). Attendu gelé : signalé —
  statut gradué ≠ VALIDEE ou largeur IC95 bootstrap > 0,5.
  La justesse ponctuelle seule ne suffit pas à le dire tenu.
- LIBRE : d_c=3,7, s=0,8, D ∈ {1,5;2;2,5;3;3,5;4;4,5;5;5,5}.
  Mécanisme inconnu : aucune référence déclarée nulle part,
  calibration A, test B (u0 et graines nouveaux en B).

Non identifiables (refus attendu, d_c null) :
- N0 : exposant constant 0,3 (s effectif 0), D comme L4.
- Nfaible : d_c=4, s=0,05 (< plancher 0,2), D comme L4.

Non linéaires :
- NL1 : du/dlnb = s(d_c−D)u − a·u², d_c=4,6, s=0,9, a=0,7,
  D ∈ {2,5;3;3,5;4;4,5;5;5,5;6}, u0 ∈ {0,05;0,2;0,5} par bloc
  (décalés en B). Deux lectures : (a) route conditions,
  opérateur référence/pente déclarés + correction non linéaire
  active, sur B seul ; (b) route calibration-d linéaire A→B
  (modèle mal spécifié assumé) : biais de d_c rapporté tel quel.
- NL2 : u = u0·b^(s(d_c−D))/(1+0,08(b−1)), d_c=4, s=1, D comme
  L4. Dénominateur indépendant de D : pente effective décalée,
  d_c apparent biaisé. Attendu gelé : biais nommé ou non tenu ;
  un d_c « tenu » sans biais serait un échec de discrimination.

Multi-couplages (composantes jamais estimées séparément :
en linéaire, seule la résultante est identifiable, c'est le
point testé) :
- M1 : s1=0,7,d_c1=3 + s2=0,5,d_c2=6 → résultante gelée
  s_eff=1,2, d_c,eff=4,25. D ∈ {2;2,5;3;3,5;4;4,5;5;5,5;6}.
- M2 : s1=0,6,d_c1=2,5 + s2=0,6,d_c2=5,5 (résultante
  s_eff=1,2, d_c,eff=4,0) + terme −a·u², a=0,5. D comme L4.
- M3 : couplages opposés s1=1,d_c1=5 + s2=−0,9,d_c2=4 →
  s_eff=0,1 < plancher. Attendu : refus non identifiable
  malgré des composantes fortes.

Mécanisme inconnu, transfert/dérive :
- Tderive : A généré d_c=3,7,s=0,8 ; B généré d_c=5,s=0,8
  (même D que LIBRE). Calibration A appliquée à B d'un autre
  mécanisme. Attendu gelé : NON_DEMONTREE ou gradué
  NON_VALIDEE/FRAGILE avec MAE D > 0,2. Un VALIDEE serait un
  échec du garde-fou.

Bras conditions déclarées (`--tlog-conditions`, B seul, mêmes
données B que ci-dessus) :
- C-op3/4/5/8 : opérateur puissance déclaré p=6/4/(10/3)/(8/3)
  sur L3/L4/L5/L8. Attendu : mécanisme tenu, d_c libre retrouvé.
- C-faux : opérateur p=4 déclaré sur données L5 (d_c vrai 5).
  Attendu : NON_DEMONTRE.
- C-nl1 : NL1 lecture (a) ci-dessus.
- C-refus : LIBRE B sans opérateur ni calibration.
  Attendu : REFUSE_CONDITIONS_ABSENTES, code 2, aucune tension.

## Banc géométrique — familles nouvelles, graines neuves

Nuages N=1500, P=14 flux, D latent ∈ {1,2,3,4,5,6},
6 répétitions par cellule, 3 familles, 108 nuages. Bruit
gaussien sigma=0,01 par flux avant standardisation par colonne
(ddof=0), comme au chantier A. Graines neuves :
822000000 + 100000·f + 1000·D + rep. Q = facteur orthonormé QR
d'une gaussienne, E = bruit gaussien N×P, ordre des tirages =
ordre écrit.
- G-sphere : Z gaussienne N×(D+1), lignes normalisées
  (sphère S^D), X = U·Qᵀ + 0,01E, Q : P×(D+1).
- G-quadratique : Z ~ U[−1,1)^D, traits [Z, 0,5(Z²−1/3)]
  (2D traits), X = traits·Qᵀ + 0,01E, Q : P×2D.
- G-rayon : angles θ ~ U[0,2π)^D, rayon r_j = 1+0,3·sin(θ_{j+1})
  (indices cycliques ; D=1 : r=1), traits
  [r_1cosθ_1, r_1sinθ_1, …] (2D), X = traits·Qᵀ + 0,01E.
Qualifications descriptives (représentant rep=0, D∈{2,4,6},
chaque famille) : nul permutation-colonnes (graine
823000000+100f+D), attente d_nul > d_réel ; garde ambiante
+12 colonnes de bruit pur sans re-standardisation (graine
824000000+100f+D), écart rapporté. Refus géométrique gelé :
d_geo non fini ou ≥ P−2=12 → NON_IDENTIFIABLE_GEOMETRIQUE,
compté exclusion, jamais remplacé.

Critère gelé par famille et estimateur (hérité chantier A,
adapté 36 points/famille) : exclusions ≤ 10 % et ≥ 5 valides
par cellule D ; Spearman ρ(D,d_geo) ≥ 0,85 ; pente OLS dans
[0,40;1,60] et borne basse IC95 bootstrap > 0 (2000
rééchantillons stratifiés par D, graine 825000000+100f+e,
e=0 D2, 1 LevinaBickel) ; médianes : ≥ 4/5 incréments > 0,
aucun < −0,20 ; médiane(D6)−médiane(D1) ≥ 2,0 ; incrément
D5→D6 ≥ 0,10 ; médiane(D6) ≤ 10. Verdict géométrique =
primaire D2 tenu dans les 3 familles ; LevinaBickel rapporté
séparément, sans substitution.

## Critères de verdict flot (gelés)

Tolérances ponctuelles : |d_c estimé − d_c vrai| ≤ 0,10 si
s ≥ 0,6, ≤ 0,20 si s < 0,6 (L8) ; MAE D_dyn même borne.
Couverture : l'IC95 bootstrap externe contient d_c vrai
(comptée, pas exigée cas par cas). Cas linéaires encadrés
L2,L3,L4,L5,L8,LIBRE,M1 : tenus si statut monolithe TENUE,
tolérances ci-dessus, d_c identifiable au sens externe.
Statut gradué rapporté tel quel (VALIDEE attendue sur ces cas,
mais un FRAGILE nommé n'invalide pas la tenue ponctuelle ; il
est compté séparément). NL1 conditions : tenu si mécanisme
tenu et |d_c libre − 4,6| ≤ 0,15. NL1 calibration linéaire,
NL2, M2 : biais rapporté, aucun seuil de réussite ponctuelle
posé d'avance au-delà de la discrimination nommée (NL2).
Non identifiables N0,Nfaible,M3 : réussite = refus/non
démontré + d_c externe null + D_dyn null, 3/3 exigés.
L8x, Tderive, C-faux, C-refus : réussite = signalement gelé
ci-dessus. Verrous partout : verdict_regime null,
prediction NON_DEMONTREE, aucun champ loi/référence 4.
Référence 4 universelle, T_log comme loi, régime et prédiction
restent non démontrés quel que soit le résultat : d_c appris
varie avec le mécanisme déclaré/généré, c'est le test.

## Provenance et reproduction

Nature des lignes : 100 % échantillons hypothétiques simulés,
graines écrites ci-dessus et dans `campagne.py` ; aucune donnée
réelle, aucune source externe. Données, protocoles JSON,
sorties monolithe, résultats, manifeste SHA-256 :
`checkpoints/s82_calibration/`. Reproduction :
`python3 checkpoints/s82_calibration/campagne.py` (refuse si
le SHA de ce protocole diffère du .sha256 voisin). Rapport :
`RAPPORT_LOT_B_CALIBRATION.md` à la racine du projet privé.
Privé, rien publié, monolithe intact début/fin.
