# Flux dérivés, séries courtes et longues — rapport

Date: 2026-12-28. Privé, rien publié, monolithe 2.10.0 intact SHA-256 `9e542869e12cffccb1738cdef47ebfa7d44e98b766b3e7408474042709e465c2`, aucune intégration.

## Verdict simple
**Hypothèse non démontrée en l'état, et inverse long terme réfutée sur ce banc.** Les dérivés mathématiques exposent une information déjà présente et aident nettement certains systèmes, surtout variance, corrélation et fréquence. Mais en confirmatoire neuf, séries courtes, le gain est trop petit et la localisation ne s'améliore presque pas. En séries longues, les dérivés aident **plus**, pas moins. Donc pas de seuil fixe intégré maintenant.

Un dérivé ne crée pas d'information nouvelle au sens de Shannon: il réexprime les flux de base sous une forme que l'estimateur lit mieux. L'utilisateur doit fournir les flux; le pipeline peut montrer des exemples agnostiques, pas inventer silencieusement des flux puis les compter comme indépendants.

## Protocoles gelés et provenance
- V1 gelé avant calcul, SHA `1a131177...`: scan brut. Échec instructif: il confond lien et cassure, tendance/sigmoïde témoins donnent de grands scores; témoin hétéroscédastique réservé active la volatilité. Aucun seuil V1 réutilisé.
- V2 gelé avant calcul V2, SHA `fc52ded3...`: cassure au-delà du lisse, résidualisation base lisse fixe, graines neuves, familles confirmatoires neuves.
- Données simulées par les scripts du lot, aucun réel, aucun PDAC. Longueurs n=40,80,160,320,1280,5120. Base utilisateur 2 flux. Ensembles: A base; B 20 flux dérivés vote par flux; C mêmes dérivés familles un vote; D duplication linéaire contrôle gonflement; E oracle 8 flux indépendants vrais; F exemples fixes 9 flux familles un vote.
- Dérivés causaux seulement: différences/retards, écart à moyenne mobile, volatilité mobile, pente locale, EMA, carré, valeur absolue, produits croisés. Aucun futur.
- Sélection V2: 120 séries/système/longueur, transitions moyenne/variance/corrélation/fréquence, témoins AR/tendance/sigmoïde/périodique. Confirmatoire V2: transition réservée coefficient AR 0,10 vers 0,75, témoins réservés moyenne+variance lisses et AR tanh stationnaire.

## Résultats V2, cassure au-delà du lisse

Court n<=320, confirmatoire poolé par moyenne des longueurs:

| Ensemble | AUC rang | Puissance | Fausses | Erreur localisation médiane |
|---|---:|---:|---:|---:|
| A base | 0,503 | 0,044 | 0,071 | 0,259 |
| B dérivés naïfs | 0,471 | 0,065 | 0,100 | 0,287 |
| C dérivés familles | 0,526 | 0,048 | 0,068 | 0,255 |
| D duplication | 0,503 | 0,054 | 0,073 | 0,262 |
| E oracle indépendant | 0,474 | 0,054 | 0,114 | 0,300 |
| F exemples fixes | 0,503 | 0,062 | 0,072 | 0,250 |

Porte gelée court: C gagne +0,023 AUC contre A, sous +0,03 exigé; localisation -1,5% seulement, sous -15% exigé; fausses 6,8% sous 7,5%; gain conditionnel ΔAUC environ 0,000, sous 0,02. **Porte non tenue.** F ne gagne rien en AUC confirmatoire court.

Sélection court, mêmes ensembles: A AUC 0,492, C 0,575 (+0,083), F 0,531 (+0,039), D 0,486. Les dérivés aident donc les familles sélection, mais le gain ne généralise pas assez à la famille réservée. C'est exactement pourquoi la porte confirmatoire existe.

Long n>=1280, confirmatoire:

| Ensemble | AUC rang | Puissance | Fausses | Localisation |
|---|---:|---:|---:|---:|
| A base | 0,777 | 0,521 | 0,156 | 0,260 |
| B dérivés naïfs | 0,847 | 0,629 | 0,121 | 0,000 |
| C dérivés familles | 0,912 | 0,762 | 0,098 | 0,000 |
| E oracle | 0,865 | 0,696 | 0,167 | 0,300 |
| F exemples | 0,881 | 0,613 | 0,096 | 0,000 |

Gain C contre A long: +0,135 AUC. **Inverse long terme réfutée ici:** plus de points rend les dérivés plus lisibles, le bruit d'estimation baisse. Familles un vote contient partiellement les fausses, 9,8% contre 12,1% naïf, mais reste au-dessus de 5% nominal parce que les témoins réservés diffèrent des témoins sélection.

Nombre de dérivés emboîtés pour 90% du gain oracle, sélection: aucun à n=40/80, 6 à n=160, 10 à n=320/1280/5120. Encore l'inverse de « beaucoup en court, peu en long » sur ce banc: en très court, ajouter ne suffit pas; en long, davantage de dérivés deviennent exploitables.

## Information conditionnelle: exposée, pas créée
Classification avant/après par résumés, validation croisée par série.
- Sélection court: ΔAUC C +0,199, F +0,196, oracle E +0,054; baisse log-loss C 0,439. Les dérivés exposent variance/corrélation/fréquence que les résumés de niveau lisent mal. Ils battent même l'oracle de niveau, preuve que ce n'est pas de l'information nouvelle, c'est une meilleure lecture.
- Confirmatoire court: base déjà AUC 0,999-1,000 parce que le résumé autocorrélation lit directement le changement AR; ΔAUC C environ 0,000, baisse log-loss 0,028. Plafond, pas absence totale d'utilité, mais porte ΔAUC non tenue.
- Long confirmatoire: ΔAUC 0,000 au plafond, log-loss gain C 0,019.

## Corrélations et nombre effectif
Confirmatoire, médianes:
- B dérivés: moyenne |r| 0,246 à n=40 vers 0,118 à n=5120; nombre effectif 6,66 vers 9,11 pour 20 flux affichés.
- F exemples: |r| 0,256 vers 0,129; nombre effectif 4,55 vers 5,51 pour 9 flux.
- D duplication linéaire: |r| environ 0,56-0,58; nombre effectif 1,96-1,99 pour 8 flux affichés. Le contrôle montre le gonflement pur: compter les colonnes ment, le nombre effectif dit vrai.
- Oracle E: nombre effectif 5,87 vers 7,97 pour 8 flux.

Donc les bons dérivés ne sont pas de simples copies: ils augmentent le nombre effectif. Mais 20 colonnes ne valent jamais 20 flux indépendants.

## T_log et long terme
Avec d_eff ci-dessus, `(d_eff-4)ln(n)` chez les témoins confirmatoires:
- B: 10,6 à n=40, 17,0 à 80, 23,2 à 160, 28,8 à 320, 38,1 à 1280, 45,8 à 5120.
- F: 2,2, 4,5, 6,5, 8,6, 11,9, 13,9.
- A base: négatif, -7,6 vers -17,2.

Ton intuition ln(n) est juste sur le risque: si d_eff dépasse 4 à cause des dérivés, un seuil fixe sur T_log brut finira par alerter sur des témoins longs. La correction n'est pas « moins de flux en long » d'après ce banc, c'est **ne jamais seuiller T_log brut sans normalisation par n et calibration témoin par longueur**, et compter les familles, pas les colonnes.

## Ablation et rotation
Ablation C sélection: retirer volatilité fait chuter AUC n=320 de 0,567 à 0,502 et n=1280 de 0,729 à 0,684; retirer niveau améliore souvent la cassure, 0,628 à n=320 et 0,676 à 1280 selon longueur, parce que le niveau porte le lien lisse. Croisé aide en court sélection, retrait n=80: 0,604 vers 0,620 en fait amélioration, donc instable; confirmatoire long volatilité porteuse, retrait 0,831 vers 0,696.
Familles les plus informatives ici: volatilité d'abord, non-linéaire ensuite, différence utile selon système, niveau à séparer du verdict cassure, croisé seulement si l'utilisateur fournit au moins deux flux réels.
Rotation axe de contrôle par tri sur un flux: AUC confirmatoire proche 0,5, dispersion localisation 0,21-0,35. Trier par un flux détruit l'axe; ce n'est pas une rotation valide pour seuiller. La rotation honnête reste: chaque flux utilisateur en contrôle déclaré, autres analysés, familles un vote, jamais dérivé en contrôle sans le nommer.
Zones V1 bootstrap blocs: écart-type localisation médian environ 0,23, IQR environ 0,41-0,45. Un point de seuil court sans zone serait malhonnête.

## Seuil fixe: pas intégré, forme candidate seulement
La porte gelée échoue, donc aucun seuil fixe n'entre dans le monolithe. Forme candidate à tester sous nouveau protocole si Zackary veut continuer:
1. L'utilisateur fournit les flux. Le pipeline ne crée aucun flux compté. Il peut afficher les exemples F comme recettes à appliquer par l'utilisateur, étiquetées dérivées, familles déclarées.
2. Garde d'admission fixe candidate: nombre effectif au moins 3, moyenne |r| au plus 0,75, familles au moins 3, sinon avertissement « flux insuffisants ou trop corrélés », pas verdict.
3. Aucun seuil sur nombre brut de colonnes ni T_log brut. Seuil de score calibré par longueur n et par familles, ou score normalisé divisé par une fonction déclarée de ln(n) validée sur témoins.
4. Court n<=320: exiger zone d'instabilité et abstention si zone large; ne pas promettre que beaucoup de dérivés réparent le manque de points.
5. Long: dérivés permis, familles un vote obligatoire, calibration fausses par n obligatoire à cause ln(n).

## Ce que ça veut dire et ne veut pas dire
Veut dire: dérivés causaux bien choisis, regroupés en familles, exposent de vraies structures et augmentent le nombre effectif sans duplication pure; ils aident surtout quand n grandit.
Ne veut pas dire: information nouvelle créée, seuil universel démontré, beaucoup de flux obligatoires en court, inverse long terme, régime ou prédiction démontrés. Référence 4, T_log loi, régime et prédiction restent non démontrés.

## Fichiers
- `checkpoints/flux_derives_court/PROTOCOLE_GELE.md`, `PROTOCOLE_GELE_V2.md`
- `checkpoints/flux_derives_court/run_flux_derives.py`, `run_flux_derives_v2.py`
- `checkpoints/flux_derives_court/resultats.json`, `resultats_v2.json`
- `checkpoints/flux_derives_court/MANIFEST_SHA256.txt`
