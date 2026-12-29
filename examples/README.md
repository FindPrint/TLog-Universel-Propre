# Exemple minimal / Minimal example
Données **synthétiques**, générées pour l'exemple, étiquetées comme telles : elles ne prouvent rien sur le réel.
```bash
python3 addendum-v2.12.0/monolith/TLog_Universel_Propre.py --verify
python3 addendum-v2.12.0/monolith/TLog_Universel_Propre.py --capabilities
```
Pour vos données : CSV UTF-8, une ligne d'en-tête, colonnes numériques nommées sans ambiguïté, axe et groupes déclarés selon la route choisie (`--help` / `--capabilities`). Commencez par `--qualification`, lisez les refus (code 2) comme des résultats, déclarez une baseline simple avant tout score, et gardez un réservé disjoint par groupe. Ne mettez jamais de données identifiables dans un exemple public.

## Commande exacte (données synthétiques, graine 20261229)
```bash
python3 addendum-v2.12.0/monolith/TLog_Universel_Propre.py --qualification --input examples/synthetique.csv --column flux_a --order ordered_time
```
Sans `--column`, refus nommé « colonne ambigue » : la première colonne (souvent l'axe/contrôle) n'est jamais mesurée en silence. C'est le comportement attendu, pas un bug. Dictionnaire : `pas` = index synthétique, `flux_a/flux_b` = sinus/cosinus + bruit gaussien, aucune signification réelle.
