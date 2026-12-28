# PROTOCOLE GELÉ — Figures micro/méso/macro (prototype externe)

Gel : 2026-12-28, avant tout résultat de ce chantier. Aucune modification du
monolithe propre `monolith/TLog_Universel_Propre.py` v2.4.0
(SHA-256 relevé avant gel : 6f1b6fc48b46173415cd3b67ae8f2d1e4e49bbc678e9a297ba78759dae37c8c1).
Prototype 100 % externe, privé, rien publié. Théorie C1–C8 inchangée.
`verdict_regime` candidat seulement via portes ; prédiction et T_log non démontrés :
ce chantier ne peut ni les démontrer ni les améliorer algorithmiquement.

## Question de Zackary
Ajouter des images sur chaque analyse micro/méso/macro peut-il aider
(1) les étiquettes, (2) la prédiction, (3) la théorie, (4) la lecture humaine ?

## Principe directeur (énoncé avant résultats)
Une figure dérivée du même JSON ne contient aucune information nouvelle :
elle ne peut pas améliorer étiquettes ni prédiction côté algorithme
(traitement de données). Elle peut seulement, en hypothèse, changer la
lecture humaine (vitesse, erreurs, repérage d'artefacts). Aucun test humain
réel n'est possible dans ce chantier : proxy automatisé nommé ci-dessous,
qui ne vaut pas preuve humaine.

## Systèmes (vérité connue sauf réel)
- S1 TRANSITION : contrôle x∈[0,100], n=400, graine 20261228.
  flux_A : saut de moyenne à x=40 ; flux_B : saut à x=55 (suit) ;
  flux_C : bruit seul. Vérité : A mène, B suit, C rien.
- S2 STATIONNAIRE (témoin) : x∈[0,100], n=400, 3 flux AR(1) φ=0,5 sans saut.
  Vérité : aucun seuil, abstention attendue.
- S3 SIGMOÏDE LISSE : x∈[0,100], n=400, flux = logistique centrée 50,
  largeur 8, + bruit faible ; 2e flux sigmoïde centrée 50 largeur 14.
  Vérité : transition lisse, pas de cassure franche.
- S4 RÉEL : solaire dev12 (`checkpoints/dev12/data/solaire.csv`, t,valeur,
  provenance dans dev12) — vérité inconnue, lecture seulement.

## Analyses (routes du monolithe, en lecture seule, sorties JSON)
Par système synthétique : `--rotation` (contrôle x), `--ancres` sur flux_A,
`--cascade` si la route l'accepte sur le même CSV. Réel : `--ancres` valeur.
Paramètres réduits et déclarés : n-null et n-boot petits (prototype),
graines fixes. Tout échec de route est rapporté, pas contourné en silence.

## Figures (matplotlib, PNG, 3 échelles)
- MICRO (par système) : flux bruts vs contrôle, seuil(s) vertical(aux),
  zone d'instabilité ombrée si présente dans le JSON, seuils de cascade
  en marques. Étiquette candidat/abstention/lisse en titre, jamais un
  verdict de régime hors portes.
- MÉSO (par système synthétique) : rotations — seuil selon le flux cible
  (qui mène / qui suit) ; ancres C1–C8 — rangs/champs vs bande nulle si
  présente dans le JSON, sinon valeurs brutes nommées telles quelles.
- MACRO (tous systèmes) : carte systèmes × (étiquette, position du seuil
  en % du contrôle, largeur de zone en %), abstentions explicites.

## Test d'aide — proxy automatisé (pas un humain)
Extraction depuis les PNG seuls, par couleur de légende déclarée :
position pixel de la ligne de seuil et bornes de la zone ombrée,
converties en coordonnées données via la boîte d'axes enregistrée dans
un sidecar technique (équivalent machine de « lire l'axe ») ; couleur des
cellules macro décodée en étiquette. Comparaison au JSON (erreur 0 par
construction pour les nombres seuls).
Mesures : erreur de lecture du seuil et des bornes de zone (% de l'étendue
du contrôle), étiquettes macro correctes, ordre meneur/suiveur lu sur
micro/méso, faux candidat visuel (S2/S3 montrés candidats), champs
numériques du JSON non récupérables depuis la figure (perte), ambiguïtés
(zone plus étroite que 3 px, lignes confondues, étiquette absente).

## Critères chiffrés gelés
- LECTURE : erreur médiane de seuil ≤ 1,0 % de l'étendue ET erreur médiane
  des bornes de zone ≤ 2,0 % → figure fidèle en lecture grossière.
- ÉTIQUETTE : 100 % des cellules macro décodées correctement.
- AJOUT : ≥ 3 relations correctement lues depuis les figures seules parmi
  {A avant B, C sans seuil marqué, S2 abstention, S3 lisse/non-franc,
  zone ≠ point} ET aucun faux candidat visuel sur S2/S3.
- PERTE : si > 50 % des champs numériques du JSON ne sont pas récupérables
  depuis la figure → verdict obligatoire « la figure ne remplace pas le JSON ».
- DÉCISION : intégration opt-in OUI si LECTURE + ÉTIQUETTE + AJOUT passent ;
  NON sinon. Même si OUI : opt-in seulement, JSON reste la source, aucune
  étiquette ni prédiction nouvelle issue des figures.
- Étiquettes/prédiction/théorie : verdict séparé, fondé sur le principe
  directeur + artefacts éventuellement visibles (bord, lisse vs cassure) ;
  aucune amélioration ne sera revendiquée sans test humain ou test
  d'étiquetage indépendant, absents ici.

## Limites nommées d'avance
Proxy pixel ≠ lecteur humain (pas de vitesse, pas de compréhension mesurées) ;
OCR absent (tesseract non installé) donc texte des figures non relu par machine ;
4 systèmes seulement ; paramètres nuls/bootstrap réduits ; réel solaire sans
vérité terrain ; figures dérivées du JSON, donc test de fidélité de rendu,
pas d'apport d'information.
