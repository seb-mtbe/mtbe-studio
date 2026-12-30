# MTBE Studio
Appli de validation et de publication des vidéos MTB Explorer (Android : ouvrir la page dans Chrome puis « Installer l'application »).
- `data.json` : vidéos, légendes, statuts, journal. `videos/` : les vidéos (publiques, déjà prêtes à publier).
- `studio/AGENT.md` : brief de l'agent de communication. `studio/montage/` : scripts de montage. `studio/captures/` : banque de captures de l'appli.
- Publication : Actions > Publier (essai à blanc par défaut). Un seul secret à saisir par seb : META_ACCESS_TOKEN (la Page, son jeton et le compte Instagram sont retrouvés automatiquement).
- Aucune clé ni aucun mot de passe dans ce dépôt, qui est public.
- `tchat.js` : onglet Tchat. Chaque message de seb est une fiche (issue) « tchat » du dépôt privé `mtbe-publication`, ses fichiers vont sur la branche `tchat-medias` de ce même dépôt, la réponse de l'agent est un commentaire. L'agent est la tâche Claude « Agent du tchat MTBE Studio », de garde dans un fil Claude et réveillée par le workflow « Sonnette du tchat » du dépôt privé, qui commente la demande de fusion « Sonnette » à garder ouverte (abonnement Claude, sans API payante). Photos réduites et sans position GPS ; une vidéo est envoyée en images clés, plus le fichier d'origine jusqu'à 25 Mo.
