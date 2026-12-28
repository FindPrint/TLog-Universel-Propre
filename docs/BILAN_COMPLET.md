# Bilan complet de l'atelier privé TLog, 27–28 décembre 2026

**Statut : dépôt préparé, rien n'est publié. La publication se fera seulement
sur le mot de Zackary Drasse-Ménard.** Il résume les 67 rapports `RAPPORT_*.md` présents dans
`~/workspace/tlog-prive-niveau-superieur/` au moment de la rédaction, plus
`BILAN_2026-12-27.md`. Chaque chiffre ci-dessous est repris d'un rapport nommé ;
les rapports restent la source de vérité, ce bilan ne les remplace pas.
L'original V3.2.4 (`f89401dc…`) et l'archive privée section 37
(`a17b6068…`, 27 445 lignes) sont restés intacts pendant tout l'atelier.

---

## Page simple — l'essentiel en une page

**Verdict d'abord.** En deux jours, l'atelier a construit un instrument
beaucoup plus honnête et beaucoup mieux gardé, et il a mesuré proprement ce
que la théorie ne démontre pas encore. Le logiciel est prouvé comme logiciel ;
la science — référence 4 universelle, T_log comme loi, régime démontré,
prédiction — reste **non démontrée**, et c'est écrit dans les sorties de
l'instrument lui-même (`verdict_regime = None`, `prediction = NON_DEMONTREE`).

**Ce qui fonctionne maintenant, mesuré :**

1. **L'instrument refuse proprement.** Qualification avant toute mesure,
   garde anti-artefact *m* (le « seuil 4 » fabriqué par le plongement est
   bloqué : alertes bruit blanc/AR passées de 8/8 à 0/8), anti-bord strict
   (un seuil au bord est masqué, pas rapporté), abstention quand il ne sait
   pas, refus de fuite quand on calibre et teste sur les mêmes données.
2. **Les classes C1–C8 existent comme lecture séparée** (confinement,
   saturation-rugosité, criticité-transition, criticité-ralentissement,
   dynamique-complexité, chaos, nulls, IAAFT seul), jamais moyennées en un
   verdict. C1 et C2 sont tenues (AUC 0,815 et 0,917) ; C3 ne l'est pas
   (0,538), C4 est non concluant (0,648), C8 est restreinte à C5/C6 après
   deux échecs au critère gelé (0,143 puis 0,133 contre 0,15 exigé).
3. **La calibration séparée fonctionne.** Quand un mécanisme porte une
   référence, l'instrument l'apprend sur un bloc A et la vérifie sur un bloc
   B jamais vu, sans jamais imposer 4 : références 2, 3, 4, 5, 8 et 3,7
   retrouvées avec une erreur ≤ 0,008, dimension dynamique retrouvée sur B
   (MAE ≤ 0,018), non-identifiables refusés 3/3. Sur données réelles, la
   calibration dans le domaine nommé tient 4 fois sur 5 — et aucun R réel
   n'est proche de 4 (voisins de 0 ou négatifs).
4. **Le monolithe propre est l'instrument de travail** : version
   `2.10.0-universel-propre-multi-references`, 15 743 lignes, SHA-256
   `9e542869…465c2`, autotests 23/23, régénération depuis `modules_propre/`
   identique octet par octet, aucune commande dormante exposée.

**Ce qui a échoué, au même niveau que les réussites :**

1. **La prédiction n'est pas démontrée**, partout où elle a été testée au
   critère gelé : prospectif dev10 (spécificité 0,271), alerte calibrée
   dev11 (25/48 détectées, 23/48 fausses), dev13–dev15 non tenus, portes
   0/16 supérieures aux baselines, trois verrous Brier 0,1972 contre 0,1776
   pour la persistance. Le **rang** transfère entre domaines (médiane AUC
   0,776) quand l'alarme casse (0/6 paires) : le produit honnête est un
   score de rang, pas une alarme — et même le rang causal casse sur des
   domaines nouveaux (médiane AUC 0,561 contre 0,765 avant).
2. **Le pont géométrie–flot ne tient pas sur le réel.** Tenu en simulé S82
   (9/9 mécanismes), il échoue sur ERA5 (pente négative −0,059, R² 0,110
   contre 0,30 exigé) et les lecteurs géométriques essayés ensuite échouent
   leurs portes confirmatoires (5/8, puis 4/10 cellules). Aucune intégration
   n'a été faite sur ces échecs.
3. **Les portes de régime se sont ouvertes une fois, puis refermées en
   calibration honnête** : candidat `transition` 6/12 avec abstention 4/4
   sur témoins, puis 0/66 quand les bandes des trois régimes sont apprises
   honnêtement sur un jeu séparé. La cassure sépare (rejet des nuls 21/22
   contre 0/12 témoins) ; les votes d'ancres, non.
4. **La référence 4 universelle est falsifiée en l'état** : la référence
   apprise suit le mécanisme déclaré (2, 3, 4, 5, 8, 3,7), elle ne converge
   pas vers 4 ; sur le réel elle est voisine de 0. Le « 4 » retrouvé est la
   signature d'un opérateur d'ordre 4 déclaré (φ⁴ : R̂ = 4,00005), pas une
   constante universelle. T_log ne sort plus que sous conditions déclarées
   ou calibration externe — sinon refus nommé, aucune valeur.

**Ce qui reste ouvert** est listé en §5 : lecteur géométrique monotone
confirmé, votes repensés sous nouveau gel, mécanisme déclaré non trivial
tenu sur réel, et la décision de dépôt — qui reste celle de Zackary, rien
n'étant publié par ce bilan.

---

## 1. Comment lire ce bilan

- **Démontré / tenu** = critère écrit et gelé avant les données, puis
  satisfait sur des graines ou un bloc jamais vus. Rien d'autre ne porte ce
  mot ici.
- **Échoué / non tenu** = critère gelé manqué. Les échecs sont rapportés au
  même niveau de détail que les réussites, avec leurs chiffres.
- **Ouvert** = piste nommée, non testée ou non tranchée ; elle exige un
  nouveau protocole gelé avant données nouvelles. Aucun réglage après
  lecture n'a été recyclé en preuve pendant l'atelier ; quand un signe ou un
  seuil aurait pu être retourné après coup, les rapports disent
  explicitement que cela n'a pas été fait.
- **Candidat ≠ régime démontré.** Un candidat de porte opt-in, un score de
  rang, une calibration validée dans un domaine nommé ne démontrent ni un
  régime, ni une loi, ni une prédiction.
- Les vérités terrain (Tc d'Ising = 2,269185…, hc du TFIM = 1, Kc de
  Kuramoto, m = 1 du branchement) n'ont servi qu'en jugement post-hoc, hors
  pipeline, sans retour dans les paramètres.

## 2. Le livrable : lignée des monolithes

Trois fichiers, trois rôles, aucun écrasé :

| Fichier | Rôle | Version / taille / SHA-256 |
|---|---|---|
| Original V3.2.4 | parent, jamais modifié | `f89401dc3e894aa3c42a909b67e0fb75baa36d65d9d2024ffe09a8ec3fa70464` |
| `monolith/TLog_Private_Next_Monolith.py` | archive privée sections 20–37 (gouvernance fermée, contrat des 18 routes) | `3.13.0-private-gouvernance-section37`, 27 445 lignes, `a17b6068c162633587f92816f8f61c42cdc0a1a8ca2f563d466aa4e6e5b02b2f` |
| `monolith/TLog_Universel_Propre.py` | **instrument de travail courant** | `2.10.0-universel-propre-multi-references`, **15 743 lignes**, `9e542869e12cffccb1738cdef47ebfa7d44e98b766b3e7408474042709e465c2`, autotests **23/23**, `--verify` code 0, régénération `modules_propre/` octet par octet |

Sources : `RAPPORT_SECTION37.md`, `RAPPORT_MODULES.md`,
`RAPPORT_MONOLITHE_PROPRE.md`, `RAPPORT_REECRITURE.md`,
`RAPPORT_MULTI_REFERENCES.md`, `RAPPORT_MULTI_D_LARGE.md` (hash revérifié
avant/après ce dernier lot, inchangé).

Trajectoire du propre, chaque étape avec équivalence contre la baseline
capturée avant édition : 1.0.0 (16 493 lignes, aucune dormante exposée,
rotation unifiée) → zone d'instabilité + pas déclaré (dev23, 9/9 critères)
→ réécriture 2.0.0 (17 174 → 9 354 lignes, −45,5 %, sorties identiques
35/36 hors gouvernance) → audit externe (fuites trouvées, §4.9) → 2.1.0
fuites corrigées 12/12 + candidates V3.2.5 testées → 2.3.0 cascade nulls +
portes opt-in → 2.4.0 découplage garde *m* → 2.5.0 figures opt-in →
2.6.0 conditions T_log → 2.7.0 survie → 2.8.0 calibration D → 2.9.0 statut
de calibration gradué → **2.10.0 multi-références**. Le candidat externe
V3.2.5 a été audité sans être adopté comme moteur : base V3.2.4 + couche de
gardes S68, quatre idées reprises après test de généralisation seulement
(`RAPPORT_V325.md`, `RAPPORT_FUITES_CANDIDATES.md`). Équivalence sur données
réelles : 30/30 cas, codes de retour identiques, flottants JSON identiques
sans tolérance (`RAPPORT_EQUIVALENCE_REEL_V21.md`).

## 3. Ce qui est démontré / tenu, chiffré

### 3.1 Trois verdicts séparés, familles de flux (27 déc.)
Lien, cassure et régime répondent séparément au lieu d'un seul mot. PDAC
TCGA : lien oui (p = 0,005), cassure non (deltaBIC = −76,8), régime non
établi — descriptif, aucune conclusion clinique. Familles de flux dérivés :
rotations stationnaires 3/3 NON contre 6/6 SOLIDE en flux dérivés comptés
un par un. Saturation, divergence et criticité coexistent (Ising à Tc,
branchement critique) mais aucun des 29 champs ne lit les trois séparément.
Source : `RAPPORT_FINAL_PRIVE.md`, `BILAN_2026-12-27.md`.

### 3.2 Cassure : défaut corrigé, compromis mesuré
v1 échouait deux portes (sigmoïde k = 10 à n = 2000 : 100 % de fausses
cassures ; bruit AR(1) : 18–41 %). v2 (spline df par BIC, nuls par blocs) :
fausses cassures iid ≤ 5 % partout, porte tenue ; puissance marche 1σ à
n = 121 : 65 %, porte échouée à petite taille. v3 (nuls IAAFT) : fausses
cassures en bruit corrélé 0–1 %, puissance step AR n = 178 tombée à 13 %.
v4 deux étages : entre les deux, aucune version ne tient les deux portes en
bruit corrélé à petite taille. C'est un compromis mesuré, pas un défaut
caché. Sources : `RAPPORT_DEV2.md`, `RAPPORT_DEV3_BRASB.md`, `RAPPORT_DEV7.md`.

### 3.3 Classes C1–C8 et garde anti-artefact *m*
Théorie révisée par les décisions de Zackary : **C1 confinement, C2
saturation-rugosité, C3 criticité-transition, C4 criticité-ralentissement,
C5 dynamique-complexité, C6 chaos, C7 nulls, C8 IAAFT seul** (restreinte
C5/C6). Validation sur graines neuves : C1 AUC 0,815 tenue, C2 AUC 0,917
tenue, C3 AUC 0,538 non tenue, C4 AUC 0,648 non concluant ; corrélation
C3/C4 ≈ −0,02 (deux lectures distinctes). La dimension de reconstruction
*m* fabrique le seuil 4 (bruit blanc m = 4 : d ≈ 3,98–4,17, 16/16 dans
[3,5 ; 4,5] ; S80-D : 156/156) ; la garde *m* intégrée ramène les alertes
seuil-4 de 8/8 à 0/8 sur blanc et AR, 0/8 logistique. F3 reste témoin
dormant dans l'archive, réactivable, exclu du propre : rien ne justifie de
le brancher dans un verdict. Sources : `RAPPORT_DEV8.md`, `RAPPORT_DEV9.md`,
`RAPPORT_DEV9_2.md`, `RAPPORT_C8_IAAFT.md`, `RAPPORT_C8_SUITE.md`,
`RAPPORT_AUDIT_F3.md`, `RAPPORT_FIGURES_AUTO.md` §5.

### 3.4 v6.2 intégré, mono-colonne, anti-bord, rang comme produit
Cascade cinq seuils en chaîne causale (pas un verdict, aucun consensus
exigé), témoins jamais moyennés, mono-colonne **en plus** du multi-flux,
anti-bord strict (groupe ≥ max(15, ⌈0,10 n⌉) de chaque côté, CI hors garde,
sinon `BORD_NON_EVALUABLE` masqué ; exception descriptive explicite
seulement). Rotation : détection 8/8, ordre mono 8/8, mais brutes et
familles lisent deux seuils réels (40 % contre 65 %) — la loupe choisit le
maillon de la chaîne, résultat principal nommé. Hybride supervisé dormant,
non certifié, jamais diagnostic (exemple synthétique étiqueté : AUC 0,896,
rappel 0,983 au prix d'une spécificité 0,316). Sources :
`RAPPORT_INTEGRATION_V62.md`, `RAPPORT_PIPELINE_V62.md`,
`RAPPORT_MONO_FEATURE.md`, `RAPPORT_ANTI_BORD.md`, `RAPPORT_HYBRIDE.md`,
`RAPPORT_REPARATIONS.md` §4.

### 3.5 Aiguillage, zone d'instabilité, pas déclaré
Dev20 tenu aux deux familles au critère gelé (stochastique : couverture
19/20, biais médian 0,017, RMSE 0,032) après trois échecs de généralisation
dev17–dev19 rapportés tels quels. En externe réel (dev21) : réponses 7/10,
abstentions 3/10, branche lisse jamais choisie (0/10) ; dev22 : branche
lisse dehors 3/4 mais dépendante du pas (équinoxes à ~2 jours, NIST routé
bruité au pas grossier), zones de scan réelles 45,9–59,1 points contre 15
exigés. Dev23 intégré : point jamais rapportable seul, zone toujours,
`SENSIBLE_AU_PAS` nommé, 9/9 critères. Sources : `RAPPORT_DEV17.md` à
`RAPPORT_DEV22.md`, `RAPPORT_ZONE_PAS.md`.

### 3.6 Portes opt-in : ouvertes une fois, puis le verrou mesuré
Avec n_null = 99 (plancher Holm 0,03 au lieu de 0,075 impossible à 39) et
calibration apprise sur un jeu A séparé : candidat `transition` sur **6/12**
balayages de transition B, abstention **4/4** sur témoins négatifs, rejet
des trois nuls sur les 12 transitions (p Holm 0,03), aucun rejet sur
blanc/AR1. Seuils scan proches des vérités post-hoc (Ising 2,17–2,34 selon
L, TFIM 0,90–0,925, Kuramoto 1,625–1,80, branchement 1,03–1,05). Puis les
trois verrous, chacun mesuré : garde *m* a raison sur le fond (artefact
17/18 sur rampe), calibration honnête des trois régimes ferme la porte
partout (**0/66**, bandes apprises qui se recouvrent), prédiction échoue
contre les baselines. Réparation tenue et intégrée : découplage garde *m*
(sensibilité 20/24, faux positifs primaires 0/40, sigmoïde+bruit bloquée
0/16 par la protection pic). Sources : `RAPPORT_PORTES_SYSTEMES.md`,
`RAPPORT_CASCADE_NULLS.md`, `RAPPORT_TROIS_VERROUS.md`,
`RAPPORT_REPARATIONS.md`.

### 3.7 Conditions T_log, calibration D, statut gradué, multi-références
- **Conditions (2.6.0)** : opérateur/interaction, axe D, échelles b,
  observable déclarés avant calcul, ou calibration externe A→B ; sinon refus
  nommé, aucune valeur. Critères gelés C1–C10 tenus. S80-D : φ⁴
  R̂ = 4,00005 IC95 [3,996 ; 4,004] hors échantillon, φ⁶ R̂ = 3,001, leurre
  2,5 retrouvé, leurres sans référence rejetés par les garde-fous.
- **Réel (ERA5, solaire, climat, finance, hydrologie)** : calibration dans
  le domaine nommé tenue **4/5**, mécanisme sans corrélation rejeté sur le
  champ réel, refus corrects 6/6, transferts entre domaines rejetés 2/2,
  aucun R réel proche de 4.
- **Calibration D auto (2.8.0)** : le code découpe, apprend R et s sur A,
  évalue sur B jamais vu, inverse D par trajectoire ; 6 fuites sur 6
  refusées ; quartique R appris 4,001, sextique 3,001, leurre 2,502, leurre
  sans référence non démontré ; réel tenu 3/3 en domaine nommé.
- **Statut gradué (2.9.0)** : validée / fragile / non validée hors
  échantillon aux seuils gelés ; simulé validé 3/3, réel fragile 3/3
  (finance fragile sur le seul taux d'identifiabilité 0,87 < 0,90, aucun
  seuil déplacé).
- **Lot B S82** : d_c apprise pour 2/3/4/5/8/3,7, erreur ≤ 0,008, IC95
  contenant la vérité 7/7 ; D dynamique MAE 0,003–0,018 sur B ; refus non
  identifiables 3/3 ; verrous 22/22.
- **Multi-références (2.10.0)** : deux références séparées apprises en
  simulé (dc1 = 3,9998, dc2 = 3,0000, MAE 0,0161 au lot C), route opt-in
  avec refus non identifiable ; sur ERA5 réel, refus propre (IC95 dc1 trop
  large : 1,360 et 1,226 contre seuil 1,0), puis axe D élargi :
  identifiabilité levée (largeurs 0,618/0,553 et 0,772/0,554) mais MAE log
  B 0,228 et 0,289 contre 0,15 gelé — **non démontrée**, références
  apprises proches de 0.
- **Survie (2.7.0)** : route durée/événement réécrite propre, portes 12/12,
  HR mesuré 0,328 pour vrai 0,333 synthétique, non certifiée, jamais
  diagnostic. **Figures (2.5.0)** : lecture humaine opt-in seulement, la
  figure ne remplace jamais le JSON (perte 99,5 % des champs), aucun humain
  testé, proxy nommé.

Sources : `RAPPORT_CONDITIONS_TLOG.md`, `RAPPORT_REEL_TLOG.md`,
`RAPPORT_REEL_SURVIE.md`, `RAPPORT_CALIBRATION_D.md`,
`RAPPORT_STATUT_CALIBRATION_B.md`, `RAPPORT_LOT_B_CALIBRATION.md`,
`RAPPORT_S82.md`, `RAPPORT_POUSSER_LOIN.md`, `RAPPORT_MULTI_REFERENCES.md`,
`RAPPORT_MULTI_D_LARGE.md`, `RAPPORT_SURVIE.md`, `RAPPORT_FIGURES_AUTO.md`.

## 4. Ce qui a échoué / n'est pas démontré, au même niveau

### 4.1 Référence 4 universelle et T_log comme loi — non démontrés
La référence apprise suit le mécanisme généré/déclaré (2, 3, 4, 5, 8, 3,7 ;
résultante multi-couplage 4,25) sans attraction vers 4 ; sur le réel elle
est voisine de 0 ou négative (ERA5, solaire, finance ; multi-références
réel : dc1/dc2 proches de 0). Le 4 ne sort que d'un opérateur d'ordre 4
déclaré ou d'une calibration qui l'apprend. Aux portes, T_log :
`TLOG_NON_DEMONTRE` 16/16 (garde *m* bloque 10/16, accord des signes 0,5
< 0,6 sur les 6 restants) ; calibration élargie : évalué 6/78, non démontré
72/78. Aucun champ loi/référence 4 n'existe dans les sorties. Sources :
`RAPPORT_S82.md`, `RAPPORT_LOT_B_CALIBRATION.md`, `RAPPORT_REEL_TLOG.md`,
`RAPPORT_PORTES_SYSTEMES.md`, `RAPPORT_TROIS_VERROUS.md`,
`RAPPORT_MULTI_D_LARGE.md`, `RAPPORT_FIGURES_AUTO.md` §5.

### 4.2 Prédiction — non démontrée sur tous les bancs gelés
Dev10 prospectif : sensibilité 39/48 = 0,813, spécificité 13/48 = 0,271
(35 fausses alertes/48) — l'alarme lit la dérive du paramètre. Dev11
calibré : 25/48 détectées, 23/48 fausses. Dev12 externe : descriptif tenu
3/3 domaines, prospectif climat seul sous lecture seuils respectifs,
solaire et finance non tenus. Dev13/14 prétraitement et résidus : aucun
domaine ne tient sensibilité ≥ 0,5 et spécificité ≥ 0,8 ensemble. Dev15 :
0/3 chantiers ; transfert C1–C8 0/6 paires au seuil mais AUC_B 6/6 ≥ 0,735,
médiane 0,776 — **le rang transfère, l'alarme casse**. Dev16 cascades comme
traits : médiane AUC 0,597, pire. Portes : prédiction supérieure 0/16
(10 `ECHEC_BASELINE`, 6 `NON_DEMONTREE`). Trois verrous : Brier candidat
0,1972 contre persistance 0,1776, rappel 0, composite anti-orienté dès A
(AUC brute 0,275) ; retourner C4 ne répare pas (Brier 0,2002 contre
0,1833, aucun signe C4 universel). Rang produit : inter-domaines médiane
AUC 0,585 (z) et 0,660 (borné) contre 0,70 exigé ; causal même domaine
0,765 (z) puis **0,561 sur quatre domaines nouveaux** — le rang ne
généralise pas partout. Sources : `RAPPORT_DEV10.md` à `RAPPORT_DEV16.md`,
`RAPPORT_RANG.md`, `RAPPORT_RANG_CLASSES.md`, `RAPPORT_DEV22.md`,
`RAPPORT_PORTES_SYSTEMES.md`, `RAPPORT_TROIS_VERROUS.md`,
`RAPPORT_REPARATIONS.md`.

### 4.3 Pont géométrie–flot — tenu en simulé, échoué sur réel, non intégré
S82 lot A : pont Delta = c·(d_est − d_c) tenu 3/3 familles, 9/9 mécanismes
avec référence, leurre rejeté 3/3 — mais flot construit dans la famille du
modèle, d_c empirique dépendant de la famille (étalement 0,785 pour d_c 4).
Pont scalaire : pente c **négative** partout en simulé (−1,31 / −3,05 /
−2,00) parce que d_est géométrique décroît quand D croît sur séries
quasi-périodiques ; réel R² 0,229 < 0,30. Pont D2 réel ERA5 : porte
monotonie 0,633 < 0,70, c = −0,059 IC95 [−0,146 ; −0,001], R² 0,110 < 0,30,
d_c 29,3 non identifiable ; la MAE réservée bat les baselines par
séparation entre variables, pas par la loi affine annoncée — inverser le
signe après lecture serait recycler, non fait. Lecteurs suivants : rang
effectif PCA échoue la porte confirmatoire 5/8 (saturation ambiante),
détrendage causal + rang 4/10, débruitage Marchenko-Pastur n'aide pas ;
pont ERA5 réservé non exécuté, conformément aux protocoles. D multivarié
Levina-Bickel primaire : monotone 0/3 familles, pont non exécuté, aucune
substitution d'estimateur. Sources : `RAPPORT_S82.md`,
`RAPPORT_PONT_DEST_FLOT.md`, `RAPPORT_PONT_D2_REEL.md`,
`RAPPORT_LECTEUR_GEOMETRIQUE.md`, `RAPPORT_DETRENDAGE_RANG.md`,
`RAPPORT_D_MULTIVARIE_STATUT.md`.

### 4.4 Votes d'ancres et régime — porte fermée en calibration honnête
Le 6/12 des portes tenait en partie à des bandes posées par construction ;
bandes q05–q95 apprises honnêtement sur A : candidat correct 0/66,
abstention 66/66, témoins 12/12 abstention, aucun faux candidat. Votes
repensés (rang nul C7/C8 + accord 2 classes) : correct 29/54, faux régime
12/54, barre manquée, non intégré. C3 médiane ne réagit proprement que sur
Ising (AUC 0,824), champs contradictoires ailleurs ; InformationD1 bat la
médiane C3 (0,703 contre 0,505) sans la remplacer (inversé Kuramoto 0,309).
Aucun verdict de régime n'est produit : `verdict_regime = None` partout.
Sources : `RAPPORT_TROIS_VERROUS.md`, `RAPPORT_REPARATIONS.md`,
`RAPPORT_DEV9_2.md`, `RAPPORT_DEV22.md`.

### 4.5 Estimateurs — discriminent, ne battent pas les baselines simples
Lot C S82, 1 078 batteries : contrastes gelés saturés (14–25 champs sur 35
à AUC parfaite par contraste), familles à peine cohérentes (|rho| intra
0,296 contre inter 0,220), 18 doublons |rho| ≥ 0,90 dont Katz ↔ lag-1
−0,995, disponibilité CorrelationD2 20 % et SpectralDimension 18 % sur
séries scalaires, bruit d'observation qui tue le signal (8,8 % médian à
bruit 2), cadence fragile (invariance décimée ×4 : 7/37), contradictions de
signe micro/méso/macro 0,30–0,54. Validation réservée : **au-delà des
baselines simples 0/111 paires** ; localisation Tc erreur médiane
estimateurs 0,19–0,23 contre 0,06 pour l'écart-type. Pousser plus loin :
fenêtre adaptative jamais adaptée (plancher partout), localisation des
transitions connues moins bonne que l'observable physique, lecteur spectral
qui comprime la dimension ; seul gain : multi-couplages à deux références
retrouvées. Sources : `RAPPORT_LOT_C_ESTIMATEURS.md`, `RAPPORT_S82.md`,
`RAPPORT_POUSSER_LOIN.md`.

### 4.6 Seuils de rampe Ising — biais de définition, pas de précision physique
Scan extrapolé vitesse zéro 2,223, biais −0,046, Tc = 2,269 hors IC ;
centre de plateau 2,234 (biais −0,035) ; pic de susceptibilité 2,308 ;
Binder équilibre 2,263–2,268 contenant Tc : le générateur est correct, le
biais est dans la définition du seuil du scan. Grille raffinée : résolution
locale tenue, écart à Tc aggravé (+0,066 contre +0,056). Dev17/18/19 :
sélection agnostique des sondes non tenue en stochastique. Sources :
`RAPPORT_FINAL_PRIVE.md`, `RAPPORT_DEV2.md`, `RAPPORT_ANTI_BORD.md`,
`RAPPORT_DEV17.md` à `RAPPORT_DEV19.md`.

### 4.7 Deux échecs de signalement de la calibration (lot B)
(1) Extrapolation d_c = 8 hors plage D déclarée 2–5 : sort VALIDEE avec
IC95 de largeur 0,127 < 0,5 gelé — valeur juste (7,9999), signalement gelé
non tenu. (2) Distorsion d'échelle indépendante de D (NL2) : sort
TENUE/VALIDEE avec d_c apparent biaisé de −0,368 (3,632 contre 4 vrai),
IC95 excluant la vérité, aucun garde-fou ne le voit. « Validée » veut donc
dire stabilité dans la construction déclarée, pas vérité du mécanisme.
Couverture IC95 9/12, manqués = mal spécifiés. Source :
`RAPPORT_LOT_B_CALIBRATION.md`.

### 4.8 C8, cassure petite taille, rang causal nouveau domaine
C8 IAAFT seul : critère général 0,15 manqué deux fois (0,143 puis 0,133),
définition de travail restreinte C5/C6, séparation générale non démontrée.
Cassure : aucune version ne tient fausses ≤ 5 % **et** puissance ≥ 80 % en
bruit corrélé à n = 178. Rang causal : médiane AUC 0,561 sur
hydrologie/niveau marin/géomagnétique/sismique contre 0,765 avant, C4
effondré, référence passée non échangeable sous dérive décennale. Sources :
`RAPPORT_C8_IAAFT.md`, `RAPPORT_C8_SUITE.md`, `RAPPORT_DEV7.md`,
`RAPPORT_DEV22.md`.

### 4.9 Gouvernance : fuites trouvées par audit, corrigées, retestées
Audit externe du propre 2.0.0 : `--output` égal à `--input` écrasait
l'entrée avec code 0, télémétrie pouvant s'ajouter à l'entrée, seuil masqué
anti-bord encore lisible dans le même JSON, arguments dupliqués acceptés en
silence. Corrigé en 2.1.0, testé 12/12, masquage réel vérifié sur données
réelles (60 blocs masqués, 486 valeurs passées à `null`). Deux audits
d'autre IA sur l'archive retestés avant correction (contrat exhaustif des
18 routes, abréviations refusées, permutation sans IID déclarée bloquée).
Rotation/ablation automatique : refusée (étiquette sigmoïde échouée 6/6,
porteurs fantômes 3/6) ; 139/158 options dormantes inventoriées, jamais
auto-déclaration. Sources : `RAPPORT_AUDIT_PROPRE.md`,
`RAPPORT_FUITES_CANDIDATES.md`, `RAPPORT_GOUVERNANCE.md`,
`RAPPORT_SECTION37.md`, `RAPPORT_FIGURES_AUTO.md`,
`RAPPORT_EQUIVALENCE_REEL_V21.md`.

## 5. Ce qui reste ouvert

1. **Lecteur géométrique monotone confirmé** au primaire gelé, sur familles
   et graines réservées, avant tout pont réel — trois candidats ont échoué
   leur porte (Levina-Bickel multivarié 0/3, rang PCA 5/8, détrendé 4/10).
2. **Votes repensés** branchés à cascade/Holm/anti-bord/protection sous
   nouveau gel (la règle rang-nul est partielle : 29/54, faux 12/54).
3. **Mécanisme déclaré non trivial tenu sur réel**, tolérances resserrées
   gelées d'avance, garde sur |s| de calibration ; axe D plus riche ou
   observables à mécanisme déclaré pour les multi-références réelles.
4. **Signalement d'extrapolation et de distorsion d'échelle** dans la
   calibration (les deux échecs du §4.7), sous protocole gelé.
5. **Prédiction** : aucun chemin démontré ; les pistes nommées
   (standardisation intra-famille, signe par famille, événement sur
   résidus) exigent chacune un nouveau gel et des graines neuves. Le rang
   reste le produit, avec sa limite de domaine nouveau nommée.
6. **C3** : champs à re-trier (InformationD1 candidat post-hoc, à geler
   avant test) ; **C8** : séparation générale toujours non démontrée.
7. **Décision de dépôt** : rien n'est publié. Si Zackary décide un dépôt,
   le standard déjà convenu s'applique — dépôt structuré complet
   (README FR/EN, rapport, protocole, provenance, données, résultats,
   figures, code), manifeste SHA-256, archive zip en Release, retest avant
   publication, et seulement sur son mot. Ce bilan ne préjuge pas de cette
   décision ; il constate que le contenu honnête d'un tel dépôt serait
   « instrument gardé + calibration séparée tenue + référence 4 / T_log /
   régime / prédiction non démontrés », échecs inclus au même niveau.

## 6. Provenance

- **Nature des lignes.** Trois natures, jamais confondues dans les rapports :
  (a) échantillons hypothétiques simulés maison (formules, graines et
  protocoles gelés hachés dans chaque checkpoint ; vérités connues par
  construction) ; (b) réanalyse et mesures instrumentales/publiées réelles
  (ERA5 ECMWF/Copernicus via Open-Meteo, CC BY 4.0 ; CO2 NOAA GML Mauna Loa ;
  solaire WDC-SILSO ; finance FRED DGS10 ; hydrologie USGS ; provenance
  complète et hachages dans `checkpoints/reel_tlog/donnees/PROVENANCE.md`,
  npz ERA5 `e91ee64d…`) ; (c) PDAC descriptif seulement, aucune conclusion
  clinique, le seuil n'ayant pas séparé de réponse thérapeutique. Aucun mot
  humain n'est présenté comme mesure.
- **Production des valeurs.** Protocoles écrits et hachés (SHA-256) avant
  les runs de chaque campagne ; calibration sur bloc/jeu A, évaluation sur
  bloc/jeu B jamais vu ; vérités terrain en jugement post-hoc seulement ;
  aucun réglage après lecture recyclé ; incidents d'interface avant
  résultats consignés dans les rapports concernés (pont D2, lecteur
  géométrique, détrendage) sans changement de seuil ni de critère.
- **Hachages de référence.** Original V3.2.4 `f89401dc…70464` ; archive
  section 37 `a17b6068…b02b2f` (27 445 lignes) ; propre courant 2.10.0
  `9e542869…465c2` (15 743 lignes, revérifié par hachage direct à la
  rédaction de ce bilan) ; théorie C1–C8 `60717262…f03809` embarquée
  verbatim. Manifestes SHA-256 par checkpoint, vérifiés dans les rapports.
- **Ce qui manque.** Aucune validation clinique, financière ou climatique ;
  aucun humain testé sur les figures ; pas d'oracle externe pour la survie ;
  segments réels d'un même domaine non indépendants au sens fort ; années
  ERA5 non indépendantes, réanalyse et non mesure de station directe ;
  fenêtres chevauchantes dans les AUC de rang (descriptives) ; multiplicités
  de runs parfois non corrigées, nommées dans les rapports. Ce bilan est
  une synthèse de rapports, pas une ré-exécution : les chiffres sont ceux
  des rapports cités, revérifiés par lecture croisée pour les clés
  (monolithe 2.10.0, portes, calibration, pont, prédiction, référence 4).

## 7. Glossaire

- **Ancre** : lecture d'une classe C1–C8 sur une série, rapportée seule,
  jamais moyennée aux autres classes.
- **Anti-bord** : garde qui masque un seuil trop proche du bord des données
  (`BORD_NON_EVALUABLE`) au lieu de le rapporter comme un seuil.
- **AUC** : qualité de classement entre deux groupes ; 0,5 = hasard, 1 =
  séparation parfaite. Un AUC de rang n'est pas une alarme.
- **Bloc A / bloc B** : partie des données pour apprendre (calibration) /
  partie jamais vue pour vérifier. Mélanger les deux = fuite, refusée.
- **Candidat** : sortie d'une porte opt-in (« transition candidate ») ;
  ce n'est pas un régime démontré.
- **Cassure** : changement de pente le long de l'axe, testé contre une
  pente de référence lisse et des nuls ; distinct du lien et du régime.
- **d_c / R** : référence de dimension apprise par calibration (dimension
  où la tension s'annule) ; suit le mécanisme, ne vaut 4 que si les données
  l'apprennent.
- **D dynamique** : dimension d'une trajectoire retrouvée par inversion de
  la calibration ; distincte de la dimension géométrique d'un nuage.
- **Garde *m*** : refus des lectures de dimension quand l'estimateur suit
  la dimension de reconstruction *m* — artefact, pas mesure.
- **IAAFT (C8)** : nul qui préserve distribution exacte et amplitudes
  spectrales ; qualifie différemment surtout C5/C6, séparation générale non
  démontrée.
- **Nul (C7)** : série de référence sans la structure testée (blanc,
  permutation si échangeabilité IID déclarée, fBm, blocs, résidus) ; le rang
  contre nul qualifie, il ne verdict pas.
- **Pont géométrie–flot** : hypothèse Delta = c·(d_est − d_c) reliant
  dimension géométrique et flot d'échelle ; tenue en simulé S82, échouée
  sur réel, non intégrée.
- **Porte** : ensemble de critères gelés (nuls Holm, accord d'ancres,
  stabilité, anti-bord…) qu'un candidat doit tous passer ; une porte fermée
  produit une abstention nommée, pas un silence.
- **Qualification** : contrôle d'entrée unique, avant toute mesure ; non
  qualifié = aucun instrument calculé, code retour 2.
- **Rang** : percentile d'une période contre une référence (passé causal ou
  autre domaine) ; produit descriptif, alarme toujours `None`.
- **T_log** : tension s·(D−R)·ln b sous conditions déclarées ou calibration
  externe ; sans conditions, refus nommé et aucune valeur. Loi générale non
  démontrée.
- **Zone d'instabilité** : intervalle multi-fenêtres autour d'un seuil ;
  le point ne se rapporte jamais seul.

## 8. Limites de ce bilan

Synthèse rédigée à partir des rapports présents dans le dossier au moment
de l'écriture (67 `RAPPORT_*.md` + `BILAN_2026-12-27.md`) ; les rapports de
checkpoint détaillés (`checkpoints/*/RAPPORT*.md`) n'ont été lus qu'à
travers leurs rapports de synthèse cités. Aucun run n'a été relancé pour ce
bilan, aucun chiffre n'a été recalculé, sauf les hachages des deux
monolithes revérifiés directement. Si un rapport postérieur contredit un
chiffre ici, le rapport postérieur fait foi et ce brouillon doit être
corrigé avant tout usage. Rien n'est publié ; la décision de dépôt, son
contenu et son moment appartiennent à Zackary.

## 9. Fichiers sources cités

Dossier : `~/workspace/tlog-prive-niveau-superieur/`

- Cadre et 27 déc. : `BILAN_2026-12-27.md`, `RAPPORT_FINAL_PRIVE.md`,
  `RAPPORT_DEV2.md`, `RAPPORT_DEV3_BRASB.md`, `RAPPORT_DEV6_C5.md`,
  `RAPPORT_DEV7.md`, `RAPPORT_DEV8.md`, `RAPPORT_DEV9.md`,
  `RAPPORT_DEV9_2.md`, `RAPPORT_C8_IAAFT.md`, `RAPPORT_C8_SUITE.md`,
  `RAPPORT_AUDIT_F3.md`, `RAPPORT_REORG_C1C5.md`,
  `RAPPORT_REFACTOR_PROFOND.md`, `RAPPORT_MONOLITHE_C1C7.md`,
  `RAPPORT_PIPELINE_V62.md`, `RAPPORT_INTEGRATION_V62.md`,
  `RAPPORT_HYBRIDE.md`, `RAPPORT_MONO_FEATURE.md`, `RAPPORT_RANG.md`,
  `RAPPORT_RANG_CLASSES.md`, `RAPPORT_ANTI_BORD.md`,
  `RAPPORT_GOUVERNANCE.md`, `RAPPORT_SECTION37.md`.
- Prédiction et transfert : `RAPPORT_DEV10.md` à `RAPPORT_DEV20.md`.
- Réel, aiguillage, zone/pas : `RAPPORT_DEV21.md`, `RAPPORT_DEV22.md`,
  `RAPPORT_ZONE_PAS.md`, `RAPPORT_REEL_TLOG.md`, `RAPPORT_REEL_SURVIE.md`.
- Monolithe propre et gouvernance : `RAPPORT_MONOLITHE_PROPRE.md`,
  `RAPPORT_MODULES.md`, `RAPPORT_REECRITURE.md`, `RAPPORT_AUDIT_PROPRE.md`,
  `RAPPORT_FUITES_CANDIDATES.md`, `RAPPORT_V325.md`,
  `RAPPORT_EQUIVALENCE_REEL.md`, `RAPPORT_EQUIVALENCE_REEL_V21.md`,
  `RAPPORT_CASCADE_NULLS.md`, `RAPPORT_FIGURES_AUTO.md`.
- Portes et réparations : `RAPPORT_PORTES_SYSTEMES.md`,
  `RAPPORT_TROIS_VERROUS.md`, `RAPPORT_REPARATIONS.md`.
- Conditions, calibration, statut : `RAPPORT_CONDITIONS_TLOG.md`,
  `RAPPORT_SURVIE.md`, `RAPPORT_CALIBRATION_D.md`,
  `RAPPORT_STATUT_CALIBRATION_B.md`, `RAPPORT_D_MULTIVARIE_STATUT.md`.
- S82 et ponts : `RAPPORT_S82.md`, `RAPPORT_LOT_B_CALIBRATION.md`,
  `RAPPORT_LOT_C_ESTIMATEURS.md`, `RAPPORT_PONT_DEST_FLOT.md`,
  `RAPPORT_PONT_D2_REEL.md`, `RAPPORT_POUSSER_LOIN.md`,
  `RAPPORT_LECTEUR_GEOMETRIQUE.md`, `RAPPORT_DETRENDAGE_RANG.md`.
- Multi-références : `RAPPORT_MULTI_REFERENCES.md`,
  `RAPPORT_MULTI_D_LARGE.md`.
- Livrable : `monolith/TLog_Universel_Propre.py` (2.10.0, 15 743 lignes,
  `9e542869…465c2`), `monolith/TLog_Private_Next_Monolith.py` (archive,
  `a17b6068…b02b2f`), source modulaire `modules_propre/`.
