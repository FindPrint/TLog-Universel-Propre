# Guide des fichiers / File guide
| Chemin | Rôle | Ne pas confondre avec |
|---|---|---|
| README.md / README.en.md | Entrée, limites, version courante | Bilan historique |
| BILAN_COMPLET.md | État au 28 déc. 2026 | État courant (addenda) |
| PROVENANCE.md | Sources, licences tierces, exclusions, hachages | Licence MIT du code |
| CITATION.cff / LICENSE | Citation ORCID / MIT code+textes originaux | Licences des données tierces |
| code/ | Monolithe historique 2.10.0 du dépôt initial | Version courante en addendum-v2.12.0/ |
| addendum-vX.Y.Z/ | Campagne datée : README, provenance, rapports, protocoles, checkpoints, manifeste | Dépôt entier |
| rapports/ protocoles/ resultats/ figures/ | Campagnes initiales (67 rapports) | Addenda ultérieurs |
| docs/ | Reproduction, glossaire, parcours, guide, errata, accessibilité | Rapports de campagne |
| examples/ | Exemple minimal synthétique étiqueté | Preuve réelle |
| tools/verifier_depot.py | Vérification une commande, échec bruyant | Preuve scientifique |
## Dictionnaire CSV (générique)
Chaque campagne publie son dictionnaire propre quand des CSV sont livrés. Colonnes fréquentes : identifiant de ligne/fenêtre ; groupe/sujet (unité d'indépendance) ; bloc calibration/réservé ; étiquette déclarée ; traits/flux numériques ; score ; baseline ; gain = score − baseline hors échantillon. Lire le dictionnaire de la campagne avant toute réutilisation ; une colonne sans définition ne doit pas être interprétée.
