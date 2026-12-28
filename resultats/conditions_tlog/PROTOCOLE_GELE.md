# Conditions T_log — protocole gelé avant runs de campagne
# 28 décembre 2026, privé, rien publié

## Question (mots de Zackary, 11 h 21)
Si T_log fonctionne sous conditions précises que le monolithe peut
déclarer — interaction précise, dimension d'espace, axe déclaré,
multi-échelles — alors : dans ces conditions, référence du
mécanisme ; hors de ces conditions, calibrer. Le tout agnostique au
domaine et universel (aucun domaine codé dans le moteur).

## Construction à tester (route opt-in --tlog-conditions)
Qualification déclarée dans le protocole préenregistré JSON :
opérateur/interaction (type puissance d'ordre p, ou référence et
pente s déclarées, provenance requise), colonne axe dimension
d'espace D, colonne multi-échelles b, colonne observable u>0,
colonne condition (intercept par trajectoire) optionnelle,
colonne série optionnelle (déclenche la garde m).
Modèle de flot : ln u = c_condition + s·(R−D)·ln b
(correction non linéaire optionnelle du/dlnb = s(R−D)u − a·u²).
Tension rapportée par D : s·(D−R)·ln(b_max/b_min), signe seulement,
aucun verdict de régime, aucune moyenne entre classes.
Référence : mécanisme déclaré (p → R=2p/(p−2), s=(p−2)/2) OU
calibration externe apprise sur jeu A (provenance, domaine de
validité, SHA du jeu A distinct du jeu B testé). Jamais 4 figé :
4 ne sort que d'un opérateur d'ordre 4 déclaré ou d'une calibration.
Refus nommé REFUSE_CONDITIONS_ABSENTES (code 2, T_log null) si
conditions du mécanisme incomplètes ET calibration absente/invalide.
Hors conditions d'opérateur mais calibré : lecture calibrée,
domaine nommé, pas universelle.
Garde m : série déclarée → alerte_seuil4_gardee ; artefact m ou
non testable bloque T_log. Sans série, d n'est pas estimé par
embedding : garde m NON_APPLICABLE nommée, pas contournée en silence.
Garde-fous anti-leurre (S80-D) : s libre proche de 0 = référence
non identifiable ; RMSE modèle libre / pentes libres par D borné ;
R libre comparé à R déclaré/calibré à tolérance du protocole.

## Données de campagne (simulées, échantillons hypothétiques)
D ∈ {2,3,3.5,4,4.5,5}, u0 ∈ {0.05,0.2,0.8},
b ∈ {1,2,4,8,16,24,32,48}, bruit log-normal σ=0.05,
graines A et B distinctes. Aucune donnée réelle.

## Critères gelés
- C1 quartique linéaire (ordre 4 déclaré) : statut mécanisme tenu,
  |R̂−4| ≤ 0,05, |ŝ−1| ≤ 0,05.
- C2 sextique (ordre 6 déclaré) : tenu, |R̂−3| ≤ 0,05, |ŝ−2| ≤ 0,10.
- C3 leurre référence 2,5 déclarée : tenu, |R̂−2,5| ≤ 0,05
  (la méthode ne force pas 4).
- C4 quartique non linéaire a=1, correction déclarée : tenu,
  |R̂−4| ≤ 0,10, |â−1| ≤ 0,20.
- C5 leurres sans référence (exposant constant 0,3 ; saturant en
  ln b) sous opérateur quartique déclaré : NON_DEMONTRE les deux.
- C6 sans opérateur et sans calibration : REFUSE_CONDITIONS_ABSENTES,
  code retour 2, aucune valeur T_log.
- C7 hors conditions calibré : R,s appris sur jeu A seulement,
  testés sur jeu B jamais vu (graines, u0 décalés) : statut calibré
  tenu ; calibration du mauvais mécanisme appliquée à B :
  NON_DEMONTRE. Calibration dont le SHA jeu A = SHA jeu B : refus.
- C8 série bruit blanc déclarée : garde m bloque, NON_DEMONTRE.
- C9 agnosticité : aucun nom de domaine dans le nouveau module
  (grep), aucun 4 codé comme référence par défaut.
- C10 intégration : --verify code 0, --selftest tout vert,
  régénération modules_propre identique octet par octet, archive
  SHA inchangé, équivalence routes existantes contre baseline
  capturée avant (hors version/schéma/SHA/capabilities/contrats).

Seuils route (dans chaque protocole JSON de campagne) :
min_dimensions=3, min_echelles=4, span_ln_b_min=1.0,
tolerance_reference=0.05 (0.10 non linéaire),
tolerance_pente_s=0.10, s_abs_min=0.2,
rmse_ratio_libre_pentes_libres_max=2.0,
rmse_ratio_fixe_libre_max=2.0.
Aucun seuil déplacé après lecture des résultats ; tout écart nommé.
