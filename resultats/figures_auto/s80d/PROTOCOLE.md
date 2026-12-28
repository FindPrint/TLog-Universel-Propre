# S80-D — Retest indépendant RG : référence 4 conditionnelle ou artefact ?
## Protocole gelé AVANT résultats — 2026-12-28

Privé, rien publié. Aucune modification du monolithe.
Monolithe lu seulement : `~/workspace/tlog-prive-niveau-superieur/monolith/TLog_Universel_Propre.py`,
version déclarée `2.4.0-universel-propre-reparations-decouplage`,
SHA-256 au gel : `6f1b6fc48b46173415cd3b67ae8f2d1e4e49bbc678e9a297ba78759dae37c8c1`, 11 173 lignes.
Théorie : TLog C1–C8 de Zackary Drasse-Ménard ; référence 4 et T_log NON démontrés avant ce test.
Artefact connu : la dimension de reconstruction m fabrique d≈4 à m=4 (bruit blanc) ; garde m intégrée au monolithe.

## 1. Question exacte et hypothèse conditionnelle

Le mécanisme RG (groupe de renormalisation, niveau arbre / dimension d'ingénierie)
dit, pour un champ scalaire en dimension d'espace D, sous grossissement d'échelle
b = e^l (l = ln b ≥ 0) :

- couplage quartique φ⁴ : dimension d'ingénierie [u] = 4 − D, donc
  `u(b) = u0 · b^(4−D)`, référence (exposant nul) à **D = 4** ;
- couplage sextique φ⁶ : [v] = 6 − 2D = 2·(3 − D), donc
  `v(b) = v0 · b^(6−2D)`, référence à **D = 3**, pente en D égale à −2, pas −1 ;
- correction non linéaire autour de D = 4 (type Wilson–Fisher, convention l croissant) :
  `du/dl = (4−D)·u − a·u²`, a > 0, point fixe u* = (4−D)/a pour D < 4.

Hypothèse à tester, **conditionnelle et de mécanisme, pas universelle par décret** :
si (et seulement si) un observable suit ce flot, alors un ajustement aveugle
(sans coefficient de référence inscrit) retrouve la référence propre à
l'opérateur (4 pour φ⁴, 3 pour φ⁶), prédit hors échantillon aux échelles
nouvelles mieux qu'une référence fausse fixée, et échoue / discrimine sur des
leurres où la référence n'est pas 4.
Question séparée : les 29 estimateurs du monolithe (route ancres, import des
fonctions, aucun D vrai fourni à l'estimateur) retrouvent-ils, sur une série
unique, D ou la référence ? Et la garde m : d suit-il m ou D vrai ?

**Pièges nommés d'avance (anti-circularité) :**
1. Générer `u = u0·b^(4−D)` puis ajuster la pente de log u vs log b est une
   identité algébrique si D est connu et le modèle est le générateur. Le test
   n'a de valeur que par : bruit, hors-échantillon en b, comparaison
   libre vs fixée 4 vs fixée 3, leurres à référence ≠ 4, sextique,
   non-linéaire, et limites d'identifiabilité. Un succès sur le seul bras
   quartique linéaire ne prouve ni l'universalité de 4, ni T_log, ni que
   les estimateurs de série voient D.
2. **Identifiabilité** : dans `log y = α + (R−D)·l`, si D n'est pas déclaré
   comme variable de condition, seuls R−D (un nombre) est identifiable ;
   R et D séparément ne le sont pas. L'ajustement de flot reçoit donc D
   comme axe de condition déclaré (comme une température déclarée), jamais
   R ; le bras « D caché, condition unique » doit montrer la dégénérescence.
3. D (dimension d'espace du flot RG) et d (dimension effective estimée sur
   une série, ex. TwoNN en plongement de délai m) sont des objets différents.
   Aucun pont entre eux n'est supposé ; il doit être mesuré ou refusé.
4. Une série d'ordre 0D (Langevin φ⁴/φ⁶, §4) ne voit D qu'à travers le
   couplage effectif à échelle fixée, u_eff = u0·B^(4−D) (ou v_eff).
   Des couples (D, u0) différents donnant le même u_eff donnent la même loi
   de série : D y est non identifiable par construction, et c'est un
   résultat à mesurer (paires appariées), pas un défaut du script.

## 2. Bras A — observables de flot, ajustement aveugle de la référence

### 2.1 Génération (graines gelées)
- D vrai ∈ {2, 3, 3.5, 4, 4.5, 5} ; couplage initial u0 (ou v0) ∈ {0.05, 0.2, 0.8}.
- Échelles d'entraînement b ∈ {1, 1.5, 2, 3, 4, 6, 8, 12, 16} ;
  échelles test hors échantillon b ∈ {24, 32, 48} (extrapolation, jamais vues à l'ajustement).
- Bruit multiplicatif log-normal sur l'observable : log y = log y_vrai + ε,
  ε ~ N(0, σ), σ ∈ {0.05, 0.15} ; 40 trajectoires répliquées par
  (mécanisme, D, u0, σ) pour le bras principal, graine maîtresse 20261228,
  graines dérivées par compteur déterministe.
- Mécanismes générateurs :
  1. `quartique_lineaire` : u(b) = u0·b^(4−D).
  2. `quartique_non_lineaire` : du/dl = (4−D)u − a·u², a = 1, solution fermée
     logistique (u0/(1+u0·l) si D = 4).
  3. `sextique_lineaire` : v(b) = v0·b^(6−2D).
  4. `sextique_non_lineaire` : dv/dl = (6−2D)v − a·v², a = 1, solution fermée.
  5. `mixte` : y(b) = u(b) + 0.5·v(b), u et v linéaires découplés, u0 = v0.
  6. `leurre_R2p5` : y(b) = u0·b^(2.5−D) (autre opérateur, référence 2,5).
  7. `leurre_sans_D` : y(b) = u0·b^0.3 (exposant indépendant de D).
  8. `leurre_saturant` : y(b) = u0·(1 + 2·(1 − exp(−l/1.5))) (saturation en l, aucun R).
- Nature des lignes : échantillons hypothétiques simulés, aucune donnée réelle,
  aucune mesure instrumentale. Provenance = ce protocole + script + graines.

### 2.2 Modèles ajustés (harnais externe, hors monolithe ; D = axe déclaré, R jamais fourni)
Sur log y, α libre par groupe u0 (condition initiale), partagé entre D :
- `libre` : log y = α_u0 + (R − D)·l, R libre.
- `fixe4`, `fixe3` : même modèle, R fixé à 4 / 3.
- `libre_s` : log y = α_u0 + s·(R − D)·l, s et R libres (sextique : attendu s=2, R=3).
- `pentes_libres` : une pente libre par D (benchmark saturé, aucune référence) ;
  puis régression des pentes sur D : pente attendue −1 (quartique) / −2 (sextique).
- `non_lineaire` : solution fermée de du/dl = (R−D)u − a·u², R et a libres,
  log u0 libre par groupe ; ajusté sur log y par moindres carrés (scipy).
- Bras dégénérescence : condition D unique (D = 3, quartique linéaire),
  montrer que (R, D) et (R+δ, D+δ) donnent des prédictions identiques
  (écart max < 1e-9) : R non identifiable sans D déclaré.

### 2.3 Métriques et critères chiffrés gelés (bras A)
Par mécanisme × σ : R̂ médian sur répliques bootstrapées par trajectoire
(bootstrap cluster : rééchantillonner les trajectoires entières, 200 tirages,
graine 20261229), IC95 percentile de R̂ ; RMSE hors échantillon sur log y
(b test), rapportée par modèle ; biais moyen test.
- **A1 quartique linéaire tenu** si : |R̂ − 4| ≤ 0,15 (médiane, σ = 0,15 inclus),
  IC95 contient 4, RMSE_test(fixe4) ≤ 1,10 × RMSE_test(libre) ET
  RMSE_test(fixe4) ≤ 0,70 × RMSE_test(fixe3).
- **A2 sextique = référence propre, pas 4** si : modèle libre_s donne
  |R̂ − 3| ≤ 0,15 et ŝ ∈ [1,7 ; 2,3], ET RMSE_test(fixe4, s=1) ≥ 1,30 ×
  RMSE_test(libre_s). Si A2 tient, « référence 4 universelle » est réfutée
  au niveau mécanisme : la référence dépend de l'opérateur.
- **A3 non-linéaire** : le modèle non_lineaire récupère |R̂ − 4| ≤ 0,20
  (quartique) et, pour u0 = 0,8, RMSE_test(non_lineaire) ≤ 0,80 ×
  RMSE_test(libre linéaire) ; le biais de R̂ du modèle linéaire sur données
  non linéaires est rapporté tel quel (attendu ≠ 0 : saturation).
- **A4 leurre R = 2,5 discriminé** si : |R̂_libre − 2,5| ≤ 0,15 ET
  RMSE_test(fixe4) ≥ 1,30 × RMSE_test(libre). Sinon la méthode force 4 : échec.
- **A5 leurres sans référence rejetés** si, pour `leurre_sans_D` et
  `leurre_saturant` : la régression pentes_libres vs D a une pente dont
  l'IC95 exclut −1, ou RMSE_test(libre) ≥ 1,30 × RMSE_test(pentes_libres).
  Sinon : la méthode hallucine une référence là où il n'y en a pas.
- **A6 mixte** : aucun critère de succès imposé ; rapporter R̂ libre / libre_s
  et RMSE : un observable mélangeant deux opérateurs n'a pas de référence
  unique, l'ajustement doit le montrer (RMSE libre > RMSE pentes_libres ou
  R̂ entre 3 et 4 selon l'échelle), pas le cacher.

## 3. Bras B — les 29 estimateurs du monolithe sur séries (D jamais fourni)

### 3.1 Génération des séries (toy 0D nommé, pas une théorie des champs en D dimensions)
Paramètre d'ordre φ, Langevin suramorti, potentiel V = r·φ²/2 + u_eff·φ⁴/4
(quartique) ou r·φ²/2 + v_eff·φ⁶/6 (sextique), r = +0,2 (phase désordonnée,
un seul puits), T = 1, dt = 0,01, 15 000 pas gardés après 2 000 de chauffe,
sous-échantillonnage ×10 → n = 1 500 points par série.
Échelle de grossissement fixée B = 8 : u_eff = u0·B^(4−D), v_eff = v0·B^(6−2D).
Grille : D ∈ {2, 3, 3.5, 4, 4.5, 5} × u0 ∈ {0.05, 0.2, 0.8} ×
{quartique, sextique} × 3 répliques = 108 séries. Graines déterministes.
Lecture : `ancres_c1_c8(x, n_null=0)` importée du monolithe (29 champs
C2/C3/C5/C6 + C1/C4), plus `garde_m_declaration(x)` (m ∈ 2..8, TwoNN et
LevinaBickel). Aucun D, aucun u0, aucun mécanisme passé à l'estimateur.
Témoins : bruit blanc gaussien n = 1 500, 6 répliques ; AR(1) ρ = 0,9, 6 répliques.

### 3.2 Critères chiffrés gelés (bras B)
- **B1 les estimateurs retrouvent la référence** seulement si TOUT tient :
  (i) à D = 4, médiane C3 (champs transition) dans [3,5 ; 4,5] ;
  (ii) |d_C3 − 4| à D = 4 inférieur d'au moins 0,5 à sa médiane sur D ≠ 4 ;
  (iii) AUC de classification D = 4 vs D ≠ 4 par |d_C3 − 4| (inversé) ≥ 0,80.
  Sinon : non tenu, chiffres rapportés champ par champ (29 champs, corrélation
  de Spearman de chaque champ avec D et avec log u_eff).
- **B2 identifiabilité par u_eff (paires appariées)** : couples de conditions
  (D, u0) ≠ (D′, u0′) de la grille quartique dont u_eff coïncide à 1 % près
  ou, à défaut dans la grille, séries supplémentaires appariées exactes
  u_eff ∈ {0.2, 2.0} réalisées par (D=2, u0=u_eff/64), (D=4, u0=u_eff),
  (D=5, u0=8·u_eff), 6 répliques chacune. Critère de non-identifiabilité :
  AUC D=2 vs D=5 sur chaque champ C3/C5 dans [0,35 ; 0,65] pour au moins
  80 % des champs, alors que les mêmes champs séparent u_eff=0,2 vs 2,0
  (AUC ≥ 0,80 pour au moins un champ) — la série voit le couplage, pas D.
- **B3 garde m** : pour chaque série, pente d vs m (TwoNN, LevinaBickel) et
  d à m = 4. Artefact confirmé sur ce bras si : d_TwoNN(m=4) ∈ [3,5 ; 4,5]
  pour ≥ 50 % des séries tous D confondus (témoins inclus) ET
  |Spearman(d_TwoNN(m=4), D)| < 0,3, alors que la pente médiane d vs m est
  rapportée et le statut garde_m du monolithe compté (ARTEFACT_M_SUSPECT / autre).
  d suit m ou D : trancher par ces deux nombres, pas par impression.

## 4. Verdict — règle de lecture gelée

- **Mécanisme conditionnel tenu** = A1 + A2 + A4 + A5 tiennent (A3, A6 rapportés) :
  la référence est réelle *pour l'opérateur qui la porte*, retrouvable en
  aveugle sur observables de flot multi-échelles avec D déclaré comme axe,
  et la méthode discrimine les leurres. Portée exacte : cela ne démontre ni
  une référence 4 universelle (A2 la réfute pour φ⁶), ni T_log, ni que d
  estimé sur une série unique vaille D.
- **Estimateurs de série** : verdict séparé par B1/B2/B3. Si B1 échoue et
  B2/B3 confirment non-identifiabilité + artefact m, la conclusion est :
  les 29 champs lisent couplage/rugosité/artefact m, pas la référence RG ;
  tout d≈4 sur série unique reste suspect sans garde m et sans axe D déclaré.
- Tout critère non tenu est rapporté NON TENU avec son chiffre ; aucun
  critère n'est déplacé après résultats. Écarts au protocole nommés dans le rapport.

## 5. Sorties gelées
Dans `checkpoints/figures_auto/s80d/` : ce PROTOCOLE.md (+ SHA-256),
`script_s80d.py`, `resultats_s80d.json`, `brasA_flots.csv`, `brasB_series.csv`,
`brasB_paires_appariees.csv`, figures PNG (flots + ajustements, R̂ par mécanisme,
d vs m, champs vs D / u_eff), `RAPPORT_S80D.md`, `MANIFEST_SHA256.txt`.
Reproductibilité : `python3 script_s80d.py` régénère tout (graines ci-dessus).
Budget : séries n = 1 500, 108 + 36 appariées + 12 témoins ; ancres importées,
pas de nul C7/C8 dans ce bras (n_null = 0, nommé).
