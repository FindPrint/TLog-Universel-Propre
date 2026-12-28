# Dev13 — détendance, désaisonnalisation, prospectif roulant
## Verdict
**NON TENU comme preuve générale. Le prétraitement causal ne crée
pas l'alerte prospective ; prédiction toujours non démontrée.**
Protocole gelé avant résultats SHA 9a9ee82e…, mêmes 3 domaines
dev12, fenêtre roulante causale, seuil quantile 90 première moitié,
prospectif seconde moitié, horizon 24 mois/26 semaines, critères
sens>=0,5 spec>=0,8 écrits avant. Privé, monolithe inchangé.
## Résultats brut -> prétraité
- Climat n=825, 47 positions prospectives : événement défini
  présent 47/47, spécificité indéfinie. Sensibilité brut 0,979 ->
  prétraité 0,319. La tendance rend l'événement trivial : limite
  de définition nommée, pas une réussite brute.
- Solaire n=3335, 256 positions : sens 0,165 -> 0,204,
  spec 0,699 -> 0,660. Critères non tenus.
- Finance n=1408, 141 positions : sens 0,547 -> 0,512,
  spec 0,491 -> 0,600. Sensibilité tenue, spécificité non.
## Lecture
Détendance/désaisonnalisation causales améliorent la spécificité
finance, dégradent le climat trivial, ne séparent pas le solaire.
L'événement futur en niveau est confondu par la tendance climat ;
prochaine définition à geler : événement sur résidus prétraités
des deux côtés, jamais recyclée ici après lecture.
Fichiers checkpoints/dev13/ protocole, script, resultats.json.
