# Créer un rendu à valider
Depuis la racine du dépôt, sur ta branche de travail remise à jour (`git fetch origin main && git checkout -f -B TA-BRANCHE origin/main`) :
1. Écris `/tmp/demande.json` (exemples plus bas), puis `python3 studio/creation/creer.py /tmp/demande.json`.
2. REGARDE `/tmp/controle.jpg` : texte lisible, rien de coupé, sens juste, charte respectée. Sinon corrige et relance (remets d'abord le dépôt à jour).
3. `python3 studio/creation/deposer.py ID /tmp/commit.txt /tmp/corps.md` met en ligne et affiche le marqueur à placer dans la réponse du tchat.
Correction d'un rendu existant : même chose avec `"id": "v5"` dans la demande. Le statut repasse toujours à « à valider ».

## Formats
- `image` : publication 1080×1350, Instagram et Facebook. `story` : image 1080×1920, Instagram seulement, sans sondage ni lien cliquable (impossibles automatiquement). `video` : Reel 1080×1920 de 3 à 60 s, Instagram et Facebook, plus TikTok préparé.
- `heure` et `date` : heure de Paris, dans le futur.
- `fond` (facultatif) : photo. Sans fond, courbes de niveau MTBE.
- `"ia": true` si un visuel est généré par IA ; écris alors « Visuel généré par IA » dans chaque légende.

```json
{"format":"image","titre":"Ta suspension est réglée… à l'aveugle ?","date":"2026-12-30","heure":"18:30",
 "surtitre":"Suspension","texte":"Ta suspension est réglée…","accent":"à l'aveugle ?","sous":"Dis-nous en commentaire comment tu fais.",
 "legendes":{"instagram":"…","facebook":"…"}}
```
```json
{"format":"video","titre":"…","date":"2026-12-30","heure":"18:30",
 "scenes":[{"duree":2,"texte":"Accroche","accent":"en bronze ?"},
  {"duree":3,"texte":"Pars des","accent":"bonnes valeurs.","sous":"Une phrase courte.","capture":"studio/captures/sag3.png"}],
 "legendes":{"instagram":"…","facebook":"…","tiktok":"…"}}
```
Vidéo avec les images de seb : `"video_fond":"/chemin/video.mp4"`, `"debut":4` (secondes), `"son":true` pour garder le son. La fin MTBE (logo, inscription) s'ajoute seule ; `"fin":false` la retire. Captures réelles disponibles : `studio/captures/` (regarde-les avant de les choisir, elles contiennent des données de démonstration : dis-le dans la légende).

## Mettre à jour les rapports
`python3 studio/creation/analyser.py /tmp/demande.json /tmp/commit.txt /tmp/corps.md` enregistre ton analyse et les chiffres TikTok dans l'onglet Stats (format en tête du fichier).
