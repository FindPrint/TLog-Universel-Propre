# Dev14 gelé avant résultats 2026-12-27 21h36 go Zackary
Mêmes 3 domaines dev12/13, mêmes W/pas/H/périodes.
Alerte: score dev13 sur résidus fenêtre passée seulement
(détendance linéaire + désaisonnalisation par phase, fenêtre).
Événement: modèle tendance+saison ajusté fenêtre passée seulement,
extrapolé causalement sur horizon H, résidus futurs;
événement si |moyenne résidus futurs| > 1 écart-type résidus fenêtre.
Seuil alerte quantile 90 première moitié positions, prospectif
seconde moitié. Critères: sens>=0.5, spec>=0.8, lead=H.
Comparaison dev13 prétraité événement niveau. Aucun recyclage.
Privé, tests hors monolithe, rien publié.
