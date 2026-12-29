# Lecteur externe — difficultés anticipées et réponses

Relu du point de vue d'un lecteur qui ne connaît ni l'auteur, ni l'historique, ni le vocabulaire.

| Difficulté probable | Réponse dans le dépôt |
|---|---|
| « Universel » sonne comme loi prouvée | Limites en tête du README FR/EN : procédure partout, référence apprise/déclarée, science non démontrée |
| Quelle version utiliser ? | README nomme 2.12.0 courante + chemin + SHA ; racine `code/` étiquetée historique 2.10.0 |
| Trop d'addenda, par où commencer ? | Carte des addenda avec verdict honnête par version ; lecture 15 minutes |
| Jargon C1–C8, nul, anti-bord, AUC | `docs/GLOSSAIRE.md`, théorie en une page |
| Reproduire sans contexte | `docs/REPRODUCTION.md` : venv, commandes, sorties attendues, dépannage, manifeste |
| Données absentes ou licence floue | `PROVENANCE.md` : sources, licences tierces non relicenciées, exclusions nommées, hachages |
| Usage médical tentant | Non-diagnostic, non certifié, aucune conclusion clinique, en tête |
| SHA/selftest pris pour preuve scientifique | Dit explicitement : intégrité/contrats logiciels seulement |
| Anglophone perdu | README.en.md complet, glossaire bilingue des termes clés |
| Accessibilité | Markdown texte, tableaux simples, aucun sens porté seulement par une image/couleur, liens relatifs |
| Critiquer sans se perdre | CONTRIBUTING : issue reproductible en 6 éléments, jamais de données sensibles |
| Sécurité / secrets | SECURITY.md, code de conduite, contribution sans données identifiables |
| Citer correctement | CITATION.cff, ORCID, licence MIT limitée au code/textes originaux |

Limites restantes assumées : rapports de campagne majoritairement en français ; pas de DOI ; pas de revue par les pairs ; Windows/macOS non garantis ; certaines données tierces à retélécharger chez leur source pour licence.
