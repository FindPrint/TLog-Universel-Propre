# Pont d_est–flot — protocole gelé, 28 décembre 2026
Privé, rien publié. Écrit et haché avant les runs du pont.

## Question
Deux observables distincts se relient-ils sans circularité ?
Voie géométrique : d_est des estimateurs du monolithe sur série brute,
filtré garde m, qualifié nuls C7/C8 sur représentants.
Voie dynamique : Delta_flot = pente de T_obs(b)=-ln[u(b)/u(1)]
contre ln b, échelles micro/méso/macro déclarées.
Régression Delta = c*(d_est - d_c) ; d_c = ordonnée empirique,
jamais injectée dans la régression. Seule la différence
D_eff - d_c est identifiable du flot seul : le pont teste si
d_est géométrique fournit l'ancre manquante.

## Estimateur primaire (gelé)
d_est primaire = médiane Levina-Bickel du balayage garde m
(m=4..8, retard 1), seulement si garde m ne suit pas m ;
sinon point exclu et compté. Secondaire : TwoNN même règle.
Batterie complète rapportée par point, aucune moyenne de champs
hétérogènes. Nuls C7 (blanc, permutation, fbm_h05) et C8
(IAAFT), n_null=5, sur représentants (1 par D simulé, série
complète tronquée 1500 par domaine réel), rangs rapportés.

## Bras simulés
Mécanismes : quartique (d_c vrai 4, s=1), sextique (3, s=2),
leurre référence 2,5 (s=1), leurre sans référence (s=0).
D entier 1..6, 4 graines par cellule (20261228+...), série
quasi-périodique somme de D sinusoïdes fréquences
incommensurables, n=1500, bruit gaussien 0,01. Flot :
u(b)=exp(c - s*(D-d_c)*ln b + bruit 0,01), b dans
{1,1.5,2,3,4,6,8,12,16} (micro 1-2, méso 3-6, macro 8-16),
c par condition. Delta mesuré par pente OLS T_obs vs ln b.
La vérité d_c ne sert qu'au jugement post-hoc.

## Bras réel
Séries publiques déjà provenancées checkpoints/reel_tlog
(climat NOAA, solaire SILSO, finance FRED, hydrologie).
Segments non chevauchants longueur 384. d_est comme ci-dessus.
Flot réel : u(b)=écart-type des moyennes de blocs de taille b,
b dans {1,2,4,8,16}, T_obs=-ln[u(b)/u(1)], Delta pente OLS.
Aucune vérité d_c réelle : seuls pente, R2, d_c empirique et IC.

## Régression et critères gelés
OLS Delta ~ d_est par mécanisme et réel poolé ; bootstrap
percentile 2000 rééchantillonnages de points, graine 20261228,
IC95 de c et d_c=-intercept/c (si c>0).
Pont TENU (simulé, par mécanisme avec référence) si :
c>0 et IC95 c exclut 0 ; R2>=0,50 ; |d_c empirique - vrai|<=0,50 ;
exclusions garde m <=25% des points.
Leurre sans référence : tenu si NON tenu (c IC inclut 0 ou R2<0,50).
Pont TENU (réel) si : c>0, IC95 exclut 0, R2>=0,30, IC95 d_c
largeur <=4. Sinon NON_DEMONTRE, raisons nommées.
Intégration monolithe seulement si simulé tenu 3/3 mécanismes
avec référence + leurre rejeté + réel tenu. Sinon aucun code.

## Calibration D — propreté
--verify, --selftest, refus de fuite calibration-d rejoués
(campagne existante), équivalence qualification/ancres
baseline calibration_d. Aucun seuil déplacé après lecture.
