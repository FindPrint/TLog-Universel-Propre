# Test étranger indépendant — copie propre chronométrée
Protocole : copie propre (overlay racine + fichiers racine existants + addendum-v2.12.0), aucun contexte oral, commandes du README seulement.
- `python3 tools/verifier_depot.py --selftest` : **OK en 2,7 s** (SHA monolithe, manifeste écart 0, verify rc 0).
- `python3 addendum-v2.12.0/monolith/TLog_Universel_Propre.py --selftest` : **25/25 en 3 min 59 s** sous contention machine (durée variable, nommée dans REPRODUCTION).
Blocages trouvés et corrigés avant retest : exemple sans CSV exécutable → `examples/synthetique.csv` + commande exacte + refus colonne ambiguë expliqué ; version courante vs historique ambiguë → README nomme chemin/SHA ; parcours absent → PARCOURS 5/30/reproduction ; aucun vérificateur → tools/verifier_depot.py échec bruyant.
Limite : test par l'auteur en copie propre, pas un humain externe réel ; à refaire par un tiers.
