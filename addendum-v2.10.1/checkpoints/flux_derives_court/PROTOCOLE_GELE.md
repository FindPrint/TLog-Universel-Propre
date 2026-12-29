# Protocole gelé — flux dérivés, séries courtes et longues
Date: 2026-12-28, avant tout calcul de ce lot. Privé, monolithe intact, aucune intégration sans porte confirmatoire.

## Question de Zackary
Une série courte a-t-elle besoin de beaucoup de flux ? Si les flux indépendants n'existent pas, des dérivés mathématiques des flux existants peuvent-ils apporter une information nouvelle sans gonfler artificiellement les corrélations ? Faut-il un seuil fixe dans le pipeline, l'utilisateur ajoutant les flux, le pipeline ne créant pas les flux sauf exemples agnostiques et universels ? Beaucoup de flux en court terme, inverse en long terme, notamment parce que T_log gonfle en ln(n) ?

## Distinction théorique gelée
Un dérivé déterministe ne crée pas d'information de Shannon au-delà des flux de base (inégalité de traitement des données). Il peut seulement exposer, sous forme utile à un estimateur fini, une information déjà présente. Le test mesure donc un gain d'estimation conditionnel, pas une création d'information. Un oracle de flux indépendants vrais sert de borne supérieure distinguant information nouvelle réelle et réexpression.

## Banc
- Longueurs n = 40, 80, 160, 320, 1280, 5120. Court: n<=320. Long: n>=1280.
- Flux de base utilisateur: 2 flux. Oracle indépendant: 8 flux vrais indépendants conditionnellement au régime.
- Systèmes transition, cassure vraie à fraction 0,50: saut de moyenne, saut de variance, saut de corrélation, changement de fréquence. Famille réservée confirmatoire: saturation non linéaire.
- Témoins sans cassure: AR(1) stationnaire, tendance lisse, sigmoïde lisse, périodique stationnaire. Famille témoin réservée: bruit hétéroscédastique lisse sans cassure.
- Sélection: graines 2026122801..., 160 séries par système et longueur. Confirmatoire: graines neuves 2026122901..., famille transition et témoin réservées, mêmes n et effectifs. Aucun réglage après lecture confirmatoire.

## Ensembles comparés
A base seule (2 flux).
B base + tous dérivés naïfs (familles niveau/différence/volatilité/non-linéaire/croisé), vote par flux.
C mêmes dérivés, familles un vote (moyenne z intra-famille puis vote famille).
D base dupliquée/transformée linéairement (contrôle gonflement pur).
E oracle 8 flux indépendants vrais.
F exemples recommandés fixes seulement: différence lag1, écart à moyenne mobile causale, volatilité mobile causale, produit croisé; familles un vote. Aucune sélection par série, aucune formule de domaine.

Dérivés causaux seulement: retards/différences, moyenne et écart-type mobiles trailing, pente locale trailing, EMA, carré, valeur absolue, produit croisé, différence normalisée. Aucun futur, aucun ajustement sur toute la série pour créer un flux.

## Mesures
- Information conditionnelle pratique: gain ΔAUC et baisse log-loss, validation croisée par série, classification régime avant/après à partir de résumés, base contre base+dérivés; oracle comme borne.
- Corrélation: moyenne |r| hors diagonale, nombre effectif de flux par ratio de participation des valeurs propres, conditionnement.
- Lien/rang: AUC du score de scan transition contre témoins.
- Cassure: score maxsep standardisé sur splits 0,15..0,85, fausses alertes témoins au seuil calibré sélection seulement (quantile 95 témoins sélection par n et ensemble), puissance transitions au même seuil.
- Seuil/localisation: erreur absolue médiane de fraction estimée contre 0,50, zone d'instabilité par bootstrap de blocs descriptif sur sous-échantillon.
- Ablation: retrait famille par famille. Rotation: chaque flux de base puis dérivé représentatif en axe de contrôle, autres analysés; rapporter dispersion et fausses lectures témoins.
- Long terme/T_log: croissance témoin de (d_eff-4)ln(n), du score naïf et du score familles; nombre de dérivés nécessaire pour atteindre 90% du gain oracle par n.

## Portes gelées
Porte court terme tenue si, en confirmatoire n<=320 poolé et au moins 3/4 longueurs courtes:
1. F ou C améliore AUC rang d'au moins +0,03 contre A et erreur localisation baisse d'au moins 15%;
2. fausses alertes témoins <=7,5% au seuil sélection;
3. gain conditionnel ΔAUC >=0,02;
4. nombre effectif augmente d'au moins +1,0 sans moyenne |r| >0,75 pour l'ensemble recommandé;
5. D contrôle gonflement ne satisfait pas 1-3 ensemble.
Porte inverse long terme tenue si à n>=1280 le gain C/F contre A est <+0,01 AUC ou fausses alertes/score témoin croissent avec n en vote naïf B, et familles un vote contient cette croissance.
Seuil fixe proposé seulement si les deux portes tiennent: recommandation d'exemples dérivés seulement sous n<=320, refus/alerte si nombre effectif <3 ou moyenne |r|>0,75, jamais création automatique par le pipeline; l'utilisateur fournit les flux, le pipeline peut montrer les exemples F.
Si une porte échoue: aucune intégration, aucune substitution d'ensemble après coup, résultat nommé non démontré/partiel selon portes.

## Provenance
Données simulées par ce lot, générateurs et graines dans le script. Aucune donnée réelle, aucun PDAC. Monolithe 2.10.0 SHA 9e542869... vérifié avant/après, non modifié.
