# Protocole gelé — Lorenz, plafond de plongement

Gel : 29 décembre 2026, sur le mot de Zackary (« 1 et 2 », lot 1), après le
bras A du protocole v2.3 (Lorenz n = 20 000 : 0/20 plateau, 0/20 succès ;
nuls longs k = 0/120). Aucune cellule de ce protocole n'a été lancée avant
ce gel. Seul un smoke hors protocole (graine 9999, étiqueté smoke, jamais
un résultat) a servi à la concordance du noyau de pente optimisé et au
dimensionnement.

## En simple

Le bras A v2.3 a échoué avec un plongement plafonné à 260 vecteurs
(pas ~77). Question falsifiable : le plafond est-il le verrou ? On refait
exactement le même test avec un nombre de vecteurs déclaré et un pas fixe,
graines neuves, témoins nuls longs, critère de plateau inchangé. Si Lorenz
tient, la configuration est réparée dans ce périmètre. Si ça casse encore,
l'estimateur/configuration est fermé pour ce cas, et le plafond n'était
pas le verrou. Même un succès n'établirait ni d_ref = 4 universel, ni la
loi T_log, ni un régime physique, ni une prédiction.

## Instrument gelé — un seul changement déclaré

- Base inchangée : pilote `pilote_tlog_v22.py` SHA-256
  `8c7d229f89e0bb20b86ec8fc7b1d9ccd8654e17240eb27762820cdb55a566802`,
  monolithe V1.3.0 SHA-256
  `880cfb6dc377c8730554f52b5d78bdfda2fa789ba2b56e66158cfff3afbc8d0e`
  (générateurs, tau adaptatif, plateau D2(m) tolérances 0,15/0,10 sur
  fenêtre de 4, domaine d'échelles quantiles 3 %–35 %, 18 rayons,
  Theiler, bootstrap par blocs circulaires avec exclusion des vecteurs
  traversant un raccord, bande [3,5 ; 4,5], porte fréquence ≥ 0,80).
- **Changement unique** : plongement à **1 968 vecteurs déclarés**,
  **pas fixe stride = 10** (starts 0, 10, …, 19 670, tous les m),
  au lieu du plafond 260 vecteurs / stride ~77 de `delay_embed`.
  Standardisation globale de la série comme l'original ;
  theiler_idx = ceil(tau / 10). Le span maximal (m = 14, tau ≤ 25)
  reste dans n = 20 000.
- Noyau de pente optimisé `slope_fast.c` : même formule exacte que
  `_correlation_slope` (distances au carré, tri radix, quantiles
  3 %/35 %, corrélations aux 18 rayons, pente log-log, clip [0, m+1]).
  **Porte de concordance** vérifiée avant gel sur smoke graine 9999 :
  écart maximal 5,3e-15 contre l'original sur les 13 valeurs D2(m).
- Comptes inchangés vs v2.3 : bootstrap série B = 200, sensibilité L
  100/100, sensibilité raccords 50, substituts B_sub = 19, bootstrap
  dans substitut B = 100. Résolution de fréquence 0,005, nommée limite.
- Reprenable : un checkpoint JSON par cellule, jamais écrasé,
  2 travailleurs locaux, cellules entrelacées.

## Cellules — graines neuves

- Lorenz RK4 (σ = 10, ρ = 28, β = 8/3, dt = 0,01, warmup 2 000,
  génération du pilote inchangée), n = 20 000, **graines 3000–3019**
  jamais utilisées.
- Témoins nuls longs : bruit blanc, AR(1) φ = 0,5 / 0,9, n = 20 000,
  mêmes graines 3000–3019 (60 cellules nulles).
- Substituts IAAFT Lorenz, graines 3000–3004, B_sub = 19, descriptifs
  (proportions de régimes et fréquences de plateau rapportées, hors
  verdict).
- Total : 85 cellules.

## Critère gelé — inchangé du bras A v2.3

- **Succès** : au moins **16/20** graines Lorenz avec plateau ponctuel,
  d_plateau ∈ [1,3 ; 2,8] **et** fréquence bootstrap de plateau ≥ 0,80,
  **et** **k = 0** faux régimes (saturation/criticité/divergence,
  verdict robuste en L comme l'analyse d'origine) sur les 60 cellules
  nulles longues.
- **Échec** : sinon, branche fautive nommée. Lecture : le plafond de
  plongement n'était pas (ou pas seul) le verrou ; estimateur D2 du
  moteur V1 qui ne sature pas sur Lorenz dans cette configuration.
  Ne démontre pas que Lorenz n'a pas de dimension finie (≈ 2,05).
- Rapporté aussi, hors verdict : fréquences continues, fenêtres,
  vecteurs utilisés par m au bootstrap, régimes IAAFT, robustesse L.
- Aucune intégration au monolithe propre sauf tenue complète, et alors
  seulement en candidate opt-in descriptive à retester ; aucun
  branchement PDAC ; verdict en analyse, jamais en prédiction.

## Provenance et limites

Données 100 % synthétiques simulées, vérité par construction ;
générateurs exacts dans le code gelé, graine et SHA-256 de chaque série
dans son checkpoint. Ce qui manque, nommé : pas de données réelles ;
B = 200 inférieur au pilote d'origine (B = 1000) ; exécution locale
2 travailleurs ; double exécution GPT en pause depuis le 14 décembre.
Monolithe propre 2.11.0 intact avant le lot.
