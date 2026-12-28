# Portes sur plus de systèmes et tailles — 28 déc. 2026

## Verdict d'abord
**Les portes se sont ouvertes pour la première fois : candidat
`transition` sur 6 balayages de transition B sur 12, abstention sur
les 4 témoins négatifs sur 4. Prédiction supérieure hors échantillon :
0 sur 16 (10 `ECHEC_BASELINE`, 6 `NON_DEMONTREE`). T_log :
`TLOG_NON_DEMONTRE` 16 sur 16. Référence 4, T_log universel, régime
démontré et prédiction restent non démontrés ; un candidat de porte
opt-in n'est pas une preuve de régime.**
Privé, rien publié, monolithe 2.3.0 inchangé, archive intacte.

En langage simple : avec assez de tirages nuls pour que le plancher
Holm ne bloque plus par construction, et une calibration apprise sur
un jeu A séparé, l'instrument dit « transition candidate » sur la
moitié des systèmes qui basculent vraiment, et il s'abstient sur tous
les témoins sans transition. Il ne prédit toujours pas mieux que les
baselines simples, et la formule T_log ne tient toujours pas.

## Protocole gelé, puissance, calibration A / test B
Protocole écrit et haché avant génération B
(`checkpoints/portes_systemes/PROTOCOLE_GELE.md` + `.sha256`) :
- Puissance Holm avant : 3 nuls sans IID (iaaft, blocs, residus),
  alpha 0,05. Plancher p ajustée 3/(n_null+1) : 0,075 à n_null=39
  (porte impossible, run précédent), **0,03 à n_null=99 choisi**.
  Rejet exige p_min <= 0,0167, p_médiane <= 0,025, p_max <= 0,05.
- A calibration seulement : Ising L8/L10, TFIM L6/L8, Kuramoto N50,
  branchement, logistique (graines 101-105), témoins 106-109.
  Calibration dérivée de A seulement (`calibration_externe_A.json`) :
  votes C2/C3/C4/C6, bandes transition = étendue A élargie,
  saturation dessous, surge dessus ; C1/C5 écartées des votes
  (dispersion A extrême) ; d_ref T_log = médianes A par classe
  (C2 1,023 ; C3 0,894 ; C5 1,685 ; C6 0,851), jamais 4 figé.
- B test jamais vu : Ising L12/16/24/32, TFIM 1D exact L10/12/14,
  Kuramoto N80/120, branchement x2, logistique, 4 témoins négatifs
  (blanc, AR1, sinus, Ising stationnaire T=3,50). Graines 201-213.
  Générateurs dans `scripts/generateurs.py` (Ising damier Metropolis
  rampe chauffage 1,5-3,5, 200 pts ; TFIM diagonalisation exacte
  éparse h 0-3, 121 pts ; Kuramoto K 0-3 ; branchement immigration
  m 0,4-1,6 ; logistique r 2,8-4,0). Vérités post-hoc seulement.
- Critères identiques par système : p Holm toutes <= 0,05, accord
  ancres >= 0,6 et >= 3 votes sans moyenne, stabilité m, dispersion
  échelles <= 20 pts, anti-bord strict. Prédiction walk-forward
  contre persistance/AR1/tendance. T_log par classe, garde m.

## Résultats B (16 runs, rc 0 partout, ~96 s en parallèle x2)
| Système B | Candidat | Votes | p Holm | Seuil scan (vérité) | Prédiction | T_log |
|---|---|---|---|---|---|---|
| Ising L12 | abstention (garde m) | trans 3, surge 1 | 0,03 x3 | 2,173 (Tc 2,269) | ECHEC (9 év.) | NON |
| Ising L16 | abstention (garde m) | trans 4 | 0,03 x3 | 2,264 | ECHEC (8) | NON |
| Ising L24 | abstention (accord 0,5, garde m) | trans 2, surge 2 | 0,03 x3 | 2,344 | ECHEC (6) | NON |
| Ising L32 | abstention (garde m) | trans 3, surge 1 | 0,03 x3 | 2,334 | NON (2 év.) | NON |
| TFIM L10 | **transition** | trans 4 | 0,03 x3 | 0,900 (hc 1) | NON (0 év.) | NON (accord signes 0,5) |
| TFIM L12 | **transition** | trans 4 | 0,03 x3 | 0,925 | NON (0) | NON (0,5) |
| TFIM L14 | **transition** | trans 4 | 0,03 x3 | 0,900 | NON (0) | NON (0,5) |
| Kuramoto N80 | abstention (accord 0,5, garde m) | trans 2, surge 1, sat 1 | 0,03 x3 | 1,800 (Kc ~1,60) | ECHEC (6) | NON |
| Kuramoto N120 | **transition** | trans 3, surge 1 | 0,03 x3 | 1,625 | ECHEC (5) | NON (0,5) |
| Branchement B1 | abstention (garde m) | trans 4 | 0,03 x3 | 1,030 (m=1) | NON (3 év.) | NON |
| Branchement B2 | **transition** | trans 4 | 0,03 x3 | 1,050 | NON (3) | NON (0,5) |
| Logistique | **transition** | trans 4 | 0,03 x3 | 3,830 (accum. 3,570) | ECHEC (9) | NON (0,5) |
| Témoin blanc | abstention | trans 2, sat 2 | 1,0 | 37,7 % | ECHEC | NON |
| Témoin AR1 | abstention | trans 4 | 0,98/0,48/0,98 | 16,0 % | ECHEC | NON |
| Témoin sinus | abstention (anti-bord) | trans 3, sat 1 | — | masqué bord | ECHEC | NON |
| Témoin Ising stat. | abstention (anti-bord) | trans 2, sat 2 | — | masqué bord | ECHEC | NON |

Lecture :
- **Rejet des nuls** : p brutes au plancher 0,01 contre les trois
  nuls sur les 12 balayages de transition (p Holm 0,03), aucun rejet
  sur blanc/AR1, anti-bord sur sinus/stationnaire. La porte nuls
  sépare transition et témoins sur ce lot.
- **Ce qui bloque encore** : garde artefact m sur Ising 4/4,
  Kuramoto N80, branchement B1 (d suit m sur flux de rampe bruités) ;
  accord d'ancres 0,5 sur Ising L24 et Kuramoto N80. Les votes
  transition dominent presque partout, y compris témoins AR1/sinus
  (4 et 3 votes) : les votes seuls ne séparent pas, ce sont les
  nuls et l'anti-bord qui protègent.
- **Seuils scan** proches des vérités post-hoc : Ising 2,17-2,34
  selon L (biais de définition connu), TFIM 0,90-0,925 (taille
  finie), Kuramoto 1,625-1,80, branchement 1,03-1,05, logistique
  3,83 (scan lit l'entrée chaos, pas l'accumulation). Point jamais
  rapportable seul : zones au rapport cascade, non recopiées ici.
- **Prédiction** : aucune supérieure. Brier candidat toujours
  au-dessus de la persistance ; rappel 0-1 selon système, faux
  positifs souvent > 0,2. TFIM/branchement : événements insuffisants.
- **T_log** : garde m bloque 10/16 ; sur les 6 restants accord des
  signes 0,5 < 0,6 partout (signes partagés transition/saturation/
  divergence par classe). Aucune classe ne porte un signe stable.

## Limites nommées
- Calibration A petite (7 balayages), bandes larges par construction,
  votes transition faciles ; candidat != régime démontré.
- Un seul lot B, graines uniques par taille sauf branchement x2 ;
  pas d'IC sur les comptes 6/12 et 0/4.
- Garde m rejette les rampes Ising bruitées : soit artefact réel des
  estimateurs de dimension sur m, soit garde trop stricte pour ce
  flux ; non tranché ici, aucun réglage après coup.
- Prédiction : événement de hausse future sur balayage ordonné,
  pas un temps réel ; baselines fortes (persistance).
- Générateurs maison (damier, immigration, fréquences gaussiennes),
  provenance et graines dans les scripts ; données synthétiques,
  aucune conclusion clinique/financière/climatique.

## Fichiers
`checkpoints/portes_systemes/` : PROTOCOLE_GELE.md/.sha256,
calibration_externe_A.json, tensions_A.json, data_A/, data_B/,
protocoles/ (16 JSON), runs_B/ (16 sorties + rc + stderr),
resume_B.json, scripts/ (generateurs, gen_A, calibration_A,
protocoles_B, gen_B, run_B, resume_B), MANIFEST_SHA256.txt.
