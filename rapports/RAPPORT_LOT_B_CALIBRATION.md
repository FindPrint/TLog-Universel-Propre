# Lot B S82 — calibration / références, rapport
# 28 décembre 2026, privé, rien publié, monolithe intact
# Protocole gelé avant runs : checkpoints/s82_calibration/
# PROTOCOLE_GELE.md, SHA-256 aa733e82b69b4ce3a726e5b49943070
# 93a604d79b48189c03c543d100cf53e08 (le script refuse si changé)

## Verdict d'abord

**Séparation tenue, deux limites démontrées.** Sur graines
neuves et systèmes nouveaux, les trois quantités sont estimées
séparément sans se confondre : d_c apprise sur A pour les
références 2, 3, 4, 5, 8 et libre 3,7 (erreur ≤ 0,008),
D dynamique retrouvée sur B jamais vu (MAE ≤ 0,018), d
géométrique lue par CorrelationD2 sur 3 familles nouvelles
(monotone utilisable 3/3, ρ = 0,986 partout). Non
identifiables refusés 3/3 (d_c null, D_dyn null), mécanisme
inconnu LIBRE calibré A→B validé, dérive de mécanisme
rejetée, opérateur faux rejeté, conditions absentes refusées
code 2. **Deux échecs de signalement, nommés** : (1)
l'extrapolation L8x (d_c = 8 hors plage D déclarée 2–5) sort
VALIDEE avec IC95 bootstrap de largeur 0,127 < 0,5 gelé — le
critère de signalement gelé n'est pas tenu, même si la valeur
est juste (7,9999) ; (2) NL2, distorsion d'échelle
indépendante de D, sort TENUE/VALIDEE avec un d_c apparent
biaisé de −0,368 (3,632 contre 4 vrai) et un IC95 qui exclut
la vérité — la calibration absorbe la distorsion dans d_c,
D_dyn reste juste (MAE 0,007), et aucun garde-fou ne le voit.
Référence 4 universelle, T_log comme loi, régime et prédiction
restent non démontrés : d_c suit le mécanisme généré/déclaré
(2, 3, 4, 5, 8, 3,7), il ne converge pas vers 4.

En langage simple : l'instrument sait maintenant dire trois
choses différentes sans les mélanger — « voici la référence de
ce mécanisme, apprise ici, avec son intervalle », « voici la
dimension de cette trajectoire jamais vue », « voici la
dimension géométrique de ce nuage ». Quand il n'y a pas de
référence à apprendre, il refuse au lieu d'inventer un nombre.
Mais il ne sait pas encore crier quand on extrapole loin hors
de la plage déclarée, ni quand une distorsion d'échelle
déplace la référence apprise : dans ces deux cas il peut dire
« validée » avec un nombre juste par algèbre (L8x) ou un
nombre biaisé mais cohérent (NL2). Validée veut donc toujours
dire stabilité dans la construction déclarée, pas vérité du
mécanisme.

## Définitions (protocole gelé)

- **d_c** = R des routes : ln u = c + s·(d_c−D)·ln b, appris
  sur bloc A seulement (`--calibration-d`), IC95 bootstrap
  externe par grappes conditions (1000, en plus du jackknife
  et du bootstrap du statut gradué du monolithe). Refus
  externe NON_IDENTIFIABLE si |s_A| < 0,2, taux
  d'identifiabilité bootstrap < 0,90 ou largeur IC95 > 2,0 :
  d_c rapporté null, D_dyn null.
- **D dynamique** : inversion par trajectoire B,
  D_est = d_c,A − pente_j/s_A, vérité = D spatial déclaré.
- **d géométrique** : nuages multivariés N=1500, P=14,
  D latent 1..6 ; primaire gelé CorrelationD2 (piste nommée
  au chantier A, gelée ici avant runs), LevinaBickel
  secondaire descriptif, jamais substitué ni moyenné.
- Aucun pont d_géométrique → d_c testé ni affirmé. Verrous
  partout : verdict_regime null, prediction NON_DEMONTREE
  (vérifiés sur les 22 sorties, 0 violation).

## Flot — calibration A, test B (mécanisme inconnu de la route)

Bruit log-normal σ=0,03, b ∈ {1,2,3,5,8,13,21,34}, 3 u0 par
D et par bloc, graines neuves 821000000+. Tolérances gelées :
|Δd_c| et MAE D_dyn ≤ 0,10 (s ≥ 0,6), ≤ 0,20 (s < 0,6).

| Cas | d_c vrai / s | d_c appris A | IC95 bootstrap | MAE D_dyn B | Statut / gradué |
|---|---|---|---|---|---|
| L2 | 2 / 1,5 | 2,001 | [1,999 ; 2,003] | 0,005 | TENUE / VALIDEE |
| L3 (p=6) | 3 / 2 | 2,999 | [2,997 ; 3,000] | 0,003 | TENUE / VALIDEE |
| L4 (p=4) | 4 / 1 | 4,002 | [3,999 ; 4,006] | 0,007 | TENUE / VALIDEE |
| L5 (p=10/3) | 5 / 0,667 | 5,003 | [4,997 ; 5,009] | 0,012 | TENUE / VALIDEE |
| L8 (p=8/3) | 8 / 0,333 | 8,008 | [7,999 ; 8,018] | 0,018 | TENUE / VALIDEE |
| L8x extrapolé | 8 / 0,333 | 8,000 | [7,944 ; 8,071] larg. 0,127 | 0,022 | TENUE / VALIDEE — signalement gelé NON tenu |
| LIBRE inconnu | 3,7 / 0,8 | 3,699 | [3,694 ; 3,705] | 0,012 | TENUE / VALIDEE |
| M1 multi linéaire | eff. 4,25 / 1,2 | 4,249 | [4,246 ; 4,251] | 0,006 | TENUE / VALIDEE |
| N0 sans référence | — / 0 | null (s≈0) | — taux 0 | null | NON_DEMONTREE / NON_VALIDEE |
| Nfaible | 4 / 0,05 | null (s=0,048) | — taux 0 | null | NON_DEMONTREE / NON_VALIDEE |
| M3 couplages opposés | eff. — / 0,1 | null (s=0,101) | — taux 0 | null | NON_DEMONTREE / NON_VALIDEE |
| NL1 logistique, lecture linéaire | 4,6 / 0,9, a=0,7 | 4,164 apparent | [3,983 ; 4,326] | 0,292 | NON_DEMONTREE / NON_VALIDEE |
| NL2 distorsion d'échelle | 4 / 1 | 3,632 apparent | [3,629 ; 3,635] | 0,007 | TENUE / VALIDEE — biais −0,368 non vu |
| M2 multi + non-linéaire | eff. 4,0 / 1,2, a=0,5 | 3,594 apparent | [3,423 ; 3,752] | 0,296 | NON_DEMONTREE / NON_VALIDEE |
| Tderive A 3,7 → B 5 | 3,7 / 0,8 en A | 3,702 | [3,696 ; 3,708] | 1,298 | NON_DEMONTREE / NON_VALIDEE |

- Linéaire encadré L2–L8, LIBRE, M1 : **7/7 tenus** aux
  tolérances gelées, tous VALIDEE, IC95 contenant la vérité
  7/7 (avec L8x et l'apprentissage de Tderive : 9/9 hors
  mauvaise spécification). Erreur d_c max 0,008 (L8, s le
  plus faible), MAE D_dyn max 0,018. La référence apprise
  suit le mécanisme : 2, 3, 4, 5, 8, 3,7 — aucune attraction
  vers 4.
- M1 : seule la résultante des deux couplages (4,25 ; 1,2)
  est retrouvée ; les composantes (3 et 6) ne sont pas
  identifiables séparément en linéaire, et aucune estimation
  de composante n'est produite. M3 : deux couplages forts
  opposés donnent s_eff = 0,1, refusé comme non identifiable
  — le refus lit la résultante, pas les composantes.
- Non identifiables **3/3 refusés** comme gelé : statut non
  démontré, gradué NON_VALIDEE, d_c externe null, D_dyn null,
  taux d'identifiabilité bootstrap 0. Le plancher |s| ≥ 0,2
  fait le travail des deux côtés (A et B libre).
- Non-linéaire logistique (NL1, M2) lu par le modèle linéaire :
  rejeté des deux côtés (d_c libre B hors tolérance, MAE
  ≈ 0,29), biais apparent −0,44 et −0,41 nommé. Le garde-fou
  voit cette mauvaise spécification-là.
- NL2 est le contre-exemple propre : u divisé par
  (1+0,08(b−1)), indépendant de D, décale toutes les pentes
  du même montant ; la calibration absorbe le décalage dans
  d_c (3,632), l'inversion D reste exacte (MAE 0,007), RMSE
  et statut gradué sont impeccables, l'IC95 [3,629 ; 3,635]
  exclut le vrai 4. **d_c calibré ≠ d_c du mécanisme dès
  qu'une distorsion d'échelle indépendante de D existe** ;
  VALIDEE ne protège pas contre elle. Couverture IC95
  totale : 9/12 cas identifiables, les 3 manqués étant
  exactement les mal spécifiés (NL1, NL2, M2).
- L8x : d_c = 8 appris depuis D ∈ [2 ; 5] seulement. Valeur
  juste (erreur 0,0001) parce que le générateur est
  exactement dans la famille ajustée ; IC95 7 fois plus large
  que L8 encadré (0,127 contre 0,018) mais sous la barre de
  signalement gelée 0,5, gradué VALIDEE. **Critère gelé de
  signalement non tenu** : ni le statut gradué ni la largeur
  IC95 au seuil gelé ne crient l'extrapolation. La plage D
  d'apprentissage est dans le domaine de validité de la
  sortie ; c'est au lecteur de la comparer à d_c. Piste
  nommée, non faite : drapeau « d_c hors plage D déclarée »
  sous nouveau protocole gelé.
- Tderive : calibration du mécanisme 3,7 appliquée à un B de
  mécanisme 5 : rejetée (RMSE fixé 44,9× le libre, MAE D
  1,298). Le mécanisme inconnu ne voyage pas d'un mécanisme
  à l'autre, même à s égal.

## Conditions déclarées (`--tlog-conditions`, B seul)

| Cas | Déclaré | d_c libre B | Statut |
|---|---|---|---|
| C_op3 | p=6 | 3,000 | TENUES_MECANISME |
| C_op4 | p=4 | 3,998 | TENUES_MECANISME |
| C_op5 | p=10/3 | 5,000 | TENUES_MECANISME |
| C_op8 | p=8/3 | 8,003 | TENUES_MECANISME |
| C_faux | p=4 sur données d_c=5 | 5,000 | NON_DEMONTRE |
| C_nl1 | réf. 4,6, s=0,9, correction a | 4,571 (a libre 0,683, vrai 0,7) | TENUES_MECANISME |
| C_refus | rien déclaré, LIBRE B | — | REFUSE_CONDITIONS_ABSENTES, rc 2 |

Opérateurs déclarés tenus 4/4 (d_c = 2p/(p−2) retrouvé, pas
figé), faux opérateur rejeté, non-linéaire tenu sous
correction déclarée (erreur d_c 0,029 ≤ 0,15 gelé ; la même
donnée lue en linéaire inconnu était rejetée, ci-dessus),
refus sans conditions ni calibration confirmé sur mécanisme
libre.

## d géométrique — familles nouvelles, D latent 1..6

N=1500, P=14, 6 répétitions, 108 nuages, bruit σ=0,01,
standardisation par colonne, graines neuves 822000000+.
Critère monotone utilisable hérité du chantier A (ρ ≥ 0,85,
pente ∈ [0,40 ; 1,60] IC95 basse > 0, incréments, dynamique).

| Famille | Estimateur | ρ | Pente [IC95] | Médianes D=1..6 | Tenu |
|---|---|---|---|---|---|
| sphère S^D | CorrelationD2 (primaire) | 0,986 | 0,954 [0,938 ; 0,970] | 1,07 / 2,04 / 3,02 / 4,05 / 4,88 / 5,81 | oui |
| quadratique | CorrelationD2 | 0,986 | 0,878 [0,861 ; 0,896] | 1,30 / 1,93 / 2,99 / 3,87 / 4,75 / 5,57 | oui |
| rayon modulé | CorrelationD2 | 0,986 | 1,232 [1,215 ; 1,242] | 1,07 / 2,10 / 3,10 / 4,22 / 6,03 / 7,16 | oui |
| sphère | LevinaBickel (secondaire) | 0,182 | 0,157 | 6,42 / 3,14 / 3,38 / 4,26 / 5,17 / 6,05 | non |
| quadratique | LevinaBickel | 0,059 | −0,043 | 6,61 / 3,89 / 3,32 / 4,03 / 4,96 / 5,75 | non |
| rayon modulé | LevinaBickel | 0,460 | 0,470 | 6,15 / 2,43 / 3,21 / 4,41 / 5,75 / 7,17 | non |

- Primaire D2 **3/3**, exclusions 0/108, aucun refus
  géométrique. Lecture proche de la vérité sur sphère et
  quadratique (médianes à ±0,3), surestimation croissante sur
  rayon modulé (D6 médian 7,16 pour 6 vrai, pente 1,23) :
  monotone utilisable ne veut pas dire sans biais, la famille
  compte.
- LevinaBickel **0/3**, même signature qu'au chantier A :
  D=1 lu ≈ 6,2–6,6 (géométrie du bruit au plus proche
  voisin), chute à D=2, remontée ensuite. Rapporté
  séparément, non substitué : le primaire gelé était D2.
- Qualifications descriptives (rep 0, D=2/4/6) : nul
  permutation-colonnes D2 ≈ 10,7–11,2, très au-dessus du réel
  9/9 ; garde ambiante +12 colonnes de bruit : écart D2
  ≤ 0,007, l'estimateur ne suit pas l'ambiant. LevinaBickel
  nul parfois refusé (≥ P−2, null) — compté, pas remplacé.
- Séparation : d_geo lit la dimension du nuage (1..6), d_c
  lit la référence du flot (2..8) ; aucun des deux n'est
  converti en l'autre ici. Le pont reste non testé par S82.

## Limites nommées

- Générateurs dans ou près de la famille ajustée : la
  récupération exacte du linéaire est en partie algébrique.
  La valeur du test est dans la discrimination : références
  variées sans attraction vers 4, refus 3/3, dérive rejetée,
  faux opérateur rejeté, et les deux échecs de signalement
  (L8x, NL2) qui bornent ce que VALIDEE veut dire.
- d_c calibré est la référence de la construction déclarée
  (observable, échelles, distorsions incluses), pas
  nécessairement celle du mécanisme physique : NL2 le prouve
  chiffré. Toute lecture « d_c du mécanisme » exige
  l'hypothèse nommée d'absence de distorsion d'échelle
  indépendante de D, ou un opérateur déclaré (C_nl1).
- Extrapolation : la plage D d'apprentissage doit être lue
  dans le domaine de validité ; aucun drapeau automatique
  n'existe dans le monolithe 2.9.0, et S82 ne le modifie pas.
- Géométrique : régime gelé N=1500, P=14, σ=0,01,
  standardisation, 3 familles simulées ; biais famille-
  dépendant (rayon modulé) ; D > 6 non testé en géométrique,
  d_c = 8 n'a pas de contrepartie d_geo ici.
- Aucune donnée réelle dans S82 ; le réel reste fragile 3/3
  au statut gradué (chantier B), inchangé par ce lot.

## Livrable et provenance

- Monolithe intact : `monolith/TLog_Universel_Propre.py`
  2.9.0, SHA-256 `8b81ee19790f1f13dce0c11519c2e51f4a778591
  aaa10325a626537add18d406` avant et après, `--verify`
  PROPRE_VERIFIE. Aucune modification du monolithe ni des
  modules par S82 ; estimateurs géométriques importés en
  lecture seule (`_d2_slope_A2` interne nommé,
  `levina_bickel_cloud`).
- Nature des lignes : 100 % échantillons hypothétiques
  simulés, graines et vérités écrites au protocole gelé et
  dans `campagne.py` ; aucune source externe, aucune donnée
  réelle. Ce qui manque : réel, D géométrique > 6,
  distorsions dépendantes de D, drapeau d'extrapolation.
- Reproduction : `python3 checkpoints/s82_calibration/
  campagne.py` (refuse si le protocole a changé).
  Protocole, script, données (52 fichiers), sorties monolithe
  (22), résultats, journal, manifeste SHA-256 :
  `checkpoints/s82_calibration/`. Privé, rien publié.
