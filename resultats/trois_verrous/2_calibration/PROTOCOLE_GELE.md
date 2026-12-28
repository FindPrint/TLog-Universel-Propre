# Protocole gelé — verrou 2, calibration élargie et test B neuf
## 28 déc. 2026, 09 h 27 EST (go Zackary), privé, rien publié

Écrit et haché (`PROTOCOLE_GELE.sha256`) AVANT toute génération A ou B
et avant tout résultat B. Aucun réglage après lecture B : ni fenêtre,
ni graine, ni bande, ni critère. Un bug mécanique nommé avant génération
peut être corrigé avec mention au rapport ; après génération B, toute
correction impose de le dire et invalide la comparaison silencieuse.

Monolithe propre 2.3.0 inchangé, route opt-in `--evaluate-gates`
seulement : `monolith/TLog_Universel_Propre.py`,
SHA-256 `3d541225e7f79b150254e14d0223440c55221939d2e3508c5aaf49300feab5b6`,
11 116 lignes. Un candidat de porte n'est pas un régime démontré.

## Précédent et ce qui change, nommé d'avance
Précédent `checkpoints/portes_systemes/` + `RAPPORT_PORTES_SYSTEMES.md` :
calibration A petite (7 balayages transition), bandes saturation/surge
posées dessous/dessus par construction, graines uniques par taille,
candidat transition 6/12 B, abstention témoins 4/4, prédiction
supérieure 0/16, T_log 0/16.
Verrou 2 : (1) A élargi à 99 séries, 3 régimes appris chacun sur des
exemples A, graines multiples par taille/système ; (2) bandes
saturation/transition/surge toutes dérivées de A (q05–q95 élargies),
chevauchement = abstention d'ancre ; (3) classes C1–C6 toutes
candidates, aucune exclusion après coup (précédent : C1/C5 écartées) ;
(4) B neuf 78 séries, graines et tailles disjointes de A et du
précédent, identifiants neutres B001–B078 (le monolithe ne voit ni
système ni régime) ; (5) flux Ising/Kuramoto moyennés sur fenêtre de
mesure déclarée (précédent : instantané unique) — différence de
générateur nommée, appliquée à A et B également, donc les comptes ne
sont pas directement comparables au précédent.

## Systèmes, régimes, mesures indépendantes
Six familles agnostiques, chacune en saturation / transition / surge
par fenêtre ou observable déclarés dans `scripts/generateurs.py` :
- Ising 2D damier Metropolis, continuation, flux moyennés sur 8
  instantanés : transition T 1,5→3,5 flux m ; saturation h 0→1,2 à
  T=2,8 flux m (réponse saturante) ; surge β 1/4,5→1/2,35 flux |m|
  (approche de Tc=2,269185 par au-dessus). 200 pts.
- TFIM 1D exact éparse (déterministe, graine sans effet, répliques =
  tailles seulement) : transition h 0→3 flux mz2 (hc=1) ; saturation
  h 1,2→4,5 flux mx ; surge h 0,1→0,98 flux entropie d'intrication.
  121 pts.
- Kuramoto fréquences N(0,1) (Kc≈1,596), R moyenné sur 100 pas :
  transition K 0→3 ; saturation K 2→6 ; surge K 0,5→1,85. 121 pts.
- Branchement immigration 2, ensemble : transition m 0,4→1,6 flux
  logpop moyen (m=1) ; saturation pop vs temps m=0,85 ; surge pop vs
  temps m=1,04. 121 / 160 pts.
- Logistique ensemble de conditions initiales : transition r 2,8→4,0
  flux x_mean (accumulation 3,5699) ; saturation r 1,3→2,9 flux
  x_mean (point fixe 1−1/r) ; surge r 3,05→3,92 flux amplitude
  p95−p5 de l'attracteur. 201 pts.
- Réponse générique agnostique : saturation A(1−exp(−kt)) ;
  transition sigmoïde centre 0,4–0,6 ; surge exponentielle
  normalisée ; paramètres et bruit tirés par graine dans les plages du
  code. 200 pts.
Étiquette vérifiée par mesures indépendantes du monolithe
(`scripts/mesures.py`, profil de pente du flux orienté lissé) :
saturation = ratio pente fin/début ≤ 0,40, max de pente ≤ 40 % de la
fenêtre, pente finale ≤ 0,35 × pente max ; surge = ratio ≥ 2,5, max
de pente ≥ 60 %, pente début ≤ 0,40 × pente max ; transition = point
critique connu dans 15–85 % de la fenêtre, amplitude ≥ 5 σ des
différences (MAD), max de pente dans 10–90 %. Série A non confirmée :
exclue de la calibration, comptée, jamais ré-étiquetée. Série B non
confirmée : gardée dans les comptes principaux, signalée, comptes
secondaires sur étiquettes confirmées aussi rapportés.
Témoins négatifs B : bruit blanc, AR1 φ=0,9, sinus + bruit, Ising
stationnaire T=3,50 (instantanés, comme précédent), 3 graines chacun.

## Plan A / B (scripts/plan.py, énumération déterministe)
A calibration seulement, 99 séries = 33 par régime : Ising L8/L10 ×3
graines, TFIM L6/L8/L10, Kuramoto N40/N60 ×3, branchement ensemble
64/128 ×3, logistique ensemble 16/32 ×3, générique ×6. Graines
110000+.
B test jamais vu, 78 séries = 22 par régime + 12 témoins : Ising
L14/L22 ×2, TFIM L11/L13, Kuramoto N70/N110 ×2, branchement 96/160
×2, logistique 24/48 ×2, générique ×4, témoins ×3 par type. Graines
210000+ (témoins 220000+), disjointes de A et du précédent (101–213).
Vérités externes (Tc, hc, Kc, m=1, accumulation) post-hoc seulement,
jamais dans le pipeline.

## Calibration externe, dérivée de A seulement
Tensions C1–C8 de A par le monolithe (`ancres_c1_c8`, n_null=0,
graine 20261228, flux principal du plan). Règle gelée
(`scripts/calibration_A.py`) : bande par régime et classe C1–C6 =
[q05, q95] des tensions A confirmées, élargie de 5 % de la largeur
+ 0,01 par côté ; classe finie sur < 80 % d'un régime ou n < 5 : pas
de bande (ancre abstention). Votes sans moyenne, chevauchement =
abstention d'ancre (logique monolithe). d_ref T_log par classe
C2/C3/C5/C6 = médiane A transition confirmée, jamais 4 figé ;
epsilon 0,5. Calibration écrite et hachée avant génération B.

## Puissance Holm calculée avant
3 nuls sans IID (iaaft, blocs, residus), alpha 0,05, correction Holm,
n_null = 99 gelé : résolution p brute 0,01, plancher p ajustée
3/100 = 0,03 ≤ 0,05, porte possible par construction. Rejet de tous
les nuls exige p_min ≤ 0,0167, p_médiane ≤ 0,025, p_max ≤ 0,05.
n_null = 39 donnerait un plancher 0,075 > 0,05 (porte impossible,
leçon du run d'avant le précédent). Puissance réelle non garantie :
elle dépend de l'écart score/nuls, inconnu avant B.
Précision des comptes B (Wilson 95 %, calculée avant) : n=22 par
régime, taux 11/22 → IC [0,307 ; 0,693], 22/22 → [0,851 ; 1],
0/22 → [0 ; 0,149] ; témoins n=12, 12/12 abstentions → [0,758 ; 1].
Multiplicité entre les 78 runs B non corrigée (Holm par run
seulement) : les témoins estiment le taux de faux candidat, nommé
comme limite.

## Critères gelés par série B (identiques au précédent)
Protocole JSON par série, domaine neutre, graine portes 20261228,
n_null 99, alpha 0,05, Holm, nuls iaaft/blocs/residus. Candidat
saturation/transition/surge seulement si : seuil évaluable anti-bord
strict, p Holm toutes ≤ 0,05, accord ancres ≥ 0,6 et ≥ 3 votes sans
moyenne, stabilité m (d ne suit pas m), dispersion échelles pas
1/2/5 ≤ 20 pts. Sinon abstention motivée. Note structurelle nommée
d'avance : un candidat saturation/surge exige donc aussi une cassure
centrale rejetée contre les nuls ; une saturation plate sans cassure
centrale donnera abstention par construction de la porte.
Prédiction active, mêmes réglages que le précédent : horizon 5,
delta 0,5 sd, fenêtre 20, min_train 60, pas origines 2, seuil alarme
0,5, coefs pente 2,0 / variance 0,5, événements min 5, rappel min
0,5, faux positifs max 0,2, IC blocs 5/200 ;
EVALUEE_SUPERIEURE_HORS_ECHANTILLON seulement si Brier < persistance,
AR1 et tendance avec IC95 de différence entièrement sous 0.
T_log actif : fractions tailles 0,3/0,5/0,7/0,85/1,0, accord signes
≥ 0,6, d par classe C2/C3/C5/C6 jamais moyenné, d_ref calibration A,
garde artefact m obligatoire.
Lecture gelée : aucun seuil global de réussite inventé ; verdict =
comptes candidat correct / abstention / faux candidat par régime et
par système, abstention témoins, prédiction et T_log, avec IC
Wilson. Candidat ≠ régime démontré, référence 4 et T_log universel
non démontrés tant que les comptes ne le disent pas.

## Code gelé par ce protocole (SHA-256)
- scripts/plan.py `b63017455fb81e0b9a1cae3c4aba23dee2d3a492fb3f6d79cc2c8a2bc9b65041`
- scripts/generateurs.py `2aac11303999802bd0ec71b6646632e656226d7363fedbadac14e36c70b6b2ca`
- scripts/mesures.py `583ff587e2ca2c4e4a9ab916fa92ae968a0211d61f2b347a0c05c65742ffc29f`
- scripts/gen.py `7f26cc63942a2c6fcdb0d0d8fe870534b1405871d98603a85c69d3058fcc4196`
- scripts/tensions_A.py `756372ae27afe2576bff28f1bb310bf1b18fa1937df584a4d93691fd1c234c8c`
- scripts/calibration_A.py `5bd35e9dd3d96702751c64daa9a7896e35c34c8cf128e834db1aaf61dcdac98a`
- scripts/protocoles_B.py `7cec076d71ef1a739830053d034632bbef5bebab1a4e3ca1508d5f4747165c96`
- scripts/run_B.py `eac19c0d74e28766bba09774e76503135f8446a12c650b625ad39e52e4783ccb`
- scripts/resume_B.py `6c8c8d0805ddb3b42f2592e486d7bdd32373bb913dc378132f942764cfa0574e`
- scripts/manifeste.py `524e7f6e5b79993db0a1ac925089d6fe63c02d4f4a814b7403452ecbf778d7ca`
Test mécanique avant gel : tailles minuscules, graine jetable 999,
formes et finitude seulement, aucune tension lue, rien conservé ;
bug mécanique nommé et corrigé avant gel : lag logistique NaN quand
écart-type nul (nan_to_num). Provenance : données synthétiques maison,
générateurs et graines dans les scripts et plans ; aucune donnée
réelle, aucune conclusion clinique/financière/climatique.
