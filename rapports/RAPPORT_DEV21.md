# Dev21 — épreuve externe de l'aiguillage gelé (chantier 1, 2026-12-28)
Protocole gelé avant résultats :
`checkpoints/dev21_externe/PROTOCOLE_DEV21.md`
SHA-256 `749f3031657c733e63a379ba51636aae1be794a38bbce904927e9b3b54d38502`.
Privé, rien publié. Monolithe inchangé avant/après :
`a17b6068c162633587f92816f8f61c42cdc0a1a8ca2f563d466aa4e6e5b02b2f`
(27 445 lignes, section 35). Seuil bruit dev20 inchangé :
0,04206727548990689 (≈ 0,0421), bande ambiguë [0,028045 ; 0,063101].
Aucune retouche, aucun rerun de réglage.

## Verdict, en langage simple
**L'aiguillage fonctionne comme garde-fou sur données réelles —
il s'abstient quand il ne sait pas — mais sa branche « lisse »
n'a jamais été choisie en externe (0/10 runs), et ses estimations
scan sont instables d'une fenêtre à l'autre. Ce n'est ni une
validation externe de l'exactitude (aucune vérité de seuil
n'existe pour ces séries), ni un échec du seuil : c'est la mesure
de ce que le seuil calibré en synthétique fait sur du réel.**

Primaires (série complète) : réponses 3/4, abstention 1/4
(climat, ambigu). Tous runs : réponses 7/10, abstentions 3/10,
routes `bruite_scan` 7, `ambigu` 3, `lisse_pics` 0.
Qualification 10/10 qualifiés, avertissement non bloquant
`integrite_source` 10/10. `verdict_regime = None` et
`prediction = NON_DEMONTREE` partout, comme gelé.
Stabilité train/test (lecture gelée) : climat non évaluable,
solaire **non stable** (écart 51,0 points de %), finance non
évaluable. Aucune prédiction, aucun régime, aucune conclusion
clinique (PDAC descriptif) ni financière.

## Chiffres — primaires
| Domaine | n | ratio bruit | ratio/seuil | route | estimation | position* | anti-bord |
|---|---|---|---|---|---|---|---|
| Climat CO2 | 825 | 0,034622 | 0,823 | ambigu, ABSTENTION | — | — | pics fam. 2016,04 à 84,2 % (non retenu) |
| Solaire SN | 3 335 | 0,211127 | 5,019 | bruite_scan | 1793,538 | 16,0 % | split 534/3335 = 16,01 %, score 0,312, EVALUABLE |
| Finance DGS10 | 1 408 | 0,064837 | 1,541 | bruite_scan | index 141 | 10,0 % | split 141 = minimum requis 141, score 1,978, EVALUABLE mais collé à la garde |
| PDAC (descriptif) | 178 | 0,919682 | 21,862 | bruite_scan | PROLIF −0,840 | 54,9 % de l'étendue | split 20/178 = 11,24 %, score 0,722, EVALUABLE |

\* Position dans l'étendue des valeurs du contrôle. Pour PDAC,
54,9 % de l'étendue ≠ 11,24 % des tumeurs : PROLIF est asymétrique,
les deux chiffres disent des choses différentes.
L'estimation rendue par la route est le meilleur de la grille
uniforme ; la grille raffinée du solaire complet lit 1792,373
(score 0,313 contre 0,312), écart nommé, pas corrigé.

## Chiffres — train70 / test30 (stabilité, descriptive)
| Domaine | train70 ratio → route, estimation (position) | test30 ratio → route, estimation (position) | lecture gelée |
|---|---|---|---|
| Climat | 0,056234 → ambigu, abstention | 0,088143 → bruite_scan, 2017,042 (52,2 %, split 129/248, score 3,442) | non évaluable |
| Solaire | 0,223229 → bruite_scan, 1791,874 (22,0 %, score 0,469) | 0,195799 → bruite_scan, 2004,373 (73,0 %, score 0,726) | **non stable, écart 51,0 points** |
| Finance | 0,068133 → bruite_scan, index 463 (47,1 %, score 3,266) | 0,053205 → ambigu, abstention | non évaluable |

## Lecture honnête, domaine par domaine
- **Climat** : la série la plus « lisse » à l'œil (tendance CO2)
  tombe dans la bande ambiguë en complet (0,0346) et en train
  (0,0562), et bascule bruité en test (0,0881). Mécanisme lisible :
  le ratio divise le bruit des différences par l'écart-type total ;
  une longue tendance gonfle le dénominateur et fait baisser le
  ratio. La route dépend donc de la fenêtre, pas seulement de la
  nature de la série. L'abstention complet est le comportement
  honnête ; le pic familles non retenu (2016,04, 84,2 %, près du
  bord haut 85 %) montre ce que la branche lisse aurait risqué.
- **Solaire** : bruité sans ambiguïté partout (ratio ~0,20,
  5× le seuil), mais le scan segmente les cycles : 1793 en complet
  et train, 2004 en test. Score faible en complet (0,312).
  Segmentation descriptive de cycles, pas transition démontrée —
  même limite que dev12, où le prospectif solaire était non tenu.
- **Finance** : complet juste au-dessus de la bande ambiguë
  (0,0648 contre borne 0,0631, ratio/seuil 1,541) : la route
  bruité tient à 3 % près. Estimation complet index 141, exactement
  au minimum anti-bord, alors que train lit index 463 (47,1 %) :
  ajouter le test déplace la lecture du centre au bord admissible.
  Test seul : ambigu, abstention. Aucune recommandation financière.
- **PDAC descriptif** : ratio 0,920, bruité massif, scan
  PROLIF −0,840, split 20/178 (11,24 %), score 0,722 — exactement
  la grille du rapport anti-bord (−0,840, 11,24 %, 0,722),
  cohérence vérifiée. 12 flux = 12 familles singletons (aucune
  corrélation > 0,90), pics familles médiane pondérée 0,502,
  pas d'abstention pics, mais la route scan ne les utilise pas.
  Aucune conclusion clinique, registre PDAC inchangé.

## Ce que dev21 établit et n'établit pas
Établit : qualification avant mesure tient 10/10 en externe ;
l'abstention ambiguë se déclenche sur du réel (3/10) au lieu de
forcer une route ; l'anti-bord scan est respecté partout
(7/7 EVALUABLE, dont 1 collé à la garde, finance complet) ;
aucun régime ni prédiction émis.
N'établit pas : l'exactitude d'aucune estimation (pas de vérité
externe) ; la branche `lisse_pics` en externe (0/10, mono-flux
climat/solaire/finance = 1 famille, abstention pics structurellement
impossible, limite nommée au protocole) ; la stabilité des
estimations scan (solaire non stable, finance déplacée, climat
route dépendante de la fenêtre) ; la transférabilité du seuil
0,0421 hors calibration synthétique A — les séries réelles à
tendance/cycles vivent près ou au-dessus de la bande.
Toute retouche du seuil ou de la bande exigerait un nouveau
protocole gelé avec calibration externe déclarée ; rien n'a été
retouché ici.

## Provenance et fichiers
Données dev12 réutilisées sans retéléchargement (provenances
`checkpoints/dev12/data/*provenance*.json`) : climat NOAA GML
Mauna Loa CO2 mensuel, entrée SHA-256 `82d6a67c…ab1`, n=825 ;
solaire WDC-SILSO SN V2.0 CC BY-NC, `3e5f4964…af1`, n=3 335 ;
finance FRED DGS10 hebdomadaire, `f2df92e6…a57`, n=1 408.
PDAC TCGA-PAAD descriptif, `f450113c…20a5`, n=178 tumeurs,
contrôle PROLIF axe externe. Hashes complets au protocole.
`checkpoints/dev21_externe/` : protocole + SHA, `analyse_dev21.py`
(lecture seule), `resultats/` 10 JSON de route, `synthese_dev21.json`,
journaux (dont une tentative 1 échouée avant tout résultat,
`/usr/bin/time` absent, conservée), `MANIFEST_SHA256.txt`.
Durée des 10 runs : ~15 s mural. Privé, rien publié, original intact.
