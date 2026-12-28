# Dev22 chantier 2/4 — stabilité de l'estimation scan en fonction de la fenêtre

Gelé le 2026-12-28 AVANT tout résultat dev22 (aucune fenêtre dev22
calculée avant ce fichier ; son SHA-256 est consigné dans
`PROTOCOLE.sha256` avant le lancement). Privé, tests hors monolithe,
rien publié, monolithe non modifié, original V3.2.4 intact.
Aucun réglage après lecture des résultats : toute retouche exigerait
un nouveau protocole gelé.

## Question

Dev21 (protocole `749f3031…`, rapport `checkpoints/dev21_externe/
RAPPORT_DEV21.md`) a mesuré, sur l'aiguillage gelé : solaire écart
train/test 51,0 points de % (non stable), climat route dépendante de
la fenêtre (ambigu en complet/train, bruité en test), finance
estimation complète collée à la garde anti-bord. Question dev22 :
comment l'estimation scan (et la route qui la retient ou s'abstient)
varie-t-elle systématiquement avec la taille et la position de la
fenêtre d'analyse, et quelle **zone d'instabilité** faut-il rapporter
au lieu d'un point ? Aucune vérité de seuil n'existe pour les séries
réelles : aucun score d'exactitude réel ne sera prononcé. La vérité
connue vient uniquement du synthétique gelé ci-dessous.

## Instrument gelé (lecture seule)

- Monolithe privé `monolith/TLog_Private_Next_Monolith.py`,
  SHA-256 `a17b6068c162633587f92816f8f61c42cdc0a1a8ca2f563d466aa4e6e5b02b2f`,
  27 445 lignes, section 35 aiguillage dev20. Vérifié avant et après.
- Fonctions importées telles quelles, sans copie modifiée :
  `pn_aiguillage(header, mat, control="t")` (qualification d'abord,
  puis route) et, pour le diagnostic secondaire seulement,
  `pn_grille_raffinee(ctrl, Y)`.
- Seuil bruit inchangé `PN_AIGUILLAGE_SEUIL_BRUIT =
  0.04206727548990689`, bande ambiguë [seuil/1,5 ; seuil×1,5] =
  [0,028045 ; 0,063101] → abstention `aiguillage_ambigu`.
  Au-dessus : `bruite_scan`, estimation = meilleur de la grille
  uniforme anti-bord. En dessous : `lisse_pics`, estimation = pic
  familles (mono-flux ici : 1 famille).
- **Estimation primaire (retenue)** = celle de la route, ou `None`
  si abstention. **Scan forcé descriptif (secondaire)** =
  `pn_grille_raffinee` appliqué à chaque fenêtre qualifiée quelle
  que soit la route, étiqueté non retenu dès que la route n'est pas
  `bruite_scan`. Il sert uniquement à séparer instabilité de route
  et instabilité du scan lui-même ; il ne remplace jamais une
  abstention et n'est jamais moyenné avec l'estimation retenue.
- **Anti-bord strict, aucune exception** (`descriptive_bord` jamais
  activé) : split scan admissible seulement si chaque groupe
  ≥ `max(15, ceil(0,10·n_fenêtre))` ; pics cherchés dans
  [15 %, 85 %] des indices de la fenêtre. Chaque estimation est
  vérifiée `EVALUABLE` après coup en lecture. « Collée à la garde »
  est gelé comme : `min(split, n−split) − groupe_minimum_requis ≤ 2`.
- Sorties attendues : `verdict_regime = None` et
  `prediction = NON_DEMONTREE` sur chaque fenêtre, vérifiés.
  Aucun régime, aucune prédiction, aucune conclusion climatique,
  solaire ou financière.

## Données réelles (dev12, aucun retéléchargement)

Provenances complètes : `checkpoints/dev12/data/*provenance*.json`
et `PROVENANCE_SOLAIRE.json`. Nature des lignes : mesures
instrumentales/d'observatoire, un flux `valeur`, contrôle `t`.

1. Climat — NOAA GML Mauna Loa CO2 mensuel (ppm), entrée
   `climat_t_valeur.csv` SHA-256
   `82d6a67cb727424102cf94e6f26af69400051f00f80935e777f20b8a592a4ab1`,
   n=825, t = année décimale 1958,2027–2026,875. Confondants nommés
   d'avance : tendance longue + saisonnalité annuelle.
2. Solaire — WDC-SILSO nombre de taches mensuel V2.0 (CC BY-NC),
   entrée `solaire.csv` SHA-256
   `3e5f4964ddbef70f2cd32e54a0d6d2cd908976d98505bd88ddc70204a045faf1`,
   n=3 335, t = année décimale 1749,042–2026,873. Confondant nommé
   d'avance : cycles ~11 ans, amplitude variable.
3. Finance — FRED DGS10 hebdomadaire (%), entrée
   `finance_t_valeur.csv` SHA-256
   `f2df92e6c0113dddb4bb9fef30f88cbfe0b93f6f3bcf0c241ef9f4c5d4a95457`,
   n=1 408, t = index entier 0–1407. Confondant nommé d'avance :
   régimes de taux longs, aucune recommandation financière.

## Fenêtres gelées (réel et synthétique, même grille)

Tailles (fraction de n) : **[0,30 ; 0,50 ; 0,70 ; 0,85 ; 1,00]**.
Positions de départ (fraction de n) : **0, 0,10, 0,20, …** tant que
départ + taille ≤ 1, plus le départ final `1 − taille` s'il n'y est
pas déjà (cas taille 0,85 → départ 0,15). Total gelé : taille 0,30 →
8 fenêtres, 0,50 → 6, 0,70 → 4, 0,85 → 3, 1,00 → 1 ; **22 fenêtres
par série**, 66 fenêtres réelles.
Indices déterministes : `départ_idx = floor(départ_frac · n)`,
`taille_n = floor(taille_frac · n)` (n si taille = 1,00),
`fin_idx = min(n, départ_idx + taille_n)`, fenêtre = lignes
[départ_idx, fin_idx) dans l'ordre du fichier (déjà trié par t).
La fenêtre (1,00 ; 0) est la série complète : ancre de réplication
dev21 (voir plus bas). (0,70 ; 0) ≈ train70 et (0,30 ; 0,70) ≈
test30 à l'arrondi d'indice près, écart nommé, pas corrigé.

Limite structurelle nommée d'avance : une fenêtre ne peut estimer
que dans son intérieur admissible anti-bord ; la dispersion des
positions entre fenêtres disjointes est donc en partie structurelle
(censure), pas seulement de l'instabilité d'instrument. C'est
pourquoi la lecture primaire se fait par strates gelées (ci-dessous)
et, en synthétique, sur les fenêtres où la vérité est admissible.

## Synthétique à vérité connue (gelé)

n = 1 000, contrôle t = index 0–999, un flux. 20 répétitions par
type, graine `20261228 + 1000·type_index + répétition`
(type_index 0–3, répétition 0–19), `numpy.random.default_rng`.
Même grille de 22 fenêtres : 4 types × 20 × 22 = 1 760 fenêtres.
Vérité, quand elle existe : contrôle 500 (position 50,05 % de
l'étendue complète 0–999).

- S1 `step_bruite` (type 0) : y = 0 avant 500, 1,0 à partir de 500,
  + bruit gaussien iid σ=0,5. Vérité 500. Route attendue gelée :
  `bruite_scan`.
- S2 `sigmoid_lisse` (type 1) : y = 1/(1+exp(−(i−500)/40)) +
  bruit gaussien iid σ=0,005. Vérité 500 (centre/inflexion).
  Route attendue gelée : `lisse_pics`.
- S3 `nul_stationnaire` (type 2) : y = bruit gaussien iid σ=1.
  **Aucune vérité** : tout point estimé est un artefact du scan.
- S4 `tendance_sans_rupture` (type 3) : y = 3·i/1000 +
  0,2·sin(2π·i/50) + bruit gaussien iid σ=0,02. **Aucune vérité**
  (mécanisme type climat : tendance + saisonnalité, pas de rupture).

Fenêtre synthétique « admissible-vérité » (S1/S2 seulement, gelé) :
l'indice de vérité 500 vérifie
`départ_idx + groupe_minimum ≤ 500 ≤ fin_idx − groupe_minimum`,
avec le groupe minimum anti-bord de la fenêtre. Lecture primaire
S1/S2 sur ces fenêtres ; les autres sont rapportées comme censure
structurelle, jamais comptées comme erreurs d'instrument.

## Mesures par fenêtre (gelées)

Domaine/type, répétition, taille_frac, départ_frac, départ_idx,
fin_idx, n_fenêtre, contrôle min/max de la fenêtre, qualifié,
`noise_ratio`, ratio/seuil, route, statut, abstention + raison,
estimation retenue, position % dans l'étendue de la fenêtre et
position % dans l'étendue de la série complète
(`100·(est − min_complet)/(max_complet − min_complet)`), split_idx,
score maxsep Cohen (scan), anti-bord (statut, groupe minimum,
distance au bord, collée à la garde oui/non), estimation pics
familles + positions (descriptif), scan forcé (estimation,
positions, split, score, anti-bord), `verdict_regime`,
`prediction`. Une ligne JSON par fenêtre dans
`resultats_fenetres.jsonl` (écriture incrémentale, reprise possible
sans recalcul des lignes déjà écrites si le script est relancé à
l'identique).

## Zone d'instabilité rapportée au lieu d'un point (gelée)

Pour chaque ensemble de fenêtres ci-dessous, sur les positions %
complètes des estimations **retenues** (scan forcé calculé à part,
jamais fusionné) : nombre de fenêtres, comptes par route, taux
d'abstention, nombre d'estimations retenues, médiane,
**zone centrale 80 % = [q10 ; q90]** et sa largeur en points de %,
IQR [q25 ; q75], étendue [min ; max]. Si moins de 5 estimations
retenues : zone = `NON_ESTIMABLE` (le compte est rapporté, aucun
point de substitution). Histogramme gelé des positions retenues en
bins [0,10), …, [90,100] % ; « dispersion multimodale signalée » si
au moins deux bins distants d'au moins 20 points contiennent chacun
au moins 20 % des estimations retenues.
Ensembles gelés, par domaine réel : (a) toutes fenêtres (22) —
borne haute descriptive de l'instabilité, censure incluse ;
(b) par taille ; (c) ancrées début (départ 0, 5 tailles) ;
(d) ancrées fin (départ = 1−taille, 5 tailles) ;
(e) glissantes taille 0,50 (6 départs). Par type synthétique :
par répétition (zone sur ses fenêtres, et sur ses fenêtres
admissibles-vérité pour S1/S2), puis résumé sur les 20 répétitions
(médianes de largeur, couverture) et positions poolées.

## Critères de stabilité écrits avant résultats (gelés)

Réel, par domaine — verdict `STABLE` seulement si **tous** tiennent :
1. route majoritaire ≥ 80 % des 22 fenêtres et abstentions ≤ 20 % ;
2. largeur de la zone centrale 80 % (toutes fenêtres, retenues)
   ≤ 15 points de % (seuil repris de la lecture dev21) ;
3. strate ancrées début : ≥ 4/5 estimations retenues et
   max − min des positions ≤ 15 points ;
4. strate ancrées fin : ≥ 4/5 estimations retenues et
   max − min des positions ≤ 15 points ;
5. aucune estimation retenue collée à la garde dans les strates
   ancrées début/fin (complète incluse).
Si estimations retenues < 11/22 : verdict
`NON_EVALUABLE_ABSTENTION`. Sinon, si un critère échoue :
`NON_STABLE_ZONE` — la zone est le résultat, pas un point.
Chaque sous-critère est rapporté individuellement, tenu ou non.

Synthétique S1/S2 (fenêtres admissibles-vérité) — verdict
`ZONE_CALIBREE_TENUE` seulement si **tous** tiennent :
1. route attendue ≥ 80 % des fenêtres admissibles poolées ;
2. couverture : la zone centrale 80 % par répétition (fenêtres
   admissibles) contient la vérité (50,05 %) dans ≥ 16/20
   répétitions ;
3. largeur médiane (sur répétitions) de cette zone ≤ 15 points ;
4. ≥ 80 % des estimations retenues admissibles poolées à
   ±5 points de la vérité.
Sinon `ZONE_CALIBREE_NON_TENUE`, sous-critères rapportés un par un.
L'étendue [min ; max] et la couverture sur toutes fenêtres sont
rapportées en descriptif secondaire.

Synthétique sans vérité S3/S4 — pas d'exactitude possible ; lecture
gelée : `FAUSSE_STABILITE_SIGNALEE` si, poolé par type, route
majoritaire ≥ 80 % **et** largeur de zone centrale 80 % (toutes
fenêtres, retenues) ≤ 15 points (un point stable là où il n'y a
rien serait le danger) ; sinon `INSTABILITE_VISIBLE` (zone large
et/ou routes partagées : le rapport en zone dit honnêtement qu'il
n'y a pas de point). Scores scan médians rapportés et comparés à
S1 en descriptif, sans seuil de score inventé après coup.

## Ancre de réplication dev21 (gelée)

La fenêtre complète doit reproduire dev21 à l'arrondi près :
climat ambigu, ratio 0,034622, abstention ; solaire `bruite_scan`,
estimation 1793,538, position 16,0 % ; finance `bruite_scan`,
estimation index 141, position 10,0 %, collée à la garde.
Tolérance gelée : ratio à 1e-6 relatif, estimation de grille
identique. Tout écart est rapporté tel quel, sans ajustement,
et arrête toute conclusion de stabilité jusqu'à explication.

## Sorties et provenance

`checkpoints/dev22/2_stabilite/` : `PROTOCOLE.md` + `PROTOCOLE.sha256`
(gelés avant résultats), `run_dev22_stabilite.py` (hors monolithe,
lecture seule du monolithe et des données dev12),
`resultats_fenetres.jsonl`, `synthese.json`, `RAPPORT.md`,
`MANIFEST_SHA256.txt`. Le rapport ouvre en langage simple (verdict
d'abord), donne les zones au lieu des points, chaque sous-critère,
la provenance complète, ce qui est établi et ce qui ne l'est pas,
et ce qui manque. Privé, rien publié.
