# Protocole gelé V2 — cassure au-delà du lisse
Date: 2026-12-28, après échec du score primaire V1, avant tout calcul V2.

## Raison, sans recyclage
V1 a montré que le scan brut confond lien et cassure: tendance/sigmoïde témoins produisent de grands scores, et le témoin hétéroscédastique réservé active les dérivés de volatilité. Aucun seuil V1 n'est réutilisé. V2 teste la question avec le score de cassure déjà doctrine du pipeline: marche au-delà d'une tendance lisse. Graines neuves, familles confirmatoires neuves jamais calculées dans ce lot.

## Score
Pour chaque flux, résidualisation sur base lisse fixe: constante, linéaire, quadratique, sin/cos 1 et 2 cycles sur la série. Puis scan de marche standardisé splits 0,15..0,85 sur résidus, agrégation RMS par flux ou familles un vote. Lien brut rapporté séparément, jamais mélangé au verdict cassure.

## Banc
Mêmes n=40,80,160,320,1280,5120; 120 séries/système/longueur.
Sélection graines 2026123001: transitions moyenne/variance/corrélation/fréquence; témoins AR/tendance/sigmoïde/périodique.
Confirmatoire graines 2026123101: transition réservée changement de coefficient AR(1) 0,10 vers 0,75; témoins réservés moyenne+variance sinusoïdales lisses et AR non linéaire stationnaire tanh.
Mêmes ensembles A base, B dérivés naïfs, C dérivés familles un vote, D duplication linéaire, E oracle 8 indépendants, F exemples fixes familles un vote. Mêmes dérivés causaux V1.

## Mesures et portes
Identiques à V1: AUC rang cassure, puissance/fausses au q95 témoins sélection par n/ensemble, localisation, gain conditionnel ΔAUC/log-loss par résumés, corrélation/nombre effectif, (d_eff-4)ln(n), ablation familles, rotation contrôles, zones profil.
Porte court confirmatoire n<=320: C ou F AUC >=A+0,03 poolé et 3/4 longueurs, localisation -15%, fausses <=7,5%, ΔAUC conditionnel >=0,02, d_eff +>=1 et moyenne |r|<=0,75, D ne passe pas ensemble.
Porte inverse long n>=1280: gain C/F <+0,01 AUC ou croissance fausses/score témoin B avec n contenue par C.
Seuil fixe proposé seulement si deux portes tiennent. Sinon aucune intégration.
