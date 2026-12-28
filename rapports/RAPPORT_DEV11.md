# Dev11 — alerte calibrée, prospectif neuf
27 décembre 2026, go Zackary 20 h 55. Privé, rien publié, tests hors
monolithe, monolithe lu non modifié SHA 3fa71ab8…, original intact,
aucune conclusion clinique.

## En langage simple
Verdict : **NON TENU**. Calibrer le seuil sur un jeu séparé et
retirer les composantes inversées n'a pas suffi : en prospectif sur
graines neuves, l'alarme détecte 25 transitions sur 48 avant le
point critique et sonne à tort sur 23 témoins sur 48. Le mot
prédiction n'est pas employé. Aucun réglage après les résultats B.

## Protocole gelé
Critères écrits et hachés avant runs :
`checkpoints/dev11/CRITERES_GELES_DEV11.md`
SHA-256 faf41bad7622901e1d2ab00b0c047ef0176ea33d6324ff011c05653b848ffd85.
Mêmes 4 systèmes/rampes/témoins/t* que dev10-1. Calibration graines
A 920001+, prospectif graines B 930001+, 96 + 96 runs, aucune graine
dev10. Score primaire figé avant calibration : moyenne des z
[lag1, log tau, log variance (C4), BoxCounting, InformationD1],
fenêtres 250/pas 125, détrend linéaire, base 6 fenêtres, directions
montantes. Aucune médiane C2 ni C5, composantes inversées face à
tau retirées. Alerte S > seuil, 2 fenêtres consécutives.

## Calibration A seulement
Grille seuil 0,50–4,00 pas 0,25, objectif gelé sensibilité +
spécificité, égalité spécificité puis seuil bas. Seuil choisi **1,00** :
calibration sensibilité 25/48 = 0,521, spécificité 24/48 = 0,500,
somme 1,021, lead médian 0,052. Note honnête : le seuil 3,00 donne
la même somme à 2e-16 près (sensibilité 0,104, spécificité 0,917) ;
le départage numérique a choisi 1,00, aucun des deux ne tient les
critères en calibration. Règle écrite et hachée avant B :
`REGLE_GELEE.json` SHA-256
bfb0ae38a7320b72c85a6d66268a5d05dc7963d0b3f6343b6f55d0f8dc00187e.
Secondaires descriptifs calibration : C4 seul meilleur somme
sensibilité 0,979/spécificité 0,208 au seuil 0,50 ; BoxCounting seul
0,000/0,938 ; InformationD1 seul 0,083/0,979. Les candidats
mécanisme seuls n'alertent presque jamais en fenêtre 250.

## Prospectif B, graines jamais vues
| Système | Sensibilité | Spécificité | Fausses | Lead médian |
|---|---|---|---|---|
| Ising L36 | 4/12 = 0,333 | 12/12 = 1,000 | 0 | 0,047 |
| Kuramoto N137 | 9/12 = 0,750 | 1/12 = 0,083 | 11 | 0,083 |
| Branchement | 12/12 = 1,000 | 0/12 = 0,000 | 12 | 0,187 |
| Logistique | 0/12 = 0,000 | 12/12 = 1,000 | 0 | — |
| **Global** | **25/48 = 0,521** IC95 0,383–0,655 | **25/48 = 0,521** IC95 0,383–0,655 | **23/48** | **0,125** |

Critères gelés : sensibilité ≥ 0,70 non ; spécificité ≥ 0,80 non ;
lead médian dans (0 ; 0,35] oui (0,125) ; ≥ 3 systèmes sensibilité
≥ 0,50 non (2/4). **NON TENU, 1 condition sur 4.**

## Lecture
- Le score combiné dégrade la logistique à 0/12 : BoxCounting et
  InformationD1 en fenêtre 250 tirent la moyenne sous le seuil là
  où C4 seul alertait 12/12 en dev10. Candidat mécanisme en lecture
  d'ancres ne veut pas dire bon champ d'alerte en fenêtre courte.
- Kuramoto et branchement alertent transition et témoin presque
  toujours : le score lit la dérive sous-critique, comme dev10.
- Ising et logistique n'alertent presque jamais à tort mais
  manquent la transition. Aucun seuil unique global ne sépare les
  quatre systèmes : en calibration, toute la grille reste somme
  ≤ 1,021, à peine au-dessus du hasard 1,000.
- Comparaison dev10 : sensibilité 0,813 → 0,521, spécificité
  0,271 → 0,521. Le compromis a bougé, le total n'a pas progressé.
  Calibrer un seuil global ne crée pas la séparation absente.
- Piste nommée, non lancée : seuils par système calibrés séparément
  ou score sans Box/Info en fenêtre, à nouveau gel et graines
  neuves ; ne pas recycler B en calibration sans le dire.

## Limites et fichiers
t* approché Ising/Kuramoto, rampes synthétiques, témoins en dérive,
12 reps/cellule. `checkpoints/dev11/` : critères gelés + SHA,
`run_dev11.py` SHA 5be25f16…, features A/B, `REGLE_GELEE.json`,
`resultats_dev11.json` SHA 3196e2d1…, journaux. Reproduction :
`python3 run_dev11.py all` régénère depuis les caches features.
Référence 4 et T_log toujours non démontrés.
