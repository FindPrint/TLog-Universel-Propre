# Protocole gelé — garde nombre effectif
Date: 2026-12-28 16h30 EST, avant tout calcul du lot. Privé, rien publié.
## Question
La garde candidate tient-elle sur graines neuves et systèmes réservés jamais calculés dans le lot flux dérivés: nombre effectif >=3, moyenne |r| <=0,75, familles déclarées >=3, familles un vote, score de cassure calibré par longueur n, zone obligatoire en court. L'utilisateur fournit les flux; les exemples dérivés sont étiquetés recettes, jamais créés ni comptés indépendants par le pipeline.
## Banc
Longueurs n=40,80,160,320 court; 1280,5120 long. Base 2 flux utilisateur.
Calibration seuils: témoins ar/trend/sigmoid/periodic, graines 2026124101, 160 séries/système/n, seuil q95 par n et ensemble.
Évaluation réservée graines 2026124201, 120 séries/système/n:
- transitions réservées: retournement signe couplage, amortissement oscillation, taux de rafales, queues lourdes;
- témoins réservés: chirp lisse, GARCH stationnaire, mémoire longue fractionnaire approchée, carte logistique stationnaire bruitée.
Ensembles: A base; F exemples fixes 9 flux 5 familles; C 20 dérivés 5 familles; D duplication linéaire 8 colonnes famille unique déclarée; G duplication + bruit faible 8 colonnes 4 familles déclarées adversarial; H volatilité seule 4 flux 1 famille.
Score: cassure au-delà du lisse V2, résidualisation base lisse fixe, scan marche splits 0,15..0,85, familles un vote. Admission garde calculée par série avant score rapporté; refus = abstention, aucun verdict. Zone = largeur profil >=90% du pic, rapportée 100% en court.
## Portes d'intégration, toutes requises
1. Admission F et C >=80% chaque régime court/long; rejet D,G,H >=95% poolé.
2. Fausses alertes parmi admis F et C <=7,5% court et long poolés.
3. Gain AUC admis F ou C contre A >=+0,03 court, >=0,00 long, sans baisse puissance >0,05 au seuil calibré par n.
4. Localisation médiane F ou C améliore A d'au moins 10% en court et ne dégrade pas >10% en long.
5. Duplication D/G ne passe pas ensemble admission+fausses+gain.
Si une porte échoue: aucune intégration, monolithe intact, exemples seulement.
