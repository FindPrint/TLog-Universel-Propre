# Protocole gelé — observabilité de d(w), avant tout nouveau T_log(w)
Date: 2026-12-30 (America/Toronto). Demande Zackary 13:44 EST: les
deux, confirmation d'abord; ce bras s'exécute après le verdict du
bras 1 hydrologie, séquentiel. Instrument: monolithe 2.15.0 SHA-256
4057bcb4c8b706555cfaccbb9c88ea1dd841b1af29c7d9c54714a4c26265c9be;
théorie C1-C8 inchangée. Question: d(w) est-il observable de façon
stable — évaluable, peu dispersé entre séries neuves, peu biaisé
contre une référence connue quand elle existe, et abstention
déclarée quand il ne l'est pas — avant tout nouveau banc T_log(w)?
w mesuré (longueur de fenêtre), jamais libre, jamais ajusté par
domaine. Aucune intégration théorie/code sans porte tenue.

## Définition gelée de d(w)
Identique au banc w du 30 déc.: d(w) = médiane du champ
CorrelationD2 (fonction correlation_d2 méthode A2 du monolithe)
sur segments non chevauchants de longueur w, w dans
{256, 512, 1024, 2048}, série n=8192. Lecture statique de
comparaison: d(2048) seul, même définition.

## Familles synthétiques déclarées, graines disjointes
Calibration: graines 2026131101..2026131120 par famille.
Réservés neufs: graines 2026131201..2026131220 par famille.
Aucune graine du banc w précédent (2026129201..2026129320) recyclée.
Familles à référence connue (dimension de corrélation ou de graphe
publiée, cible de biais):
- sinus pur période 64 + bruit blanc sigma 0,1: référence 1,0
  (cercle limite; bruit faible déclaré).
- Hénon x (a=1,4, b=0,3, transitoire 1000 rejeté): référence 1,21.
- Lorenz x (sigma=10, rho=28, beta=8/3, RK4 pas 0,01, transitoire
  2000 rejeté, sous-échantillon 1 sur 5): référence 2,05.
- fBm H=0,3 (synthèse spectrale): référence graphe 2-H = 1,7.
- fBm H=0,7 (synthèse spectrale): référence graphe 2-H = 1,3.
Familles sans attracteur de basse dimension (abstention attendue):
- bruit blanc gaussien.
- AR(1) phi=0,9.
- marche aléatoire cumulée.
- sinus période 64 + bruit blanc sigma 1,0 (rapport 1, comme le
  banc w précédent mais graines neuves).

## Mesures par famille et par w, réservés seulement pour le verdict
- fraction évaluable: séries réservées avec d(w) fini / 20.
- médiane et dispersion inter-séries: IQR / (|médiane| + 1e-12).
- biais: médiane réservée - référence, familles à référence.
- stabilité intra-série: |d(w) première moitié - d(w) seconde
  moitié| médiane réservée (chaque moitié n=4096, mêmes segments).
- abstention déclarée d'avance, règle unique: une lecture
  famille/w est déclarée NON OBSERVABLE si fraction évaluable
  < 0,90 OU dispersion > 0,15 OU médiane > 3,5 (saturation de
  plongement). Sinon observable. La règle ne voit pas la référence.

## Portes gelées
Porte A (observable là où une référence existe): il existe une
échelle w déclarée où au moins 4 des 5 familles à référence sont
observables selon la règle ET |biais| <= 0,25 pour chacune de ces
familles observables.
Porte B (abstention là où il n'y a pas d'attracteur): à cette même
échelle w, au moins 3 des 4 familles sans attracteur sont déclarées
non observables par la règle.
Porte C (apport de l'échelle contre statique): la meilleure échelle
au sens du nombre de familles à référence observables avec
|biais| <= 0,25 fait strictement mieux que la lecture statique
d(2048), OU d(2048) atteint déjà 5/5 et alors l'échelle n'apporte
rien (verdict borné nommé, pas un échec d'observabilité).
Verdict d'observabilité tenu si A et B tiennent à une même échelle;
C rapportée séparément. Si tenu: d(w) observable dans ce périmètre
synthétique nommé, candidate pour un futur banc T_log(w) sous
nouveau protocole gelé, aucune intégration immédiate. Si non tenu:
d(w) non observable de façon stable dans ce périmètre, aucun
nouveau T_log(w) justifié, aucune entrée théorie/code.
Lecture bornée: ni loi T_log, ni référence 4, ni régime, prédiction,
causalité, clinique. Réel: aucun terrain réel nouveau dans ce bras;
l'ambiguïté réelle du net w (0/20, 0/3) reste le verdict réel en
vigueur. Rien publié sans mot de Zackary.
