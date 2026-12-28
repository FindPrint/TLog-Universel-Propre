# Multi-références réel, axe D élargi

28 décembre 2026, mot de Zackary 15 h 24. Privé, rien publié,
monolithe intact, aucune intégration.

## Verdict d'abord

**Identifiabilité levée, tenue non démontrée.** Avec l'axe D
élargi déclaré (7 valeurs, exposant total d'agrégation
0 à 3 pas 0,5, contre D=1..3 avant), les deux paires ERA5
deviennent identifiables aux seuils inchangés : largeurs
IC95 dc1/dc2 = 0,618/0,553 primaire et 0,772/0,554
secondaire, toutes sous le seuil gelé 1,0, contre
1,360/0,438 et 1,226/0,594 avant. Mais la MAE log sur le
bloc B réservé échoue au seuil gelé 0,15 : 0,228 primaire,
0,289 secondaire, statut `MULTI_REFERENCES_NON_DEMONTREE`,
gradué `NON_VALIDEE` aux deux paires. Références apprises
proches de 0, jamais proches de 4. Élargir D rend les
références mesurables, il ne rend pas la forme couplée
prédictive au seuil déclaré sur ce champ.

En langage simple : avant, l'instrument refusait parce que
le premier seuil était trop flou. Maintenant il peut le
mesurer, et ce qu'il mesure ne prédit pas assez bien les
années réservées. Ce n'est ni une référence 4, ni une loi,
ni un régime, ni une prédiction démontrée.

## Protocole gelé

`checkpoints/multi_d_large/PROTOCOLE_GELE.md`, SHA-256
`5055cea1a047f145d3712b2166c7b27a2a347796e80b1534ee0b680d3adb839e`,
gelé et haché avant tout calcul de cette campagne, vérifié
par le script avant run. Aucun seuil déplacé après lecture.

Axe D déclaré honnêtement : D est l'exposant total
d'agrégation, pas un nombre d'axes spatiaux inventé ni une
dimension spatiale mesurée. D ∈ {0 ; 0,5 ; 1 ; 1,5 ; 2 ;
2,5 ; 3}. Construction constante : anomalies par mois
calendaire, climatologie par décennie séparée, lissage boîte
séparable fractionnaire de largeur L = b^(D/3) par axe
(temps, latitude, longitude), volume ~ b^D, noyau à
recouvrement exact, longitude circulaire, latitude et temps
en réflexion. Observable = variance population du champ
lissé de l'année. b ∈ {1, 2, 3, 4, 6}, condition = année,
normalisation par médiane des ancres b=1 du bloc A seulement.

Provenance : même réanalyse ERA5 (ECMWF/Copernicus) via
Open-Meteo, CC BY 4.0, grille mensuelle déjà provenancée
(`checkpoints/reel_tlog/donnees/PROVENANCE.md`, npz SHA-256
`e91ee64d…`), aucun téléchargement nouveau. Nature :
réanalyse, pas mesure de station directe. A = années
2000–2009, B réservé = 2010–2019, jamais vu en calibration.
Paires déclarées avant lecture : primaire
température/vent, secondaire température/précipitations.

## Résultats

700 lignes par paire (20 années × 7 D × 5 b), 280 points
hors ancre par bloc. Baselines : persistance de l'ancre
(route) ; construction D=1..3 précédente en comparateur
nommé, grille et construction différentes.

| Paire | Statut | Gradué | dc1 [IC95] | dc2 [IC95] | Largeurs IC95 | MAE log B | R2 B | Réduction vs persistance |
|---|---|---|---|---|---|---|---|---|
| Primaire température/vent | NON_DEMONTREE rc 0 | NON_VALIDEE | 0,176 [−0,134 ; 0,485] | 0,463 [0,186 ; 0,739] | 0,618 / 0,553 | 0,228 | 0,902 | 0,834 |
| Secondaire température/précipitations | NON_DEMONTREE rc 0 | NON_VALIDEE | −0,071 [−0,457 ; 0,315] | 0,126 [−0,151 ; 0,404] | 0,772 / 0,554 | 0,289 | 0,868 | 0,806 |
| Refus sans opt-in | REFUSE_FUITE_OU_DECOUPAGE rc 2 | NON_VALIDEE | — | — | — | — | — | — |

Détail primaire : s1=0,639, s2=0,849, couplages
a=−0,656, b=1,180, c=2,052, d=−0,776 ; MAE A 0,221,
MAE B u 0,201 / v 0,255, persistance B 1,373, condition
jacobienne 86,3. Seul échec nommé par la route : MAE log
test B 0,228 > 0,15 déclarée. La réduction vs persistance
(0,834 ≥ 0,20) et l'identifiabilité (largeurs ≤ 1,0,
pentes ≥ 0,05) tiennent ; le gradué fragile échoue sur la
seule MAE (R2 0,902 ≥ 0,50, réduction ≥ 0,20, IC ≤ 1,0).

Détail secondaire : s1=0,600, s2=0,913, couplages
a=−0,324, b=0,565, c=0,973, d=−0,235 ; MAE A 0,250,
MAE B u 0,219 / v 0,358, persistance B 1,489, condition
jacobienne 49,3. Même seul échec : MAE 0,289 > 0,15.

Comparateur D=1..3, construction différente nommée :
MAE B 0,167 primaire et 0,240 secondaire, refus non
identifiable. La construction D élargi identifie mieux
(largeurs dc1 presque divisées par deux) mais prédit moins
bien en MAE absolue sur B. Aucune supériorité globale
affirmée : les deux constructions échouent la tenue, pour
des raisons différentes et nommées.

## Limites nommées

- D exposant d'agrégation déclaré, pas dimension spatiale
  mesurée ; 7 valeurs de D corrélées par construction (même
  champ lissé), pas 7 mesures indépendantes. L'identifiabilité
  gagnée peut en partie venir de cette corrélation.
- Réanalyse, cellules anisotropes, réflexion aux bords,
  années non indépendantes, forme normale couplée imposée
  comme hypothèse de lecture, pas mécanisme démontré.
- Références apprises proches de 0 sur ce champ et cette
  construction ; aucune proximité à 4, aucune loi, aucun
  régime, prédiction toujours non démontrée.
- Monolithe intact avant/après : SHA-256
  `9e542869e12cffccb1738cdef47ebfa7d44e98b766b3e7408474042709e465c2`,
  version 2.10.0, aucune intégration, rien publié.

Fichiers : `checkpoints/multi_d_large/` (protocole gelé et
son SHA, script, tables, protocoles JSON, sorties,
`resultats.json`, `MANIFEST_SHA256.txt` vérifié 13/13).
