# Réorganisation C1-C5 du monolithe privé — 27 décembre 2026
Go de Zackary 11 h 08. Privé, rien publié. Tests et calibrations hors
monolithe. Original V3.2.4 intact début/fin :
f89401dc3e894aa3c42a909b67e0fb75baa36d65d9d2024ffe09a8ec3fa70464.
Copie avant : 654ca249... 21 658 lignes. Après :
7978b57228c727dfc86ad751b2e7b9afcf0ca4c574d29cef20aff43175a494a9,
21 880 lignes.

## Ce qui a bougé
1. Carte C1-C5 + table des routes en tête du fichier, avant la
   section 01 : ordre logique théorie, donnée, qualification unique
   avant les classes, C1 saturation, C2 criticité, C3
   dynamique-complexité, C4 chaos, C5 nulls, lecture des classes,
   axe, interface ; annexe dormante nommée.
2. Déplacement pur du bloc 20 (trois verdicts, axe) après les blocs
   21 ancres, 22 cassure v3/ancres calibrées, 23 C5 : classes et C5
   d'abord, axe ensuite. Aucun code du bloc modifié.
3. Section 24 qualification unique, route --private-qualification :
   un seul verdict qualifie/non + raisons, appelle les contrats
   existants S55 sceau et contrat de nul, S57 temps, S61 sélection
   prospective et fenêtre Theiler, S62 support D2, sans les réécrire.
   Lieu logique avant C1-C5, lieu physique fin de fichier pour
   dépendances, dit dans la carte et dans la sortie. Sceau source et
   support D2 = avertissements nommés non bloquants. Anciens contrats
   dormants nommés. Autotest 4/4.
4. C5 : section 23 reste le lieu C5 ; anciens nuls section 04 nommés
   dormants dans la carte. Annexe dormante nommée : extensions 07A,
   F3 section 09 moteur témoin, multi-axes 11, loupe 12, nul
   périodique 13, cassure v1/v2.

## Équivalence, aucun changement de comportement
Batterie externe checkpoints/reorg_c1c5/equivalence.py, graines fixes,
avant/après : --verify, --capabilities, --private-ancres,
--private-c5 n-null 2, --private-next sans lien, --mode axe
quantique nulls 9, autotests dev1/2/3/6. Résultat : toutes les
sorties identiques hors durées et empreintes du fichier, codes retour
identiques. Seuls ajouts voulus : route --private-qualification et
son autotest dans l'inventaire. --verify retourne 1 avant et après :
sceau global du parent déjà non vérifié dans la copie privée depuis
les sections 20-23, sections 01-19 vérifiées, pas un nouveau défaut.
Exemple qualification réelle bin200 colonne m : qualifie true,
avertissement S55_sceau_source, S62 D2 AVAILABLE_DESCRIPTIVE.

## Ce qui n'a pas bougé, et pourquoi
- Sections 01-19 intactes, empreintes de section vérifiées : les
  déplacer casserait les sceaux et les dépendances croisées sans gain
  mesuré. Les champs C1-C4 restent dans le registre section 03, pas
  éclatés par classe : ce serait un rewrite, pas un déplacement pur.
- Pas de fusion profonde des moteurs natif et F3, pas de fusion des
  quatre couches de qualification en un seul code : la porte unique
  appelle les contrats existants, elle ne les remplace pas. Le dire
  franchement : c'est une réorganisation lisible et vérifiable, pas
  encore l'architecture finale où chaque formule vit une seule fois
  dans sa classe. Étape suivante possible, section par section avec
  équivalence, sur le mot de Zackary.
