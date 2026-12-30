# Rapport — observabilité de d(w), avant tout nouveau T_log(w)

**Verdict d'abord : observabilité non tenue aux portes gelées,
aucune intégration, aucun nouveau banc T_log(w) justifié en l'état.**
Porte A (observable là où une référence existe) : **non tenue** à
toutes les échelles, meilleur **3/5** familles à référence contre
**>= 4/5** exigées. Porte B (abstention sans attracteur) : **tenue
4/4** à toutes les échelles. Porte C : l'échelle n'apporte rien
contre la lecture statique d(2048), **3/5 des deux côtés**.

En simple : d(w) lit très bien un cercle, Hénon et Lorenz, et il
s'abstient correctement sur le bruit blanc, l'AR(1), la marche
aléatoire et le sinus noyé. Mais sur les fBm, la dimension lue est
dispersée, souvent non évaluable, et loin de la référence graphe :
l'abstention le signale, mais la porte exigeait 4 familles sur 5
observables, et on en a 3. On ne déplace pas la porte après coup.

## Chiffres, réservés neufs, 10 graines par famille

d(w) = médiane CorrelationD2 (méthode A2 du monolithe) sur segments
non chevauchants de longueur w, n=8192, définition du banc w.
Règle non observable gelée : évaluable < 0,90 ou dispersion
IQR/|médiane| > 0,15 ou médiane > 3,5.

Familles à référence, médiane (dispersion, biais) :
- sinus faible bruit, réf 1,0 : w256 1,143 (0,002, +0,143),
  w512 1,135 (0,001, +0,135), w1024 1,138 (0,003, +0,138),
  w2048 1,137 (0,001, +0,137). Observable, biais tenu.
- Hénon, réf 1,21 : 1,233 (+0,023), 1,219 (+0,009), 1,212
  (+0,002), 1,210 (−0,000), dispersions 0,009–0,023. Observable,
  biais tenu, quasi exact à w2048.
- Lorenz, réf 2,05 : 1,739 (−0,311, biais non tenu à w256),
  1,916 (−0,134), 1,936 (−0,114), 1,912 (−0,138), dispersions
  0,008–0,026. Observable, biais tenu dès w512, sous-estimation
  stable d'environ 0,13.
- fBm H=0,3, réf graphe 1,7 : évaluable 0,9/0,5/0,1/0,2 selon w,
  médianes 2,66/3,08/4,16/2,20, biais +0,50 à +2,46.
  Non observable à toutes les échelles.
- fBm H=0,7, réf graphe 1,3 : évaluable 1,0/1,0/0,7/1,0,
  médianes 1,47/1,57/1,44/1,99, dispersions 0,23–0,61.
  Non observable à toutes les échelles (dispersion).
- Porte A par échelle : w256 **2/5**, w512 **3/5**, w1024 **3/5**,
  w2048 **3/5** ; exigé >= 4/5 : non tenue partout.

Familles sans attracteur, abstention :
- bruit blanc : évaluable **0/10** à toutes les échelles.
- AR(1) phi=0,9 : évaluable 0,7/0,1/0/0, médianes 3,93 et 5,37
  quand évaluable (saturation).
- marche aléatoire : évaluable 1,0/0,9/0,7/0,7, médianes
  1,90–2,53, dispersions 0,36–0,65 : non observable par dispersion.
- sinus + bruit rapport 1 : évaluable 0,1/0/0/0.
- Porte B : **4/4** non observables à chaque échelle, tenue.

Porte C : meilleure échelle 3/5 = statique d(2048) 3/5,
l'échelle n'apporte pas sur ce banc.

## Provenance et protocole

- Protocole gelé avant résultats :
  `checkpoints/observabilite_d_w/PROTOCOLE_GELE.md`, SHA-256
  `9c2f12fda86fff986685f46e5bd7efd0d8faac1a640f7d3febe1cfc55cb063bd`.
- Amendement avant tout résultat lu (cache 0/360, redémarrage
  machine constaté, coût correlation_d2) : graines réservées
  10 par famille au lieu de 20, calibration non calculée (aucune
  mesure ne l'utilisait), stabilité par moitiés retirée
  (descriptive) ; portes et règle d'abstention inchangées.
  `AMENDEMENT.md`, SHA-256
  `e806c8cc7de5254f2455a7ba96bbc34b9d88388ec39433c88074dc48553d39e4`.
- Graines réservées neuves 2026131201..2026131210, aucune graine
  du banc w précédent recyclée. Générateurs dans le runner
  (sinus, Hénon a=1,4 b=0,3, Lorenz RK4, fBm synthèse spectrale,
  blanc, AR(1), marche). 90 jobs, cache reprenable, résultats
  `resultats.json`.
- Instrument : monolithe 2.15.0 SHA-256
  `4057bcb4c8b706555cfaccbb9c88ea1dd841b1af29c7d9c54714a4c26265c9be`,
  théorie C1–C8 inchangée. Aucune modification.

## Limites et lecture bornée

La référence fBm est la dimension de graphe 2−H ; CorrelationD2 en
plongement ne la lit pas de façon stable ici, et l'abstention le
dit honnêtement. Cela borne d(w) : observable et peu biaisé sur
attracteurs déterministes de basse dimension (cercle, Hénon,
Lorenz), abstention correcte sans attracteur, non observable sur
fBm dans ce périmètre. Ni loi T_log, ni référence 4, ni régime,
prédiction, causalité, clinique. L'ambiguïté réelle du net w
(0/20 électricité, 0/3 parole) reste en vigueur. Rien publié sans
mot de Zackary.
