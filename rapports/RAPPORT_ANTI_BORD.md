# Anti-bord strict, grille raffinée et améliorations pipeline

Date : 27 décembre 2026, 22 h 28–22 h 29 EST, sur le mot de Zackary.
Privé, rien publié. Original V3.2.4 intact :
`f89401dc3e894aa3c42a909b67e0fb75baa36d65d9d2024ffe09a8ec3fa70464`.
Copie privée : 25 345 lignes `c5844a31…` → **25 927 lignes
`0007ba363bac1436022fad85735497c3c8a7483b0bd0cefae4d0387230ebbe3c`**,
section 34 `PRIVATE_ANTI_BORD_GRILLE_RAFFINEE`, version
`3.11.0-private-anti-bord-grille-raffinee`.

## Verdict d'abord

**Anti-bord strict : intégré et appliqué.** Un seuil au bord n'est
plus rapporté comme un seuil : il devient `BORD_NON_EVALUABLE`,
distance au bord écrite, valeur masquée. La seule exception est
`--descriptive-bord`, explicite, étiquetée `DESCRIPTIF_BORD` dans
la sortie. Aucune exception silencieuse.

**Maillage raffiné centré : intégré, verdict partagé.** Il tient
comme résolution locale à budget égal (pas de 1 split près du centre
contre 2 en uniforme sur Ising, score +0,049), mais il ne rapproche
pas du point critique connu : sur Ising bin200, l'uniforme lit
2,325 (écart +0,056 vs Tc = 2,269185) et la raffinée 2,335
(écart +0,066), un bin plus loin. Raffiner la grille raffine la
définition du seuil du scan, biais comprise ; ce n'est pas une
amélioration de précision physique. Sur PDAC descriptif, gain nul,
même seuil. Aucun réglage après vérité : le centre est le seuil lu
par la grille uniforme grossière, Tc n'a servi qu'à évaluer après
coup, hors monolithe.

## 1. Filtre strict anti-bord

Règle gelée dans le code, `pn_anti_bord_seuil` :

- groupe de chaque côté >= `max(15, ceil(0,10 n))` ;
- CI95 entièrement hors zone de garde
  `[0, 100*min_groupe/n]` et symétrique — un CI qui entre dans la
  garde touche le bord au sens strict, même sans atteindre 0/100 ;
- distances écrites : `distance_bord_min_pct`,
  `distance_bord_min_n`, raisons nommées.

Appliqué à :

- **Cascade 5 seuils** (`pn_v62_cascade`, donc v62 et mono-feature) :
  chaque zone filtrée, seuil masqué si au bord.
- **Bootstrap** (`pn_v62_bootstrap_ci`) : seuil et CI masqués si
  groupe trop petit ou CI en garde.
- **Walk-forward** : seuil train masqué par fold si au bord.
- **Rang** (`pn_anti_bord_rang`) : rang <= 2 ou >= 98 saturé au
  bord de la référence, ou référence < 20 fenêtres, masqué ;
  chaque classe C1–C8 filtrée individuellement.
- **Hybride** (`pn_anti_bord_hybride`) : seuil probabilité hors
  (0,02 ; 0,98), classe minoritaire >= 15, sous-groupe n >= 30 et
  positifs >= 10, sinon `BORD_NON_EVALUABLE`, aucun modèle rapporté.
  Toujours dormant par défaut, non certifié, jamais diagnostic.

## 2. Rang causal sortie principale, C6/C4 tête

- `--private-rang` sans référence fournie = sortie principale
  `rang_causal_meme_domaine` (défaut, fenêtre passée causale).
  Référence fournie = `rang_transfert_reference_fournie_secondaire`.
- `lecture_transfert_tete: ["C6", "C4"]`,
  `lecture_autres_classes: ["C1", "C2", "C3", "C5", "C7", "C8"]` ;
  chaque classe porte `role_transfert` tête ou lecture. Le
  composite C2/C4/C6 est inchangé, rien n'est moyenné en verdict,
  alarme toujours `None`, prédiction non démontrée.

## 3. Familles de flux obligatoires

`pn_familles_obligatoires` audite les dérivés connus
(`m/abs_m/m2/m4`, `mz2/m4/binder`, `energy/e2`) présents dans un
multi-flux. Non regroupés, par exemple familles déclarées séparées
via `--families-json`, = refus strict
`FAMILLES_NON_REGROUPEES_REFUS`, instruments non calculés, sauf
`--descriptive-bord` qui étiquette
`DESCRIPTIF_DERIVES_NON_REGROUPES`. Mono-feature lit une colonne à
la fois par construction, avec étiquette dérivés non indépendants,
jamais moyennées.

## 4. Gabarit protocole événement défini avant

Route `--private-protocole-evenement` : gabarit complet, événement
défini avant lecture des résultats, provenance et hash des données,
paramètres gelés, critères sensibilité/spécificité/lead/AUC,
comparateurs, interdits (régler après lecture, recycler les graines
test, changer l'événement après résultats). Un champ `None`
restant = protocole non gelé.

## 5. Maillage raffiné centré près du seuil lu

`pn_grille_raffinee(ctrl, Y, n_candidats=81)`, intégré aux sorties
v62 et mono-feature (`grille_raffinee_centree`) :

1. grille uniforme grossière sur les splits admissibles anti-bord,
   seuil lu ;
2. grille raffinée même budget de candidats : moitié concentrée
   géométriquement près du seuil lu (±15 % de n, pas resserré au
   centre), moitié uniforme sur l'admissible ;
3. comparaison écrite : meilleur seuil et score des deux grilles,
   résolution locale, gain de score, déplacement du seuil, temps
   et candidats évalués des deux côtés.

### Ising bin200, contrôle temperature, familles m+abs_m+m2+m4, energy

Données `ising_classique_rampe_bin200.csv`, SHA-256
`a633a02951584e2f7d7921478ce5c95c69a6e9b38144d7ef0e6a23c2952b541e`,
n = 200, min groupe 20, splits admissibles [20, 180].

- Cascade : 5/5 zones évaluables, central 2,335 à 41,5 %,
  distance au bord 41,5 points. Bootstrap évaluable, CI95
  [35,0 ; 48,5] %.
- Uniforme : 81 candidats, résolution 2 splits, seuil 2,325 à
  41,0 %, score 6,080, temps ~0,007 s.
- Raffinée : 74 candidats distincts évalués, résolution locale
  1 split, seuil 2,335 à 41,5 %, score 6,129, gain +0,049,
  déplacement +0,5 point, temps ~0,007 s.
- Vérité externe après coup seulement : Tc Onsager 2,269185.
  Écart uniforme +0,056, raffinée +0,066. **La raffinée résout
  mieux le maximum du scan, elle ne corrige pas le biais de
  définition du seuil**, déjà mesuré en dev2 (extrapolé 2,223,
  Binder 2,263–2,268 référence).

### PDAC TCGA, contrôle PROLIF, descriptif seulement

Données `pdac_tcga_prolif.csv`, SHA-256
`f450113c0b70b8a168d2d311de0ec952249fdd6ac2aa1208bf113b36a5e320a5`,
n = 178 tumeurs, min groupe 18, garde 10,11 %. Aucune conclusion
clinique, registre 8/21 inchangé.

- Cascade v62 : central **masqué** `BORD_NON_EVALUABLE`, split 15
  à 8,43 %, groupe bas 15 < 18, distance au bord 8,43 points ;
  bord_bas, avant, bord_haut sans seuil évaluable ; après
  évaluable à 89,89 %. Bootstrap masqué : CI [8,43 ; 90,46] %
  entre dans les deux gardes.
- Mono-feature CEACAM5 : même verdict strict, central masqué ;
  avec `--descriptive-bord`, seuil −1,038 à 8,43 % rapporté
  étiqueté `DESCRIPTIF_BORD`, exactement l'exception explicite.
- Grille : uniforme et raffinée lisent le même seuil admissible
  −0,840 à 11,24 %, score 0,722, gain 0, déplacement 0.
  L'anti-bord déplace la lecture du maximum brut au bord vers le
  premier seuil admissible ; c'est le filtre qui travaille, pas
  le raffinement.

### Rang Ising, exemple de saturation

`--private-rang` colonne m, fenêtre 60, pas 5 : avant, rang 100,0
rapporté ; après, `BORD_NON_EVALUABLE` masqué, raisons rang saturé
et référence 17 fenêtres < 20, distance au bord 0. Sortie
principale `rang_causal_meme_domaine`, tête C6/C4 écrite.

## Équivalence et autotests

- Ancres C1–C8 Ising m avant/après : identiques sauf
  `canonical_sha256` de qualification, empreinte de la source
  modifiée, attendu.
- `--capabilities` : ne diffère que par la nouvelle route
  `--private-protocole-evenement` et le nouvel autotest
  `private_anti_bord`.
- Autotests : anti-bord **15/15**, v6.2 11/11, mono-feature 14/14,
  rang 15/15 (attentes mises à jour pour le masquage strict),
  hybride 10/10, qualification 5/5, C1–C8 7/7, garde m 9/9.
- Compilation OK. Original intact, privé, rien publié.

## Limites nommées

- La zone de garde 10 % et le minimum 15 sont un choix de
  conception gelé dans le code, pas une constante calibrée sur
  population ; à recalibrer seulement sous nouveau protocole.
- La grille raffinée concentre autour du seuil lu : si le seuil
  lu est un artefact, elle raffine l'artefact. Anti-bord strict
  toujours appliqué aux deux grilles.
- Le rang saturé masqué peut cacher un vrai extrême ; la lecture
  descriptive étiquetée reste disponible sur demande explicite.
- Référence 4, T_log, prédiction et régime toujours non démontrés.

## Fichiers

- Monolithe : `monolith/TLog_Private_Next_Monolith.py`
- Exemples : `checkpoints/anti_bord/exemple_ising_v62_anti_bord.json`,
  `exemple_pdac_v62_anti_bord.json`,
  `exemple_pdac_mono_anti_bord.json`,
  `exemple_pdac_mono_descriptif_bord.json`,
  `rang_ising_apres.json`, `gabarit_protocole_evenement.json`
- Équivalence : `checkpoints/anti_bord/*_avant.json`,
  `*_apres.json`
