# Dev13 gelé avant résultats 2026-12-27 21h34 go Zackary
Domaines dev12: climat CO2 mensuel, solaire mensuel, finance hebdo.
Prétraitement causal fenêtre seulement: détendance linéaire fenêtre,
désaisonnalisation période 12 climat/solaire, 52 finance, moyennes
par phase dans fenêtre passée seulement. Brut comparé même règle.
Fenêtre W=240 mois/260 sem, pas 6/4, horizon futur H=24/26.
Score alerte: z fenêtre [lag1, log tau approx, log variance] moyenne.
Seuil calibré première moitié positions (quantile 90 scores),
prospectif seconde moitié seulement. Événement futur: |moyenne H -
moyenne fenêtre| > 1 écart-type fenêtre. Critères écrits: sens>=0.5,
spec>=0.8, lead=H pas. Aucun réglage après lecture. Privé.
