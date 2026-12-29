# Erratum gel v2.3 — avant tout run

29 décembre 2026, avant la première cellule (0 checkpoint produit) :
les chemins du runner passent de `Path.home()` à des chemins absolus
`/home/hatch/...`, car l'unité systemd a HOME=/root et le premier lancement
a échoué à l'import sans produire aucune cellule. Aucun paramètre, critère,
graine ni compte modifié. Hashes regénérés dans GEL_SHA256.txt.
