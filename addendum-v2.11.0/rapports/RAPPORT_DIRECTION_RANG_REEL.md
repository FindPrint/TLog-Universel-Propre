# Direction rang faible, bruit, réel ERA5, transfert — 29 décembre 2026

## Verdict
**Non tenu en faible/bruit et non démontré sur réel. Route 2.11.0 reste
descriptive étiquetée systèmes forts seulement; aucune modification du
monolithe dans ce lot.**

En simple: quand le signal est faible ou le bruit double, la direction
devient surtout NEUTRE. Sur ERA5, les deux familles sont souvent d'accord
sur l'étiquette, mais le test de stabilité gelé échoue partout — avec un
défaut de construction nommé ci-dessous.

## Provenance
Protocole gelé avant calcul `checkpoints/direction_rang_reel/PROTOCOLE_GELE.md`
SHA-256 `95a5ff4325f3f6dce3d748c3860fb90407774d431cb1d805a43a5dfcac257cd8`,
graines neuves 202702xx. Instrument monolithe 2.11.0 SHA `364fff8d…`,
bande neutre 0.15 inchangée, familles jamais moyennées.
ERA5: Open-Meteo Historical Weather API models=era5, réanalyse ECMWF/
Copernicus CC BY 4.0, grille mensuelle 2000-2019, SHA npz `e91ee64d…`,
détail `checkpoints/reel_tlog/donnees/PROVENANCE.md`. Réanalyse, pas
mesure de station. Transfert: SILSO solaire, NOAA CO2, FRED DGS10, USGS
débit, séries déjà provenancées même fichier.

## A Faible/bruit, vérité signe, 288 séries
Chargement a/2↔a, a∈{0.2,0.4,0.7}, bruit σ∈{1,2}, p=6 n=600.
- d_erank étiquette correcte poolée **28.8%** (porte ≥80% échouée),
  confinement 29.9%, divergence 27.8%, NEUTRE 70.8%.
- d_pr **43.4%**, confinement 40.3%, divergence 46.5%, NEUTRE 53.8%.
- Seule cellule parfaite: a=0.7 σ=1, 100% deux familles/directions.
  a=0.4 σ=1: d_pr 75-87.5%, d_erank 45.8-58.3%. σ=2 effondre presque tout.
Lecture: signe fort tenu hier ne généralise pas au faible; bande neutre
absorbe le signal faible plutôt que crier faux, ce qui est honnête mais
pas une lecture utilisable en faible.

## B ERA5 réel, 72 lectures, aucune vérité signe
Anomalies mois calendaire, variable×longitude, colonnes 12 latitudes,
240 mois, 6 fenêtres.
- Accord étiquettes familles **79.2%** (porte ≥80% manquée de peu):
  température 83.3%, précipitations 70.8%, vent 83.3%.
- NEUTRE d_erank 26.4%, d_pr 19.4%. COMPRESSION 37/72 deux familles.
- Stabilité bootstrap blocs gelée: stable≥80% **0%** deux familles,
  médiane ~49%. Porte B échouée.
Défaut de construction nommé, sans changer le verdict: bootstrap par
blocs réordonne le temps, donc delta dernier-premier tiers devient
aléatoire par construction; stabilité ~50% attendue même si lecture
réelle stable. Ce critère ne peut pas démontrer la stabilité temporelle.
Un retest exigerait nouveau protocole, ex. sous-périodes déclarées ou
jackknife années, jamais recyclage de ce lot en PASS.

## C Transfert scalaire dérivé, descriptif
Retards 0,1,2,3,6,12 étiquetés dérivés jamais indépendants.
Solaire désaccord COMPRESSION/NEUTRE; climat COMPRESSION/COMPRESSION;
finance NEUTRE/NEUTRE; hydrologie COMPRESSION/COMPRESSION.
Stabilités bootstrap 44.7-53.3%, même défaut de construction.
Aucune vérité, aucun transfert démontré.

## Limite à porter dans publication
Direction rang: signe démontré systèmes réservés forts/propres 72/72;
faible/bruit non tenu; réel ERA5 accord 79.2% sans vérité ni stabilité
démontrée; transfert non démontré. Référence 4, T_log loi, régime et
prédiction toujours non démontrés.
