# Bell-peak burst de moyenne seulement — 29 décembre 2026

## Verdict
**Non tenu. Aucune intégration. Monolithe 2.11.0 intact.**

En simple : restreindre le lecteur au seul burst de moyenne (un saut de
niveau qui revient des deux côtés) répare la localisation — la zone du pic
contient le centre vrai dans 98,8 % des cas détectés, contre 18,2 % au test
précédent — mais le lecteur reste pris entre deux feux : calibré pour ne
presque jamais crier sur témoins, il crie encore trop sur les réservés
(8,75 % de fausses alertes, porte ≤ 7,5 %) et il devient trop sourd sur les
vrais bursts (puissance 67,2 %, porte ≥ 80 %). Le silence et la puissance
ne tiennent pas ensemble sur ce banc. Aucun verdict régime, descriptif
seulement, privé, rien publié.

## Chiffres des portes (protocole gelé avant tout calcul)
Protocole : `checkpoints/bell_burst_moyenne/PROTOCOLE_GELE.md`, SHA-256
`c47925633dab384bd45d6d0530ba3033983d0670c37f1d4eb8047f5e431cec45`.
Seuils choisis par la règle gelée sur calibration témoins seulement
(6 types × 24 = 144 séries) : **T_bump = 5,0, T_retour = 1,5,
T_amp = 0,7**, fausses calibration 4,17 % (6/144, porte ≤ 5 % tenue).
Aucun seuil antérieur (bump ≥ 1,5 / amplitude ≥ 4,0 du 29 déc.) réutilisé :
lecteur redéfini (pic de la trajectoire de contraste centre-flancs,
échelle par MAD des moyennes de 12 blocs de 50), systèmes et graines neufs
(famille 202729xx).

| Porte gelée | Résultat | Verdict |
|---|---|---|
| Calibration fausses ≤ 5 % | 4,17 % (6/144) | tenue |
| Fausses témoins réservés poolées ≤ 7,5 % | **8,75 % (21/240)** | **échouée** |
| Fausses par type ≤ 33,3 % | max 33,3 % (Markov persistant 8/24) | tenue, à la limite |
| Abstention hors périmètre (témoins) | 91,25 % (219/240) | rapportée |
| Puissance burst poolée ≥ 80 % | **67,2 % (86/128)** | **échouée** |
| Puissance par amplitude ≥ 70 % | A=1,4 : 57,8 % ; A=2,0 : 76,6 % | **échouée (1,4)** |
| Puissance par durée ≥ 70 % | 60 pas : 54,7 % ; 120 pas : 79,7 % | **échouée (60)** |
| Zone contient le centre ≥ 80 % des détectés | 98,8 % (85/86), erreur médiane 0 pas | tenue |
| Durable classé burst ≤ 10 % | 9,4 % (6/64) | tenue, à la limite |

## Détail par type (réservés, jamais utilisés pour calibrer)
Fausses alertes témoins (24 séries/type) : Markov persistant p=0,992
**8/24 (33,3 %)** ; burst de variance retour 6/24 (25 %) ; régime
persistant de variance 3/24 (12,5 %) ; GARCH fort 2/24 ; burst de
fréquence retour 2/24 ; AR1 rho=0,85, AR1 rho=-0,4, mémoire longue d=0,4,
tendance lente, Student-t4 : 0/24 chacun.
Lecture : le lecteur ne confond ni la mémoire longue, ni l'AR fort, ni la
tendance ; il confond ce qui ressemble vraiment à un burst de niveau —
un séjour Markov de ~125 pas entre deux séjours bas — et, plus
surprenant, un burst de variance, dont la moyenne d'intervalle dérive
assez pour passer le pic quand l'échelle de bloc est sous-estimée.

Puissance par cellule (8 séries/cellule) : plateau 120 pas 87,5–100 %
sauf A=2,0 AR1 75 % ; plateau 60 pas blanc 87,5–100 %, AR1 rho=0,5
37,5–50 % ; trapèze 120 pas 37,5–100 % ; trapèze 60 pas 12,5–75 %
(pire cellule : trapèze 60, A=1,4, base AR1 : 1/8).
Diagnostic post-hoc nommé (aucun réglage après réservés) : sur les
42 bursts manqués, 41 échouent au seul seuil bump ≥ 5,0 (retour : 1,
amplitude : 3) ; 28/42 sont des trapèzes et 31/42 sur base AR1. Le seuil
bump, poussé au maximum de la grille par la calibration, est le verrou :
l'échelle `sigma_m` (MAD de 12 moyennes de bloc) est trop bruitée pour
séparer témoins persistants et bursts courts sur fond corrélé.

Durable séparé (16/type, jamais compté comme burst) : shift de moyenne
blanc 0/16, shift AR1 0/16, rampe de niveau 0/16 — séparation tenue ;
shift de variance durable **6/16 (37,5 %)** classé burst, même faiblesse
que le burst de variance témoin. Abstention durable avec raison
`durable_like` : 48/64.

## Baselines simples comparées (même calibration, sans porte)
- CUSUM durable (seuil calibré 2,0) : fausses réservées 1,25 %,
  puissance burst **0 %**, durable 0 % — il ne voit que les shifts
  énormes, aucun burst de ce banc ne le déclenche.
- Fenêtre glissante 60 (seuil 8,0, fausses calibration 9,7 % au maximum
  de grille) : fausses réservées 12,1 %, puissance burst 83,6 %,
  durable 1,6 % — plus puissante que le bell, mais elle crie davantage
  et ne sait pas exiger le retour des deux côtés.
Aucune baseline ne domine : le bell reste le seul à localiser (98,8 %)
et à séparer le durable de moyenne, au prix de la puissance.

## Provenance
- Définitions relues dans `RAPPORT_CANDIDATES_V480.md` et
  `RAPPORT_V480.md` (candidate V4.8.0, upload Zackary SHA
  `18a532162b77c2615aa4015c85d5338f215f1565358db28cbedb2b2c8b60267f`) ;
  aucun code V4.8.0 copié, aucun seuil ni système/graine antérieur repris
  comme preuve.
- Données 100 % synthétiques générées par
  `checkpoints/bell_burst_moyenne/run_bell_burst.py` aux graines
  202729xx du protocole gelé ; aucune donnée réelle, aucune mesure
  instrumentale, aucun mot humain comme donnée. 576 séries au total
  (144 calibration, 240 témoins réservés, 128 bursts, 64 durables),
  checkpoints individuels `records/*.json`, `resultats.json`
  SHA-256 `202b49a3c4075d12c9e9ad4326b1b1bca8ca69b5f19ed372fac94cb308b90bb4`,
  rerun à graines identiques : résultat bit à bit identique.
- Monolithe 2.11.0, 16 006 lignes, SHA-256
  `364fff8d07bf1c70125e1ace6c35340e7291a574acfe9beaa647b6fcc08cb138`,
  vérifié intact avant/après (aucune intégration, portes non tenues).
  Théorie C1–C8 SHA-256
  `60717262c14c64d2602cfdd049115ec6e69c47792263891d4896682a55f03809`,
  inchangée, livrée avec le monolithe.
- Ce qui manque : données réelles, bursts sur fond GARCH/mémoire longue,
  amplitudes < 1,4 écart et durées < 60 pas, échelle de bloc plus stable
  (plus de blocs ou échelle longue portée), et toute lecture régime.
  Suite candidate seulement sous nouveau protocole gelé : repenser
  l'échelle (le verrou mesuré), pas baisser les seuils après coup.
  Référence 4, T_log loi, régime et prédiction toujours non démontrés.
