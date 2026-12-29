# Protocole gelé — nul paramétrique régime persistant (pré-période déclarée)
Date: 2026-12-29, gelé AVANT tout calcul du lot. Privé, rien publié.
Suite classe régime persistant non tenue (blocs n/4: fausses longues 0,5-2,4% tenues mais puissance 1,9-2,4% contre porte 50%, silence acheté; rapport RAPPORT_REGIME_PERSISTANT.md, protocole précédent SHA 20dbefa7…). Monolithe de départ 2.11.0, SHA-256 364fff8d07bf1c70125e1ace6c35340e7291a574acfe9beaa647b6fcc08cb138.

## Question
Un nul paramétrique Markov/régime estimé UNIQUEMENT sur une pré-période déclarée (aucune fuite post) rend-il la puissance (>=50%) sans rouvrir les fausses alertes (<=7,5%) sur régime persistant, là où les blocs n/4 achetaient le silence ?

## Méthode gelée
- Utilisateur fournit 2 flux, déclare la classe `regime_persistant` ET la pré-période: fraction 0,40 du début (pre_len=floor(0,40*n)), supposée antérieure à toute transition cherchée. Dans ce banc la transition vraie est à 0,50, donc la pré-période est propre par construction; en usage réel cette déclaration est la responsabilité de l'utilisateur, nommée comme telle.
- Abstention (aucun score paramétrique rendu) si: classe non déclarée; pré-période non déclarée; pre_len < 100; variance pré nulle; EM échoue (log-vraisemblance non finie); occupation effective d'un état < 3% de la pré-période. Les comparateurs blocs sont calculés à titre de comparaison seulement, ils ne sont pas la route proposée.
- Ensembles et score identiques aux lots précédents: A base 2 flux, F exemples 9/5 familles, C dérivés 20/5 familles un vote; score cassure au-delà du lisse (résidualisation QR, profil t, scan 0,15-0,85), recettes étiquetées lots précédents, jamais créées par le pipeline.
- Modèle nul paramétrique: Markov-switching AR(1) à 2 états sur les 2 flux: x_t = a_s + rho_s * x_{t-1} + eps, eps ~ N(0, Sigma_s), rho_s scalaire par état borné [-0,95; 0,95], matrice de transition P 2x2. Estimation EM (Hamilton filter + lissage) sur la pré-période SEULEMENT: le code ne reçoit que base[:pre_len] pour l'estimation (audit anti-fuite: permuter le segment post ne change pas les paramètres estimés, vérifié dans le run). Priors déclarés: pseudo-comptes P diag +2, hors-diag +0,5; plancher valeurs propres Sigma >= 1e-8 + 1e-6 * variance moyenne pré. Deux initialisations déterministes depuis la pré-période (partage médian et quartiles sur PC1 pré), on garde la meilleure log-vraisemblance pré. EM max 60 itérations, tolérance relative 1e-7.
- Simulation du nul: B=49 séries de longueur n depuis le modèle estimé (état initial ~ distribution stationnaire de P, x0 ~ N(mu_s, Sigma_s/(1-rho_s^2))), dérivés recalculés sur chaque série simulée.
- Comparateurs mêmes séries, B=49: blocs joints n/4 L=max(25,n//4) (route non tenue précédente) et blocs courte L=max(4,round(n^(1/3))).
- Alerte: p=(1+#{nul>=obs})/(B+1) <= 0,05, séparée du rang z=(obs-médiane nuls)/IQR nuls. Localisation = argmax du scan, erreur |loc-0,50| sur transitions.

## Banc — graines neuves, systèmes réservés (paramètres jamais utilisés aux lots précédents)
Graines séries base 2026123101, nuls 2027010101 (offsets par méthode), dérivées par crc32(systeme|n|rep) comme lot précédent.
n=80,320 (court, reps 60); n=1280,5120 (long, reps 40/30). 6 systèmes x 190 séries = 1140 séries, 3420 records (A/F/C).
Témoins régime persistant stationnaires: markov_dwell40 (pstay 0,975, mu +-0,7, sd 0,7), markov_var2 (pstay 0,96, sd 1,3/0,45), regime_ar2 (pstay 0,965, rho 0,8/0,2, mu +-0,45).
Transitions à 0,50: regime_mean_shift2 (mu régimes +-0,7 pstay 0,97, +0,9 post), dwell_change2 (pstay 0,92 -> 0,985 post, mu +-0,7), level_shift_persist2 (mu +-0,55 pstay 0,97, +1,1 post).
Abstention non déclaré et pré-période insuffisante (n=80, pre_len=32) évaluées chaque série.

## Portes — puissance d'abord, toutes requises pour intégration
1. PUISSANCE longue paramétrique >= 50% poolée transitions, pour F ET pour C (séries non abstenues).
2. Fausses paramétriques <= 7,5% court (non abstenues, donc n=320) ET long, pour F ET C; aucun témoin long > 15% en F/C.
3. Abstention 100% si non déclaré ou pré-période insuffisante; couverture déclarée longue >= 95% (couverture court rapportée: 50% attendue par construction min_pre=100, n=80 abstenu).
4. Localisation médiane longue F et C <= 0,25.
Comparateurs rapportés sans porte. Échec d'une porte: aucune intégration, monolithe 2.11.0 intact (hash vérifié après run). Tenue complète: intégration opt-in descriptive seulement, théorie inchangée. Référence 4, T_log loi, régime, prédiction non démontrés quel que soit le verdict.
