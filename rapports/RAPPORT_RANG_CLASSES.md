# Rang par classe C1-C8, deux façons — rapport (2026-12-27 21h59)

## Verdict
Oui, possible et intégré : chaque classe C1 à C8 a maintenant son
rang percentile individuel 0-100 à côté du composite, jamais moyenné
en verdict, alarme toujours None. Validation gelée : critère du
composite borné NON TENU dans les deux façons (médiane AUC 0,660
inter-domaines, 0,649 causal, pour 0,70 exigé). Le rang par classe
est un produit descriptif honnête, pas une alarme, prédiction non
démontrée.

## Produit monolithe
Section 33 étendue, route `--private-rang` inchangée plus sortie
`rang_par_classe_c1_c8` et `--n-null-rang` (défaut 10).
Représentants : C1 moins_log_ratio_ecart_type, C2 Higuchi, C3 TwoNN,
C4 lag1, C5 LevinaBickel, C6 SampleEn, C7 z lag1 contre permutations
seedées, C8 z SampleEn contre IAAFT seedés (définition de travail
restreinte C5/C6, séparation non démontrée). Percentile brut : haut =
valeur haute parmi les références, aucun signe de risque imposé.
Copie 25 199 lignes `1f75adfe…` → 25 345 lignes `c5844a31…`.
Original V3.2.4 intact `f89401dc…`. Privé, rien publié.
Exemple finance causal : composite 67,1 ; rangs C1 51,6 / C2 67,1 /
C3 36,1 / C4 27,7 / C5 99,4 / C6 66,5 / C7 75,5 / C8 18,1
(155 fenêtres de référence passées, descriptif, aucune conclusion
financière). Fichier checkpoints/rang_classes/exemple_finance_causal.json.

## Validation, protocole gelé avant résultats
checkpoints/rang_classes/PROTOCOLE.md SHA `5e219756…`, traits et
événement volatilité gelés dev15-3 (climat/solaire/finance, fenêtres
chevauchantes, AUC descriptifs). Signes orientés par calibration
seulement. Composite borné = moyenne des percentiles orientés C1-C8.
Comparateur = composite z C2/C4/C6 existant, même référence.

### 1. Inter-domaines A vers B (6 paires)
Composite borné AUC : 0,720 / 0,661 / 0,659 / 0,679 / 0,655 / 0,628,
médiane 0,660. Composite z existant médiane 0,585. Le borné
transfère mieux et plus régulièrement, sans atteindre 0,70.
AUC médiane par classe : C1 0,617, C2 0,500, C3 0,468, C4 0,682,
C5 0,600, C6 0,721, C7 0,490, C8 0,556. C6 et C4 portent le rang
transférable ; C3 et C7 sont sous le hasard en médiane ; C2 sature
en percentile (valeurs hors référence, égalités aux bornes, AUC
0,500 sur 4 paires sur 6).

### 2. Causal même domaine (référence passé, test seconde moitié)
Composite borné AUC : climat 0,773, solaire 0,649, finance 0,599,
médiane 0,649. Composite z existant : 0,894 / 0,765 / 0,582,
médiane 0,765. En causal même domaine, le z existant bat le borné :
la saturation qui nuisait entre domaines ne nuit pas contre son
propre passé.
AUC médiane par classe : C1 0,641, C2 0,663, C3 0,447, C4 0,686,
C5 0,362, C6 0,538, C7 0,435, C8 0,496. Aucune classe seule ne
tient partout ; C5 inverse en causal alors qu'elle aidait entre
domaines, signe instable nommé.

## Couverture, limite nommée
La moyenne de percentiles se resserre vers le centre : fraction
composite borné <=80 de 0,947 à 1,000 inter-domaines et 0,979 à
1,000 causal, contre 0,80 nominal. Le composite borné est un score
0-100 borné, pas un percentile calibré. Les rangs par classe, eux,
sont de vrais percentiles contre leur référence. Ne pas lire le
composite borné comme « plus risqué que X % » sans recalibration
quantile, non faite ici, aucun recyclage après lecture.

## Équivalence et autotests
Ancres C1-C8 Ising m avant/après identiques hors empreinte source ;
capabilities inchangée hors version rang. Autotests : rang 14/14,
qualification 5/5, C1-C8 7/7, mono-feature 14/14, garde m 9/9,
v6.2 11/11, hybride 10/10. S57_qualification 9/10 avant et après,
full_seal False préexistant, inchangé par ce chantier.

## Limites
Un représentant par classe, événement par construction, fenêtres
chevauchantes sans IC, C7 collinéaire au lag-1, C8 définition non
démontrée, aucune conclusion clinique, financière ou climatique,
référence 4 et T_log non démontrés.
