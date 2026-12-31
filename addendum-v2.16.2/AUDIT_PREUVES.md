# Audit preuves — théorème TLog 2.16.1 (retest indépendant)
Protocole gelé 0ce0857b… avant résultats.

## Volet 1 axiomatique
- Vrai sous hypothèses renforcées: continuité en b (Cauchy multiplicatif) + régularité en D
  (continuité/mesurabilité/borne sur intervalle, ou « affine » au sens littéral).
  Sans régularité en D, h additive pathologique (Hamel) avec h(1)=s existe: unicité fausse
  telle qu'énoncée « continue en b, affine en D » si affine = équation A3 seule.
- Code ne teste pas A3 affine: checks A3=antisymétrie, A4=intensivité, A5=log-ratio,
  tous tautologiques sur la formule elle-même. Vérification numérique ≠ preuve d'unicité.
- Intensivité tau=s(D-R): exacte, règle dérive ln n si b rapport d'échelles intrinsèque;
  si b=n taille échantillon, tau reste fonction de D estimé(n) qui peut dériver.
- Support: bornes [1,2] typiques, pas strictes en échantillon fini. Mesuré ici:
  BoxCounting 0,988 (<1), Higuchi nul 2,008 (>2). Garde utile comme support déclaré,
  pas théorème sur sortie estimateur. PermutationEntropy [0,1] seule borne stricte.
- Défaut R=4.0 dans route/fonctions: référence par défaut, contraire esprit aucun 4 figé;
  exiger R déclaré ou calibré serait plus agnostique.

## Volet 2 non-convergence
- Algèbre exacte et triviale: ker moyenne dim k-1, Pythagore. Vrai.
- Empirique: représentants choisis (1/classe), normalisation |va|+|vb| arbitraire,
  unités incommensurables; dist RMS > |moyenne| presque toujours sauf direction identique.
  Statut SEPARATION_NON_CONVERGENTE_DEMONTREE sur-étiquette une mesure descriptive.
- Ne démontre ni séparabilité de dynamiques canoniques ni utilité prédictive.

## Volet 3 flot Bernoulli
- EDO exacte sous s>0,a>0,u0>0,b>b0. Bassins corrects. b<b0 inverse signe T_log.
  a=0 ou s<0: autres bassins, exclus par hypothèses (code les refuse, bien).
- Wilson-Fisher/phi4: analogie de forme, EDO supposée non dérivée du système mesuré.
  R=4 seulement si classe phi4 déclarée; sens physique corrigé dans ce cadre seulement.
- Calibration A: c libre par D (5 params) + R,s,a; B ancre u0 lue sur B (déclarée,
  exclue métriques) donc prédiction conditionnelle à ancre B, pas prédiction absolue.
  D de B interpolés entre D de A dans autotests.
- Seuils statut gelés dans code, pas protocole externe; leurre/fuite rejetés (mesuré).

## Logiciel mesuré
- verify rc0 sceau vrai 27 routes; refus opt-in rc2; complet THEOREME_VERIFIE,
  erreurs axiomes ≤1,78e-15, RK4 2,47e-9 (conformes annonces).
- selftest 28/28 (annoncé 26/26: écart de comptage, +verify+dormante), 91 s.
- séparabilité sinus vs blanc n-null2: moyenne 0,081, RMS 0,344, perte 0,765
  (annoncé 0,0042/0,6927/99,4% sur autre paire/longueur: non reproduit tel quel, sens même).
- flot synthétique: R 4,001 s 1,001 a 0,501 R2 0,99997 confirmé; leurre NON_CONFIRME
  R2 -0,661; fuite NON_CONFIRME. Conformes sens.
- Diff 2.15.0→2.16.1: seulement module theoreme + gouvernance/version/sceau.
  Ancres et rang identiques hors version/SHA sur série gelée. Théorie verbatim SHA identique.
- 2.16.0 verify rc0 aussi; diff 2.16.0→2.16.1 = 2 corrections annoncées + capabilities.
