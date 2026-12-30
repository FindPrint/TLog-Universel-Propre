# Amendement acquisition — bras 2b parole
Date: 2026-12-30 (America/Toronto), avant éligibilité et avant toute
batterie. Premier lancement arrêté RuntimeError locuteurs 0 après
téléchargement et hash de l'archive officielle (2428923189 octets,
SHA-256 af14739ee7dc311471de98f5f9d2c9191b18aedfe957f4a6ff791c709868ff58):
les noms de membres tar ne correspondent pas au motif exact
mot/fichier attendu par le parseur (préfixe de chemin). Aucune
éligibilité jugée, aucune batterie, aucun mix, aucune valeur lue.
Correction: normaliser le nom de membre en retirant un préfixe ./
éventuel avant découpage, et appliquer la même normalisation à la
sélection des fichiers voulus. Portes, partage, axe, conditions et
seuils inchangés.
