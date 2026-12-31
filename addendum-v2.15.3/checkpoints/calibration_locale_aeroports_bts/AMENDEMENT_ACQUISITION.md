# Amendement acquisition — aéroports BTS
Date: 2026-12-30 (America/Toronto), avant toute batterie et avant
tout signe lu. Le transport urllib donne des IncompleteRead
répétés (FAA 4 retries puis succès; BTS 2019-02, 2 retries en
cours au moment de l'arrêt). Amendement de transport seulement:
téléchargement par curl -L --retry 6, tailles vérifiées contre les
HEAD du gel, SHA-256 consignés comme prévu. Sélection FAA déjà
faite sur métadonnée (403 hubs parsés, 62 L/M, 267 N, 80 retenus),
aucune porte, aucun seuil, aucune série modifiés. Fichiers déjà en
cache raw_tmp conservés tels quels.
