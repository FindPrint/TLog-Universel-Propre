# Protocole gelé — réparation 2, votes d'ancres repensés
## 28 déc. 2026, ~09 h 55 EST (mandat Zackary), privé, rien publié

Écrit et haché (`PROTOCOLE_GELE.sha256`) AVANT toute génération A ou B
et avant tout résultat. Aucun réglage après lecture B : ni graine, ni
seuil de rang, ni marge, ni critère. Bug mécanique nommé avant
génération B : correction avec mention ; après génération B, toute
correction invalide la comparaison silencieuse et doit être dite.

Monolithe propre 2.3.0 NON modifié, lu seulement via `ancres_c1_c8` :
`monolith/TLog_Universel_Propre.py`, SHA-256
`3d541225e7f79b150254e14d0223440c55221939d2e3508c5aaf49300feab5b6`,
11 116 lignes, vérifié avant/après. Un candidat de vote n'est ni un
candidat de porte (cascade/Holm/anti-bord/garde m hors périmètre ici)
ni un régime démontré ; référence 4, T_log et prédiction hors sujet.

## Précédent et hypothèse de réparation
Verrou 2 (`checkpoints/trois_verrous/2_calibration/RAPPORT.md`) :
bandes q05–q95 honnêtes des trois régimes recouvrantes, 1 vote médian,
3 exigés, candidat correct 0/66, abstention 66/66, témoins 12/12.
Cause mesurée : le chevauchement fait taire les ancres, pas l'absence
de meneur (meneur B saturation 17/22). Réparation testée ici, deux
changements gelés ensemble : (1) qualification par rang contre nul
C7/C8 — une classe ne vote que si ses champs sont extrêmes contre son
nul de référence, au lieu d'exiger une bande exclusive ; (2) accord de
2 classes indépendantes au lieu de 3 votes de bandes, direction par
plus proche médiane A standardisée avec marge. Comparateur gelé :
ancienne règle 3 votes de bandes, recalculée sur les mêmes A/B.

## Systèmes, régimes, étiquettes
Mêmes 6 familles, fenêtres, flux et mesures indépendantes d'étiquette
que le verrou 2 : `scripts/generateurs.py` et `scripts/mesures.py`
repris verbatim (SHA identiques au verrou 2, ci-dessous). Régimes
saturation/transition/surge par construction, étiquette vérifiée par
profil de pente indépendant du monolithe ; A non confirmée exclue de
la calibration et comptée, jamais ré-étiquetée ; B non confirmée
gardée aux comptes principaux, signalée, comptes secondaires sur
confirmées rapportés. Témoins négatifs B : blanc, AR1 φ=0,9, sinus,
Ising stationnaire T=3,50, 3 graines chacun (12).
Plan (`scripts/plan.py`) : A 63 (21/régime : Ising L9/L12 ×2, TFIM
L7/L9/L11, Kuramoto N50/N80 ×2, branchement 72/144 ×2, logistique
20 ×2 + 40, générique ×3), graines 310000+. B 66 (18/régime : Ising
L16/L26 ×2, TFIM L12, Kuramoto N90/N130 ×2, branchement 112/192 ×2,
logistique 28 ×2 + 56, générique ×2 ; + 12 témoins), graines 410000+,
témoins 420000+, identifiants neutres B001–B066. Graines et tailles
disjointes du verrou 2 (A 110000+/B 210000+) et du précédent (101–213) ;
TFIM déterministe, taille neuve = série neuve. Vérités externes
(Tc, hc, Kc…) post-hoc seulement, jamais dans les votes.

## Ancres et rangs (monolithe, réglages gelés)
`ancres_c1_c8(x, n_null=9, seed=20261229, nulls=["permutation",
"iaaft"])` sur le flux principal déclaré. Permutation = C7, référence
C1–C4 ; IAAFT = C8 seul, référence C5–C6 (séparation C7/C8 non
démontrée le 27 déc., nommée). Rang d'une classe = percentile médian
de ses champs contre son nul de référence (percentiles du monolithe,
aucun recalcul maison). n_null=9 gelé pour coût mesuré avant gel
(~25 s/série n=200, série jetable graine 999, valeurs jetées) :
résolution de rang 1/9, limite nommée d'avance.

## Calibration A seulement, avant génération B
`scripts/calibration.py`, écrite et hachée avant B : par classe C1–C6,
médiane de tension par régime (A confirmées), échelle = IQR poolé A
confirmées tous régimes (plancher 0,05), bandes [q05, q95] élargies
5 % + 0,01/côté (règle verrou 2, pas de bande si < 80 % finies ou
n < 5). Descriptif rangs A rapporté, jamais utilisé par les règles.

## Règles de vote gelées (`scripts/votes.py`)
NOUVELLE : classe qualifiée si tension finie, rang extrême
(≤ 1/9 ou ≥ 8/9) et marge d1 ≤ 0,75·d2, d_r = |T − médiane_r|/échelle ;
vote = régime de d minimal. Candidat si ≥ 2 votes qualifiés
concordants, vainqueur strictement devant le deuxième, part du
vainqueur ≥ 2/3 des votes qualifiés, et au moins un vote concordant
de C1–C4 (C5+C6 seuls partagent la référence C8 : non indépendants au
sens gelé). Sinon abstention motivée, raisons comptées.
ANCIENNE (comparateur, partie ancres du verrou 2 seulement) : classe
vote si tension dans exactement une bande ; candidat si ≥ 3 votes,
vainqueur unique, accord ≥ 0,6. Sans cascade/Holm/anti-bord/garde m :
les comptes ne sont pas comparables au 0/66 de porte du verrou 2,
seulement entre règles sur ce B-ci.

## Critères candidat correct / faux positifs, verdict gelé
Correct = candidat = étiquette de régime ; faux régime = candidat ≠
étiquette ; FP témoin = tout candidat sur témoin négatif. Comptes par
régime et système, IC95 Wilson, A descriptif en échantillon seulement.
Précision calculée avant : n=54 régimes, 27/54 → IC [0,373 ; 0,627] ;
témoins n=12, 0/12 FP → [0 ; 0,243], 2/12 → [0,047 ; 0,448].
Verdict sur B principal, barres gelées :
- SUCCES_REPARATION si correct nouvelle ≥ 50 % des 54, correct
  nouvelle > correct ancienne, FP témoins ≤ 2/12, faux régime ≤
  correct/3.
- PARTIEL si correct nouvelle > correct ancienne et FP ≤ 2/12, autres
  barres manquées.
- ECHEC sinon (y compris FP > 2/12 quel que soit le correct).
Multiplicité : une seule comparaison de règles gelée, pas de recherche
de variante après B. Aucune conclusion clinique/financière/climatique.

## Code gelé par ce protocole (SHA-256)
- scripts/plan.py `5b89f7e175da24ed20117d7966391c2f9005995648ae77e79a92bfbc1dd5b3f6`
- scripts/generateurs.py `2aac11303999802bd0ec71b6646632e656226d7363fedbadac14e36c70b6b2ca` (verbatim verrou 2)
- scripts/mesures.py `583ff587e2ca2c4e4a9ab916fa92ae968a0211d61f2b347a0c05c65742ffc29f` (verbatim verrou 2)
- scripts/gen.py `34e8747e4317b0897f415a7456d4faee837c8e42def055372a065ce839db234e`
- scripts/ancres.py `195ad5127704c518b4e721df73851680b25346b0ec30b5539fe004b6c5bae9d5`
- scripts/votes.py `5a066f39ef62e9439132854c8a60be569766a4607bf95e691739c6b79a2734d4`
- scripts/calibration.py `91a8a39caa5b8a55f6354168d400797711596c6e6b69641d74fcd0c668b911e1`
- scripts/evaluation.py `7f05111ac4ebe011046a5f3f90ab5214517018468e260391c49fd92105aa21bc`
- scripts/manifeste.py `524e7f6e5b79993db0a1ac925089d6fe63c02d4f4a814b7403452ecbf778d7ca`
Test mécanique avant gel : comptes du plan, graines disjointes,
logique de vote sur dictionnaires synthétiques (candidat, rang dans le
nul, égalité 2/2/2, marge équidistante), chronométrage ancres série
jetable ; aucune donnée A/B générée ni lue. Provenance : 100 %
synthétique maison, générateurs/graines/plans dans ce checkpoint.
