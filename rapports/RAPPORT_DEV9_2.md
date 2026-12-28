# Dev9 chantier 2 — C3/C4 en profondeur : balayages fins des points critiques (27 décembre 2026)

Privé, rien publié. Protocole `PROTOCOLE_DEV9.md` point 2 (go Zackary 14 h 05).
Design gelé avant tout run : `checkpoints/dev9/2_c3c4/DESIGN_GELE_DEV9_2.md`
(SHA-256 `71011e00…d5f6`), script externe `dev9_2_c3c4.py` (`21fdb4ec…57f7`),
résultats `resultats_dev9_2.json` (`3dad2dd8…fd55`), courbes médianes
`courbes_medianes.csv` (`05d729ad…db73`), 429 checkpoints série (json+npz)
dans `checkpoints/dev9/2_c3c4/series/`, durée 468,6 s, audit indépendant des
AUC depuis les checkpoints : écart max 0.
Lecture seule : copie privée jamais importée ni modifiée par ce chantier
(hash lu au début `f7d86e2f…`, à la fin `c9e5be80…` : elle bouge sous l'autre
chantier, comme annoncé) ; batterie C3 = les 5 fonctions de l'original stable
`f89401dc…` (inchangé début/fin), exactement les appels de
`_v25_legacy_battery` pour ces champs. Contexte dev8 : C3 AUC 0,538 non tenue,
C4 0,648 non concluant, corrélation C3/C4 −0,02.

## En simple

On a balayé finement autour de quatre points critiques connus (Ising Tc,
Kuramoto Kc, branchement m=1, logistique r∞), 13 points par balayage,
plusieurs tailles, et regardé qui réagit près du critique : la géométrie C3,
le ralentissement C4 (tau), ou leur désaccord. Réponse courte : **C4 réagit
là où l'observable est stationnaire et ralentit vraiment (Ising parfaitement,
Kuramoto partiellement et décalé, branchement du côté sous-critique
seulement, logistique pas du tout). C3 en médiane ne réagit proprement que
sur Ising ; ailleurs elle est partielle, inversée ou muette, et ce sont ses
champs qui se contredisent** (InformationD1 réagit sur Ising et branchement,
TwoNN et VisibilityGraph sont souvent inversés, CorrelationD2 presque
toujours invalide). Le désaccord C3/C4 ne signale pas la proximité du
critique : il signale l'asymétrie des régimes et les changements de
composition de la médiane C3. Aucune moyenne entre classes, référence 4 et
T_log non testés ici.

## Directions figées avant runs (design gelé, jamais retournées)

Par famille×taille, puis médiane sur les tailles : C3 (médiane des d des
5 champs ancienne C2) et C4 principal (log tau_int, formule dev8 ; lag1 et
log variance secondaires) doivent être **plus hauts près du critique que
loin** (proche = critique ±1 pas de grille, loin = 2 points extrêmes par
côté), croître quand la distance normalisée |log(param/critique)|
(logistique |r−r∞|) décroît (Spearman > 0), et culminer au critique ±1 pas.
« Réagit » = AUC proche/loin médiane ≥ 0,70, Spearman médian ≥ 0,30, pic
médian ≤ 1 pas ; « partiel » si AUC ≥ 0,60 ou Spearman ≥ 0,30 sans les
trois ; « inversé » si AUC < 0,45. Désaccord (secondaire) : hypothèse figée
|D| plus grand près que loin, D = z robuste(C3) − z robuste(C4) dans
famille×taille. Échecs attendus nommés d'avance mais comptés comme échecs :
rampe surcritique du branchement, tau plancher et lag1 négatif logistiques.
Séries : recettes dev7B/dev8, n=2000, 3 graines appariées le long du
balayage (6 x0 logistique), graines `2027122900 + famille_id*100000 +
taille_idx*1000 + i*17`, observables m(t) Ising L∈{16,32,48} T=Tc±Δ,
R(t) Kuramoto N∈{45,90,180} K=Kc×facteur, log1p(Z) branchement
Z0∈{10,50,200} m∈[0,70 ; 1,35], x(t) logistique r=r∞±Δ (grilles complètes
dans le design). IC95 AUC : bootstrap par série stratifié, 2000 tirages,
graine 20271229 (optimiste, graines appariées : nommé).

## Verdicts par famille (lecture gelée)

| famille | score | verdict | AUC méd. [IC95] | Spearman dist. | pic (pas) | AUC sous / sur |
|---|---|---|---|---|---|---|
| Ising | C3 médiane | **réagit** | 0,824 [0,694 ; 0,972] | 0,450 | 1 | 0,917 / 0,750 |
| Ising | C4 log tau | **réagit** | 1,000 [1,000 ; 1,000] | 0,798 | 1 | 1,000 / 1,000 |
| Ising | C4 lag1 | réagit | 1,000 | 0,745 | 1 | 1,000 / 1,000 |
| Ising | \|désaccord\| | ne réagit pas | 0,509 [0,324 ; 0,731] | −0,013 | 1 | 0,583 / 0,667 |
| Kuramoto | C3 médiane | partiel | 0,602 [0,370 ; 0,750] | 0,206 | 3 | 0,750 / 0,500 |
| Kuramoto | C4 log tau | partiel | 0,731 [0,509 ; 0,907] | 0,221 | 3 | 0,722 / 0,833 |
| Kuramoto | C4 lag1 | partiel | 0,852 [0,722 ; 0,991] | 0,405 | 2 | 0,889 / 1,000 |
| Kuramoto | \|désaccord\| | ne réagit pas | 0,491 [0,259 ; 0,648] | 0,033 | 4 | 0,639 / 0,083 |
| Branchement | C3 médiane | **inversé** | 0,444 [0,278 ; 0,667] | −0,088 | 6 (bord m=0,70) | 0,000 / 0,833 |
| Branchement | C4 log tau | partiel | 0,667 [0,481 ; 0,815] | 0,467 | 1 | **1,000 / 0,500** |
| Branchement | C4 lag1 | ne réagit pas | 0,500 | 0,146 | 6 | 1,000 / 0,000 |
| Branchement | \|désaccord\| | **inversé** | 0,222 [0,093 ; 0,408] | −0,488 | 6 | 0,000 / 0,167 |
| Logistique | C3 médiane | ne réagit pas | 0,519 [0,319 ; 0,708] | 0,048 | 4 (r=3,50) | 0,556 / 0,500 |
| Logistique | C4 log tau | ne réagit pas | 0,500 (tau=0,5 constant) | — | — | 0,500 / 0,500 |
| Logistique | C4 lag1 | ne réagit pas | 0,500 | 0,094 | 6 | 1,000 / 0,000 |
| Logistique | \|désaccord\| | partiel* | 0,701 [0,532 ; 0,852] | 0,208 | 4 | 0,611 / 0,826 |

\* Logistique : tau constant ⇒ z(C4)=0, D = z(C3) seul ; ce « partiel » est
un artefact de construction, pas un désaccord mesuré.

Par taille, l'essentiel : Ising C3 AUC 0,880/0,824/0,806 (L16/32/48, pic
T=2,229/2,269/2,229), C4 AUC 1,000 partout mais pic tau à T=2,119 (L16,
retournements d'aimantation, tau médian 300) contre 2,309 (L32/48, +1 pas) ;
contraste log tau proche−loin décroissant avec L (3,68/2,72/2,06), pas
d'aiguisage C3 avec la taille (contrastes 0,18/0,16/0,20). Kuramoto C3 AUC
0,657/0,602/**0,398** (N45/90/180 : se dégrade avec N), C4 log tau
0,370/0,907/0,731 (N45 inversé, tau médian 279 au bord K=2,71 ; pic tau
K=1,548 à N90, K=1,389 à N180, donc décalé sous Kc), lag1 AUC
0,796/0,981/0,852 mais valeurs toutes entre 0,996 et 0,999 (contraste
0,001–0,002 : R(t) est lisse à dt=0,05, lag1 sature). Branchement : Z0 sans
effet visible, comme nommé d'avance (C3 AUC 0,444/0,444/0,546, C4
0,556/0,722/0,667) ; tau monte de ~2,6–3,0 (m=0,70) à 148–283 (m=1) puis
plafonne à 316 au-dessus (fenêtre d'autocorrélation saturée, rampe).
Logistique : C3 médiane culmine à r=3,50 (3,07), vaut 1,44 à r∞ et ~0,9
au-dessus ; lag1 passe de −1,000 (r=3,2) à −0,911 (r∞) à −0,498 (r=3,9) :
monotone en r, pas en distance à r∞.

## Les champs C3 se contredisent (AUC médiane tailles, pic en pas)

| champ | Ising | Kuramoto | Branchement | Logistique |
|---|---|---|---|---|
| InformationD1 | **1,000 réagit** (pic 1) | 0,648 partiel (pic 4) | **0,806 réagit** (pic 0, m=1 exact) | 0,500 |
| FisherInfo | 0,833 partiel (pic 2) | 0,694 partiel (pic 2) | 0,500 (sous 0 / sur 1) | 0,500 (sous 0 / sur 1) |
| VisibilityGraph | 0,472 | 0,694 partiel (pic 3) | **0,083 inversé** | 0,854 partiel (pic 4, r=3,50) |
| TwoNN | **0,130 inversé** | 0,926 partiel (pic 2, sous 0,333 / sur 1) | **0,000 inversé** | 0,382 inversé |
| CorrelationD2 | 0,000 inversé, valide 14/117 | valide 17/117 seulement | valide 2/117 | 0,000 inversé, valide ≥r∞ seulement |

La médiane C3 mélange donc des champs de signes opposés, et sa **composition
change le long du balayage** : TwoNN valide 9/9 sous m≤1 puis 0/9 au-dessus
(branchement, d'où le plateau C3=1,19 en rampe et le pic au bord m=0,70 où
la médiane vaut ~3,2), validité TwoNN croissante avec K (Kuramoto, valeurs
~23–26 près de Kc quand valide), CorrelationD2/TwoNN qui n'apparaissent
qu'à partir de r∞ (logistique). Une partie des « réactions » de la médiane
est un effet de composition, pas de géométrie. InformationD1 est le seul
champ qui réagit proprement sur deux familles (Ising, branchement) ; le
choisir après coup serait du post-hoc : piste descriptive à geler avant un
nouveau test, pas un verdict.

## Désaccord C3/C4 : pas un signal de proximité

L'hypothèse figée |D| plus grand près du critique est rejetée sur 3 familles
sur 4 (AUC 0,509 Ising, 0,491 Kuramoto, 0,222 inversé branchement ; le
0,701 logistique est l'artefact tau constant ci-dessus). En revanche le
désaccord décrit l'asymétrie des régimes : corrélation Spearman C3–C4 par
balayage de −0,81/−0,76/−0,77 (branchement : C3 haut et tau bas loin sous
le critique, l'inverse au-dessus), +0,09/+0,49/+0,39 (Ising L16/32/48),
−0,03/+0,04/−0,11 (Kuramoto, quasi indépendantes comme en dev8),
indéfinie logistique (tau constant). Le −0,02 global de dev8 mélangeait
donc des signes opposés selon la famille. C3 et C4 restent deux lectures
distinctes ; leur désaccord qualifie le côté et la composition, il ne
localise pas le point critique sur ce banc.

## Ce que ça change par rapport à dev8

Dev8 comparait critique contre deux témoins lointains ; le balayage fin
montre où ça réagit : C4 tau est un vrai lecteur de ralentissement du côté
sous-critique (AUC sous : Ising 1,000, branchement 1,000, Kuramoto 0,722)
et au-dessus seulement quand l'état reste stationnaire (Ising 1,000,
Kuramoto 0,833, branchement 0,500 rampe, logistique 0,000 lag1). C3
médiane réagit sur Ising (0,824, cohérent avec le 1,000 dev8 sur cette
famille) mais pas ailleurs ; son échec dev8 (0,538) n'était pas un défaut
de témoins, c'est la médiane de champs contradictoires à composition
variable. Kuramoto reste le cas limite : réaction C4 réelle mais décalée
sous Kc et instable en taille (N45 inversé), C3 qui se dégrade à N180.

## Limites

3 graines par point (6 logistique), graines appariées le long du balayage :
IC bootstrap optimistes, pas de bootstrap cluster. Observable scalaire
unique par famille (m, R, log1p Z, x) : les verdicts portent sur ces
observables, pas sur les systèmes entiers. Tau plafonne (fenêtre 500 :
316 branchement surcritique, 300 Ising L16) et plancher logistique (0,5
partout). Kc théorique N infini appliqué à N fini ; branchement
surcritique = rampe non stationnaire, Z0 n'est pas une vraie taille après
burn ; logistique : accumulation ≠ ralentissement critique, fenêtres
périodiques au-dessus, pic C3 à r=3,50 hors critique. CorrelationD2
majoritairement invalide ; composition de la médiane C3 variable le long
des balayages (effet mesuré ci-dessus). Étiquettes par construction.
Référence 4, T_log et verdict de régime : non testés, rien démontré de plus.
Suites possibles sur le mot de Zackary seulement : geler un candidat C3
restreint (InformationD1 seul, ou médiane à composition fixe) et le tester
sur graines neuves ; observable branchement stationnaire (incréments) ;
garde de composition/validité dans la lecture C3.
