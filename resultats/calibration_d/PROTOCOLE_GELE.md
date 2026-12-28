# Calibration auto de D — protocole gelé, 28 décembre 2026
# Privé, rien publié. Écrit et haché avant les runs de campagne.
# Demande Zackary 11 h 48 : le code calibre lui-même, formule
# sœur de T_log qui explique D, du moins sa calibration.

## Question

Le monolithe peut-il calibrer lui-même la référence de
dimension, sans calibration externe fournie, par une formule
sœur de T_log, de façon agnostique au domaine et universelle
comme procédure — découpage déclaré, jamais le même jeu des
deux côtés, domaine de validité nommé en sortie, refus de
fuite — et cette calibration tient-elle hors échantillon sur
simulé (quartique, sextique, leurres) et sur réel déjà
provenancé (ERA5, solaire, finance) ?

## Formule sœur (à implémenter, opt-in explicite)

Tension : T_log(D,b) = s·(D−R)·ln b.
Flot observable : ln u = c_condition + s·(R−D)·ln b.
Calibration inverse sur le jeu A seulement, moindres carrés
ln u = c + alpha·ln b + beta·D·ln b, puis s = −beta,
R = alpha/s. R est la dimension de référence où la tension
s'annule ; elle est apprise, jamais figée (aucun 4 codé).
Inversion par trajectoire du jeu B : pente_j = d ln u/d ln b,
D_estimé,j = R_A − pente_j/s_A, comparé au D déclaré.
L'ajustement libre sur B sert de garde-fou d'évaluation
seulement ; il ne réajuste jamais la calibration.
Routes prudentes inchangées : verdict_regime None,
prediction NON_DEMONTREE. Calibration tenue ≠ régime,
≠ prédiction supérieure, ≠ référence universelle.

## Construction exigée

- Route canonique opt-in `--calibration-d` +
  `--enable-calibration-d` explicite + protocole JSON
  préenregistré (domaine_nomme par l'appelant).
- Découpage déclaré dans le protocole : type `temporel` ou
  `blocs`, colonne bloc, blocs d'apprentissage A et blocs de
  test B explicites, embargo optionnel. Le code fait le
  découpage lui-même à partir de cette déclaration ; il ne
  choisit ni les blocs, ni le domaine, ni les seuils.
- Refus de fuite `REFUSE_FUITE_OU_DECOUPAGE` code 2,
  calibration null : découpage absent/incomplet, blocs A/B
  qui se recouvrent, lignes non assignées, temporel non
  croissant ou embargo violé, lignes identiques entre A et
  B, contenu A identique au contenu B, conditions partagées
  entre A et B sans autorisation déclarée, référence/pente
  fournies dans le protocole (la calibration auto doit
  apprendre, pas recevoir la réponse).
- Identifiabilité des deux côtés : |s_A| et |s_B libre| ≥
  s_abs_min, sinon référence non identifiable (corrige la
  faiblesse nommée de la campagne réelle : plancher contrôlé
  sur B seulement).
- Garde m : série déclarée → garde obligatoire sur le bloc
  test ; sinon non applicable nommée (d n'est pas estimé par
  reconstruction dans cette route).
- Sortie : R_A, s_A, IC95 jackknife de R_A, ajustements
  libre/fixé sur B, ratios RMSE, D estimé par trajectoire B
  et erreur contre D déclaré, tension par D seulement si
  tenu, domaine de validité (domaine nommé, découpage,
  plages D/b de A, SHA canoniques A et B distincts).

## Seuils gelés (hérités, aucun réglage après lecture)

Simulé : tolérance R 0,05, tolérance s 0,10 (campagne
conditions). Réel : tolérance R 0,25, tolérance s 0,15
(campagne réelle gelée). Communs : s_abs_min 0,2, ratios
RMSE libre/pentes-libres et fixé/libre ≤ 2,0, D distinctes
≥ 3, b distinctes ≥ 4, span ln b ≥ 1 dans chaque bloc.
Erreur D moyenne sur B ≤ tolérance R du bras (même échelle
que R, règle posée ici avant runs). Tenu = tous les
garde-fous passés ; sinon NON_DEMONTREE ou refus nommé.
Aucun seuil déplacé après lecture ; tout écart de code
corrigé impose relance entière de la campagne, nommée.

## Bras simulé (échantillons hypothétiques, graines écrites)

D ∈ {2,3,3.5,4,4.5,5}, b ∈ {1,2,4,8,16,32}, bruit
log-normal σ=0,02, trajectoires u0 distinctes par bloc,
conditions uniques par bloc, bloc 0 = A, bloc 1 = B,
découpage temporel déclaré.
- S1 quartique : u = u0·b^(4−D). Attendu R_A ≈ 4, s_A ≈ 1.
- S2 sextique : u = u0·b^(2·(3−D)). Attendu R_A ≈ 3, s_A ≈ 2.
- S3 leurre référence 2,5 : u = u0·b^(2.5−D). Attendu
  R_A ≈ 2,5, pas 4.
- S4 leurre sans référence : u = u0·b^0,3. Attendu
  NON_DEMONTREE, R non identifiable, D estimé null.
- S5 fuites : blocs recouvrants, lignes dupliquées A/B,
  temporel inversé, découpage absent, référence fournie,
  opt-in absent. Attendu refus code 2 chacun.

## Bras réel (provenance campagne reel_tlog, rien de nouveau)

Tables dérivées déjà provenancées dans
`checkpoints/reel_tlog/donnees/` (PROVENANCE.md là-bas) :
grille ERA5 A 2000–2009 / B 2010–2019, moments solaire
SILSO et finance FRED moitiés temporelles. Construction de
cette campagne : concaténation A+B avec colonne bloc
(0=A, 1=B) et condition rendue unique par bloc, nommée ;
aucune valeur modifiée. Découpage temporel déclaré,
seuils réels ci-dessus. Attendu honnête : procédure tenue
ou non par domaine nommé ; aucun R proche de 4 exigé ni
prédit ; transfert entre domaines non testé ici (déjà
rejeté 2/2 dans la campagne réelle).

## Intégration

Intégrer seulement si : autotests verts, campagne conforme
aux attendus ci-dessus (tenus tenus, leurres et fuites
refusés/non démontrés), équivalence qualification/ancres
contre baseline capturée avant modification (identique hors
gouvernance), régénération modules_propre identique octet
par octet, archive intacte, version et sceau à jour.
Sinon : ne pas intégrer, rapporter l'échec tel quel.
