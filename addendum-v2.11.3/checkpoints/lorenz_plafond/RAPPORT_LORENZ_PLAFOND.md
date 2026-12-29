# Rapport — Lorenz, plafond de plongement (29 décembre 2026)

## Verdict : non tenu. Aucune intégration, monolithe 2.11.0 intact.

En simple : passer de 260 à 1 968 vecteurs de plongement, pas fixe 10,
ne répare pas Lorenz. Une seule graine sur 20 montre un plateau
ponctuel, et sa fréquence bootstrap (0,695) reste sous la porte 0,80.
Succès 0/20 contre 16/20 exigés. Les témoins restent propres :
k = 0 faux régime sur 60 cellules nulles longues, IAAFT 95/95 sans
plateau. Le plafond de plongement n'était pas le verrou ; l'estimateur
D2 du moteur V1, dans cette configuration, ne sature pas sur Lorenz.

## Protocole et provenance

- Protocole gelé avant tout run :
  `checkpoints/lorenz_plafond/PROTOCOLE_GELE_LORENZ_PLAFOND.md`,
  SHA-256 `082aab5fa0b304a3cc38f61f248ab9417a3c0fc618c295686030d417031301dd`.
  Runner et noyau gelés dans `GEL_SHA256.txt` du lot.
- Un seul changement vs bras A v2.3 : plongement déclaré 1 968 vecteurs,
  stride fixe 10 (starts 0, 10, …, 19 670, tous les m = 2..14),
  theiler_idx = ceil(tau/10), au lieu du plafond 260 vecteurs / stride ~77.
  Tout le reste inchangé : générateurs du pilote, tau adaptatif, plateau
  tolérances 0,15/0,10 fenêtre 4, échelles quantiles 3 %–35 %, bootstrap
  par blocs B = 200 (sensibilités L 100/100, raccords 50), bande
  [3,5 ; 4,5], porte fréquence ≥ 0,80, d_plateau ∈ [1,3 ; 2,8].
- Noyau de pente optimisé `slope_fast.c`, même formule exacte que
  `_correlation_slope` ; concordance smoke graine 9999 avant gel :
  écart maximal 5,3e-15 sur les 13 valeurs D2(m).
- Données 100 % synthétiques, vérité par construction : Lorenz RK4
  (σ = 10, ρ = 28, β = 8/3, dt = 0,01, warmup 2 000), n = 20 000,
  graines neuves 3000–3019 ; témoins bruit blanc, AR(1) 0,5/0,9 mêmes
  graines ; IAAFT Lorenz graines 3000–3004 × 19. Graine et SHA-256 de
  chaque série dans son checkpoint. 85/85 cellules terminées,
  checkpoints individuels dans `checkpoints/lorenz_plafond/checkpoints/`,
  résultats agrégés `resultats.json`, analyse rejouable
  `analyse_lorenz_plafond.py` (lecture seule des checkpoints).

## Chiffres

- **Lorenz** : plateau ponctuel 1/20 (graine 3003, fenêtre m0 = 3,
  fenêtres [3, 4], d_plateau = 1,760, dans [1,3 ; 2,8]), fréquence
  bootstrap de plateau 0,695 < 0,80, verdict indéterminé.
  **Succès 0/20, porte ≥ 16/20 échouée.**
- **Témoins nuls longs** : bruit blanc 20/20 sans plateau, AR(1) 0,5
  20/20, AR(1) 0,9 20/20 ; **k = 0/60 faux régimes**, porte tenue.
- **IAAFT** : 95/95 substituts sans plateau.
- **Courbe D2(m) médiane Lorenz** (20 graines) : m2 1,456 ; m3 1,622 ;
  m4 1,749 ; m5 1,845 ; m6 1,907 ; m7 2,058 ; m8 2,334 ; m9 2,680 ;
  m10 3,150 ; m11 3,863 ; m12 4,840 ; m13 5,679 ; m14 6,131.
  La courbe monte sans saturer : les pas entre m successifs dépassent
  la tolérance 0,10 dès m7–m8, et le span temporel (m−1)·tau avec
  tau = 25 atteint 325 pas à m14. Plus de vecteurs ne change pas cette
  forme ; comparer bras A v2.3 (260 vecteurs) : 0/20 plateau à
  n = 20 000. Ici 1/20, sous la porte bootstrap.
- Coût nommé : la seule cellule avec plateau (graine 3003) a pris
  706 s de bootstrap complet ; les cellules sans plateau ~1,4 s.

## Ce que ça veut dire, et ne veut pas dire

- Le verrou Lorenz n'est pas le nombre de vecteurs du plongement dans
  cette configuration. Fermer cette piste : ne pas régler stride,
  nombre de vecteurs ou tolérances après coup pour faire passer Lorenz.
- Ça ne démontre pas que Lorenz n'a pas de dimension finie (≈ 2,05
  dans la littérature), ni rien sur d_ref = 4, T_log comme loi, un
  régime physique ou une prédiction : tous toujours non démontrés.
- Le critère reste propre sur les nuls longs (k = 0/60 ici, k = 0/120
  au bras A v2.3) et le bras B cube4 de v2.3 reste tenu dans son
  périmètre exact ; ce lot ne les modifie pas.
- Aucune intégration au monolithe propre 2.11.0 (16 006 lignes,
  SHA-256 `364fff8d07bf1c70125e1ace6c35340e7291a574acfe9beaa647b6fcc08cb138`,
  intact), théorie C1–C8 inchangée.

## Limites nommées

Pas de données réelles ; B = 200 (résolution de fréquence 0,005) ;
exécution locale 2 travailleurs reprenables ; double exécution GPT en
pause depuis le 14 décembre 2026. Suite seulement sous nouveau
protocole gelé sur terrain nouveau, pas en réglant ce lecteur.
